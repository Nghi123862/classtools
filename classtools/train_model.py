"""
train_model.py - CLI entry point cho ClassTools ML Pipeline

Chạy: python train_model.py

Pipeline:
1. Sinh dữ liệu tổng hợp (500 sinh viên)
2. Tiền xử lý dữ liệu
3. Huấn luyện 3 models (RandomForest, GradientBoosting, LogisticRegression)
4. Đánh giá và so sánh
5. Lưu best model

Output:
- Models: app/ml/models/
- Data: app/ml/data/
- Plots: app/static/img/
"""

import os
import sys
import time

# Thêm project root vào path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)


def main():
    """Chạy toàn bộ ML pipeline."""
    start_time = time.time()

    print("=" * 70)
    print("🎓 CLASSTOOLS - STUDENT PERFORMANCE PREDICTION PIPELINE")
    print("=" * 70)
    print(f"📁 Project root: {PROJECT_ROOT}")

    # Đường dẫn các thư mục
    data_dir = os.path.join(PROJECT_ROOT, 'app', 'ml', 'data')
    model_dir = os.path.join(PROJECT_ROOT, 'app', 'ml', 'models')
    plot_dir = os.path.join(PROJECT_ROOT, 'app', 'static', 'img')

    # Tạo các thư mục cần thiết
    for d in [data_dir, model_dir, plot_dir]:
        os.makedirs(d, exist_ok=True)

    data_path = os.path.join(data_dir, 'student_data.csv')

    # =========================================================================
    # Bước 1: Sinh dữ liệu
    # =========================================================================
    print("\n" + "=" * 70)
    print("📌 BƯỚC 1: SINH DỮ LIỆU TỔNG HỢP")
    print("=" * 70)

    from app.ml.generate_data import generate_synthetic_data

    if os.path.exists(data_path):
        print(f"[pipeline] File dữ liệu đã tồn tại: {data_path}")
        user_input = input("[pipeline] Sinh lại dữ liệu mới? (y/N): ").strip().lower()
        if user_input == 'y':
            df = generate_synthetic_data(n_students=500, save_path=data_path)
        else:
            print("[pipeline] Sử dụng dữ liệu hiện có.")
    else:
        df = generate_synthetic_data(n_students=500, save_path=data_path)

    # =========================================================================
    # Bước 2: Tiền xử lý
    # =========================================================================
    print("\n" + "=" * 70)
    print("📌 BƯỚC 2: TIỀN XỬ LÝ DỮ LIỆU")
    print("=" * 70)

    from app.ml.preprocess import prepare_data

    data = prepare_data(data_path)

    X_train = data['X_train']
    X_test = data['X_test']
    y_train = data['y_train']
    y_test = data['y_test']
    y_train_scores = data['y_train_scores']
    y_test_scores = data['y_test_scores']
    scaler = data['scaler']
    label_encoder = data['label_encoder']
    feature_names = data['feature_names']
    grade_names = data['grade_names']

    # =========================================================================
    # Bước 3: Huấn luyện
    # =========================================================================
    print("\n" + "=" * 70)
    print("📌 BƯỚC 3: HUẤN LUYỆN MODELS")
    print("=" * 70)

    from app.ml.train import train_all_models, train_regressor, print_comparison_table, save_best_model

    # Train classifiers
    results = train_all_models(X_train, y_train, X_test, y_test, grade_names)

    # Thêm y_test vào results (để evaluate dùng)
    for name in results:
        results[name]['y_test'] = y_test

    # Train regressor
    regressor_result = train_regressor(X_train, y_train_scores, X_test, y_test_scores)

    # In bảng so sánh
    best_name = print_comparison_table(results)

    # =========================================================================
    # Bước 4: Đánh giá và trực quan hóa
    # =========================================================================
    print("\n" + "=" * 70)
    print("📌 BƯỚC 4: ĐÁNH GIÁ VÀ TRỰC QUAN HÓA")
    print("=" * 70)

    from app.ml.evaluate import evaluate_all

    eval_metrics = evaluate_all(results, grade_names, feature_names, plot_dir)

    # =========================================================================
    # Bước 5: Lưu model
    # =========================================================================
    print("\n" + "=" * 70)
    print("📌 BƯỚC 5: LƯU BEST MODEL")
    print("=" * 70)

    best_name, metrics = save_best_model(
        results, regressor_result, scaler, label_encoder,
        feature_names, model_dir
    )

    # =========================================================================
    # Bước 6: Test prediction
    # =========================================================================
    print("\n" + "=" * 70)
    print("📌 BƯỚC 6: TEST PREDICTION")
    print("=" * 70)

    from app.ml.predict import StudentPredictor

    predictor = StudentPredictor(model_dir)

    # Test với sinh viên mẫu
    test_students = [
        {
            'name': 'Sinh viên giỏi',
            'features': {
                'avg_assignment_score': 8.5,
                'avg_quiz_score': 8.0,
                'midterm_score': 8.8,
                'attendance_rate': 95.0,
                'assignment_submission_rate': 98.0,
                'login_frequency': 15.0,
                'study_hours': 20.0,
                'previous_gpa': 8.5,
                'num_courses': 5,
            }
        },
        {
            'name': 'Sinh viên trung bình',
            'features': {
                'avg_assignment_score': 6.0,
                'avg_quiz_score': 5.5,
                'midterm_score': 6.2,
                'attendance_rate': 70.0,
                'assignment_submission_rate': 75.0,
                'login_frequency': 8.0,
                'study_hours': 10.0,
                'previous_gpa': 6.0,
                'num_courses': 5,
            }
        },
        {
            'name': 'Sinh viên yếu',
            'features': {
                'avg_assignment_score': 3.0,
                'avg_quiz_score': 2.5,
                'midterm_score': 3.0,
                'attendance_rate': 35.0,
                'assignment_submission_rate': 40.0,
                'login_frequency': 2.0,
                'study_hours': 3.0,
                'previous_gpa': 3.5,
                'num_courses': 7,
            }
        },
    ]

    for student in test_students:
        result = predictor.predict(student['features'])
        print(f"\n  🎓 {student['name']}:")
        print(f"     Predicted Score: {result['predicted_score']}")
        print(f"     Predicted Grade: {result['predicted_grade']}")
        print(f"     Risk Level:      {result['risk_level']}")
        print(f"     Confidence:      {result['confidence']}")
        if result.get('probabilities'):
            probs_str = ', '.join(f"{k}:{v:.2f}" for k, v in result['probabilities'].items())
            print(f"     Probabilities:   {probs_str}")

    # =========================================================================
    # Tổng kết
    # =========================================================================
    elapsed = time.time() - start_time

    print("\n" + "=" * 70)
    print("✅ PIPELINE HOÀN TẤT!")
    print("=" * 70)
    print(f"  ⏱️  Tổng thời gian: {elapsed:.1f}s")
    print(f"  🏆 Best model: {best_name}")
    print(f"  📊 Accuracy: {metrics['models'][best_name]['accuracy']:.4f}")
    print(f"  📊 F1 Score: {metrics['models'][best_name]['f1']:.4f}")
    if regressor_result:
        print(f"  📊 Regressor R²: {regressor_result['r2']:.4f}")
    print(f"\n  📁 Models saved to:  {model_dir}")
    print(f"  📁 Plots saved to:   {plot_dir}")
    print(f"  📁 Data saved to:    {data_dir}")
    print(f"\n  💡 Sử dụng trong code:")
    print(f"     from app.ml.predict import predict_student")
    print(f"     result = predict_student({{'midterm_score': 7.0, ...}})")


if __name__ == '__main__':
    main()
