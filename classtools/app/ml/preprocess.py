"""
preprocess.py - Pipeline tiền xử lý dữ liệu cho ClassTools ML
Xử lý: missing values, feature scaling, train/test split, encoding grade labels.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import os


# Danh sách features sử dụng cho model
FEATURE_COLUMNS = [
    'avg_assignment_score',
    'avg_quiz_score',
    'midterm_score',
    'attendance_rate',
    'assignment_submission_rate',
    'login_frequency',
    'study_hours',
    'previous_gpa',
    'num_courses',
]

# Thứ tự grade labels
GRADE_ORDER = ['A', 'B', 'C', 'D', 'F']


def score_to_grade(score):
    """Chuyển điểm số (0-10) thành xếp loại."""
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


def prepare_data(csv_path, test_size=0.2, random_state=42):
    """
    Load dữ liệu từ CSV, tiền xử lý, và chia train/test.

    Args:
        csv_path: Đường dẫn đến file CSV
        test_size: Tỉ lệ tập test (mặc định 20%)
        random_state: Seed

    Returns:
        dict chứa:
            - X_train, X_test: Features đã scale
            - y_train, y_test: Grade labels (encoded)
            - y_train_scores, y_test_scores: Điểm số gốc (cho regression)
            - scaler: StandardScaler đã fit
            - label_encoder: LabelEncoder đã fit
            - feature_names: Danh sách tên features
            - grade_names: Danh sách tên grade
    """
    print(f"[preprocess] Đang load dữ liệu từ: {csv_path}")

    # =========================================================================
    # Bước 1: Load dữ liệu
    # =========================================================================
    df = pd.read_csv(csv_path)
    print(f"[preprocess] Đã load {len(df)} bản ghi, {len(df.columns)} cột")

    # =========================================================================
    # Bước 2: Xử lý missing values
    # =========================================================================
    missing_count = df[FEATURE_COLUMNS].isnull().sum().sum()
    if missing_count > 0:
        print(f"[preprocess] Tìm thấy {missing_count} missing values, đang fill...")
        # Fill numeric với median
        for col in FEATURE_COLUMNS:
            if df[col].isnull().any():
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
                print(f"  - {col}: filled {df[col].isnull().sum()} missing → median={median_val:.2f}")
    else:
        print("[preprocess] Không có missing values.")

    # =========================================================================
    # Bước 3: Đảm bảo có cột grade
    # =========================================================================
    if 'grade' not in df.columns:
        if 'final_score' in df.columns:
            df['grade'] = df['final_score'].apply(score_to_grade)
            print("[preprocess] Đã tạo cột grade từ final_score.")
        else:
            raise ValueError("Dữ liệu cần có cột 'final_score' hoặc 'grade'!")

    # =========================================================================
    # Bước 4: Tách features và targets
    # =========================================================================
    X = df[FEATURE_COLUMNS].values
    y_grades = df['grade'].values
    y_scores = df['final_score'].values if 'final_score' in df.columns else None

    print(f"[preprocess] Features shape: {X.shape}")
    print(f"[preprocess] Phân phối grade:")
    for grade in GRADE_ORDER:
        count = (y_grades == grade).sum()
        pct = count / len(y_grades) * 100
        print(f"  {grade}: {count} ({pct:.1f}%)")

    # =========================================================================
    # Bước 5: Encode grade labels
    # =========================================================================
    label_encoder = LabelEncoder()
    label_encoder.fit(GRADE_ORDER)  # Fit theo thứ tự cố định
    y_encoded = label_encoder.transform(y_grades)
    print(f"[preprocess] Grade encoding: {dict(zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_)))}")

    # =========================================================================
    # Bước 6: Train/test split
    # =========================================================================
    if y_scores is not None:
        X_train, X_test, y_train, y_test, y_train_scores, y_test_scores = train_test_split(
            X, y_encoded, y_scores,
            test_size=test_size,
            random_state=random_state,
            stratify=y_encoded
        )
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded,
            test_size=test_size,
            random_state=random_state,
            stratify=y_encoded
        )
        y_train_scores = None
        y_test_scores = None

    print(f"[preprocess] Train: {len(X_train)} mẫu, Test: {len(X_test)} mẫu")

    # =========================================================================
    # Bước 7: Feature scaling
    # =========================================================================
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    print("[preprocess] Đã scale features với StandardScaler.")

    return {
        'X_train': X_train_scaled,
        'X_test': X_test_scaled,
        'y_train': y_train,
        'y_test': y_test,
        'y_train_scores': y_train_scores,
        'y_test_scores': y_test_scores,
        'scaler': scaler,
        'label_encoder': label_encoder,
        'feature_names': FEATURE_COLUMNS,
        'grade_names': list(label_encoder.classes_),
    }


# ============================================================================
# Test trực tiếp
# ============================================================================
if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, 'data', 'student_data.csv')

    if not os.path.exists(csv_path):
        print("File dữ liệu chưa tồn tại! Chạy generate_data.py trước.")
    else:
        result = prepare_data(csv_path)
        print(f"\nX_train shape: {result['X_train'].shape}")
        print(f"X_test shape: {result['X_test'].shape}")
        print(f"Grade names: {result['grade_names']}")
