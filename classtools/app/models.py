"""
Database Models cho ClassTools LMS
Tất cả models SQLAlchemy được định nghĩa trong file này
"""
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db


# ============================================================
# USER - Người dùng (Admin, Giảng viên, Sinh viên)
# ============================================================
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # admin, teacher, student
    full_name = db.Column(db.String(128), nullable=False)
    student_code = db.Column(db.String(20), unique=True, nullable=True)  # Mã sinh viên
    phone = db.Column(db.String(20), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    taught_classes = db.relationship('Class', backref='teacher', lazy='dynamic',
                                     foreign_keys='Class.teacher_id')
    taught_class_subjects = db.relationship('ClassSubject', backref='teacher', lazy='dynamic',
                                             foreign_keys='ClassSubject.teacher_id')
    enrollments = db.relationship('Enrollment', backref='student', lazy='dynamic',
                                  foreign_keys='Enrollment.student_id')
    activity_logs = db.relationship('ActivityLog', backref='student', lazy='dynamic',
                                    foreign_keys='ActivityLog.student_id')
    predictions = db.relationship('Prediction', backref='student', lazy='dynamic',
                                  foreign_keys='Prediction.student_id')
    graded_grades = db.relationship('Grade', backref='grader', lazy='dynamic',
                                     foreign_keys='Grade.graded_by')

    def set_password(self, password):
        """Hash và lưu mật khẩu"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Kiểm tra mật khẩu"""
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_teacher(self):
        return self.role == 'teacher'

    @property
    def is_student(self):
        return self.role == 'student'

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


# ============================================================
# CLASS - Lớp học
# ============================================================
class Class(db.Model):
    __tablename__ = 'classes'

    id = db.Column(db.Integer, primary_key=True)
    class_name = db.Column(db.String(128), nullable=False)
    class_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    semester = db.Column(db.String(10), nullable=False)  # HK1, HK2, HK3
    academic_year = db.Column(db.Integer, nullable=False)  # 2024, 2025...
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    class_subjects = db.relationship('ClassSubject', backref='class_', lazy='dynamic')

    @property
    def student_count(self):
        """Đếm số lượng sinh viên duy nhất ghi danh vào các môn của lớp này"""
        from app.models import Enrollment
        cs_ids = [cs.id for cs in self.class_subjects]
        if not cs_ids:
            return 0
        return db.session.query(Enrollment.student_id).filter(
            Enrollment.class_subject_id.in_(cs_ids),
            Enrollment.status == 'active'
        ).distinct().count()

    def __repr__(self):
        return f'<Class {self.class_code} - {self.class_name}>'


# ============================================================
# SUBJECT - Môn học
# ============================================================
class Subject(db.Model):
    __tablename__ = 'subjects'

    id = db.Column(db.Integer, primary_key=True)
    subject_name = db.Column(db.String(128), nullable=False)
    subject_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    credits = db.Column(db.Integer, nullable=False, default=3)
    description = db.Column(db.Text, nullable=True)

    # Relationships
    class_subjects = db.relationship('ClassSubject', backref='subject', lazy='dynamic')

    def __repr__(self):
        return f'<Subject {self.subject_code} - {self.subject_name}>'


# ============================================================
# CLASS_SUBJECT - Lớp-Môn (liên kết lớp học với môn học)
# ============================================================
class ClassSubject(db.Model):
    __tablename__ = 'class_subjects'

    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    semester = db.Column(db.String(10), nullable=False)
    academic_year = db.Column(db.Integer, nullable=False)

    # Relationships
    enrollments = db.relationship('Enrollment', backref='class_subject', lazy='dynamic')
    assignments = db.relationship('Assignment', backref='class_subject', lazy='dynamic')
    activity_logs = db.relationship('ActivityLog', backref='class_subject', lazy='dynamic')
    predictions = db.relationship('Prediction', backref='class_subject', lazy='dynamic')

    # Unique constraint
    __table_args__ = (
        db.UniqueConstraint('class_id', 'subject_id', 'semester', 'academic_year',
                            name='uq_class_subject_semester'),
    )

    def __repr__(self):
        return f'<ClassSubject class={self.class_id} subject={self.subject_id}>'


# ============================================================
# ENROLLMENT - Ghi danh sinh viên vào lớp-môn
# ============================================================
class Enrollment(db.Model):
    __tablename__ = 'enrollments'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    class_subject_id = db.Column(db.Integer, db.ForeignKey('class_subjects.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(20), default='active')  # active, completed, dropped

    # Relationships
    grades = db.relationship('Grade', backref='enrollment', lazy='dynamic')

    # Unique constraint - mỗi sinh viên chỉ ghi danh 1 lần vào 1 lớp-môn
    __table_args__ = (
        db.UniqueConstraint('student_id', 'class_subject_id',
                            name='uq_student_class_subject'),
    )

    def __repr__(self):
        return f'<Enrollment student={self.student_id} class_subject={self.class_subject_id}>'


# ============================================================
# ASSIGNMENT - Bài tập / Kiểm tra
# ============================================================
class Assignment(db.Model):
    __tablename__ = 'assignments'

    id = db.Column(db.Integer, primary_key=True)
    class_subject_id = db.Column(db.Integer, db.ForeignKey('class_subjects.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    type = db.Column(db.String(20), nullable=False)  # homework, quiz, midterm, final
    max_score = db.Column(db.Float, nullable=False, default=10.0)
    weight = db.Column(db.Float, nullable=False, default=0.0)  # Trọng số (%)
    due_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    grades = db.relationship('Grade', backref='assignment', lazy='dynamic')

    def __repr__(self):
        return f'<Assignment {self.title} ({self.type})>'


# ============================================================
# GRADE - Điểm số
# ============================================================
class Grade(db.Model):
    __tablename__ = 'grades'

    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('enrollments.id'), nullable=False)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    score = db.Column(db.Float, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    graded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    graded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # Unique constraint - mỗi enrollment chỉ có 1 điểm cho mỗi assignment
    __table_args__ = (
        db.UniqueConstraint('enrollment_id', 'assignment_id',
                            name='uq_enrollment_assignment'),
    )

    def __repr__(self):
        return f'<Grade enrollment={self.enrollment_id} assignment={self.assignment_id} score={self.score}>'


# ============================================================
# ACTIVITY_LOG - Nhật ký hoạt động sinh viên
# ============================================================
class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    class_subject_id = db.Column(db.Integer, db.ForeignKey('class_subjects.id'), nullable=True)
    activity_type = db.Column(db.String(30), nullable=False)  # login, view_material, submit_assignment, take_quiz
    duration_minutes = db.Column(db.Integer, default=0)
    activity_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    details = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<ActivityLog student={self.student_id} type={self.activity_type}>'


# ============================================================
# PREDICTION - Kết quả dự báo ML
# ============================================================
class Prediction(db.Model):
    __tablename__ = 'predictions'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    class_subject_id = db.Column(db.Integer, db.ForeignKey('class_subjects.id'), nullable=False)
    predicted_score = db.Column(db.Float, nullable=False)
    predicted_grade = db.Column(db.String(2), nullable=True)  # A, B, C, D, F
    confidence = db.Column(db.Float, nullable=True)  # 0.0 - 1.0
    risk_level = db.Column(db.String(10), nullable=True)  # low, medium, high, critical
    feature_importance = db.Column(db.Text, nullable=True)  # JSON string
    model_version = db.Column(db.String(50), nullable=True)
    predicted_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Prediction student={self.student_id} score={self.predicted_score}>'
