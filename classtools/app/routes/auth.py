"""
Routes xác thực: Đăng nhập, Đăng ký, Đăng xuất, Hồ sơ
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.forms import LoginForm, RegisterForm, ProfileForm, ChangePasswordForm

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Đăng nhập"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Tên đăng nhập hoặc mật khẩu không đúng.', 'danger')
            return redirect(url_for('auth.login'))

        if not user.is_active:
            flash('Tài khoản của bạn đã bị khóa. Vui lòng liên hệ quản trị viên.', 'warning')
            return redirect(url_for('auth.login'))

        login_user(user)
        flash(f'Chào mừng {user.full_name} đã đăng nhập!', 'success')

        # Redirect về trang trước đó hoặc dashboard
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect(url_for('main.dashboard'))

    return render_template('auth/login.html', form=form, title='Đăng nhập')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Đăng ký tài khoản sinh viên"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = RegisterForm()
    if form.validate_on_submit():
        # Kiểm tra username đã tồn tại
        if User.query.filter_by(username=form.username.data).first():
            flash('Tên đăng nhập đã tồn tại.', 'danger')
            return redirect(url_for('auth.register'))

        # Kiểm tra email đã tồn tại
        if User.query.filter_by(email=form.email.data).first():
            flash('Email đã được sử dụng.', 'danger')
            return redirect(url_for('auth.register'))

        # Kiểm tra mã sinh viên đã tồn tại
        if form.student_code.data:
            if User.query.filter_by(student_code=form.student_code.data).first():
                flash('Mã sinh viên đã tồn tại.', 'danger')
                return redirect(url_for('auth.register'))

        # Tạo user mới (mặc định role = student)
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            role='student',
            student_code=form.student_code.data or None,
            phone=form.phone.data or None
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash('Đăng ký thành công! Vui lòng đăng nhập.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form, title='Đăng ký')


@auth_bp.route('/logout')
@login_required
def logout():
    """Đăng xuất"""
    logout_user()
    flash('Bạn đã đăng xuất.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Xem và cập nhật hồ sơ cá nhân"""
    form = ProfileForm(obj=current_user)
    password_form = ChangePasswordForm()

    if form.validate_on_submit() and 'submit' in request.form:
        # Kiểm tra email trùng
        existing = User.query.filter(
            User.email == form.email.data,
            User.id != current_user.id
        ).first()
        if existing:
            flash('Email đã được sử dụng bởi tài khoản khác.', 'danger')
            return redirect(url_for('auth.profile'))

        current_user.full_name = form.full_name.data
        current_user.email = form.email.data
        current_user.phone = form.phone.data
        db.session.commit()
        flash('Cập nhật hồ sơ thành công!', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html', form=form,
                           password_form=password_form, title='Hồ sơ cá nhân')


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """Đổi mật khẩu"""
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Mật khẩu hiện tại không đúng.', 'danger')
            return redirect(url_for('auth.profile'))

        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash('Đổi mật khẩu thành công!', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{error}', 'danger')

    return redirect(url_for('auth.profile'))
