"""
ClassTools LMS - Flask App Factory
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

# Khởi tạo extensions (global)
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
migrate = Migrate()

# Cấu hình Flask-Login
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Vui lòng đăng nhập để tiếp tục.'
login_manager.login_message_category = 'warning'


def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)

    # Load config
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')

    from app.config import config as config_dict
    app.config.from_object(config_dict[config_name])

    # Đảm bảo thư mục data tồn tại
    data_dir = os.path.join(os.path.dirname(app.root_path), 'data')
    os.makedirs(data_dir, exist_ok=True)

    # Đảm bảo thư mục ML models tồn tại
    ml_model_dir = app.config.get('ML_MODEL_DIR')
    if ml_model_dir:
        os.makedirs(ml_model_dir, exist_ok=True)

    # Khởi tạo extensions với app
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    # User loader cho Flask-Login
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Đăng ký Blueprints
    from app.routes import register_blueprints
    register_blueprints(app)

    # Context processor - biến global cho templates
    @app.context_processor
    def inject_globals():
        return {
            'app_name': 'ClassTools',
            'app_version': '1.0.0'
        }

    # Error handlers
    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def page_not_found(e):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        from flask import render_template
        return render_template('errors/500.html'), 500

    return app
