"""
WTForms cho ClassTools LMS
"""
from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, SelectField, TextAreaField,
                     IntegerField, FloatField, BooleanField, DateTimeField,
                     SubmitField, HiddenField)
from wtforms.validators import (DataRequired, Email, Length, EqualTo,
                                 Optional, NumberRange, ValidationError)


# ============================================================
# AUTH FORMS - Đăng nhập / Đăng ký
# ============================================================
class LoginForm(FlaskForm):
    """Form đăng nhập"""
    username = StringField('Tên đăng nhập', validators=[
        DataRequired(message='Vui lòng nhập tên đăng nhập'),
        Length(min=3, max=64, message='Tên đăng nhập từ 3-64 ký tự')
    ])
    password = PasswordField('Mật khẩu', validators=[
        DataRequired(message='Vui lòng nhập mật khẩu')
    ])
    submit = SubmitField('Đăng nhập')


class RegisterForm(FlaskForm):
    """Form đăng ký tài khoản"""
    username = StringField('Tên đăng nhập', validators=[
        DataRequired(message='Vui lòng nhập tên đăng nhập'),
        Length(min=3, max=64, message='Tên đăng nhập từ 3-64 ký tự')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Vui lòng nhập email'),
        Email(message='Email không hợp lệ')
    ])
    full_name = StringField('Họ và tên', validators=[
        DataRequired(message='Vui lòng nhập họ và tên'),
        Length(min=2, max=128)
    ])
    password = PasswordField('Mật khẩu', validators=[
        DataRequired(message='Vui lòng nhập mật khẩu'),
        Length(min=6, message='Mật khẩu ít nhất 6 ký tự')
    ])
    password_confirm = PasswordField('Xác nhận mật khẩu', validators=[
        DataRequired(message='Vui lòng xác nhận mật khẩu'),
        EqualTo('password', message='Mật khẩu xác nhận không khớp')
    ])
    student_code = StringField('Mã sinh viên', validators=[
        Optional(), Length(max=20)
    ])
    phone = StringField('Số điện thoại', validators=[
        Optional(), Length(max=20)
    ])
    submit = SubmitField('Đăng ký')


class ProfileForm(FlaskForm):
    """Form cập nhật hồ sơ cá nhân"""
    full_name = StringField('Họ và tên', validators=[
        DataRequired(message='Vui lòng nhập họ và tên'),
        Length(min=2, max=128)
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Vui lòng nhập email'),
        Email(message='Email không hợp lệ')
    ])
    phone = StringField('Số điện thoại', validators=[
        Optional(), Length(max=20)
    ])
    submit = SubmitField('Cập nhật')


class ChangePasswordForm(FlaskForm):
    """Form đổi mật khẩu"""
    current_password = PasswordField('Mật khẩu hiện tại', validators=[
        DataRequired(message='Vui lòng nhập mật khẩu hiện tại')
    ])
    new_password = PasswordField('Mật khẩu mới', validators=[
        DataRequired(message='Vui lòng nhập mật khẩu mới'),
        Length(min=6, message='Mật khẩu ít nhất 6 ký tự')
    ])
    confirm_password = PasswordField('Xác nhận mật khẩu mới', validators=[
        DataRequired(message='Vui lòng xác nhận mật khẩu mới'),
        EqualTo('new_password', message='Mật khẩu xác nhận không khớp')
    ])
    submit = SubmitField('Đổi mật khẩu')


# ============================================================
# ADMIN FORMS - Quản lý người dùng
# ============================================================
class UserForm(FlaskForm):
    """Form tạo/sửa người dùng (Admin)"""
    username = StringField('Tên đăng nhập', validators=[
        DataRequired(message='Vui lòng nhập tên đăng nhập'),
        Length(min=3, max=64)
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Vui lòng nhập email'),
        Email(message='Email không hợp lệ')
    ])
    full_name = StringField('Họ và tên', validators=[
        DataRequired(message='Vui lòng nhập họ và tên'),
        Length(min=2, max=128)
    ])
    role = SelectField('Vai trò', choices=[
        ('student', 'Sinh viên'),
        ('teacher', 'Giảng viên'),
        ('admin', 'Quản trị viên')
    ], validators=[DataRequired()])
    student_code = StringField('Mã sinh viên', validators=[
        Optional(), Length(max=20)
    ])
    phone = StringField('Số điện thoại', validators=[
        Optional(), Length(max=20)
    ])
    password = PasswordField('Mật khẩu', validators=[
        Optional(), Length(min=6, message='Mật khẩu ít nhất 6 ký tự')
    ])
    is_active = BooleanField('Kích hoạt', default=True)
    submit = SubmitField('Lưu')


# ============================================================
# CLASS FORMS - Quản lý lớp học
# ============================================================
class ClassForm(FlaskForm):
    """Form tạo/sửa lớp học"""
    class_name = StringField('Tên lớp', validators=[
        DataRequired(message='Vui lòng nhập tên lớp'),
        Length(min=2, max=128)
    ])
    class_code = StringField('Mã lớp', validators=[
        DataRequired(message='Vui lòng nhập mã lớp'),
        Length(min=2, max=20)
    ])
    teacher_id = SelectField('Giảng viên phụ trách', coerce=int, validators=[
        Optional()
    ])
    semester = SelectField('Học kỳ', choices=[
        ('HK1', 'Học kỳ 1'),
        ('HK2', 'Học kỳ 2'),
        ('HK3', 'Học kỳ hè')
    ], validators=[DataRequired()])
    academic_year = IntegerField('Năm học', validators=[
        DataRequired(message='Vui lòng nhập năm học'),
        NumberRange(min=2020, max=2030)
    ])
    submit = SubmitField('Lưu')


# ============================================================
# SUBJECT FORMS - Quản lý môn học
# ============================================================
class SubjectForm(FlaskForm):
    """Form tạo/sửa môn học"""
    subject_name = StringField('Tên môn học', validators=[
        DataRequired(message='Vui lòng nhập tên môn học'),
        Length(min=2, max=128)
    ])
    subject_code = StringField('Mã môn học', validators=[
        DataRequired(message='Vui lòng nhập mã môn học'),
        Length(min=2, max=20)
    ])
    credits = IntegerField('Số tín chỉ', validators=[
        DataRequired(message='Vui lòng nhập số tín chỉ'),
        NumberRange(min=1, max=10, message='Số tín chỉ từ 1-10')
    ])
    description = TextAreaField('Mô tả', validators=[Optional()])
    submit = SubmitField('Lưu')


# ============================================================
# CLASS-SUBJECT FORMS
# ============================================================
class ClassSubjectForm(FlaskForm):
    """Form gán môn học cho lớp"""
    class_id = SelectField('Lớp học', coerce=int, validators=[DataRequired()])
    subject_id = SelectField('Môn học', coerce=int, validators=[DataRequired()])
    teacher_id = SelectField('Giảng viên', coerce=int, validators=[Optional()])
    semester = SelectField('Học kỳ', choices=[
        ('HK1', 'Học kỳ 1'),
        ('HK2', 'Học kỳ 2'),
        ('HK3', 'Học kỳ hè')
    ], validators=[DataRequired()])
    academic_year = IntegerField('Năm học', validators=[
        DataRequired(), NumberRange(min=2020, max=2030)
    ])
    submit = SubmitField('Lưu')


# ============================================================
# ENROLLMENT FORMS
# ============================================================
class EnrollmentForm(FlaskForm):
    """Form ghi danh sinh viên"""
    student_id = SelectField('Sinh viên', coerce=int, validators=[DataRequired()])
    class_subject_id = SelectField('Lớp-Môn', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Ghi danh')


# ============================================================
# ASSIGNMENT FORMS - Bài tập / Kiểm tra
# ============================================================
class AssignmentForm(FlaskForm):
    """Form tạo/sửa bài tập hoặc kiểm tra"""
    title = StringField('Tiêu đề', validators=[
        DataRequired(message='Vui lòng nhập tiêu đề'),
        Length(min=2, max=200)
    ])
    description = TextAreaField('Mô tả', validators=[Optional()])
    type = SelectField('Loại', choices=[
        ('homework', 'Bài tập'),
        ('quiz', 'Kiểm tra nhanh'),
        ('midterm', 'Giữa kỳ'),
        ('final', 'Cuối kỳ')
    ], validators=[DataRequired()])
    max_score = FloatField('Điểm tối đa', validators=[
        DataRequired(message='Vui lòng nhập điểm tối đa'),
        NumberRange(min=0.1, max=100)
    ])
    weight = FloatField('Trọng số (%)', validators=[
        DataRequired(message='Vui lòng nhập trọng số'),
        NumberRange(min=0, max=100)
    ])
    submit = SubmitField('Lưu')


# ============================================================
# GRADE FORMS - Chấm điểm
# ============================================================
class GradeForm(FlaskForm):
    """Form nhập/sửa điểm"""
    score = FloatField('Điểm', validators=[
        DataRequired(message='Vui lòng nhập điểm'),
        NumberRange(min=0, message='Điểm không được âm')
    ])
    feedback = TextAreaField('Nhận xét', validators=[Optional()])
    submit = SubmitField('Lưu điểm')


class BulkGradeForm(FlaskForm):
    """Form nhập điểm hàng loạt (container form)"""
    assignment_id = HiddenField('Assignment ID')
    submit = SubmitField('Lưu tất cả điểm')
