import os
import re

app_dir = os.path.dirname(os.path.abspath(__file__))
routes_dir = os.path.join(app_dir, 'app', 'routes')
templates_dir = os.path.join(app_dir, 'app', 'templates')

render_pattern = re.compile(r"render_template\(\s*['\"]([^'\"]+)['\"]")

print("[*] Đang kiểm tra các file template được sử dụng trong routes...")
missing_count = 0

for file in os.listdir(routes_dir):
    if file.endswith('.py'):
        filepath = os.path.join(routes_dir, file)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            matches = render_pattern.findall(content)
            for template in matches:
                template_path = os.path.join(templates_dir, template.replace('/', os.sep))
                if not os.path.exists(template_path):
                    print(f"  [!] THIẾU: File '{file}' yêu cầu template '{template}', nhưng file không tồn tại tại: {template_path}")
                    missing_count += 1
                else:
                    print(f"  [✓] Có sẵn: '{template}' (từ {file})")

if missing_count == 0:
    print("[✓] THÀNH CÔNG: Tất cả các template được sử dụng trong routes đều tồn tại!")
else:
    print(f"[x] THẤT BẠI: Thiếu {missing_count} file template.")
