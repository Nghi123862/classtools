"""
Routes Dự đoán: Dự đoán sinh viên, dự đoán lớp, lịch sử, thông tin model
"""
import json
from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import (User, ClassSubject, Enrollment, Assignment, Grade,
                         ActivityLog, Prediction)
from app.utils import teacher_or_admin_required, get_grade_letter, get_risk_level

predictions_bp = Blueprint('predictions', __name__)


def _compute_features(student_id, cs_id):
    """
    Tính toán feature vector cho dự đoán.
    Trả về dict các features.
    """
    enrollment = Enrollment.query.filter_by(
        student_id=student_id, class_subject_id=cs_id
    ).first()

    if not enrollment:
        return None

    # Lấy điểm hiện có
    grades = Grade.query.filter_by(enrollment_id=enrollment.id).all()
    assignments = Assignment.query.filter_by(class_subject_id=cs_id).all()

    # Feature 1: Điểm trung bình hiện tại
    scores = []
    for g in grades:
        if g.score is not None and g.assignment:
            normalized = (g.score / g.assignment.max_score) * 10
            scores.append(normalized)
    avg_score = sum(scores) / len(scores) if scores else 5.0

    # Feature 2: Số bài đã nộp / tổng bài
    total_assignments = len(assignments)
    completed = len([g for g in grades if g.score is not None])
    completion_rate = (completed / total_assignments * 100) if total_assignments > 0 else 0

    # Feature 3: Điểm homework trung bình
    hw_scores = []
    for g in grades:
        if g.score is not None and g.assignment and g.assignment.type == 'homework':
            hw_scores.append((g.score / g.assignment.max_score) * 10)
    avg_homework = sum(hw_scores) / len(hw_scores) if hw_scores else 5.0

    # Feature 4: Điểm quiz trung bình
    quiz_scores = []
    for g in grades:
        if g.score is not None and g.assignment and g.assignment.type == 'quiz':
            quiz_scores.append((g.score / g.assignment.max_score) * 10)
    avg_quiz = sum(quiz_scores) / len(quiz_scores) if quiz_scores else 5.0

    # Feature 5: Điểm midterm
    midterm_score = None
    for g in grades:
        if g.score is not None and g.assignment and g.assignment.type == 'midterm':
            midterm_score = (g.score / g.assignment.max_score) * 10
            break
    if midterm_score is None:
        midterm_score = avg_score  # Dùng trung bình nếu chưa có

    # Feature 6: Hoạt động
    activity_count = ActivityLog.query.filter_by(
        student_id=student_id, class_subject_id=cs_id
    ).count()

    total_duration = db.session.query(
        db.func.sum(ActivityLog.duration_minutes)
    ).filter_by(
        student_id=student_id, class_subject_id=cs_id
    ).scalar() or 0

    return {
        'avg_score': round(avg_score, 2),
        'completion_rate': round(completion_rate, 2),
        'avg_homework': round(avg_homework, 2),
        'avg_quiz': round(avg_quiz, 2),
        'midterm_score': round(midterm_score, 2),
        'activity_count': activity_count,
        'total_duration': total_duration,
        'completed_assignments': completed,
        'total_assignments': total_assignments
    }


def _map_to_ml_features(db_features, student_id):
    """Ánh xạ các thuộc tính từ database sang định dạng ML model yêu cầu"""
    # Đếm số môn đang học
    num_courses = Enrollment.query.filter_by(student_id=student_id, status='active').count() or 1
    
    # Tính toán attendance_rate dựa trên log hoạt động (hoạt động tốt -> đi học đầy đủ)
    attendance_rate = min(db_features['activity_count'] / 12 * 100, 100.0)
    if attendance_rate < 50:
        attendance_rate = 50.0 + (db_features['activity_count'] * 3.0)
    attendance_rate = min(attendance_rate, 100.0)
    
    # Tính login_frequency (số lần/tuần, giả sử học kỳ đã trôi qua 4 tuần)
    login_frequency = min(db_features['activity_count'] / 4, 15.0)
    
    # Tính study_hours (số giờ/tuần)
    study_hours = min((db_features['total_duration'] / 60) / 4, 25.0)
    
    return {
        'avg_assignment_score': db_features['avg_homework'],
        'avg_quiz_score': db_features['avg_quiz'],
        'midterm_score': db_features['midterm_score'],
        'attendance_rate': round(attendance_rate, 1),
        'assignment_submission_rate': db_features['completion_rate'],
        'login_frequency': round(login_frequency, 1),
        'study_hours': round(study_hours, 1),
        'previous_gpa': db_features['avg_score'],  # Dùng điểm trung bình hiện tại làm ước lượng GPA trước
        'num_courses': num_courses
    }


def _simple_predict(features):
    """
    Dự đoán đơn giản (rule-based) khi chưa có ML model.
    Trả về predicted_score, confidence.
    """
    # Weighted combination
    score = (
        features['avg_score'] * 0.35 +
        features['midterm_score'] * 0.25 +
        features['avg_homework'] * 0.15 +
        features['avg_quiz'] * 0.15 +
        (features['completion_rate'] / 100 * 10) * 0.05 +
        min(features['activity_count'] / 20, 1) * 10 * 0.05
    )

    # Clamp
    score = max(0, min(10, score))

    # Confidence based on data availability
    data_points = features['completed_assignments']
    if data_points >= 8:
        confidence = 0.85
    elif data_points >= 5:
        confidence = 0.70
    elif data_points >= 3:
        confidence = 0.55
    else:
        confidence = 0.40

    return round(score, 2), confidence


@predictions_bp.route('/predict-student', methods=['GET', 'POST'])
@login_required
@teacher_or_admin_required
def predict_student():
    """Dự đoán kết quả cho 1 sinh viên"""
    if request.method == 'POST':
        student_id = request.form.get('student_id', type=int)
        cs_id = request.form.get('class_subject_id', type=int)

        if not student_id or not cs_id:
            flash('Vui lòng chọn sinh viên và lớp-môn.', 'warning')
            return redirect(url_for('predictions.predict_student'))

        # Tính features từ DB
        features = _compute_features(student_id, cs_id)
        if features is None:
            flash('Sinh viên chưa ghi danh vào lớp-môn này.', 'danger')
            return redirect(url_for('predictions.predict_student'))

        # Thử dự báo bằng mô hình học máy ML thực tế
        try:
            from app.ml.predict import get_predictor
            predictor = get_predictor()
            
            if predictor.is_loaded:
                ml_input = _map_to_ml_features(features, student_id)
                res = predictor.predict(ml_input)
                predicted_score = res['predicted_score']
                predicted_grade = res['predicted_grade']
                risk_level = res['risk_level']
                confidence = res['confidence']
                feature_importance = res['feature_importance']
                # Định dạng tên feature hiển thị cho đẹp
                feature_display_names = {
                    'avg_assignment_score': 'Điểm bài tập TB',
                    'avg_quiz_score': 'Điểm trắc nghiệm TB',
                    'midterm_score': 'Điểm kiểm tra giữa kỳ',
                    'attendance_rate': 'Tỷ lệ chuyên cần (%)',
                    'assignment_submission_rate': 'Tỷ lệ hoàn thành (%)',
                    'login_frequency': 'Tần suất đăng nhập/tuần',
                    'study_hours': 'Số giờ tự học/tuần',
                    'previous_gpa': 'Điểm GPA học kỳ trước',
                    'num_courses': 'Số lượng môn học đăng ký'
                }
                feature_importance = {feature_display_names.get(k, k): v for k, v in feature_importance.items()}
                model_version = f"ML ({predictor.get_model_info().get('model_type', 'RandomForest')})"
            else:
                raise Exception("ML model not loaded")
        except Exception as e:
            # Fallback sang mô hình rule-based
            print(f"[predictions] Fallback sang rule-based do: {e}")
            predicted_score, confidence = _simple_predict(features)
            predicted_grade = get_grade_letter(predicted_score)
            risk_level = get_risk_level(predicted_score)
            feature_importance = {
                'Điểm trung bình hiện tại': 0.35,
                'Điểm giữa kỳ': 0.25,
                'Điểm bài tập': 0.15,
                'Điểm kiểm tra': 0.15,
                'Tỷ lệ hoàn thành': 0.05,
                'Mức độ hoạt động': 0.05
            }
            model_version = 'rule-based-v1'

        # Lưu kết quả dự đoán vào Database
        prediction = Prediction(
            student_id=student_id,
            class_subject_id=cs_id,
            predicted_score=predicted_score,
            predicted_grade=predicted_grade,
            confidence=confidence,
            risk_level=risk_level,
            feature_importance=json.dumps(feature_importance, ensure_ascii=False),
            model_version=model_version
        )
        db.session.add(prediction)
        db.session.commit()

        student = db.session.get(User, student_id)
        cs = db.session.get(ClassSubject, cs_id)

        return render_template('predictions/result.html',
                               prediction=prediction,
                               student=student, cs=cs,
                               features=features,
                               feature_importance=feature_importance,
                               title='Kết quả dự đoán')

    # GET - form chọn sinh viên và lớp-môn
    if current_user.role == 'admin':
        class_subjects = ClassSubject.query.all()
    else:
        class_subjects = ClassSubject.query.filter_by(
            teacher_id=current_user.id
        ).all()

    # Lấy danh sách sinh viên theo lớp-môn
    students_by_cs = {}
    for cs in class_subjects:
        enrollments = Enrollment.query.filter_by(
            class_subject_id=cs.id, status='active'
        ).all()
        students_by_cs[cs.id] = [
            {'id': e.student.id, 'name': e.student.full_name,
             'code': e.student.student_code}
            for e in enrollments
        ]

    return render_template('predictions/predict.html',
                           class_subjects=class_subjects,
                           students_by_cs=students_by_cs,
                           title='Dự đoán sinh viên')


@predictions_bp.route('/predict-class', methods=['GET', 'POST'])
@login_required
@teacher_or_admin_required
def predict_class():
    """Dự đoán kết quả cho cả lớp"""
    if request.method == 'POST':
        cs_id = request.form.get('class_subject_id', type=int)
        if not cs_id:
            flash('Vui lòng chọn lớp-môn.', 'warning')
            return redirect(url_for('predictions.predict_class'))

        cs = db.session.get(ClassSubject, cs_id)
        if not cs:
            flash('Không tìm thấy lớp-môn.', 'danger')
            return redirect(url_for('predictions.predict_class'))

        enrollments = Enrollment.query.filter_by(
            class_subject_id=cs_id, status='active'
        ).all()

        results = []
        risk_counts = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}

        for enrollment in enrollments:
            features = _compute_features(enrollment.student_id, cs_id)
            if features is None:
                continue

            # Thử dự đoán bằng mô hình học máy ML thực tế
            try:
                from app.ml.predict import get_predictor
                predictor = get_predictor()
                
                if predictor.is_loaded:
                    ml_input = _map_to_ml_features(features, enrollment.student_id)
                    res = predictor.predict(ml_input)
                    predicted_score = res['predicted_score']
                    predicted_grade = res['predicted_grade']
                    risk_level = res['risk_level']
                    confidence = res['confidence']
                    feature_importance = res['feature_importance']
                    model_version = f"ML ({predictor.get_model_info().get('model_type', 'RandomForest')})"
                else:
                    raise Exception("ML model not loaded")
            except Exception as e:
                predicted_score, confidence = _simple_predict(features)
                predicted_grade = get_grade_letter(predicted_score)
                risk_level = get_risk_level(predicted_score)
                feature_importance = {'avg_score': features['avg_score']}
                model_version = 'rule-based-v1'

            risk_counts[risk_level] += 1

            # Lưu prediction
            prediction = Prediction(
                student_id=enrollment.student_id,
                class_subject_id=cs_id,
                predicted_score=predicted_score,
                predicted_grade=predicted_grade,
                confidence=confidence,
                risk_level=risk_level,
                feature_importance=json.dumps(feature_importance, ensure_ascii=False),
                model_version=model_version
            )
            db.session.add(prediction)

            results.append({
                'student': enrollment.student,
                'prediction': prediction,
                'features': features
            })

        db.session.commit()

        # Sắp xếp theo điểm dự đoán (thấp trước = rủi ro cao)
        results.sort(key=lambda x: x['prediction'].predicted_score)

        # Thống kê lớp
        all_scores = [r['prediction'].predicted_score for r in results]
        class_stats = {
            'total_students': len(results),
            'avg_predicted': round(sum(all_scores) / len(all_scores), 2) if all_scores else 0,
            'min_predicted': round(min(all_scores), 2) if all_scores else 0,
            'max_predicted': round(max(all_scores), 2) if all_scores else 0,
            'risk_counts': risk_counts
        }

        return render_template('predictions/class_result.html',
                               cs=cs, results=results,
                               class_stats=class_stats,
                               title=f'Dự đoán lớp: {cs.subject.subject_name}')

    # GET
    if current_user.role == 'admin':
        class_subjects = ClassSubject.query.all()
    else:
        class_subjects = ClassSubject.query.filter_by(
            teacher_id=current_user.id
        ).all()

    return render_template('predictions/predict_class.html',
                           class_subjects=class_subjects,
                           title='Dự đoán cả lớp')


@predictions_bp.route('/history')
@login_required
@teacher_or_admin_required
def prediction_history():
    """Lịch sử dự đoán"""
    page = request.args.get('page', 1, type=int)
    cs_filter = request.args.get('cs_id', type=int)

    query = Prediction.query

    # Filter theo quyền
    if current_user.role == 'teacher':
        teacher_cs_ids = [cs.id for cs in ClassSubject.query.filter_by(
            teacher_id=current_user.id
        ).all()]
        query = query.filter(Prediction.class_subject_id.in_(teacher_cs_ids))

    if cs_filter:
        query = query.filter_by(class_subject_id=cs_filter)

    predictions = query.order_by(
        Prediction.predicted_at.desc()
    ).paginate(page=page, per_page=20, error_out=False)

    # Lấy danh sách lớp-môn cho filter
    if current_user.role == 'admin':
        class_subjects = ClassSubject.query.all()
    else:
        class_subjects = ClassSubject.query.filter_by(
            teacher_id=current_user.id
        ).all()

    return render_template('predictions/history.html',
                           predictions=predictions,
                           class_subjects=class_subjects,
                           cs_filter=cs_filter,
                           title='Lịch sử dự đoán')


@predictions_bp.route('/model-info')
@login_required
@teacher_or_admin_required
def model_info():
    """Thông tin model ML"""
    # Thống kê predictions
    total_predictions = Prediction.query.count()
    recent_predictions = Prediction.query.order_by(
        Prediction.predicted_at.desc()
    ).limit(10).all()

    # Phân bố risk level
    risk_distribution = {}
    for level in ['low', 'medium', 'high', 'critical']:
        risk_distribution[level] = Prediction.query.filter_by(
            risk_level=level
        ).count()

    # Model versions
    versions = db.session.query(
        Prediction.model_version,
        db.func.count(Prediction.id)
    ).group_by(Prediction.model_version).all()

    model_versions = [{'version': v, 'count': c} for v, c in versions]

    # Kiểm tra trạng thái ML model thực tế
    current_model = 'Rule-based v1 (Dự đoán dựa trên quy tắc)'
    description = 'Mô hình dự đoán kết quả học tập dựa trên điểm số hiện tại, tỷ lệ hoàn thành bài tập, và mức độ hoạt động của sinh viên.'
    features_used = [
        'Điểm trung bình hiện tại (35%)',
        'Điểm giữa kỳ (25%)',
        'Điểm bài tập trung bình (15%)',
        'Điểm kiểm tra trung bình (15%)',
        'Tỷ lệ hoàn thành bài tập (5%)',
        'Mức độ hoạt động (5%)'
    ]
    best_model_suffix = 'logisticregression'

    try:
        from app.ml.predict import get_predictor
        predictor = get_predictor()
        if predictor.is_loaded:
            ml_info = predictor.get_model_info()
            model_type = ml_info.get('model_type', 'RandomForestClassifier')
            best_model_name = ml_info.get('best_model_name', 'Random Forest')
            accuracy_val = ml_info.get('accuracy', 0.85)
            f1_val = ml_info.get('f1', 0.85)
            
            best_model_suffix = best_model_name.lower().replace(' ', '')
            current_model = f"ML Model: {best_model_name} (Học Máy)"
            description = (f"Mô hình học máy phân loại và dự đoán xếp loại của sinh viên học phần. "
                           f"Thuật toán tối ưu hiện tại: {model_type}. "
                           f"Độ chính xác (Accuracy): {accuracy_val:.2%}, chỉ số F1-Score: {f1_val:.2%}.")
            features_used = [
                'Điểm bài tập TB (avg_assignment_score)',
                'Điểm trắc nghiệm TB (avg_quiz_score)',
                'Điểm kiểm tra giữa kỳ (midterm_score)',
                'Tỷ lệ chuyên cần (attendance_rate)',
                'Tỷ lệ hoàn thành bài tập (assignment_submission_rate)',
                'Tần suất đăng nhập/tuần (login_frequency)',
                'Số giờ tự học/tuần (study_hours)',
                'Điểm GPA học kỳ trước (previous_gpa)',
                'Số lượng môn học đăng ký (num_courses)'
            ]
    except Exception as e:
        print(f"[predictions] Không thể load thông tin ML model: {e}")

    info = {
        'current_model': current_model,
        'description': description,
        'features_used': features_used,
        'total_predictions': total_predictions,
        'risk_distribution': risk_distribution,
        'model_versions': model_versions,
        'best_model_suffix': best_model_suffix
    }

    return render_template('predictions/model_info.html',
                           info=info,
                           recent_predictions=recent_predictions,
                           title='Thông tin mô hình')
