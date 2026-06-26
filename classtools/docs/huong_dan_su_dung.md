# HƯỚNG DẪN CÀI ĐẶT VÀ SỬ DỤNG HỆ THỐNG CLASSTOOLS

Tài liệu này hướng dẫn chi tiết cách thiết lập môi trường, chuẩn bị cơ sở dữ liệu, huấn luyện mô hình học máy (Machine Learning) và vận hành ứng dụng quản lý lớp học - dự báo kết quả học tập **ClassTools**.

---

## 1. Yêu cầu hệ thống

Trước khi bắt đầu cài đặt, đảm bảo máy tính của bạn đã cài đặt các công cụ sau:
*   **Ngôn ngữ lập trình**: Python 3.11, 3.12 hoặc 3.13 (đã được cấu hình trong biến môi trường `PATH`).
*   **Trình quản lý gói**: `pip` (thường được tích hợp sẵn khi cài Python).
*   **Trình soạn thảo mã nguồn** (Khuyên dùng): Visual Studio Code hoặc PyCharm.

---

## 2. Các bước cài đặt môi trường

Để chạy ứng dụng trên máy tính cục bộ của bạn, thực hiện các bước sau trong terminal hoặc command prompt tại thư mục gốc của dự án (`D:\do an tot nghiep\classtools`):

### Bước 2.1: Tạo môi trường ảo (Virtual Environment)
Môi trường ảo giúp cô lập các thư viện của dự án để tránh xung đột với các ứng dụng Python khác trên máy:
```bash
python -m venv venv
```

### Bước 2.2: Kích hoạt môi trường ảo
*   **Trên Windows (Command Prompt)**:
    ```cmd
    venv\Scripts\activate
    ```
*   **Trên Windows (PowerShell)**:
    ```powershell
    .\venv\Scripts\activate
    ```
*   **Trên macOS/Linux**:
    ```bash
    source venv/bin/activate
    ```

### Bước 2.3: Cài đặt các thư viện phụ thuộc
Cài đặt tất cả các thư viện cần thiết (Flask, scikit-learn, pandas, numpy, joblib, WTForms...) được liệt kê trong file `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

## 3. Khởi tạo Cơ sở dữ liệu và Dữ liệu mẫu (Seeding)

Dự án ClassTools sử dụng cơ sở dữ liệu cục bộ SQLite được lưu tại thư mục `data/classtools.db`. Để tự động tạo các bảng và chèn dữ liệu mẫu (Giảng viên, Sinh viên, Điểm số thành phần, Nhật ký hoạt động), hãy chạy lệnh:

```bash
python seed.py
```

### Thông tin các tài khoản mẫu sau khi chạy seed:
Hệ thống hỗ trợ phân quyền người dùng và cung cấp sẵn các tài khoản demo sau:

1.  **Tài khoản Quản trị viên (Admin)**:
    *   **Username**: `admin`
    *   **Mật khẩu**: `admin123`
    *   *Quyền hạn*: Quản trị người dùng (CRUD), quản lý lớp học sinh hoạt, danh mục môn học, theo dõi hiệu năng mô hình ML tổng thể.

2.  **Tài khoản Giảng viên (Teacher)**:
    *   **Username**: `nguyenvana` (hoặc `tranventhinh`, `lethib`)
    *   **Mật khẩu**: `123`
    *   *Quyền hạn*: Xem danh sách lớp học phần phụ trách, nhập/sửa điểm thành phần cho sinh viên, chạy mô hình dự báo học lực (cá nhân hoặc toàn bộ lớp học).

3.  **Tài khoản Sinh viên (Student)**:
    *   **Username**: `sv1` (đến `sv20`)
    *   **Mật khẩu**: `123`
    *   *Quyền hạn*: Xem điểm thành phần cá nhân, nhận xét phản hồi từ giảng viên, xem nhật ký hoạt động cá nhân.

---

## 4. Huấn luyện và Đánh giá mô hình Machine Learning

Hệ thống ClassTools cần một mô hình học máy được huấn luyện để đưa ra các dự đoán. Bạn cần chạy file pipeline học máy để sinh dữ liệu nghiên cứu, huấn luyện mô hình, lưu mô hình tối ưu nhất và vẽ các biểu đồ đánh giá:

```bash
python train_model.py
```

### Quá trình này sẽ thực hiện tự động các công việc sau:
1.  **Sinh dữ liệu huấn luyện**: Tạo file `app/ml/data/student_data.csv` gồm 500 dòng dữ liệu mô phỏng.
2.  **Tiền xử lý dữ liệu**: Chuẩn hóa các giá trị đầu vào bằng StandardScaler.
3.  **Huấn luyện các thuật toán**: So sánh Logistic Regression, Random Forest và Gradient Boosting.
4.  **Lưu trữ mô hình tốt nhất**: Lưu các file mô hình tối ưu nhất (`best_classifier.joblib`, `regressor.joblib` và `scaler.joblib`) vào thư mục `app/ml/models/`.
5.  **Xuất báo cáo trực quan**: Vẽ các biểu đồ ma trận nhầm lẫn (Confusion Matrix), tầm quan trọng đặc trưng (Feature Importance) lưu vào thư mục `app/static/img/`.

---

## 5. Khởi chạy Ứng dụng Web ClassTools

Sau khi hoàn thành huấn luyện mô hình và seed dữ liệu, bạn đã có thể khởi chạy server ứng dụng web Flask:

```bash
python run.py
```

Sau khi chạy lệnh trên, bạn mở trình duyệt web và truy cập vào đường dẫn:
```text
http://127.0.0.1:5000/
```
Giao diện đăng nhập sẽ hiển thị. Bạn có thể sử dụng thông tin các tài khoản demo ở mục 3 để đăng nhập và trải nghiệm các phân hệ chức năng tương ứng.

---

## 6. Hướng dẫn các chức năng cốt lõi trên Web

### 6.1. Hướng dẫn nhập điểm cho giảng viên
1.  Đăng nhập với vai trò giảng viên (ví dụ: `nguyenvana` / `123`).
2.  Truy cập vào menu **Quản lý điểm số**.
3.  Lựa chọn Lớp học phần đang dạy, hệ thống sẽ hiển thị bảng danh sách sinh viên.
4.  Click vào **Nhập điểm nhanh** để nhập điểm hàng loạt cho cả lớp hoặc click vào **Chi tiết điểm** cạnh tên sinh viên để cập nhật điểm bài tập, quiz, thi giữa kỳ kèm theo nhận xét cá nhân.

### 6.2. Hướng dẫn chạy dự báo học tập bằng Machine Learning
1.  Đăng nhập vai trò giảng viên.
2.  Truy cập vào menu **Dự báo học tập**.
3.  **Dự báo cá nhân**: Lựa chọn lớp học phần và chọn tên sinh viên cụ thể. Click **Dự đoán**.
    *   Hệ thống sẽ hiển thị điểm cuối kỳ dự báo, xếp loại dự đoán (A/B/C/D/F), mức độ rủi ro sư phạm (Thấp, Trung bình, Cao, Nguy cấp) và biểu đồ phân tích lý do dẫn đến kết quả này.
4.  **Dự báo cả lớp**: Giảng viên có thể chạy dự báo đồng loạt cho tất cả sinh viên trong lớp học phần để lọc ra danh sách những sinh viên có nguy cơ trượt môn cao (Risk Level là *High* hoặc *Critical*) cần can thiệp phụ đạo sớm.
