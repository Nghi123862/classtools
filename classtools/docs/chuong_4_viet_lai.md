# CHƯƠNG 4: THIẾT KẾ HỆ THỐNG VÀ TRIỂN KHAI MÔ HÌNH DỰ BÁO KẾT QUẢ HỌC TẬP TRÊN NỀN TẢNG CLASSTOOLS

## 4.1. Kiến trúc tổng thể hệ thống

### 4.1.1. Kiến trúc hệ thống ClassTools

Hệ thống quản lý học tập và dự báo kết quả ClassTools được thiết kế dựa trên mô hình **Kiến trúc nguyên khối (Monolithic Architecture)** kết hợp chặt chẽ với mẫu hình thiết kế kinh điển **MVC (Model-View-Controller)**. Việc lựa chọn kiến trúc này hướng tới sự tối ưu hóa hiệu năng vận hành cục bộ, giảm thiểu độ trễ giao tiếp mạng, đồng thời phù hợp với quy mô ứng dụng quản lý đào tạo cấp Khoa hoặc Trường trực thuộc.

Toàn bộ các thành phần nghiệp vụ của ứng dụng được đóng gói đồng bộ trong một mã nguồn duy nhất, cho phép triển khai nhanh chóng và giảm thiểu tối đa các rủi ro liên quan đến tích hợp hệ thống. Mô hình MVC của ClassTools được phân tách rõ ràng thành ba phân hệ đảm nhiệm các chức năng chuyên biệt:

*   **Model (Lớp Dữ liệu)**: Chịu trách nhiệm biểu diễn thực thể dữ liệu và quản lý toàn bộ các thao tác nghiệp vụ liên quan đến cơ sở dữ liệu (CRUD). Trong ClassTools, lớp Model được ánh xạ qua thư viện ORM **Flask-SQLAlchemy**, kết nối trực tiếp đến cơ sở dữ liệu **SQLite**. Thiết kế này giúp đóng gói các câu lệnh truy vấn phức tạp thành các phương thức hướng đối tượng, tăng cường khả năng bảo mật thông qua cơ chế tự động ngăn chặn lỗ hổng tấn công chèn mã độc SQL Injection.
*   **View (Lớp Giao diện)**: Đảm nhận chức năng cấu trúc và trực quan hóa dữ liệu để hiển thị cho người dùng cuối (Quản trị viên, Giảng viên và Sinh viên). Lớp View sử dụng tổ hợp công nghệ bao gồm **HTML5**, **CSS3 (Vanilla CSS)**, **Bootstrap 5.3** (đảm bảo tính tương thích đa nền tảng - Responsive Layout) và bộ sinh giao diện động **Jinja2 Template Engine** phía máy chủ của Flask. Để hỗ trợ ra quyết định sư phạm trực quan, thư viện **Chart.js** được tích hợp nhằm vẽ các biểu đồ phân phối điểm số và biểu thị các mức độ rủi ro học tập của sinh viên.
*   **Controller (Lớp Điều khiển)**: Đóng vai trò là bộ não điều phối luồng thông tin của toàn hệ thống. Controller tiếp nhận các yêu cầu HTTP (GET, POST) được gửi đi từ phía giao diện, thực thi các kiểm tra bảo mật và kiểm tra quyền truy cập (thông qua decorator như `@login_required` hay `@teacher_required`). Sau đó, Controller tương tác với lớp Model để rút trích thông tin, gọi mô hình Machine Learning được lưu trữ dưới dạng tệp tin Serialized (sử dụng thư viện `joblib`) để thực thi dự đoán thời gian thực, và cuối cùng đóng gói dữ liệu phản hồi truyền tải ngược lại cho lớp View.

Sự độc lập tương đối giữa ba thành phần này giúp cấu trúc dự án trở nên rõ ràng, giảm thiểu sự liên kết chặt chẽ (low coupling) giữa giao diện hiển thị và logic nghiệp vụ xử lý dữ liệu. Điều này tạo điều kiện thuận lợi cho việc mở rộng quy mô dữ liệu và nâng cấp thuật toán học máy trong các giai đoạn phát triển tiếp theo.

![Hình 4.1. Kiến trúc tổng thể hệ thống ClassTools](fig_4_1_mvc_architecture.png)

---

### 4.1.2. Luồng xử lý dữ liệu dự báo kết quả học tập

Tiến trình dự báo và nhận diện rủi ro học tập của sinh viên trên hệ thống ClassTools được thiết kế theo một chuỗi xử lý tuần tự khép kín, đảm bảo tính nhất quán dữ liệu từ thời điểm thu thập đến khi đưa ra quyết định sư phạm. Luồng xử lý dữ liệu gồm 5 giai đoạn cốt lõi:

1.  **Gửi yêu cầu dự báo**: Giảng viên thực hiện tương tác trên giao diện Dashboard, chọn một lớp học phần cụ thể hoặc chọn đích danh một sinh viên cần dự báo và nhấn nút kích hoạt. Một HTTP POST Request chứa mã định danh sinh viên (`student_id`) và lớp học phần (`class_subject_id`) được gửi tới Controller API (`/predictions/predict`).
2.  **Truy xuất dữ liệu học tập**: Lớp Điều khiển (Controller) tiếp nhận yêu cầu và điều phối các truy vấn SQL thông qua lớp Model để kéo toàn bộ lịch sử điểm thành phần (assignments, quizzes, midterm exams) cùng nhật ký hoạt động trên hệ thống (logins, submissions, study duration) của sinh viên từ cơ sở dữ liệu SQLite.
3.  **Trích xuất thuộc tính (Feature Extraction)**: Hệ thống sử dụng một mô-đun tiền xử lý nội bộ để tổng hợp và tính toán 9 chỉ số đặc trưng đầu vào phục vụ mô hình (như tỷ lệ chuyên cần, tỷ lệ nộp bài tập, điểm số trung bình các bài tập đã nộp, thời gian tự học...).
4.  **Huấn luyện / Dự toán bằng Machine Learning (ML Inference)**: Các thuộc tính sau khi trích xuất được chuyển qua lớp chuẩn hóa dữ liệu (`scaler.joblib`) nhằm đồng bộ thang đo. Sau đó, dữ liệu được truyền vào mô hình học máy tốt nhất đã huấn luyện (được nạp sẵn trong bộ nhớ từ file `best_classifier.joblib`). Mô hình tính toán và trả về kết quả dự báo gồm: *Điểm số cuối kỳ dự kiến*, *Xếp loại chữ dự kiến (A, B, C, D, F)* và *Độ tin cậy của phép dự báo*.
5.  **Lưu trữ và Trực quan hóa**: Kết quả dự toán cùng các trọng số đóng góp của đặc trưng (Feature Importance) được định dạng dưới dạng JSON và lưu trữ vào bảng `predictions` trong cơ sở dữ liệu nhằm phục vụ mục đích kiểm toán chất lượng. Đồng thời, Controller điều phối hiển thị kết quả lên giao diện dưới dạng biểu đồ thanh trực quan và cảnh báo mức độ rủi ro sư phạm (Thấp, Trung bình, Cao, Nguy cấp).

![Hình 4.2. Luồng xử lý dữ liệu dự báo trên hệ thống](fig_4_2_prediction_dataflow.png)

---

## 4.2. Thiết kế cơ sở dữ liệu

### 4.2.1. Giới thiệu cơ sở dữ liệu

Để lưu trữ thông tin ổn định và đáp ứng tốt tiêu chí tối giản trong khâu triển khai, hệ thống ClassTools sử dụng **SQLite** làm hệ quản trị cơ sở dữ liệu chính. SQLite là một cơ sở dữ liệu quan hệ dạng tệp tin (file-based database) được nhúng trực tiếp vào ứng dụng mà không cần thiết lập tiến trình máy chủ (database server process) độc lập như MySQL, PostgreSQL hay SQL Server.

Lựa chọn này mang lại những ưu thế thực tiễn cho một dự án thực tập tốt nghiệp:
*   **Triển khai dễ dàng**: Toàn bộ cơ sở dữ liệu được đóng gói trong duy nhất một tệp tin vật lý (`app.db`). Việc di chuyển, sao lưu hoặc bàn giao mã nguồn dự án diễn ra vô cùng nhanh chóng mà không gặp lỗi cấu hình hệ thống.
*   **Hiệu năng tối ưu**: Với quy mô dữ liệu quản lý trong phạm vi trường học (vài trăm sinh viên và hàng ngàn đầu điểm), SQLite thực thi các truy vấn đọc/ghi trực tiếp từ ổ đĩa với độ trễ cực thấp do không tốn hao phí giao tiếp mạng (TCP/IP socket overhead).
*   **Đầy đủ tính năng**: Mặc dù gọn nhẹ, SQLite vẫn hỗ trợ đầy đủ các tiêu chuẩn SQL quan hệ, các ràng buộc toàn vẹn khóa ngoại (Foreign Keys) và hỗ trợ giao dịch ACID mạnh mẽ, đảm bảo tính toàn vẹn của dữ liệu điểm số.

---

### 4.2.2. Các bảng dữ liệu chính

Hệ thống cơ sở dữ liệu ClassTools được thiết kế ở dạng chuẩn hóa nhằm tránh dư thừa thông tin, bao gồm **9 bảng chính** được định nghĩa cấu trúc rõ ràng:

**Bảng 4.1: Danh sách các bảng dữ liệu trong hệ thống ClassTools**

| STT | Tên bảng | Khóa chính (PK) | Khóa ngoại (FK) | Ý nghĩa nghiệp vụ / Chức năng lưu trữ |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `users` | `id` | Không có | Lưu thông tin tất cả tài khoản người dùng, phân quyền qua trường `role` (admin, teacher, student). |
| 2 | `classes` | `id` | `teacher_id` | Quản lý thông tin các lớp hành chính/lớp sinh hoạt của sinh viên theo khóa học. |
| 3 | `subjects` | `id` | Không có | Quản lý danh mục các môn học giảng dạy trong chương trình đào tạo của nhà trường. |
| 4 | `class_subjects` | `id` | `class_id`, `subject_id`, `teacher_id` | Lớp học phần thực tế (kết nối lớp sinh hoạt và môn học cụ thể trong học kỳ). |
| 5 | `enrollments` | `id` | `student_id`, `class_subject_id` | Danh sách đăng ký/ghi danh sinh viên vào từng lớp học phần cụ thể. |
| 6 | `assignments` | `id` | `class_subject_id` | Danh mục các đầu điểm thành phần được giao (bài tập, trắc nghiệm, thi giữa kỳ, cuối kỳ). |
| 7 | `grades` | `id` | `enrollment_id`, `assignment_id`, `graded_by` | Lưu kết quả điểm số chi tiết kèm theo nhận xét phản hồi của giảng viên dành cho sinh viên. |
| 8 | `activity_logs` | `id` | `student_id`, `class_subject_id` | Nhật ký tương tác của sinh viên trên hệ thống LMS (đăng nhập, xem bài học, nộp bài). |
| 9 | `predictions` | `id` | `student_id`, `class_subject_id` | Lưu trữ kết quả phân tích và dự báo học tập từ mô hình học máy (điểm số, xếp loại, rủi ro). |

---

### 4.2.3. Mối quan hệ giữa các bảng dữ liệu

Cơ cấu quan hệ dữ liệu trong ClassTools được xây dựng chặt chẽ nhằm phản ánh đúng nghiệp vụ quản lý đào tạo trong thực tế đại học:
*   Mối quan hệ giữa thực thể `users` và các thực thể khác được phân chia dựa trên vai trò (`role`). Một người dùng có vai trò là Giảng viên (`teacher`) sẽ sở hữu mối quan hệ một-nhiều với bảng `classes` (vai trò giáo viên chủ nhiệm) và bảng `class_subjects` (vai trò giảng viên phụ trách môn học). Một người dùng có vai trò Sinh viên (`student`) sẽ liên kết một-nhiều với bảng `enrollments` để đăng ký học và liên kết với bảng `activity_logs` để ghi nhận hoạt động.
*   Bảng trung gian `class_subjects` đóng vai trò hạt nhân liên kết thực thể `classes` và `subjects` theo quan hệ nhiều-nhiều, quản lý chi tiết học kỳ và năm học. Một lớp học phần sẽ có nhiều bài kiểm tra (`assignments`), từ đó làm căn cứ để giảng viên nhập điểm vào bảng `grades`.
*   Bảng `predictions` là đích đến của tiến trình phân tích dữ liệu, liên kết khóa ngoại song song với `users` (để định danh sinh viên nhận dự báo) và `class_subjects` (để định danh môn học đang dự báo), tạo thành bộ dữ liệu lịch sử giúp theo dõi tiến trình học tập của sinh viên theo thời gian.

![Hình 4.3. Sơ đồ ERD của hệ thống ClassTools](fig_4_3_database_erd.png)

---

## 4.3. Xây dựng bộ dữ liệu và tiền xử lý dữ liệu

### 4.3.1. Xây dựng bộ dữ liệu học tập

Bộ dữ liệu nghiên cứu của đề tài được thu thập và tổng hợp tự động từ cơ sở dữ liệu hoạt động thực tế trên nền tảng ClassTools. Để huấn luyện mô hình dự báo, hệ thống sử dụng **9 thuộc tính đầu vào (Features)** đại diện cho ba khía cạnh cốt lõi ảnh hưởng đến kết quả học tập của sinh viên: năng lực học tập tích lũy, mức độ tương tác trực tuyến và kết quả điểm số thành phần.

**Bảng 4.2: Các thuộc tính đầu vào (Features) của mô hình học máy**

| STT | Tên thuộc tính trong mã nguồn | Định dạng dữ liệu | Khoảng giá trị | Ý nghĩa thực tế của thuộc tính |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `avg_assignment_score` | Float | `0.0 - 10.0` | Điểm trung bình của các bài tập về nhà đã hoàn thành. |
| 2 | `avg_quiz_score` | Float | `0.0 - 10.0` | Điểm trung bình của các bài kiểm tra trắc nghiệm nhanh. |
| 3 | `midterm_score` | Float | `0.0 - 10.0` | Điểm số đạt được trong kỳ thi giữa kỳ của môn học. |
| 4 | `attendance_rate` | Float | `0.0 - 100.0` | Tỷ lệ đi học chuyên cần (%), tính theo số buổi điểm danh. |
| 5 | `assignment_submission_rate` | Float | `0.0 - 100.0` | Tỷ lệ nộp bài tập đúng hạn trên tổng số bài tập được giao (%). |
| 6 | `login_frequency` | Integer | `0 - 20` | Tần suất đăng nhập vào hệ thống LMS trung bình hàng tuần. |
| 7 | `study_hours` | Float | `0.0 - 30.0` | Số giờ tự học và đọc tài liệu môn học trung bình hàng tuần. |
| 8 | `previous_gpa` | Float | `0.0 - 10.0` | Điểm trung bình học tập tích lũy (GPA) của học kỳ liền trước. |
| 9 | `num_courses` | Integer | `1 - 8` | Số lượng môn học sinh viên đang đăng ký học trong kỳ hiện tại. |

---

### 4.3.2. Xây dựng biến đầu ra

Ứng dụng ClassTools xây dựng biến đầu ra (Target) dưới hai dạng độc lập nhằm giải quyết hai bài toán học máy khác nhau, hỗ trợ giảng viên đưa ra các góc nhìn đa chiều:

1.  **Bài toán hồi quy (Regression Target)**: Dự báo trị số điểm số chi tiết cuối kỳ (`final_score`) của sinh viên theo thang điểm 10 (Float, giá trị từ `0.0` đến `10.0`). Biến này giúp giảng viên dự tính được điểm số cụ thể của sinh viên.
2.  **Bài toán phân loại (Classification Target)**: Dự báo xếp loại học lực của sinh viên (`predicted_grade`) theo hệ thống tín chỉ chuẩn, phân chia thành 5 nhãn lớp (A, B, C, D, F). Từ kết quả xếp loại này, hệ thống sẽ tự động ánh xạ sang mức độ rủi ro học tập để cảnh báo sớm cho giảng viên.

**Bảng 4.3: Quy đổi nhãn đầu ra và mức độ rủi ro học tập**

| Xếp loại chữ | Thang điểm 10 tương ứng | Mức độ rủi ro học tập | Ý nghĩa sư phạm và Khuyến nghị hành động |
| :--- | :--- | :--- | :--- |
| **A** | `8.5 - 10.0` | Thấp (Low Risk) | Sinh viên học tập xuất sắc. Khuyến khích tiếp tục phát huy và hỗ trợ các sinh viên khác. |
| **B** | `7.0 - 8.4` | Thấp (Low Risk) | Sinh viên học tập khá. Khả năng cao đạt kết quả tốt mà không cần can thiệp đặc biệt. |
| **C** | `5.5 - 6.9` | Trung bình (Medium Risk) | Sinh viên học tập trung bình. Cần nhắc nhở nhẹ nhàng và cải thiện điểm số ở các bài tập cuối kỳ. |
| **D** | `4.0 - 5.4` | Cao (High Risk) | Sinh viên học lực yếu. Ranh giới trượt môn rất gần, cần giảng viên quan tâm sát sao và phụ đạo bổ sung. |
| **F** | `< 4.0` | Nguy cấp (Critical) | Cảnh báo trượt môn. Yêu cầu liên hệ trực tiếp, lập phương án hỗ trợ học tập đặc biệt ngay lập tức. |

---

### 4.3.3. Tiền xử lý dữ liệu

Trước khi đưa vào huấn luyện mô hình học máy, bộ dữ liệu thô trích xuất từ SQLite phải trải qua quy trình tiền xử lý nghiêm ngặt nhằm triệt tiêu nhiễu dữ liệu và nâng cao hiệu năng của các thuật toán học máy:

*   **Xử lý giá trị khuyết thiếu (Imputation)**: Đối với các thuộc tính như điểm số hoặc hoạt động bị bỏ trống do sinh viên chưa thực hiện, hệ thống áp dụng kỹ thuật thay thế bằng giá trị trung bình (`mean`) của lớp học phần đó đối với các biến số liên tục, hoặc điền trị số `0` đối với các thuộc tính đếm số lần tương tác. Điều này giúp ngăn chặn lỗi khi thực thi các phép toán ma trận trong quá trình huấn luyện.
*   **Xử lý giá trị ngoại lai (Outliers)**: Các bản ghi có thông tin bất thường (ví dụ: số giờ học lớn hơn 168 giờ/tuần hoặc điểm số nằm ngoài thang điểm 0-10) sẽ bị lọc bỏ hoặc đưa về ngưỡng giới hạn trên/dưới hợp lệ để tránh làm lệch hướng hội tụ của mô hình.
*   **Chuẩn hóa dữ liệu (Feature Scaling)**: Vì các thuộc tính đầu vào có sự chênh lệch lớn về thang đo (ví dụ: điểm số dao động từ 0 đến 10, trong khi tỷ lệ chuyên cần dao động từ 0 đến 100), hệ thống sử dụng thư viện **`StandardScaler`** từ scikit-learn để chuẩn hóa dữ liệu về phân phối chuẩn có trung bình bằng 0 và độ lệch chuẩn bằng 1:
    $$z = \frac{x - \mu}{\sigma}$$
    Việc chuẩn hóa này là bắt buộc đối với thuật toán như **Logistic Regression** nhằm đảm bảo tốc độ hội tụ nhanh và tránh việc thuộc tính có giá trị lớn lấn át các thuộc tính có giá trị nhỏ.
*   **Mã hóa nhãn (Label Encoding)**: Đối với biến phân loại xếp loại học tập (A, B, C, D, F), hệ thống sử dụng **`LabelEncoder`** để chuyển đổi sang dạng số nguyên tương ứng từ 0 đến 4 nhằm tương thích với định dạng đầu ra của các thư viện học máy.
*   **Chia tập dữ liệu (Train/Test Split)**: Để kiểm thử tính tổng quát hóa của mô hình và tránh hiện tượng quá khớp (overfitting), tập dữ liệu được phân chia theo tỷ lệ **80% huấn luyện (Training Set)** và **20% kiểm thử (Testing Set)**. Quá trình phân chia sử dụng cơ chế chia tầng dữ liệu (**`Stratified Split`**) nhằm bảo toàn tỷ lệ phân phối của các nhãn lớp (A, B, C, D, F) đồng đều trên cả hai tập dữ liệu huấn luyện và kiểm thử.

---

## 4.4. Phân tích dữ liệu và xây dựng mô hình Machine Learning

### 4.4.1. Phân tích dữ liệu khám phá (Exploratory Data Analysis - EDA)

Sau khi hoàn tất giai đoạn tiền xử lý và làm sạch dữ liệu, bước tiếp theo mang tính quyết định trước khi đưa dữ liệu vào huấn luyện là thực hiện **Phân tích dữ liệu khám phá (Exploratory Data Analysis - EDA)**. Tiến trình này giúp các nhà nghiên cứu và phát triển nắm bắt được cấu trúc sâu của dữ liệu, xác định các thuộc tính có sức ảnh hưởng mạnh mẽ nhất đến biến mục tiêu, đồng thời phát hiện các xu hướng hành vi học tập của sinh viên.

Mục tiêu cụ thể của quá trình EDA trên bộ dữ liệu ClassTools bao gồm:
*   **Phân tích phân phối của từng đặc trưng độc lập (Univariate Analysis)**: Đánh giá xem dữ liệu phân phối theo dạng chuẩn hay bị lệch, từ đó kiểm chứng tính đại diện và chất lượng của bộ dữ liệu mô phỏng hoạt động sư phạm.
*   **Phát hiện các tương quan đa biến (Multivariate Analysis)**: Định lượng mối liên hệ tuyến tính giữa các chỉ số tương tác (chuyên cần, giờ tự học, đăng nhập) và điểm số thành phần (bài tập, giữa kỳ) đối với kết quả cuối học kỳ của sinh viên.
*   **Hướng dẫn lựa chọn mô hình**: Nhận diện xem mối quan hệ giữa các biến độc lập và biến phụ thuộc có tính chất tuyến tính hay phi tuyến để thiết lập các mô hình phân loại (Logistic Regression, Random Forest, Gradient Boosting) phù hợp.

Dưới đây là các kết quả phân tích trực quan hóa được thực hiện trực tiếp trên tập dữ liệu gồm 500 sinh viên của hệ thống ClassTools:

#### A. Phân tích phân phối các đặc trưng học tập

Để quan sát tổng thể bức tranh phân phối của các thuộc tính, hệ thống đã vẽ biểu đồ phân phối Histogram kết hợp đường ước lượng mật độ nhân (KDE) đối với các biến liên tục và biểu đồ cột (Bar Chart) đối với nhãn phân loại học lực.

![Hình 4.4. Biểu đồ phân phối dữ liệu học tập của sinh viên](fig_4_4_data_distribution.png)

Từ **Hình 4.4**, có thể đưa ra các nhận định sư phạm sâu sắc như sau:
1.  **Điểm cuối kỳ (Final Score)** và **Điểm giữa kỳ (Midterm Score)**: Tuân theo phân phối tiệm cận chuẩn (phân phối hình chuông). Điểm cuối kỳ tập trung chủ yếu ở khoảng $5.5$ đến $7.5$, phản ánh đúng thực tế phân loại học lực của sinh viên tại các cơ sở giáo dục đại học.
2.  **Tỷ lệ chuyên cần (Attendance Rate)**: Phân phối bị lệch trái mạnh mẽ (skewed to the left), tập trung cao ở ngưỡng từ $80\%$ đến $100\%$. Điều này cho thấy hầu hết sinh viên đều duy trì mức độ đi học đầy đủ để đạt điều kiện dự thi, và chỉ có một bộ phận nhỏ sinh viên có tỷ lệ chuyên cần thấp (đây là nhóm đối tượng rủi ro cao).
3.  **Số giờ tự học hàng tuần (Study Hours)**: Phân phối tương đối đồng đều nhưng có xu hướng tập trung quanh mức trung bình từ $10$ đến $18$ giờ/tuần.
4.  **Xếp loại học lực (Grade Distribution)**: Phân phối nhãn chữ cho thấy số lượng sinh viên đạt loại D (Yếu) và F (Kém - trượt môn) chiếm tỷ trọng đáng kể (lần lượt là $35$ và $29$ sinh viên trên tập kiểm thử 100 mẫu), chứng minh sự cần thiết của một hệ thống cảnh báo sớm giúp giảm tỷ lệ trượt môn.

#### B. Phân tích ma trận tương quan giữa các thuộc tính

Để đo lường mối quan hệ tuyến tính giữa các thuộc tính số, hệ thống sử dụng hệ số tương quan Pearson ($r$) được trực quan hóa thông qua ma trận tương quan dạng bản đồ nhiệt (Heatmap):

![Hình 4.5. Ma trận tương quan giữa các thuộc tính](fig_4_5_correlation_matrix.png)

Phân tích ma trận tương quan ở **Hình 4.5** chỉ ra những thông tin quan trọng sau:
*   **Tương quan mạnh nhất với Điểm cuối kỳ (Final Score)**:
    *   **Điểm thi giữa kỳ (Midterm Score)** đạt hệ số tương quan cao nhất ($r = 0.81$), cho thấy kết quả giữa kỳ là chỉ báo đáng tin cậy nhất cho điểm số cuối học kỳ.
    *   **Điểm bài tập trung bình (Avg Assignment Score)** có tương quan rất mạnh ($r = 0.79$), khẳng định tầm quan trọng của việc tự học và làm bài tập về nhà đều đặn.
    *   **Tỷ lệ chuyên cần (Attendance Rate)** và **Số giờ tự học (Study Hours)** cũng đóng góp tương quan dương mạnh mẽ (lần lượt đạt $r = 0.69$ và $r = 0.68$).
*   **Tương quan giữa các biến tương tác**: Tỷ lệ nộp bài đúng hạn (`assignment_submission_rate`) và số giờ tự học (`study_hours`) có mối tương quan dương tương hỗ ($r = 0.62$), minh chứng rằng các sinh viên dành nhiều thời gian trên hệ thống LMS sẽ có xu hướng hoàn thành bài tập đầy đủ và đúng hạn hơn.
*   **Tương quan nghịch**: Số lượng môn học đăng ký (`num_courses`) thể hiện mức tương quan âm nhẹ ($r = -0.19$) với điểm số cuối kỳ. Điều này lý giải theo khía cạnh sư phạm rằng khi sinh viên đăng ký quá nhiều môn học trong một kỳ, quỹ thời gian bị phân mảnh dẫn đến hiệu quả học tập của từng môn bị giảm sút nhẹ.

Kết quả phân tích EDA ở trên đã khẳng định tính thực tiễn và hợp lý về mặt logic nghiệp vụ sư phạm của bộ dữ liệu ClassTools, đồng thời thiết lập nền tảng vững chắc để huấn luyện các thuật toán học máy ở các bước tiếp theo.

