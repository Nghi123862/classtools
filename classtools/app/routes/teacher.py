"""
Routes Giảng viên: Quản lý lớp, sinh viên, chấm điểm
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import (User, ClassSubject, Enrollment, Assignment, Grade, Prediction)
from app.forms import AssignmentForm, GradeForm
from app.utils import teacher_required

teacher_bp = Blueprint('teacher', __name__)


@teacher_bp.route('/my-classes')
@login_required
@teacher_required
def my_classes():
    """Danh sách lớp-môn của giảng viên"""
    class_subjects = ClassSubject.query.filter_by(
        teacher_id=current_user.id
    ).order_by(ClassSubject.academic_year.desc(), ClassSubject.semester.desc()).all()

    # Thêm thông tin số sinh viên cho mỗi lớp-môn
    cs_info = []
    for cs in class_subjects:
        student_count = cs.enrollments.filter_by(status='active').count()
        assignment_count = cs.assignments.count()
        cs_info.append({
            'class_subject': cs,
            'class_': cs.class_,
            'subject': cs.subject,
            'student_count': student_count,
            'assignment_count': assignment_count
        })

    return render_template('teacher/my_classes.html',
                           cs_info=cs_info,
                           title='Lớp học của tôi')


@teacher_bp.route('/class/<int:cs_id>')
@login_required
@teacher_required
def class_detail(cs_id):
    """Chi tiết lớp-môn: sinh viên, bài tập, điểm"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs or cs.teacher_id != current_user.id:
        flash('Không tìm thấy lớp-môn hoặc bạn không phụ trách lớp này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    # Danh sách sinh viên
    enrollments = Enrollment.query.filter_by(
        class_subject_id=cs_id, status='active'
    ).all()

    # Danh sách bài tập
    assignments = Assignment.query.filter_by(
        class_subject_id=cs_id
    ).order_by(Assignment.created_at).all()

    # Bảng điểm
    grade_data = []
    for enrollment in enrollments:
        student = enrollment.student
        student_grades = {}
        for assignment in assignments:
            grade = Grade.query.filter_by(
                enrollment_id=enrollment.id,
                assignment_id=assignment.id
            ).first()
            student_grades[assignment.id] = grade

        # Tính điểm trung bình có trọng số
        total_weighted = 0
        total_weight = 0
        for a in assignments:
            g = student_grades.get(a.id)
            if g and g.score is not None and a.weight > 0:
                normalized = (g.score / a.max_score) * 10
                total_weighted += normalized * a.weight
                total_weight += a.weight

        avg = (total_weighted / total_weight) if total_weight > 0 else None

        grade_data.append({
            'enrollment': enrollment,
            'student': student,
            'grades': student_grades,
            'average': avg
        })

    return render_template('teacher/class_detail.html',
                           cs=cs, enrollments=enrollments,
                           assignments=assignments,
                           grade_data=grade_data,
                           title=f'{cs.class_.class_name} - {cs.subject.subject_name}')


@teacher_bp.route('/class/<int:cs_id>/students')
@login_required
@teacher_required
def class_students(cs_id):
    """Danh sách sinh viên trong lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs or cs.teacher_id != current_user.id:
        flash('Không tìm thấy lớp-môn hoặc bạn không phụ trách lớp này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    enrollments = Enrollment.query.filter_by(
        class_subject_id=cs_id
    ).all()

    return render_template('teacher/class_students.html',
                           cs=cs, enrollments=enrollments,
                           title='Danh sách sinh viên')


# ============================================================
# QUẢN LÝ BÀI TẬP / KIỂM TRA
# ============================================================
@teacher_bp.route('/class/<int:cs_id>/assignments')
@login_required
@teacher_required
def assignments(cs_id):
    """Danh sách bài tập của lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs or cs.teacher_id != current_user.id:
        flash('Không tìm thấy lớp-môn hoặc bạn không phụ trách lớp này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    assignments_list = Assignment.query.filter_by(
        class_subject_id=cs_id
    ).order_by(Assignment.created_at).all()

    return render_template('teacher/assignments.html',
                           cs=cs, assignments=assignments_list,
                           title='Bài tập & Kiểm tra')


@teacher_bp.route('/class/<int:cs_id>/assignments/create', methods=['GET', 'POST'])
@login_required
@teacher_required
def create_assignment(cs_id):
    """Tạo bài tập mới"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs or cs.teacher_id != current_user.id:
        flash('Không tìm thấy lớp-môn hoặc bạn không phụ trách lớp này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    form = AssignmentForm()
    if form.validate_on_submit():
        assignment = Assignment(
            class_subject_id=cs_id,
            title=form.title.data,
            description=form.description.data,
            type=form.type.data,
            max_score=form.max_score.data,
            weight=form.weight.data
        )
        db.session.add(assignment)
        db.session.commit()
        flash(f'Tạo "{assignment.title}" thành công!', 'success')
        return redirect(url_for('teacher.assignments', cs_id=cs_id))

    return render_template('teacher/assignment_form.html',
                           form=form, cs=cs,
                           title='Tạo bài tập')


@teacher_bp.route('/assignments/<int:assignment_id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
def edit_assignment(assignment_id):
    """Sửa bài tập"""
    assignment = db.session.get(Assignment, assignment_id)
    if not assignment:
        flash('Không tìm thấy bài tập.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    cs = assignment.class_subject
    if cs.teacher_id != current_user.id:
        flash('Bạn không phụ trách lớp-môn này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    form = AssignmentForm(obj=assignment)
    if form.validate_on_submit():
        assignment.title = form.title.data
        assignment.description = form.description.data
        assignment.type = form.type.data
        assignment.max_score = form.max_score.data
        assignment.weight = form.weight.data
        db.session.commit()
        flash(f'Cập nhật "{assignment.title}" thành công!', 'success')
        return redirect(url_for('teacher.assignments', cs_id=cs.id))

    return render_template('teacher/assignment_form.html',
                           form=form, cs=cs, assignment=assignment,
                           title='Sửa bài tập')


@teacher_bp.route('/assignments/<int:assignment_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_assignment(assignment_id):
    """Xóa bài tập"""
    assignment = db.session.get(Assignment, assignment_id)
    if not assignment:
        flash('Không tìm thấy bài tập.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    cs = assignment.class_subject
    if cs.teacher_id != current_user.id:
        flash('Bạn không phụ trách lớp-môn này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    cs_id = cs.id
    title = assignment.title
    db.session.delete(assignment)
    db.session.commit()
    flash(f'Đã xóa "{title}".', 'success')
    return redirect(url_for('teacher.assignments', cs_id=cs_id))


# ============================================================
# CHẤM ĐIỂM
# ============================================================
@teacher_bp.route('/assignments/<int:assignment_id>/grade', methods=['GET', 'POST'])
@login_required
@teacher_required
def grade_assignment(assignment_id):
    """Chấm điểm cho 1 bài tập - tất cả sinh viên"""
    assignment = db.session.get(Assignment, assignment_id)
    if not assignment:
        flash('Không tìm thấy bài tập.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    cs = assignment.class_subject
    if cs.teacher_id != current_user.id:
        flash('Bạn không phụ trách lớp-môn này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    # Lấy tất cả enrollment
    enrollments = Enrollment.query.filter_by(
        class_subject_id=cs.id, status='active'
    ).all()

    if request.method == 'POST':
        count = 0
        for enrollment in enrollments:
            score_key = f'score_{enrollment.id}'
            feedback_key = f'feedback_{enrollment.id}'

            score_value = request.form.get(score_key)
            feedback_value = request.form.get(feedback_key, '')

            if score_value is not None and score_value.strip() != '':
                try:
                    score = float(score_value)
                    if score < 0 or score > assignment.max_score:
                        continue

                    # Tìm hoặc tạo grade
                    grade = Grade.query.filter_by(
                        enrollment_id=enrollment.id,
                        assignment_id=assignment_id
                    ).first()

                    if grade:
                        grade.score = score
                        grade.feedback = feedback_value
                        grade.graded_by = current_user.id
                    else:
                        grade = Grade(
                            enrollment_id=enrollment.id,
                            assignment_id=assignment_id,
                            score=score,
                            feedback=feedback_value,
                            graded_by=current_user.id
                        )
                        db.session.add(grade)
                    count += 1
                except (ValueError, TypeError):
                    continue

        db.session.commit()
        flash(f'Đã lưu điểm cho {count} sinh viên.', 'success')
        return redirect(url_for('teacher.grade_assignment', assignment_id=assignment_id))

    # Lấy điểm hiện có
    grade_data = []
    for enrollment in enrollments:
        grade = Grade.query.filter_by(
            enrollment_id=enrollment.id,
            assignment_id=assignment_id
        ).first()
        grade_data.append({
            'enrollment': enrollment,
            'student': enrollment.student,
            'grade': grade
        })

    return render_template('teacher/grade_assignment.html',
                           assignment=assignment, cs=cs,
                           grade_data=grade_data,
                           title=f'Chấm điểm: {assignment.title}')


@teacher_bp.route('/student/<int:student_id>/class/<int:cs_id>')
@login_required
@teacher_required
def student_detail(student_id, cs_id):
    """Xem chi tiết điểm 1 sinh viên trong 1 lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs or cs.teacher_id != current_user.id:
        flash('Không tìm thấy lớp-môn hoặc bạn không phụ trách lớp này.', 'danger')
        return redirect(url_for('teacher.my_classes'))

    student = db.session.get(User, student_id)
    if not student:
        flash('Không tìm thấy sinh viên.', 'danger')
        return redirect(url_for('teacher.class_detail', cs_id=cs_id))

    enrollment = Enrollment.query.filter_by(
        student_id=student_id, class_subject_id=cs_id
    ).first()

    if not enrollment:
        flash('Sinh viên chưa ghi danh vào lớp-môn này.', 'warning')
        return redirect(url_for('teacher.class_detail', cs_id=cs_id))

    # Lấy tất cả điểm
    assignments = Assignment.query.filter_by(class_subject_id=cs_id).all()
    grades = []
    for a in assignments:
        g = Grade.query.filter_by(
            enrollment_id=enrollment.id, assignment_id=a.id
        ).first()
        grades.append({'assignment': a, 'grade': g})

    # Dự đoán gần đây
    predictions = Prediction.query.filter_by(
        student_id=student_id, class_subject_id=cs_id
    ).order_by(Prediction.predicted_at.desc()).limit(5).all()

    return render_template('teacher/student_detail.html',
                           student=student, cs=cs, enrollment=enrollment,
                           grades=grades, predictions=predictions,
                           title=f'Chi tiết: {student.full_name}')
