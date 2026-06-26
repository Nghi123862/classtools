"""
Routes Quản trị: Quản lý Users, Classes, Subjects, ClassSubjects
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import (User, Class, Subject, ClassSubject, Enrollment)
from app.forms import UserForm, ClassForm, SubjectForm, ClassSubjectForm, EnrollmentForm
from app.utils import admin_required

admin_bp = Blueprint('admin', __name__)


# ============================================================
# QUẢN LÝ NGƯỜI DÙNG
# ============================================================
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """Danh sách người dùng"""
    page = request.args.get('page', 1, type=int)
    role_filter = request.args.get('role', '')
    search = request.args.get('search', '')

    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if search:
        query = query.filter(
            db.or_(
                User.username.ilike(f'%{search}%'),
                User.full_name.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                User.student_code.ilike(f'%{search}%')
            )
        )

    users_pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('admin/users.html',
                           users=users_pagination,
                           role_filter=role_filter,
                           search=search,
                           title='Quản lý người dùng')


@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    """Tạo người dùng mới"""
    form = UserForm()
    if form.validate_on_submit():
        # Kiểm tra username
        if User.query.filter_by(username=form.username.data).first():
            flash('Tên đăng nhập đã tồn tại.', 'danger')
            return render_template('admin/user_form.html', form=form,
                                   title='Tạo người dùng')

        # Kiểm tra email
        if User.query.filter_by(email=form.email.data).first():
            flash('Email đã được sử dụng.', 'danger')
            return render_template('admin/user_form.html', form=form,
                                   title='Tạo người dùng')

        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            role=form.role.data,
            student_code=form.student_code.data or None,
            phone=form.phone.data or None,
            is_active=form.is_active.data
        )
        # Mật khẩu mặc định hoặc do admin đặt
        password = form.password.data if form.password.data else '123456'
        user.set_password(password)

        db.session.add(user)
        db.session.commit()
        flash(f'Tạo người dùng "{user.full_name}" thành công!', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/user_form.html', form=form,
                           title='Tạo người dùng')


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    """Sửa thông tin người dùng"""
    user = db.session.get(User, user_id)
    if not user:
        flash('Không tìm thấy người dùng.', 'danger')
        return redirect(url_for('admin.users'))

    form = UserForm(obj=user)
    if form.validate_on_submit():
        # Kiểm tra username trùng
        existing = User.query.filter(
            User.username == form.username.data,
            User.id != user_id
        ).first()
        if existing:
            flash('Tên đăng nhập đã tồn tại.', 'danger')
            return render_template('admin/user_form.html', form=form,
                                   user=user, title='Sửa người dùng')

        # Kiểm tra email trùng
        existing = User.query.filter(
            User.email == form.email.data,
            User.id != user_id
        ).first()
        if existing:
            flash('Email đã được sử dụng.', 'danger')
            return render_template('admin/user_form.html', form=form,
                                   user=user, title='Sửa người dùng')

        user.username = form.username.data
        user.email = form.email.data
        user.full_name = form.full_name.data
        user.role = form.role.data
        user.student_code = form.student_code.data or None
        user.phone = form.phone.data or None
        user.is_active = form.is_active.data

        # Đổi mật khẩu nếu có nhập
        if form.password.data:
            user.set_password(form.password.data)

        db.session.commit()
        flash(f'Cập nhật người dùng "{user.full_name}" thành công!', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/user_form.html', form=form,
                           user=user, title='Sửa người dùng')


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Xóa người dùng"""
    user = db.session.get(User, user_id)
    if not user:
        flash('Không tìm thấy người dùng.', 'danger')
        return redirect(url_for('admin.users'))

    if user.id == current_user.id:
        flash('Không thể xóa tài khoản của chính mình.', 'danger')
        return redirect(url_for('admin.users'))

    name = user.full_name
    db.session.delete(user)
    db.session.commit()
    flash(f'Đã xóa người dùng "{name}".', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['POST'])
@login_required
@admin_required
def toggle_user_active(user_id):
    """Kích hoạt / khóa tài khoản"""
    user = db.session.get(User, user_id)
    if not user:
        flash('Không tìm thấy người dùng.', 'danger')
        return redirect(url_for('admin.users'))

    if user.id == current_user.id:
        flash('Không thể khóa tài khoản của chính mình.', 'danger')
        return redirect(url_for('admin.users'))

    user.is_active = not user.is_active
    db.session.commit()
    status = 'kích hoạt' if user.is_active else 'khóa'
    flash(f'Đã {status} tài khoản "{user.full_name}".', 'success')
    return redirect(url_for('admin.users'))


# ============================================================
# QUẢN LÝ LỚP HỌC
# ============================================================
@admin_bp.route('/classes')
@login_required
@admin_required
def classes():
    """Danh sách lớp học"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')

    query = Class.query
    if search:
        query = query.filter(
            db.or_(
                Class.class_name.ilike(f'%{search}%'),
                Class.class_code.ilike(f'%{search}%')
            )
        )

    classes_pagination = query.order_by(Class.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    teachers = User.query.filter_by(role='teacher', is_active=True).order_by(User.full_name).all()
    students = User.query.filter_by(role='student', is_active=True).order_by(User.full_name).all()

    return render_template('admin/classes.html',
                           classes=classes_pagination,
                           teachers=teachers,
                           students=students,
                           search=search,
                           title='Quản lý lớp học')


@admin_bp.route('/classes/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_class():
    """Tạo lớp học mới"""
    form = ClassForm()
    # Populate teacher choices
    teachers = User.query.filter_by(role='teacher', is_active=True).all()
    form.teacher_id.choices = [(0, '-- Chọn giảng viên --')] + \
                               [(t.id, t.full_name) for t in teachers]

    if form.validate_on_submit():
        if Class.query.filter_by(class_code=form.class_code.data).first():
            flash('Mã lớp đã tồn tại.', 'danger')
            return render_template('admin/class_form.html', form=form,
                                   title='Tạo lớp học')

        cls = Class(
            class_name=form.class_name.data,
            class_code=form.class_code.data,
            teacher_id=form.teacher_id.data if form.teacher_id.data != 0 else None,
            semester=form.semester.data,
            academic_year=form.academic_year.data
        )
        db.session.add(cls)
        db.session.commit()
        flash(f'Tạo lớp "{cls.class_name}" thành công!', 'success')
        return redirect(url_for('admin.classes'))

    return render_template('admin/class_form.html', form=form,
                           title='Tạo lớp học')


@admin_bp.route('/classes/<int:class_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_class(class_id):
    """Sửa lớp học"""
    cls = db.session.get(Class, class_id)
    if not cls:
        flash('Không tìm thấy lớp học.', 'danger')
        return redirect(url_for('admin.classes'))

    form = ClassForm(obj=cls)
    teachers = User.query.filter_by(role='teacher', is_active=True).all()
    form.teacher_id.choices = [(0, '-- Chọn giảng viên --')] + \
                               [(t.id, t.full_name) for t in teachers]

    if form.validate_on_submit():
        existing = Class.query.filter(
            Class.class_code == form.class_code.data,
            Class.id != class_id
        ).first()
        if existing:
            flash('Mã lớp đã tồn tại.', 'danger')
            return render_template('admin/class_form.html', form=form,
                                   cls=cls, title='Sửa lớp học')

        cls.class_name = form.class_name.data
        cls.class_code = form.class_code.data
        cls.teacher_id = form.teacher_id.data if form.teacher_id.data != 0 else None
        cls.semester = form.semester.data
        cls.academic_year = form.academic_year.data
        db.session.commit()
        flash(f'Cập nhật lớp "{cls.class_name}" thành công!', 'success')
        return redirect(url_for('admin.classes'))

    return render_template('admin/class_form.html', form=form,
                           cls=cls, title='Sửa lớp học')


@admin_bp.route('/classes/<int:class_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_class(class_id):
    """Xóa lớp học"""
    cls = db.session.get(Class, class_id)
    if not cls:
        flash('Không tìm thấy lớp học.', 'danger')
        return redirect(url_for('admin.classes'))

    name = cls.class_name
    db.session.delete(cls)
    db.session.commit()
    flash(f'Đã xóa lớp "{name}".', 'success')
    return redirect(url_for('admin.classes'))


@admin_bp.route('/classes/assign-students', methods=['POST'])
@login_required
@admin_required
def assign_students():
    """Phân phối sinh viên vào tất cả các lớp-môn của lớp học"""
    class_id = request.form.get('class_id', type=int)
    student_ids = request.form.getlist('student_ids')

    cls = db.session.get(Class, class_id)
    if not cls:
        flash('Không tìm thấy lớp học.', 'danger')
        return redirect(url_for('admin.classes'))

    class_subjects = ClassSubject.query.filter_by(class_id=class_id).all()
    if not class_subjects:
        flash('Lớp học này chưa được gán môn học nào. Hãy gán môn học trước khi phân công sinh viên.', 'warning')
        return redirect(url_for('admin.classes'))

    enrollment_count = 0
    for student_id in student_ids:
        for cs in class_subjects:
            existing = Enrollment.query.filter_by(
                student_id=student_id,
                class_subject_id=cs.id
            ).first()
            if not existing:
                enrollment = Enrollment(student_id=student_id, class_subject_id=cs.id)
                db.session.add(enrollment)
                enrollment_count += 1

    db.session.commit()
    flash(f'Đã ghi danh các sinh viên vào {len(class_subjects)} lớp-môn (tổng cộng {enrollment_count} lượt ghi danh).', 'success')
    return redirect(url_for('admin.classes'))


# ============================================================
# QUẢN LÝ MÔN HỌC
# ============================================================
@admin_bp.route('/subjects')
@login_required
@admin_required
def subjects():
    """Danh sách môn học"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')

    query = Subject.query
    if search:
        query = query.filter(
            db.or_(
                Subject.subject_name.ilike(f'%{search}%'),
                Subject.subject_code.ilike(f'%{search}%')
            )
        )

    subjects_pagination = query.order_by(Subject.subject_name).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('admin/subjects.html',
                           subjects=subjects_pagination,
                           search=search,
                           title='Quản lý môn học')


@admin_bp.route('/subjects/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_subject():
    """Tạo môn học mới"""
    form = SubjectForm()
    if form.validate_on_submit():
        if Subject.query.filter_by(subject_code=form.subject_code.data).first():
            flash('Mã môn học đã tồn tại.', 'danger')
            return render_template('admin/subject_form.html', form=form,
                                   title='Tạo môn học')

        subject = Subject(
            subject_name=form.subject_name.data,
            subject_code=form.subject_code.data,
            credits=form.credits.data,
            description=form.description.data
        )
        db.session.add(subject)
        db.session.commit()
        flash(f'Tạo môn học "{subject.subject_name}" thành công!', 'success')
        return redirect(url_for('admin.subjects'))

    return render_template('admin/subject_form.html', form=form,
                           title='Tạo môn học')


@admin_bp.route('/subjects/<int:subject_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_subject(subject_id):
    """Sửa môn học"""
    subject = db.session.get(Subject, subject_id)
    if not subject:
        flash('Không tìm thấy môn học.', 'danger')
        return redirect(url_for('admin.subjects'))

    form = SubjectForm(obj=subject)
    if form.validate_on_submit():
        existing = Subject.query.filter(
            Subject.subject_code == form.subject_code.data,
            Subject.id != subject_id
        ).first()
        if existing:
            flash('Mã môn học đã tồn tại.', 'danger')
            return render_template('admin/subject_form.html', form=form,
                                   subject=subject, title='Sửa môn học')

        subject.subject_name = form.subject_name.data
        subject.subject_code = form.subject_code.data
        subject.credits = form.credits.data
        subject.description = form.description.data
        db.session.commit()
        flash(f'Cập nhật môn học "{subject.subject_name}" thành công!', 'success')
        return redirect(url_for('admin.subjects'))

    return render_template('admin/subject_form.html', form=form,
                           subject=subject, title='Sửa môn học')


@admin_bp.route('/subjects/<int:subject_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_subject(subject_id):
    """Xóa môn học"""
    subject = db.session.get(Subject, subject_id)
    if not subject:
        flash('Không tìm thấy môn học.', 'danger')
        return redirect(url_for('admin.subjects'))

    name = subject.subject_name
    db.session.delete(subject)
    db.session.commit()
    flash(f'Đã xóa môn học "{name}".', 'success')
    return redirect(url_for('admin.subjects'))


# ============================================================
# QUẢN LÝ LỚP-MÔN (ClassSubject)
# ============================================================
@admin_bp.route('/class-subjects')
@login_required
@admin_required
def class_subjects():
    """Danh sách lớp-môn"""
    page = request.args.get('page', 1, type=int)
    class_subjects_pagination = ClassSubject.query.order_by(
        ClassSubject.academic_year.desc(),
        ClassSubject.semester.desc()
    ).paginate(page=page, per_page=20, error_out=False)

    return render_template('admin/class_subjects.html',
                           class_subjects=class_subjects_pagination,
                           title='Quản lý lớp-môn')


@admin_bp.route('/class-subjects/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_class_subject():
    """Gán môn học cho lớp"""
    form = ClassSubjectForm()
    # Populate choices
    form.class_id.choices = [(c.id, f'{c.class_code} - {c.class_name}')
                              for c in Class.query.order_by(Class.class_name).all()]
    form.subject_id.choices = [(s.id, f'{s.subject_code} - {s.subject_name}')
                                for s in Subject.query.order_by(Subject.subject_name).all()]
    teachers = User.query.filter_by(role='teacher', is_active=True).all()
    form.teacher_id.choices = [(0, '-- Chọn giảng viên --')] + \
                               [(t.id, t.full_name) for t in teachers]

    if form.validate_on_submit():
        # Kiểm tra trùng
        existing = ClassSubject.query.filter_by(
            class_id=form.class_id.data,
            subject_id=form.subject_id.data,
            semester=form.semester.data,
            academic_year=form.academic_year.data
        ).first()
        if existing:
            flash('Lớp-Môn này đã tồn tại trong học kỳ này.', 'danger')
            return render_template('admin/class_subject_form.html', form=form,
                                   title='Gán môn học cho lớp')

        cs = ClassSubject(
            class_id=form.class_id.data,
            subject_id=form.subject_id.data,
            teacher_id=form.teacher_id.data if form.teacher_id.data != 0 else None,
            semester=form.semester.data,
            academic_year=form.academic_year.data
        )
        db.session.add(cs)
        db.session.commit()
        flash('Gán môn học cho lớp thành công!', 'success')
        return redirect(url_for('admin.class_subjects'))

    return render_template('admin/class_subject_form.html', form=form,
                           title='Gán môn học cho lớp')


@admin_bp.route('/class-subjects/<int:cs_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_class_subject(cs_id):
    """Xóa lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs:
        flash('Không tìm thấy lớp-môn.', 'danger')
        return redirect(url_for('admin.class_subjects'))

    db.session.delete(cs)
    db.session.commit()
    flash('Đã xóa lớp-môn.', 'success')
    return redirect(url_for('admin.class_subjects'))


# ============================================================
# GHI DANH SINH VIÊN
# ============================================================
@admin_bp.route('/enrollments/<int:cs_id>')
@login_required
@admin_required
def enrollments(cs_id):
    """Danh sách sinh viên ghi danh trong 1 lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    if not cs:
        flash('Không tìm thấy lớp-môn.', 'danger')
        return redirect(url_for('admin.class_subjects'))

    enrolled = Enrollment.query.filter_by(class_subject_id=cs_id).all()

    # Sinh viên chưa ghi danh
    enrolled_ids = [e.student_id for e in enrolled]
    available_students = User.query.filter(
        User.role == 'student',
        User.is_active == True,
        ~User.id.in_(enrolled_ids) if enrolled_ids else True
    ).order_by(User.full_name).all()

    return render_template('admin/enrollments.html',
                           cs=cs, enrolled=enrolled,
                           available_students=available_students,
                           title='Quản lý ghi danh')


@admin_bp.route('/enrollments/<int:cs_id>/add/<int:student_id>', methods=['POST'])
@login_required
@admin_required
def add_enrollment(cs_id, student_id):
    """Ghi danh sinh viên vào lớp-môn"""
    cs = db.session.get(ClassSubject, cs_id)
    student = db.session.get(User, student_id)

    if not cs or not student:
        flash('Không tìm thấy lớp-môn hoặc sinh viên.', 'danger')
        return redirect(url_for('admin.class_subjects'))

    existing = Enrollment.query.filter_by(
        student_id=student_id,
        class_subject_id=cs_id
    ).first()
    if existing:
        flash('Sinh viên đã ghi danh trong lớp-môn này.', 'warning')
        return redirect(url_for('admin.enrollments', cs_id=cs_id))

    enrollment = Enrollment(student_id=student_id, class_subject_id=cs_id)
    db.session.add(enrollment)
    db.session.commit()
    flash(f'Đã ghi danh "{student.full_name}" vào lớp-môn.', 'success')
    return redirect(url_for('admin.enrollments', cs_id=cs_id))


@admin_bp.route('/enrollments/<int:enrollment_id>/remove', methods=['POST'])
@login_required
@admin_required
def remove_enrollment(enrollment_id):
    """Hủy ghi danh"""
    enrollment = db.session.get(Enrollment, enrollment_id)
    if not enrollment:
        flash('Không tìm thấy ghi danh.', 'danger')
        return redirect(url_for('admin.class_subjects'))

    cs_id = enrollment.class_subject_id
    db.session.delete(enrollment)
    db.session.commit()
    flash('Đã hủy ghi danh.', 'success')
    return redirect(url_for('admin.enrollments', cs_id=cs_id))
