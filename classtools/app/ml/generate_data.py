"""
generate_data.py - Tạo dữ liệu tổng hợp cho ClassTools
Sinh 500 bản ghi sinh viên với tương quan thực tế giữa features và điểm số.

Features:
    - avg_assignment_score (0-10): Điểm bài tập trung bình
    - avg_quiz_score (0-10): Điểm quiz trung bình
    - midterm_score (0-10): Điểm giữa kỳ
    - attendance_rate (0-100%): Tỉ lệ đi học
    - assignment_submission_rate (0-100%): Tỉ lệ nộp bài
    - login_frequency (0-20): Số lần đăng nhập/tuần
    - study_hours (0-30): Giờ học/tuần
    - previous_gpa (0-10): GPA kỳ trước
    - num_courses (1-8): Số môn đang học

Target:
    - final_score (0-10): Điểm cuối kỳ
"""

import numpy as np
import pandas as pd
import os


def generate_synthetic_data(n_students=500, random_state=42, save_path=None):
    """
    Sinh dữ liệu sinh viên tổng hợp với tương quan thực tế.

    Triết lý: Sinh viên chăm chỉ (học nhiều, đi học đều, nộp bài đầy đủ)
    sẽ có điểm cao hơn, nhưng có thêm nhiễu ngẫu nhiên cho thực tế.

    Args:
        n_students: Số sinh viên cần sinh
        random_state: Seed cho reproducibility
        save_path: Đường dẫn lưu file CSV (None = không lưu)

    Returns:
        pd.DataFrame chứa tất cả features và target
    """
    np.random.seed(random_state)
    print(f"[generate_data] Đang sinh {n_students} bản ghi sinh viên...")

    # =========================================================================
    # Bước 1: Sinh "latent ability" - năng lực tiềm ẩn của mỗi sinh viên
    # Giá trị từ 0-1, đại diện cho mức độ chăm chỉ + năng lực
    # =========================================================================
    ability = np.random.beta(a=2.5, b=2.5, size=n_students)  # Phân phối dạng chuông

    # =========================================================================
    # Bước 2: Sinh "effort" - mức độ nỗ lực (tương quan với ability nhưng có biến động)
    # =========================================================================
    effort = np.clip(ability + np.random.normal(0, 0.15, n_students), 0, 1)

    # =========================================================================
    # Bước 3: Sinh từng feature dựa trên ability và effort
    # =========================================================================

    # previous_gpa (0-10): Phụ thuộc mạnh vào ability
    previous_gpa = np.clip(
        ability * 7.5 + np.random.normal(2, 0.8, n_students),
        0, 10
    )
    previous_gpa = np.round(previous_gpa, 1)

    # study_hours (0-30): Phụ thuộc vào effort
    study_hours = np.clip(
        effort * 22 + np.random.normal(3, 3, n_students),
        0, 30
    )
    study_hours = np.round(study_hours, 1)

    # attendance_rate (0-100%): Phụ thuộc vào effort
    attendance_rate = np.clip(
        effort * 70 + np.random.normal(25, 8, n_students),
        0, 100
    )
    attendance_rate = np.round(attendance_rate, 1)

    # assignment_submission_rate (0-100%): Phụ thuộc vào effort
    assignment_submission_rate = np.clip(
        effort * 65 + np.random.normal(30, 7, n_students),
        0, 100
    )
    assignment_submission_rate = np.round(assignment_submission_rate, 1)

    # login_frequency (0-20 sessions/week): Tương quan với effort
    login_frequency = np.clip(
        effort * 14 + np.random.normal(3, 2.5, n_students),
        0, 20
    )
    login_frequency = np.round(login_frequency, 1)

    # num_courses (1-8): Ít tương quan, phân phối ngẫu nhiên hơn
    num_courses = np.clip(
        np.random.normal(4.5, 1.5, n_students),
        1, 8
    ).astype(int)

    # avg_assignment_score (0-10): Phụ thuộc ability + effort + submission_rate
    avg_assignment_score = np.clip(
        ability * 4.5 + effort * 3.0
        + (assignment_submission_rate / 100) * 1.5
        + np.random.normal(0.5, 0.7, n_students),
        0, 10
    )
    avg_assignment_score = np.round(avg_assignment_score, 1)

    # avg_quiz_score (0-10): Phụ thuộc ability + study_hours
    avg_quiz_score = np.clip(
        ability * 5.0 + (study_hours / 30) * 3.0
        + np.random.normal(0.8, 0.9, n_students),
        0, 10
    )
    avg_quiz_score = np.round(avg_quiz_score, 1)

    # midterm_score (0-10): Phụ thuộc ability + effort + attendance
    midterm_score = np.clip(
        ability * 4.0 + effort * 2.5
        + (attendance_rate / 100) * 2.0
        + np.random.normal(0.5, 0.8, n_students),
        0, 10
    )
    midterm_score = np.round(midterm_score, 1)

    # =========================================================================
    # Bước 4: Tính final_score (target) - tổng hợp từ nhiều yếu tố
    # =========================================================================
    final_score = np.clip(
        0.20 * avg_assignment_score
        + 0.10 * avg_quiz_score
        + 0.25 * midterm_score
        + 0.10 * (attendance_rate / 10)     # Scale 0-100 → 0-10
        + 0.05 * (assignment_submission_rate / 10)
        + 0.05 * (login_frequency / 2)      # Scale 0-20 → 0-10
        + 0.10 * (study_hours / 3)          # Scale 0-30 → 0-10
        + 0.10 * previous_gpa
        + 0.05 * np.clip(8 - num_courses, 0, 7) / 7 * 3  # Ít môn hơn → điểm cao hơn chút
        + np.random.normal(0, 0.4, n_students)   # Nhiễu ngẫu nhiên
    , 0, 10)
    final_score = np.round(final_score, 1)

    # =========================================================================
    # Bước 5: Tạo DataFrame
    # =========================================================================
    df = pd.DataFrame({
        'avg_assignment_score': avg_assignment_score,
        'avg_quiz_score': avg_quiz_score,
        'midterm_score': midterm_score,
        'attendance_rate': attendance_rate,
        'assignment_submission_rate': assignment_submission_rate,
        'login_frequency': login_frequency,
        'study_hours': study_hours,
        'previous_gpa': previous_gpa,
        'num_courses': num_courses,
        'final_score': final_score,
    })

    # =========================================================================
    # Bước 6: Thêm cột grade (phân loại)
    # =========================================================================
    df['grade'] = df['final_score'].apply(score_to_grade)

    print(f"[generate_data] Đã sinh {len(df)} bản ghi.")
    print(f"[generate_data] Phân phối grade:")
    print(df['grade'].value_counts().sort_index().to_string())
    print(f"[generate_data] Thống kê final_score:")
    print(f"  Mean: {df['final_score'].mean():.2f}, Std: {df['final_score'].std():.2f}")
    print(f"  Min: {df['final_score'].min():.1f}, Max: {df['final_score'].max():.1f}")

    # Lưu file CSV nếu có đường dẫn
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        df.to_csv(save_path, index=False)
        print(f"[generate_data] Đã lưu dữ liệu vào: {save_path}")

    return df


def score_to_grade(score):
    """Chuyển điểm số (0-10) thành xếp loại A/B/C/D/F."""
    if score >= 8.5:
        return 'A'
    elif score >= 7.0:
        return 'B'
    elif score >= 5.5:
        return 'C'
    elif score >= 4.0:
        return 'D'
    else:
        return 'F'


# ============================================================================
# Chạy trực tiếp để test
# ============================================================================
if __name__ == '__main__':
    # Lưu vào thư mục data
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(script_dir, 'data', 'student_data.csv')
    df = generate_synthetic_data(save_path=data_path)
    print("\nMẫu dữ liệu (5 dòng đầu):")
    print(df.head().to_string())
