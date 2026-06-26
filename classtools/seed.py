"""
seed.py - Seed dữ liệu mẫu cho hệ thống ClassTools.
Chạy bằng lệnh: python seed.py
"""
import random
from datetime import datetime, timedelta, timezone
from app import create_app, db
from app.models import User, Class, Subject, ClassSubject, Enrollment, Assignment, Grade, ActivityLog

app = create_app('development')

def seed_data():
    print("[seed.py] Đang khởi tạo các bảng database...")
    db.create_all()
    print("[seed.py] Bắt đầu xóa dữ liệu cũ...")
    # Xóa dữ liệu cũ theo thứ tự ràng buộc khóa ngoại
    db.session.query(ActivityLog).delete()
    db.session.query(Grade).delete()
    db.session.query(Assignment).delete()
    db.session.query(Enrollment).delete()
    db.session.query(ClassSubject).delete()
    db.session.query(Class).delete()
    db.session.query(Subject).delete()
    db.session.query(User).delete()
    db.session.commit()
    print("[seed.py] Đã xóa dữ liệu cũ.")

    print("[seed.py] Tạo tài khoản người dùng...")
    
    # 1. Tạo Admin
    admin = User(
        username='admin',
        email='admin@classtools.vn',
        role='admin',
        full_name='Quản trị viên Hệ thống'
    )
    admin.set_password('admin123')
    db.session.add(admin)

    # 2. Tạo 3 Giảng viên
    teachers_data = [
        ('nguyenvana', 'Nguyễn Văn A', 'teacher_a@classtools.vn'),
        ('tranventhinh', 'Trần Văn Thịnh', 'teacher_thinh@classtools.vn'),
        ('lethib', 'Lê Thị B', 'teacher_b@classtools.vn')
    ]
    teachers = []
    for username, full_name, email in teachers_data:
        t = User(
            username=username,
            email=email,
            role='teacher',
            full_name=full_name
        )
        t.set_password('123')
        db.session.add(t)
        teachers.append(t)

    # 3. Tạo 20 Sinh viên
    students = []
    for i in range(1, 21):
        sv_code = f"SV24{i:03d}"
        s = User(
            username=f"sv{i}",
            email=f"sv{i}@student.classtools.vn",
            role='student',
            full_name=f"Sinh viên Demo {i}",
            student_code=sv_code,
            phone=f"09123456{i:02d}"
        )
        s.set_password('123')
        db.session.add(s)
        students.append(s)

    db.session.commit()
    print(f"[seed.py] Đã tạo: 1 admin, {len(teachers)} giảng viên, {len(students)} sinh viên.")

    print("[seed.py] Tạo lớp học và môn học...")
    
    # 4. Tạo Lớp học
    classes_data = [
        ('Công nghệ thông tin K20', 'CNTT_K20', 'HK1', 2024),
        ('Khoa học máy tính K20', 'KHMT_K20', 'HK1', 2024),
        ('Hệ thống thông tin K20', 'HTTT_K20', 'HK1', 2024)
    ]
    classes = []
    for name, code, semester, year in classes_data:
        c = Class(
            class_name=name,
            class_code=code,
            semester=semester,
            academic_year=year,
            teacher_id=random.choice(teachers).id
        )
        db.session.add(c)
        classes.append(c)

    # 5. Tạo Môn học
    subjects_data = [
        ('Nhập môn Học máy', 'ML101', 3, 'Học phần cung cấp kiến thức nền tảng về Machine Learning.'),
        ('Lập trình Python', 'PY102', 3, 'Học ngôn ngữ lập trình Python và phân tích dữ liệu.'),
        ('Cơ sở dữ liệu SQL', 'DB103', 4, 'Học về mô hình quan hệ và ngôn ngữ truy vấn SQL.'),
        ('Cấu trúc dữ liệu và giải thuật', 'DSA104', 4, 'Học cấu trúc dữ liệu và giải thuật cơ bản.')
    ]
    subjects = []
    for name, code, credits, desc in subjects_data:
        subj = Subject(
            subject_name=name,
            subject_code=code,
            credits=credits,
            description=desc
        )
        db.session.add(subj)
        subjects.append(subj)

    db.session.commit()
    print(f"[seed.py] Đã tạo: {len(classes)} lớp, {len(subjects)} môn học.")

    # 6. Gán Môn học cho Lớp và giảng viên (ClassSubject)
    print("[seed.py] Liên kết Lớp - Môn (Phân công giảng dạy)...")
    class_subjects = []
    
    # Lớp 1 (CNTT) học ML và Python
    cs1 = ClassSubject(class_id=classes[0].id, subject_id=subjects[0].id, teacher_id=teachers[0].id, semester='HK1', academic_year=2024)
    cs2 = ClassSubject(class_id=classes[0].id, subject_id=subjects[1].id, teacher_id=teachers[1].id, semester='HK1', academic_year=2024)
    # Lớp 2 (KHMT) học ML và DSA
    cs3 = ClassSubject(class_id=classes[1].id, subject_id=subjects[0].id, teacher_id=teachers[0].id, semester='HK1', academic_year=2024)
    cs4 = ClassSubject(class_id=classes[1].id, subject_id=subjects[3].id, teacher_id=teachers[2].id, semester='HK1', academic_year=2024)
    # Lớp 3 (HTTT) học SQL và Python
    cs5 = ClassSubject(class_id=classes[2].id, subject_id=subjects[2].id, teacher_id=teachers[1].id, semester='HK1', academic_year=2024)
    cs6 = ClassSubject(class_id=classes[2].id, subject_id=subjects[1].id, teacher_id=teachers[2].id, semester='HK1', academic_year=2024)

    for cs in [cs1, cs2, cs3, cs4, cs5, cs6]:
        db.session.add(cs)
        class_subjects.append(cs)
    
    db.session.commit()

    # 7. Ghi danh sinh viên vào lớp-môn (Enrollment)
    print("[seed.py] Ghi danh sinh viên vào lớp-môn...")
    # Chia 20 sinh viên vào 3 lớp
    # CNTT học: sinh viên 1 -> 8
    # KHMT học: sinh viên 7 -> 14
    # HTTT học: sinh viên 13 -> 20
    enrollments = []
    for i, student in enumerate(students):
        std_idx = i + 1
        # Ghi danh CNTT
        if 1 <= std_idx <= 8:
            # Ghi danh vào cs1, cs2
            e1 = Enrollment(student_id=student.id, class_subject_id=cs1.id, status='active')
            e2 = Enrollment(student_id=student.id, class_subject_id=cs2.id, status='active')
            db.session.add(e1)
            db.session.add(e2)
            enrollments.extend([e1, e2])
        # Ghi danh KHMT
        if 7 <= std_idx <= 14:
            # Ghi danh vào cs3, cs4
            e3 = Enrollment(student_id=student.id, class_subject_id=cs3.id, status='active')
            e4 = Enrollment(student_id=student.id, class_subject_id=cs4.id, status='active')
            db.session.add(e3)
            db.session.add(e4)
            enrollments.extend([e3, e4])
        # Ghi danh HTTT
        if 13 <= std_idx <= 20:
            # Ghi danh vào cs5, cs6
            e5 = Enrollment(student_id=student.id, class_subject_id=cs5.id, status='active')
            e6 = Enrollment(student_id=student.id, class_subject_id=cs6.id, status='active')
            db.session.add(e5)
            db.session.add(e6)
            enrollments.extend([e5, e6])

    db.session.commit()
    print(f"[seed.py] Đã tạo {len(enrollments)} lượt ghi danh học phần.")

    # 8. Tạo bài tập/bài kiểm tra cho mỗi lớp-môn (Assignment)
    print("[seed.py] Tạo các cột điểm (Assignments)...")
    assignments_by_cs = {}
    for cs in class_subjects:
        assignments_by_cs[cs.id] = []
        
        # Bài tập về nhà 1 (10% trọng số)
        a1 = Assignment(
            class_subject_id=cs.id,
            title='Bài tập về nhà 1',
            description='Bài tập cơ bản kiểm tra lý thuyết và thực hành tuần 1-2.',
            type='homework',
            max_score=10.0,
            weight=10.0,
            due_date=datetime.now(timezone.utc) - timedelta(days=20)
        )
        # Bài tập về nhà 2 (10% trọng số)
        a2 = Assignment(
            class_subject_id=cs.id,
            title='Bài tập về nhà 2',
            description='Bài tập củng cố nâng cao tuần 3-4.',
            type='homework',
            max_score=10.0,
            weight=10.0,
            due_date=datetime.now(timezone.utc) - timedelta(days=10)
        )
        # Bài kiểm tra ngắn (15% trọng số)
        a3 = Assignment(
            class_subject_id=cs.id,
            title='Bài trắc nghiệm giữa chương',
            description='Bài kiểm tra trắc nghiệm nhanh 15 phút.',
            type='quiz',
            max_score=10.0,
            weight=15.0,
            due_date=datetime.now(timezone.utc) - timedelta(days=5)
        )
        # Kiểm tra giữa kỳ (25% trọng số)
        a4 = Assignment(
            class_subject_id=cs.id,
            title='Kiểm tra giữa kỳ',
            description='Kiểm tra thực hành tự luận nội dung nửa đầu học phần.',
            type='midterm',
            max_score=10.0,
            weight=25.0,
            due_date=datetime.now(timezone.utc) + timedelta(days=5)
        )
        # Thi cuối kỳ (40% trọng số)
        a5 = Assignment(
            class_subject_id=cs.id,
            title='Thi cuối kỳ',
            description='Đồ án môn học hoặc bài thi lý thuyết cuối kỳ học phần.',
            type='final',
            max_score=10.0,
            weight=40.0,
            due_date=datetime.now(timezone.utc) + timedelta(days=25)
        )

        for a in [a1, a2, a3, a4, a5]:
            db.session.add(a)
            assignments_by_cs[cs.id].append(a)

    db.session.commit()
    print("[seed.py] Đã tạo xong các đầu điểm assignments cho từng học phần.")

    # 9. Gán điểm mẫu cho từng sinh viên (Grade) + Nhật ký (ActivityLog)
    print("[seed.py] Đang tạo điểm và lịch sử hoạt động ngẫu nhiên phù hợp thực tế...")
    
    # Định nghĩa "nhóm sinh viên" ngẫu nhiên để điểm có độ tương quan
    # Nhóm 1: SV chăm học (điểm 8-10, tương tác nhiều)
    # Nhóm 2: SV trung bình (điểm 5-7.5, tương tác trung bình)
    # Nhóm 3: SV yếu, có nguy cơ rớt (điểm 2-4.5, tương tác kém, nộp trễ)
    
    student_profiles = {}
    for s in students:
        student_profiles[s.id] = random.choices(
            ['studious', 'average', 'struggling'],
            weights=[0.3, 0.5, 0.2]
        )[0]

    grades_count = 0
    logs_count = 0

    for e in enrollments:
        profile = student_profiles[e.student_id]
        cs_id = e.class_subject_id
        cs = db.session.get(ClassSubject, cs_id)
        
        # Thiết lập khoảng điểm dựa trên profile sinh viên
        if profile == 'studious':
            hw_range = (7.5, 10.0)
            quiz_range = (8.0, 10.0)
            midterm_range = (8.0, 10.0)
            final_range = (7.5, 10.0)
            active_range = (25, 45) # số lần hoạt động
        elif profile == 'average':
            hw_range = (5.5, 8.5)
            quiz_range = (5.0, 8.0)
            midterm_range = (5.5, 7.5)
            final_range = (5.0, 7.5)
            active_range = (10, 24)
        else: # struggling
            hw_range = (2.0, 5.0)
            quiz_range = (1.5, 4.5)
            midterm_range = (2.0, 4.5)
            final_range = (1.0, 4.5)
            active_range = (1, 9)

        # A. Nhập điểm cho các bài tập đã/sắp đến hạn
        # Ta nhập điểm cho bài tập 1, 2, 3 và giữa kỳ (a1, a2, a3, a4). Chưa nhập điểm cuối kỳ (thi sau)
        cs_assignments = assignments_by_cs[cs_id]
        for a in cs_assignments[:4]: # HW1, HW2, Quiz, Midterm
            if a.type == 'homework':
                score = round(random.uniform(*hw_range), 1)
            elif a.type == 'quiz':
                score = round(random.uniform(*quiz_range), 1)
            elif a.type == 'midterm':
                score = round(random.uniform(*midterm_range), 1)
            else:
                score = round(random.uniform(*final_range), 1)

            grade = Grade(
                enrollment_id=e.id,
                assignment_id=a.id,
                score=score,
                feedback=random.choice([
                    'Bài làm khá tốt, cần phát huy.',
                    'Bài nộp đầy đủ, giải thích rõ ràng.',
                    'Cần chú ý hơn lỗi logic cơ bản.',
                    'Nộp bài đúng hạn, cấu trúc tốt.',
                    'Bài làm sơ sài, thiếu nhiều nội dung.',
                    'Chưa hiểu kỹ lý thuyết, cần đọc lại bài giảng.'
                ]),
                graded_by=cs.teacher_id,
                graded_at=a.due_date + timedelta(days=2)
            )
            db.session.add(grade)
            grades_count += 1

        # B. Sinh nhật ký hoạt động ActivityLog
        num_logs = random.randint(*active_range)
        for _ in range(num_logs):
            activity_type = random.choice([
                'login', 'view_material', 'submit_assignment', 'take_quiz'
            ])
            duration = random.randint(5, 45) # 5-45 phút
            # Chọn một ngày ngẫu nhiên trong 20 ngày qua
            log_date = datetime.now(timezone.utc) - timedelta(days=random.randint(1, 25))
            
            log = ActivityLog(
                student_id=e.student_id,
                class_subject_id=cs_id,
                activity_type=activity_type,
                duration_minutes=duration,
                activity_date=log_date,
                details=f"Hoạt động {activity_type} trên trang môn học."
            )
            db.session.add(log)
            logs_count += 1

    db.session.commit()
    print(f"[seed.py] Đã gán thành công: {grades_count} đầu điểm, {logs_count} hoạt động log.")
    print("[seed.py] 🎉 Đã hoàn thành seed dữ liệu mẫu thành công!")

if __name__ == '__main__':
    with app.app_context():
        seed_data()
