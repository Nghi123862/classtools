"""
run.py - Entry point để khởi chạy ứng dụng ClassTools
"""
import os
from app import create_app, db

app = create_app(os.environ.get('FLASK_CONFIG', 'development'))

if __name__ == '__main__':
    # Tạo các bảng database nếu chưa tồn tại
    with app.app_context():
        print("[run.py] Đang kiểm tra và tạo database tables...")
        db.create_all()
        print("[run.py] Database tables đã sẵn sàng!")
    
    # Khởi chạy server Flask
    # Debug=True để tự động reload khi sửa code, phù hợp cho môi trường phát triển
    app.run(host='127.0.0.1', port=5000, debug=True)
