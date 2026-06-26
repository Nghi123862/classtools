import os
import re
import sys

# Thêm đường dẫn thư mục gốc vào path để import app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app
    app = create_app('development')
    # Lấy toàn bộ các endpoint đã đăng ký trong Flask App
    registered_endpoints = set(rule.endpoint for rule in app.url_map.iter_rules())
    print(f"[*] Đã đăng ký {len(registered_endpoints)} endpoints trong Flask.")
except Exception as e:
    print(f"[x] Lỗi khởi tạo ứng dụng Flask để lấy endpoints: {e}")
    sys.exit(1)

# Biểu thức chính quy tìm hàm url_for('...') trong HTML
url_for_pattern = re.compile(r"url_for\(\s*['\"]([^'\"]+)['\"]")

template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'templates')
errors = 0

print("[*] Đang bắt đầu quét các tệp giao diện HTML...")
for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            rel_path = os.path.relpath(filepath, template_dir)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                matches = url_for_pattern.findall(content)
                for endpoint in matches:
                    # Bỏ qua 'static' vì là endpoint mặc định của Flask để load file css/js
                    if endpoint == 'static':
                        continue
                    
                    if endpoint not in registered_endpoints:
                        print(f"  [!] LỖI tại tệp templates/{rel_path}: Không tìm thấy endpoint '{endpoint}'!")
                        errors += 1

if errors == 0:
    print("[✓] THÀNH CÔNG: Toàn bộ liên kết url_for trong các tệp HTML đều hợp lệ!")
else:
    print(f"[x] THẤT BẠI: Phát hiện {errors} lỗi liên kết cần chỉnh sửa.")
