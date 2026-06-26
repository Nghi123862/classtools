"""
Routes Điểm: Nhập điểm, cập nhật, danh sách theo lớp-môn
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import (ClassSubject, Enrollment, Assignment, Grade, User)
from app.forms import GradeForm
from app.utils import teacher_or_admin_required

grades_bp = Blueprint('grades', __name__)


@grades_bp.route('/class-subject/<int:cs_id>')
@login_required
@teacher_or_admin_required
def grade_list(cs_id):
    """Bảng điểm tổng hợp cho 1 lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs:
        flash('Không tìm thấy lớp-môn.', 'danger')
        return redirect(url_for('main.dashboard'))

    # Kiểm tra quyền: admin hoặc giảng viên phụ trách
    if current_user.role == 'teacher' and cs.teacher_id != current_user.id:
        flash('Bạn không phụ trách lớp-môn này.', 'danger')
        return redirect(url_for('main.dashboard'))

    # Lấy danh sách sinh viên và bài tập
    enrollments = Enrollment.query.filter_by(
        class_subject_id=cs_id, status='active'
    ).all()
    assignments = Assignment.query.filter_by(
        class_subject_id=cs_id
    ).order_by(Assignment.type, Assignment.created_at).all()

    # Xây dựng bảng điểm
    grade_table = []
    for enrollment in enrollments:
        student = enrollment.student
        row = {
            'student': student,
            'enrollment': enrollment,
            'grades': {},
            'average': None
        }

        total_weighted = 0
        total_weight = 0

        for assignment in assignments:
            grade = Grade.query.filter_by(
                enrollment_id=enrollment.id,
                assignment_id=assignment.id
            ).first()
            row['grades'][assignment.id] = grade

            if grade and grade.score is not None and assignment.weight > 0:
                normalized = (grade.score / assignment.max_score) * 10
                total_weighted += normalized * assignment.weight
                total_weight += assignment.weight

        row['average'] = (total_weighted / total_weight) if total_weight > 0 else None
        grade_table.append(row)

    # Sắp xếp theo tên
    grade_table.sort(key=lambda x: x['student'].full_name)

    return render_template('grades/list.html',
                           cs=cs, assignments=assignments,
                           grade_table=grade_table,
                           title=f'Bảng điểm: {cs.subject.subject_name}')


@grades_bp.route('/edit/<int:enrollment_id>/<int:assignment_id>', methods=['GET', 'POST'])
@login_required
@teacher_or_admin_required
def edit_grade(enrollment_id, assignment_id):
    """Nhập/sửa điểm cho 1 sinh viên, 1 bài tập"""
    enrollment = db.session.get(Enrollment, enrollment_id)
    assignment = db.session.get(Assignment, assignment_id)

    if not enrollment or not assignment:
        flash('Không tìm thấy thông tin ghi danh hoặc bài tập.', 'danger')
        return redirect(url_for('main.dashboard'))

    cs = enrollment.class_subject
    if current_user.role == 'teacher' and cs.teacher_id != current_user.id:
        flash('Bạn không phụ trách lớp-môn này.', 'danger')
        return redirect(url_for('main.dashboard'))

    # Tìm grade hiện có hoặc tạo mới
    grade = Grade.query.filter_by(
        enrollment_id=enrollment_id,
        assignment_id=assignment_id
    ).first()

    form = GradeForm(obj=grade)

    if form.validate_on_submit():
        score = form.score.data
        if score > assignment.max_score:
            flash(f'Điểm không được vượt quá {assignment.max_score}.', 'danger')
            return render_template('grades/edit.html',
                                   form=form, enrollment=enrollment,
                                   assignment=assignment, grade=grade,
                                   title='Nhập điểm')

        if grade:
            grade.score = score
            grade.feedback = form.feedback.data
            grade.graded_by = current_user.id
        else:
            grade = Grade(
                enrollment_id=enrollment_id,
                assignment_id=assignment_id,
                score=score,
                feedback=form.feedback.data,
                graded_by=current_user.id
            )
            db.session.add(grade)

        db.session.commit()
        flash('Lưu điểm thành công!', 'success')
        return redirect(url_for('grades.grade_list', cs_id=cs.id))

    return render_template('grades/edit.html',
                           form=form, enrollment=enrollment,
                           assignment=assignment, grade=grade,
                           title='Nhập điểm')


@grades_bp.route('/bulk-edit/<int:cs_id>/<int:assignment_id>', methods=['GET', 'POST'])
@login_required
@teacher_or_admin_required
def bulk_edit_grades(cs_id, assignment_id):
    """Nhập điểm hàng loạt cho 1 bài tập"""
    cs = db.session.get(ClassSubject, cs_id)
    assignment = db.session.get(Assignment, assignment_id)

    if not cs or not assignment:
        flash('Không tìm thấy lớp-môn hoặc bài tập.', 'danger')
        return redirect(url_for('main.dashboard'))

    if current_user.role == 'teacher' and cs.teacher_id != current_user.id:
        flash('Bạn không phụ trách lớp-môn này.', 'danger')
        return redirect(url_for('main.dashboard'))

    enrollments = Enrollment.query.filter_by(
        class_subject_id=cs_id, status='active'
    ).all()

    if request.method == 'POST':
        count = 0
        for enrollment in enrollments:
            score_key = f'score_{enrollment.id}'
            feedback_key = f'feedback_{enrollment.id}'

            score_value = request.form.get(score_key, '').strip()
            feedback_value = request.form.get(feedback_key, '')

            if score_value:
                try:
                    score = float(score_value)
                    if score < 0 or score > assignment.max_score:
                        continue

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
        return redirect(url_for('grades.grade_list', cs_id=cs_id))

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

    grade_data.sort(key=lambda x: x['student'].full_name)

    return render_template('grades/bulk_edit.html',
                           cs=cs, assignment=assignment,
                           grade_data=grade_data,
                           title=f'Nhập điểm: {assignment.title}')


@grades_bp.route('/student/<int:student_id>/summary')
@login_required
def student_grade_summary(student_id):
    """Tổng hợp điểm của sinh viên (cho teacher/admin xem)"""
    # Kiểm tra quyền
    if current_user.role == 'student' and current_user.id != student_id:
        flash('Bạn chỉ có thể xem điểm của mình.', 'danger')
        return redirect(url_for('main.dashboard'))

    student = db.session.get(User, student_id)
    if not student:
        flash('Không tìm thấy sinh viên.', 'danger')
        return redirect(url_for('main.dashboard'))

    enrollments = Enrollment.query.filter_by(student_id=student_id).all()

    summary = []
    for enrollment in enrollments:
        cs = enrollment.class_subject
        grades = Grade.query.filter_by(enrollment_id=enrollment.id).all()

        total_weighted = 0
        total_weight = 0
        grade_details = []
        for g in grades:
            if g.score is not None and g.assignment:
                if g.assignment.weight > 0:
                    normalized = (g.score / g.assignment.max_score) * 10
                    total_weighted += normalized * g.assignment.weight
                    total_weight += g.assignment.weight
                grade_details.append({
                    'assignment': g.assignment,
                    'score': g.score,
                    'feedback': g.feedback
                })

        avg = (total_weighted / total_weight) if total_weight > 0 else None

        summary.append({
            'class_subject': cs,
            'subject': cs.subject,
            'class_': cs.class_,
            'average': avg,
            'grades': grade_details,
            'status': enrollment.status
        })

    return render_template('grades/student_summary.html',
                           student=student, summary=summary,
                           title=f'Bảng điểm: {student.full_name}')
