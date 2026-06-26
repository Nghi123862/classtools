"""
Routes chính: Trang chủ, Dashboard theo vai trò
"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import User, Class, Subject, ClassSubject, Enrollment, Grade, Assignment, Prediction

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Trang chủ - redirect về dashboard nếu đã đăng nhập"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard theo vai trò người dùng"""
    if current_user.role == 'admin':
        return _admin_dashboard()
    elif current_user.role == 'teacher':
        return _teacher_dashboard()
    else:
        return _student_dashboard()


def _admin_dashboard():
    """Dashboard cho Admin"""
    stats = {
        'total_users': User.query.count(),
        'total_students': User.query.filter_by(role='student').count(),
        'total_teachers': User.query.filter_by(role='teacher').count(),
        'total_classes': Class.query.count(),
        'total_subjects': Subject.query.count(),
        'total_enrollments': Enrollment.query.filter_by(status='active').count(),
    }
    # Người dùng mới nhất
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()

    return render_template('dashboard/admin.html',
                           stats=stats, recent_users=recent_users,
                           title='Dashboard Quản trị')


def _teacher_dashboard():
    """Dashboard cho Giảng viên"""
    # Các lớp-môn giảng viên phụ trách
    my_class_subjects = ClassSubject.query.filter_by(
        teacher_id=current_user.id
    ).all()

    # Thống kê
    total_students = 0
    pending_grades = 0
    for cs in my_class_subjects:
        total_students += cs.enrollments.filter_by(status='active').count()
        # Đếm bài chưa chấm
        for assignment in cs.assignments.all():
            enrolled = cs.enrollments.filter_by(status='active').count()
            graded = Grade.query.join(Enrollment).filter(
                Enrollment.class_subject_id == cs.id,
                Grade.assignment_id == assignment.id
            ).count()
            pending_grades += max(0, enrolled - graded)

    stats = {
        'total_class_subjects': len(my_class_subjects),
        'total_students': total_students,
        'pending_grades': pending_grades,
    }

    # Dự đoán gần đây
    recent_predictions = Prediction.query.join(ClassSubject).filter(
        ClassSubject.teacher_id == current_user.id
    ).order_by(Prediction.predicted_at.desc()).limit(5).all()

    return render_template('dashboard/teacher.html',
                           stats=stats,
                           my_class_subjects=my_class_subjects,
                           recent_predictions=recent_predictions,
                           title='Dashboard Giảng viên')


def _student_dashboard():
    """Dashboard cho Sinh viên"""
    # Các khóa học đang tham gia
    my_enrollments = Enrollment.query.filter_by(
        student_id=current_user.id,
        status='active'
    ).all()

    # Tính điểm trung bình cho mỗi lớp-môn
    courses_info = []
    for enrollment in my_enrollments:
        cs = enrollment.class_subject
        grades = Grade.query.filter_by(enrollment_id=enrollment.id).all()

        total_weighted_score = 0
        total_weight = 0
        for g in grades:
            if g.score is not None and g.assignment and g.assignment.weight > 0:
                # Quy đổi về thang 10
                normalized = (g.score / g.assignment.max_score) * 10
                total_weighted_score += normalized * g.assignment.weight
                total_weight += g.assignment.weight

        avg_score = (total_weighted_score / total_weight) if total_weight > 0 else None

        courses_info.append({
            'enrollment': enrollment,
            'class_subject': cs,
            'class_': cs.class_,
            'subject': cs.subject,
            'grades_count': len(grades),
            'avg_score': avg_score
        })

    # Dự đoán gần đây
    recent_predictions = Prediction.query.filter_by(
        student_id=current_user.id
    ).order_by(Prediction.predicted_at.desc()).limit(5).all()

    stats = {
        'total_courses': len(my_enrollments),
        'total_predictions': Prediction.query.filter_by(student_id=current_user.id).count(),
    }

    return render_template('dashboard/student.html',
                           stats=stats,
                           courses_info=courses_info,
                           recent_predictions=recent_predictions,
                           title='Dashboard Sinh viên')
