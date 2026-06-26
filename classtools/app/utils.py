"""
Utility functions và decorators cho ClassTools
"""
from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def admin_required(f):
    """Decorator: chỉ cho phép admin truy cập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Vui lòng đăng nhập để tiếp tục.', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role != 'admin':
            flash('Bạn không có quyền truy cập trang này.', 'danger')
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def teacher_required(f):
    """Decorator: chỉ cho phép giảng viên truy cập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Vui lòng đăng nhập để tiếp tục.', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role != 'teacher':
            flash('Bạn không có quyền truy cập trang này.', 'danger')
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def teacher_or_admin_required(f):
    """Decorator: cho phép admin hoặc giảng viên truy cập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Vui lòng đăng nhập để tiếp tục.', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role not in ('admin', 'teacher'):
            flash('Bạn không có quyền truy cập trang này.', 'danger')
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def get_grade_letter(score, max_score=10):
    """Chuyển điểm số sang điểm chữ (thang 10)"""
    if max_score <= 0:
        return 'N/A'
    # Quy đổi về thang 10
    normalized = (score / max_score) * 10
    if normalized >= 8.5:
        return 'A'
    elif normalized >= 7.0:
        return 'B'
    elif normalized >= 5.5:
        return 'C'
    elif normalized >= 4.0:
        return 'D'
    else:
        return 'F'


def get_risk_level(predicted_score):
    """Xác định mức độ rủi ro dựa trên điểm dự đoán (thang 10)"""
    if predicted_score >= 7.0:
        return 'low'
    elif predicted_score >= 5.5:
        return 'medium'
    elif predicted_score >= 4.0:
        return 'high'
    else:
        return 'critical'


def get_risk_label(risk_level):
    """Nhãn tiếng Việt cho mức độ rủi ro"""
    labels = {
        'low': 'Thấp',
        'medium': 'Trung bình',
        'high': 'Cao',
        'critical': 'Rất cao'
    }
    return labels.get(risk_level, 'Không xác định')


def format_score(score, decimal_places=1):
    """Format điểm số"""
    if score is None:
        return 'N/A'
    return f"{score:.{decimal_places}f}"
