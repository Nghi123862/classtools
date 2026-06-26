# HƯỚNG DẪN DỮ LIỆU HUẤN LUYỆN (STUDENT_DATA.CSV)

Tài liệu này thuyết minh chi tiết về nguồn dữ liệu huấn luyện học máy, cách thức sinh dữ liệu và mô tả ý nghĩa kỹ thuật của các thuộc tính trong tệp tin dữ liệu **`student_data.csv`** của hệ thống **ClassTools**.

---

## 1. Vị trí tệp tin dữ liệu
*   **Đường dẫn file dữ liệu thô (CSV)**: `D:\do an tot nghiep\classtools\app\ml\data\student_data.csv`
*   **Đường dẫn mã nguồn sinh dữ liệu**: `D:\do an tot nghiep\classtools\app\ml\generate_data.py`

---

## 2. Tổng quan về bộ dữ liệu
Để phục vụ bài toán nghiên cứu khai phá dữ liệu giáo dục (Educational Data Mining) trong đề tài, bộ dữ liệu gồm **500 bản ghi sinh viên** đã được xây dựng. Mỗi bản ghi đại diện cho hồ sơ học tập và tương tác của một sinh viên trong một học phần cụ thể.

Bộ dữ liệu được tạo ra một cách khoa học dựa trên thuật toán phân phối thống kê để đảm bảo mối tương quan nhân quả thực tế: các sinh viên có mức độ nỗ lực cao (chăm chỉ, đi học đầy đủ, nộp bài tập đúng hạn) sẽ có xác suất cao đạt điểm số tốt, nhưng vẫn pha trộn một tỷ lệ nhiễu ngẫu nhiên để mô phỏng chính xác các biến động thực tế trong giáo dục.

---

## 3. Cấu trúc và ý nghĩa chi tiết các thuộc tính dữ liệu

Bộ dữ liệu chứa tổng cộng **11 cột dữ liệu (gồm 9 đặc trưng đầu vào, 1 nhãn hồi quy và 1 nhãn phân loại)**:

### 3.1. Các đặc trưng độc lập đầu vào (Features)

| Tên cột trong file CSV | Kiểu dữ liệu | Khoảng giá trị | Ý nghĩa thực tế của thuộc tính |
| :--- | :--- | :--- | :--- |
| `avg_assignment_score` | Float | `0.0 - 10.0` | Điểm trung bình của các bài tập về nhà đã làm trên LMS. |
| `avg_quiz_score` | Float | `0.0 - 10.0` | Điểm trung bình các bài kiểm tra trắc nghiệm nhanh 15 phút. |
| `midterm_score` | Float | `0.0 - 10.0` | Điểm thi kiểm tra giữa kỳ môn học. |
| `attendance_rate` | Float | `0.0 - 100.0` | Tỷ lệ chuyên cần (đi học đầy đủ) của sinh viên (%). |
| `assignment_submission_rate` | Float | `0.0 - 100.0` | Tỷ lệ nộp bài tập đầy đủ và đúng hạn trên tổng số bài tập (%). |
| `login_frequency` | Float | `0.0 - 20.0` | Tần suất đăng nhập vào hệ thống LMS trung bình mỗi tuần. |
| `study_hours` | Float | `0.0 - 30.0` | Số giờ tự học, đọc tài liệu môn học trung bình hàng tuần. |
| `previous_gpa` | Float | `0.0 - 10.0` | Điểm trung bình tích lũy học tập (GPA) của học kỳ trước. |
| `num_courses` | Integer | `1 - 8` | Số lượng môn học sinh viên đăng ký học trong học kỳ hiện tại. |

### 3.2. Thuộc tính phụ thuộc đầu ra (Target)

*   **`final_score` (Đầu ra Hồi quy)**:
    *   *Ý nghĩa*: Điểm thi kết thúc học phần chi tiết của sinh viên.
    *   *Định dạng*: Float, giá trị từ `0.0` đến `10.0`.
    *   *Công thức tích lũy*: Được cấu thành theo trọng số điểm thành phần thực tế trong giáo dục đại học:
        $$\text{final\_score} = 0.20 \times \text{avg\_assignment\_score} + 0.10 \times \text{avg\_quiz\_score} + 0.25 \times \text{midterm\_score} + 0.10 \times \text{attendance\_rate} + \dots + \text{nhiễu}$$

*   **`grade` (Đầu ra Phân loại)**:
    *   *Ý nghĩa*: Xếp loại học lực của sinh viên theo hệ thống điểm chữ.
    *   *Định dạng*: Nhãn chữ (`A`, `B`, `C`, `D`, `F`).
    *   *Quy tắc phân loại*: Được chuyển đổi tự động từ `final_score` theo thang đo chuẩn:
        *   **Loại A** (Giỏi): Điểm số $\ge 8.5$
        *   **Loại B** (Khá): Điểm số từ $7.0$ đến $8.4$
        *   **Loại C** (Trung bình): Điểm số từ $5.5$ đến $6.9$
        *   **Loại D** (Yếu): Điểm số từ $4.0$ đến $5.4$
        *   **Loại F** (Kém - Trượt môn): Điểm số $< 4.0$

---

## 4. Cách thức tái tạo dữ liệu huấn luyện mới

Nếu bạn muốn sinh lại dữ liệu huấn luyện ngẫu nhiên mới với số lượng sinh viên khác (ví dụ: tăng lên 1000 sinh viên hoặc thay đổi các thông số tương quan), bạn có thể chỉnh sửa hàm sinh dữ liệu trong file `app/ml/generate_data.py`, sau đó chạy lệnh pipeline:

```bash
python train_model.py
```
Lệnh này sẽ tự động ghi đè lên file dữ liệu cũ và tiến hành tiền xử lý, huấn luyện lại toàn bộ mô hình để khớp với dữ liệu mới sinh ra.
