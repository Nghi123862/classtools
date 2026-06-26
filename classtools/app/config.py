"""
Cấu hình ứng dụng ClassTools
"""
import os

basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    """Cấu hình chung"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'classtools-secret-key-2024-do-an-tot-nghiep'
    
    # SQLite database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'data', 'classtools.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload config
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    
    # ML model path
    ML_MODEL_DIR = os.path.join(basedir, 'app', 'ml', 'models')
    
    # Pagination
    ITEMS_PER_PAGE = 20


class DevelopmentConfig(Config):
    """Cấu hình phát triển"""
    DEBUG = True


class ProductionConfig(Config):
    """Cấu hình production"""
    DEBUG = False


class TestingConfig(Config):
    """Cấu hình testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Dict để chọn config
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
