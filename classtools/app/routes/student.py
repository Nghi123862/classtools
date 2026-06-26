"""
Routes Sinh viên: Xem khóa học, điểm, hoạt động
"""
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import (Enrollment, Assignment, Grade, ClassSubject,
                         ActivityLog, Prediction)

student_bp = Blueprint('student', __name__)


@student_bp.route('/my-courses')
@login_required
def my_courses():
    """Danh sách khóa học đang tham gia"""
    if current_user.role != 'student':
        flash('Chức năng này chỉ dành cho sinh viên.', 'warning')
        return redirect(url_for('main.dashboard'))

    enrollments = Enrollment.query.filter_by(
        student_id=current_user.id
    ).order_by(Enrollment.enrolled_at.desc()).all()

    courses = []
    for enrollment in enrollments:
        cs = enrollment.class_subject

        # Tính điểm trung bình
        grades = Grade.query.filter_by(enrollment_id=enrollment.id).all()
        total_weighted = 0
        total_weight = 0
        graded_count = 0
        for g in grades:
            if g.score is not None:
                graded_count += 1
                if g.assignment and g.assignment.weight > 0:
                    normalized = (g.score / g.assignment.max_score) * 10
                    total_weighted += normalized * g.assignment.weight
                    total_weight += g.assignment.weight

        avg = (total_weighted / total_weight) if total_weight > 0 else None

        total_assignments = Assignment.query.filter_by(
            class_subject_id=cs.id).count()

        courses.append({
            'enrollment': enrollment,
            'class_subject': cs,
            'class_': cs.class_,
            'subject': cs.subject,
            'teacher': cs.teacher,
            'avg_score': avg,
            'graded_count': graded_count,
            'total_assignments': total_assignments
        })

    return render_template('student/my_courses.html',
                           courses=courses,
                           title='Khóa học của tôi')


@student_bp.route('/course/<int:cs_id>')
@login_required
def course_detail(cs_id):
    """Chi tiết khóa học: bài tập và điểm"""
    if current_user.role != 'student':
        flash('Chức năng này chỉ dành cho sinh viên.', 'warning')
        return redirect(url_for('main.dashboard'))

    cs = db.session.get(ClassSubject, cs_id)
    if not cs:
        flash('Không tìm thấy khóa học.', 'danger')
        return redirect(url_for('student.my_courses'))

    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        class_subject_id=cs_id
    ).first()

    if not enrollment:
        flash('Bạn chưa ghi danh vào khóa học này.', 'warning')
        return redirect(url_for('student.my_courses'))

    # Lấy bài tập và điểm
    assignments = Assignment.query.filter_by(
        class_subject_id=cs_id
    ).order_by(Assignment.created_at).all()

    grades_info = []
    total_weighted = 0
    total_weight = 0
    for a in assignments:
        grade = Grade.query.filter_by(
            enrollment_id=enrollment.id,
            assignment_id=a.id
        ).first()

        if grade and grade.score is not None and a.weight > 0:
            normalized = (grade.score / a.max_score) * 10
            total_weighted += normalized * a.weight
            total_weight += a.weight

        grades_info.append({
            'assignment': a,
            'grade': grade
        })

    avg_score = (total_weighted / total_weight) if total_weight > 0 else None

    # Dự đoán gần đây
    predictions = Prediction.query.filter_by(
        student_id=current_user.id,
        class_subject_id=cs_id
    ).order_by(Prediction.predicted_at.desc()).limit(5).all()

    return render_template('student/course_detail.html',
                           cs=cs, enrollment=enrollment,
                           grades_info=grades_info,
                           avg_score=avg_score,
                           predictions=predictions,
                           title=f'{cs.subject.subject_name}')


@student_bp.route('/grades')
@login_required
def my_grades():
    """Tổng hợp điểm tất cả môn"""
    if current_user.role != 'student':
        flash('Chức năng này chỉ dành cho sinh viên.', 'warning')
        return redirect(url_for('main.dashboard'))

    enrollments = Enrollment.query.filter_by(
        student_id=current_user.id
    ).all()

    all_grades = []
    overall_total = 0
    overall_count = 0

    for enrollment in enrollments:
        cs = enrollment.class_subject
        grades = Grade.query.filter_by(enrollment_id=enrollment.id).all()

        total_weighted = 0
        total_weight = 0
        for g in grades:
            if g.score is not None and g.assignment and g.assignment.weight > 0:
                normalized = (g.score / g.assignment.max_score) * 10
                total_weighted += normalized * g.assignment.weight
                total_weight += g.assignment.weight

        avg = (total_weighted / total_weight) if total_weight > 0 else None
        if avg is not None:
            overall_total += avg
            overall_count += 1

        all_grades.append({
            'class_subject': cs,
            'class_': cs.class_,
            'subject': cs.subject,
            'avg_score': avg,
            'status': enrollment.status,
            'grades_count': len([g for g in grades if g.score is not None])
        })

    overall_avg = (overall_total / overall_count) if overall_count > 0 else None

    return render_template('student/my_grades.html',
                           all_grades=all_grades,
                           overall_avg=overall_avg,
                           title='Bảng điểm tổng hợp')


@student_bp.route('/activities')
@login_required
def my_activities():
    """Lịch sử hoạt động"""
    if current_user.role != 'student':
        flash('Chức năng này chỉ dành cho sinh viên.', 'warning')
        return redirect(url_for('main.dashboard'))

    activities = ActivityLog.query.filter_by(
        student_id=current_user.id
    ).order_by(ActivityLog.activity_date.desc()).limit(50).all()

    # Thống kê
    total_activities = ActivityLog.query.filter_by(student_id=current_user.id).count()
    total_duration = db.session.query(
        db.func.sum(ActivityLog.duration_minutes)
    ).filter_by(student_id=current_user.id).scalar() or 0

    stats = {
        'total_activities': total_activities,
        'total_duration': total_duration,
        'login_count': ActivityLog.query.filter_by(
            student_id=current_user.id, activity_type='login').count(),
        'submission_count': ActivityLog.query.filter_by(
            student_id=current_user.id, activity_type='submit_assignment').count(),
    }

    return render_template('student/my_activities.html',
                           activities=activities, stats=stats,
                           title='Lịch sử hoạt động')


@student_bp.route('/predictions')
@login_required
def my_predictions():
    """Xem các dự đoán của mình"""
    if current_user.role != 'student':
        flash('Chức năng này chỉ dành cho sinh viên.', 'warning')
        return redirect(url_for('main.dashboard'))

    predictions = Prediction.query.filter_by(
        student_id=current_user.id
    ).order_by(Prediction.predicted_at.desc()).all()

    return render_template('student/my_predictions.html',
                           predictions=predictions,
                           title='Kết quả dự đoán')
