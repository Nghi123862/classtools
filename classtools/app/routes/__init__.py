"""
Đăng ký tất cả Blueprints cho ClassTools
"""


def register_blueprints(app):
    """Đăng ký tất cả blueprints với Flask app"""
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.admin import admin_bp
    from app.routes.teacher import teacher_bp
    from app.routes.student import student_bp
    from app.routes.grades import grades_bp
    from app.routes.predictions import predictions_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(teacher_bp, url_prefix='/teacher')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(grades_bp, url_prefix='/grades')
    app.register_blueprint(predictions_bp, url_prefix='/predictions')
