# HƯỚNG DẪN THIẾT KẾ CƠ SỞ DỮ LIỆU (CLASSTOOLS.DB)

Tài liệu này thuyết minh chi tiết cấu trúc thiết kế cơ sở dữ liệu quan hệ của hệ thống **ClassTools**, sử dụng hệ quản trị cơ sở dữ liệu **SQLite**.

---

## 1. Vị trí tệp tin cơ sở dữ liệu
*   **Đường dẫn file database cục bộ**: `D:\do an tot nghiep\classtools\data\classtools.db`
*   **Đường dẫn định nghĩa lớp dữ liệu (SQLAlchemy Models)**: `D:\do an tot nghiep\classtools\app\models.py`

---

## 2. Cấu trúc chi tiết các bảng cơ sở dữ liệu
Cơ sở dữ liệu của hệ thống gồm **9 bảng chính** được liên kết chặt chẽ bằng các ràng buộc khóa ngoại (Foreign Keys). Dưới đây là mô tả chi tiết định dạng các cột của từng bảng:

### 2.1. Bảng `users` (Người dùng)
Lưu trữ thông tin tài khoản của toàn bộ Quản trị viên, Giảng viên và Sinh viên.
*   `id` (INTEGER, Primary Key): Mã định danh tăng tự động.
*   `username` (VARCHAR(64), Unique, Index): Tên đăng nhập tài khoản.
*   `email` (VARCHAR(120), Unique, Index): Địa chỉ email.
*   `password_hash` (VARCHAR(256)): Mật khẩu đã được mã hóa bằng thuật toán PBKDF2.
*   `role` (VARCHAR(20)): Phân quyền tài khoản (`admin`, `teacher`, `student`).
*   `full_name` (VARCHAR(128)): Họ và tên đầy đủ.
*   `student_code` (VARCHAR(20), Unique, Nullable): Mã số sinh viên (chỉ dành cho vai trò `student`).
*   `phone` (VARCHAR(20), Nullable): Số điện thoại liên hệ.
*   `is_active` (BOOLEAN): Trạng thái hoạt động của tài khoản (1 = Hoạt động, 0 = Bị khóa).
*   `created_at` (DATETIME): Thời gian khởi tạo tài khoản.
*   `updated_at` (DATETIME): Thời gian cập nhật tài khoản gần nhất.

### 2.2. Bảng `classes` (Lớp học sinh hoạt)
Lưu thông tin lớp hành chính (Ví dụ: Lớp CNTT_K20).
*   `id` (INTEGER, Primary Key): Mã định danh lớp học.
*   `class_name` (VARCHAR(128)): Tên đầy đủ của lớp.
*   `class_code` (VARCHAR(20), Unique, Index): Mã ký hiệu lớp.
*   `teacher_id` (INTEGER, Foreign Key -> `users.id`): Giáo viên chủ nhiệm quản lý lớp.
*   `semester` (VARCHAR(10)): Học kỳ hiện tại của lớp.
*   `academic_year` (INTEGER): Niên khóa/Năm học hành chính.
*   `created_at` (DATETIME): Thời gian tạo lớp.

### 2.3. Bảng `subjects` (Môn học)
Lưu trữ danh mục môn học thuộc chương trình đào tạo của nhà trường.
*   `id` (INTEGER, Primary Key): Mã định danh môn học.
*   `subject_name` (VARCHAR(128)): Tên môn học.
*   `subject_code` (VARCHAR(20), Unique, Index): Mã số môn học.
*   `credits` (INTEGER): Số tín chỉ của học phần (mặc định = 3).
*   `description` (TEXT, Nullable): Mô tả tóm tắt đề cương môn học.

### 2.4. Bảng `class_subjects` (Lớp học phần)
Bảng trung gian liên kết Lớp hành chính với Môn học chuyên ngành trong từng học kỳ.
*   `id` (INTEGER, Primary Key): Mã định danh lớp học phần.
*   `class_id` (INTEGER, Foreign Key -> `classes.id`): Liên kết đến lớp sinh hoạt.
*   `subject_id` (INTEGER, Foreign Key -> `subjects.id`): Liên kết đến môn học.
*   `teacher_id` (INTEGER, Foreign Key -> `users.id`): Giảng viên phụ trách giảng dạy.
*   `semester` (VARCHAR(10)): Học kỳ tổ chức lớp học phần (HK1, HK2, HK3).
*   `academic_year` (INTEGER): Năm học tổ chức lớp học phần.
*   *Ràng buộc đặc biệt*: Duy nhất (`UniqueConstraint`) tổ hợp gồm bốn trường (`class_id`, `subject_id`, `semester`, `academic_year`).

### 2.5. Bảng `enrollments` (Danh sách ghi danh)
Lưu trữ danh sách sinh viên tham gia học tập trong từng lớp học phần.
*   `id` (INTEGER, Primary Key): Mã định danh ghi danh.
*   `student_id` (INTEGER, Foreign Key -> `users.id`): Liên kết tới sinh viên.
*   `class_subject_id` (INTEGER, Foreign Key -> `class_subjects.id`): Liên kết tới lớp học phần.
*   `enrolled_at` (DATETIME): Thời điểm ghi danh vào lớp.
*   `status` (VARCHAR(20)): Trạng thái học tập (`active`, `completed`, `dropped`).

### 2.6. Bảng `assignments` (Bài tập và Điểm thành phần)
Lưu các đầu bài tập, bài trắc nghiệm, kỳ kiểm tra của từng lớp học phần.
*   `id` (INTEGER, Primary Key): Mã định danh bài tập.
*   `class_subject_id` (INTEGER, Foreign Key -> `class_subjects.id`): Liên kết tới lớp học phần.
*   `title` (VARCHAR(128)): Tiêu đề bài tập hoặc bài thi.
*   `description` (TEXT, Nullable): Hướng dẫn hoặc yêu cầu làm bài.
*   `type` (VARCHAR(20)): Phân loại điểm (`homework`, `quiz`, `midterm`, `final`).
*   `max_score` (FLOAT): Điểm số tối đa của bài làm (mặc định = 10.0).
*   `weight` (FLOAT): Trọng số của đầu điểm (%) đóng góp vào điểm kết thúc học phần.
*   `due_date` (DATETIME, Nullable): Hạn nộp bài.
*   `created_at` (DATETIME): Thời điểm tạo bài tập.

### 2.7. Bảng `grades` (Điểm số chi tiết)
Lưu điểm bài làm của sinh viên được nhập bởi giảng viên.
*   `id` (INTEGER, Primary Key): Mã định danh điểm số.
*   `enrollment_id` (INTEGER, Foreign Key -> `enrollments.id`): Liên kết đến bản ghi ghi danh của sinh viên.
*   `assignment_id` (INTEGER, Foreign Key -> `assignments.id`): Liên kết đến đầu điểm bài tập.
*   `score` (FLOAT): Điểm đạt được (giá trị từ 0.0 đến `max_score`).
*   `feedback` (TEXT, Nullable): Nhận xét, hướng dẫn cải thiện của giảng viên.
*   `graded_at` (DATETIME): Thời điểm chấm điểm.
*   `graded_by` (INTEGER, Foreign Key -> `users.id`): Mã của giảng viên đã chấm điểm.

### 2.8. Bảng `activity_logs` (Nhật ký hoạt động LMS)
Lưu hoạt động tương tác trực tuyến của sinh viên trên hệ thống LMS.
*   `id` (INTEGER, Primary Key): Mã định danh bản ghi log.
*   `student_id` (INTEGER, Foreign Key -> `users.id`): Mã sinh viên thực hiện hành vi.
*   `class_subject_id` (INTEGER, Foreign Key -> `class_subjects.id`, Nullable): Liên kết đến lớp học phần tương ứng.
*   `activity_type` (VARCHAR(50)): Loại hành vi (`login`, `view_material`, `submit_assignment`, `take_quiz`).
*   `duration_minutes` (INTEGER): Thời gian hoạt động tính bằng phút.
*   `activity_date` (DATETIME): Ngày ghi nhận hoạt động.
*   `details` (TEXT, Nullable): Chi tiết mô tả hoạt động.

### 2.9. Bảng `predictions` (Kết quả dự báo mô hình ML)
Lưu kết quả dự đoán của mô hình học máy phục vụ công tác giám sát, cảnh báo sớm.
*   `id` (INTEGER, Primary Key): Mã định danh bản ghi dự báo.
*   `student_id` (INTEGER, Foreign Key -> `users.id`): Mã sinh viên được dự báo.
*   `class_subject_id` (INTEGER, Foreign Key -> `class_subjects.id`): Mã lớp học phần được dự báo.
*   `predicted_score` (FLOAT): Điểm số cuối kỳ dự kiến (Thang điểm 10).
*   `predicted_grade` (VARCHAR(5)): Xếp loại học lực dự đoán (`A`, `B`, `C`, `D`, `F`).
*   `confidence` (FLOAT): Mức độ tin cậy/xác suất của phép dự đoán (%).
*   `risk_level` (VARCHAR(20)): Mức rủi ro học tập được phân lớp (`low`, `medium`, `high`, `critical`).
*   `feature_importance` (TEXT): Lưu trữ định dạng JSON thể hiện mức đóng góp chi tiết của 9 thuộc tính.
*   `model_version` (VARCHAR(50)): Phiên bản hoặc tên thuật toán sử dụng dự báo.
*   `predicted_at` (DATETIME): Thời gian chạy tiến trình dự đoán.
