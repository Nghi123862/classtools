"""
predict.py - Service dự đoán cho ClassTools
Load model đã huấn luyện và cung cấp các hàm predict.
"""

import os
import json
import numpy as np
import joblib


# Đường dẫn mặc định đến thư mục models
DEFAULT_MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')

# Feature names theo đúng thứ tự training
FEATURE_NAMES = [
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


class StudentPredictor:
    """
    Service dự đoán kết quả học tập sinh viên.

    Usage:
        predictor = StudentPredictor()
        result = predictor.predict({
            'avg_assignment_score': 7.5,
            'avg_quiz_score': 6.8,
            'midterm_score': 7.0,
            'attendance_rate': 85.0,
            'assignment_submission_rate': 90.0,
            'login_frequency': 12.0,
            'study_hours': 15.0,
            'previous_gpa': 7.2,
            'num_courses': 5,
        })
    """

    def __init__(self, model_dir=None):
        """
        Khởi tạo predictor, load model từ thư mục.

        Args:
            model_dir: Thư mục chứa models (mặc định: app/ml/models/)
        """
        self.model_dir = model_dir or DEFAULT_MODEL_DIR
        self.classifier = None
        self.regressor = None
        self.scaler = None
        self.label_encoder = None
        self.metadata = None
        self.is_loaded = False

        self._load_models()

    def _load_models(self):
        """Load tất cả model files. Xử lý lỗi nếu model chưa được train."""
        try:
            # Kiểm tra thư mục models tồn tại
            if not os.path.exists(self.model_dir):
                print(f"[predict] ⚠️ Thư mục models không tồn tại: {self.model_dir}")
                print("[predict] Hãy chạy 'python train_model.py' trước!")
                return

            # Load classifier
            classifier_path = os.path.join(self.model_dir, 'best_classifier.joblib')
            if os.path.exists(classifier_path):
                self.classifier = joblib.load(classifier_path)
                print("[predict] ✅ Loaded classifier")
            else:
                print(f"[predict] ⚠️ Không tìm thấy classifier: {classifier_path}")
                return

            # Load regressor
            regressor_path = os.path.join(self.model_dir, 'regressor.joblib')
            if os.path.exists(regressor_path):
                self.regressor = joblib.load(regressor_path)
                print("[predict] ✅ Loaded regressor")

            # Load scaler
            scaler_path = os.path.join(self.model_dir, 'scaler.joblib')
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
                print("[predict] ✅ Loaded scaler")
            else:
                print(f"[predict] ⚠️ Không tìm thấy scaler: {scaler_path}")
                return

            # Load label encoder
            encoder_path = os.path.join(self.model_dir, 'label_encoder.joblib')
            if os.path.exists(encoder_path):
                self.label_encoder = joblib.load(encoder_path)
                print("[predict] ✅ Loaded label encoder")
            else:
                print(f"[predict] ⚠️ Không tìm thấy label encoder: {encoder_path}")
                return

            # Load metadata
            metrics_path = os.path.join(self.model_dir, 'training_metrics.json')
            if os.path.exists(metrics_path):
                with open(metrics_path, 'r', encoding='utf-8') as f:
                    self.metadata = json.load(f)
                print("[predict] ✅ Loaded metadata")

            self.is_loaded = True
            print("[predict] 🎉 Tất cả models đã sẵn sàng!")

        except Exception as e:
            print(f"[predict] ❌ Lỗi khi load models: {e}")
            self.is_loaded = False

    def predict(self, features_dict):
        """
        Dự đoán kết quả cho 1 sinh viên.

        Args:
            features_dict: Dict chứa các features, ví dụ:
                {
                    'avg_assignment_score': 7.5,
                    'avg_quiz_score': 6.8,
                    'midterm_score': 7.0,
                    'attendance_rate': 85.0,
                    'assignment_submission_rate': 90.0,
                    'login_frequency': 12.0,
                    'study_hours': 15.0,
                    'previous_gpa': 7.2,
                    'num_courses': 5,
                }

        Returns:
            dict chứa:
                - predicted_score: Điểm dự đoán (0-10)
                - predicted_grade: Xếp loại (A/B/C/D/F)
                - risk_level: Mức rủi ro (low/medium/high/critical)
                - confidence: Độ tự tin của model (0-1)
                - probabilities: Xác suất cho từng grade
                - feature_importance: Tầm quan trọng của từng feature
        """
        if not self.is_loaded:
            return {
                'error': 'Models chưa được load. Hãy chạy train_model.py trước!',
                'predicted_score': None,
                'predicted_grade': None,
                'risk_level': None,
                'confidence': None,
            }

        # Chuẩn bị input features theo đúng thứ tự
        feature_values = []
        for feat_name in FEATURE_NAMES:
            value = features_dict.get(feat_name, 0)  # Default = 0 nếu thiếu
            feature_values.append(float(value))

        X = np.array(feature_values).reshape(1, -1)

        # Scale features
        X_scaled = self.scaler.transform(X)

        # Predict grade (classification)
        grade_encoded = self.classifier.predict(X_scaled)[0]
        predicted_grade = self.label_encoder.inverse_transform([grade_encoded])[0]

        # Predict confidence (probability)
        confidence = 0.0
        probabilities = {}
        if hasattr(self.classifier, 'predict_proba'):
            proba = self.classifier.predict_proba(X_scaled)[0]
            confidence = float(np.max(proba))
            for i, grade_name in enumerate(self.label_encoder.classes_):
                if i < len(proba):
                    probabilities[grade_name] = float(proba[i])
        else:
            confidence = 1.0  # Nếu model không có predict_proba

        # Predict score (regression)
        predicted_score = None
        if self.regressor is not None:
            predicted_score = float(np.clip(self.regressor.predict(X_scaled)[0], 0, 10))
            predicted_score = round(predicted_score, 1)
        else:
            # Fallback: ước lượng từ probabilities
            grade_score_map = {'A': 9.0, 'B': 7.5, 'C': 6.0, 'D': 4.5, 'F': 2.5}
            predicted_score = sum(
                probabilities.get(g, 0) * grade_score_map.get(g, 5.0)
                for g in grade_score_map
            )
            predicted_score = round(predicted_score, 1)

        # Xác định risk level
        risk_level = self._get_risk_level(predicted_grade, confidence)

        # Feature importance
        feature_importance = self._get_feature_importance()

        return {
            'predicted_score': predicted_score,
            'predicted_grade': predicted_grade,
            'risk_level': risk_level,
            'confidence': round(confidence, 4),
            'probabilities': probabilities,
            'feature_importance': feature_importance,
        }

    def predict_batch(self, features_list):
        """
        Dự đoán cho nhiều sinh viên cùng lúc.

        Args:
            features_list: List các dict features

        Returns:
            List các dict kết quả
        """
        return [self.predict(f) for f in features_list]

    def _get_risk_level(self, grade, confidence):
        """
        Xác định mức độ rủi ro dựa trên grade và confidence.

        Returns:
            'low', 'medium', 'high', hoặc 'critical'
        """
        if grade in ['A', 'B']:
            if confidence >= 0.6:
                return 'low'
            else:
                return 'medium'
        elif grade == 'C':
            if confidence >= 0.6:
                return 'medium'
            else:
                return 'high'
        elif grade == 'D':
            return 'high'
        else:  # F
            return 'critical'

    def _get_feature_importance(self):
        """
        Trích xuất feature importance từ classifier.
        Chỉ hoạt động với tree-based models (RF, GBT).
        """
        importance = {}
        if hasattr(self.classifier, 'feature_importances_'):
            importances = self.classifier.feature_importances_
            for name, imp in zip(FEATURE_NAMES, importances):
                importance[name] = round(float(imp), 4)
            # Sắp xếp theo tầm quan trọng giảm dần
            importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
        elif hasattr(self.classifier, 'coef_'):
            # Logistic Regression - lấy trung bình absolute coefficient
            avg_coef = np.mean(np.abs(self.classifier.coef_), axis=0)
            for name, coef in zip(FEATURE_NAMES, avg_coef):
                importance[name] = round(float(coef), 4)
            importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))

        return importance

    def get_model_info(self):
        """Trả về thông tin model đang sử dụng."""
        if not self.is_loaded:
            return {'status': 'not_loaded'}

        info = {
            'status': 'ready',
            'model_type': type(self.classifier).__name__,
            'features': FEATURE_NAMES,
            'grades': list(self.label_encoder.classes_) if self.label_encoder else [],
            'has_regressor': self.regressor is not None,
        }

        if self.metadata:
            best_name = self.metadata.get('best_model_name', 'unknown')
            model_metrics = self.metadata.get('models', {}).get(best_name, {})
            info['best_model_name'] = best_name
            info['accuracy'] = model_metrics.get('accuracy')
            info['f1'] = model_metrics.get('f1')

        return info


# ============================================================================
# Hàm tiện ích (dùng nhanh không cần class)
# ============================================================================
_predictor_instance = None


def get_predictor(model_dir=None):
    """Singleton pattern - tránh load model nhiều lần."""
    global _predictor_instance
    if _predictor_instance is None or (model_dir and model_dir != _predictor_instance.model_dir):
        _predictor_instance = StudentPredictor(model_dir)
    return _predictor_instance


def predict_student(features_dict, model_dir=None):
    """
    Hàm tiện ích: dự đoán cho 1 sinh viên.

    Args:
        features_dict: Dict features
        model_dir: Thư mục models (optional)

    Returns:
        Dict kết quả dự đoán
    """
    predictor = get_predictor(model_dir)
    return predictor.predict(features_dict)


def predict_batch(features_list, model_dir=None):
    """
    Hàm tiện ích: dự đoán cho nhiều sinh viên.

    Args:
        features_list: List dict features
        model_dir: Thư mục models (optional)

    Returns:
        List dict kết quả dự đoán
    """
    predictor = get_predictor(model_dir)
    return predictor.predict_batch(features_list)


# ============================================================================
# Test trực tiếp
# ============================================================================
if __name__ == '__main__':
    # Test prediction
    predictor = StudentPredictor()

    if predictor.is_loaded:
        # Sinh viên giỏi
        good_student = {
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

        # Sinh viên yếu
        weak_student = {
            'avg_assignment_score': 3.5,
            'avg_quiz_score': 3.0,
            'midterm_score': 3.2,
            'attendance_rate': 40.0,
            'assignment_submission_rate': 50.0,
            'login_frequency': 3.0,
            'study_hours': 5.0,
            'previous_gpa': 3.8,
            'num_courses': 6,
        }

        print("\n=== Dự đoán sinh viên giỏi ===")
        result = predictor.predict(good_student)
        for k, v in result.items():
            print(f"  {k}: {v}")

        print("\n=== Dự đoán sinh viên yếu ===")
        result = predictor.predict(weak_student)
        for k, v in result.items():
            print(f"  {k}: {v}")

        print("\n=== Model Info ===")
        info = predictor.get_model_info()
        for k, v in info.items():
            print(f"  {k}: {v}")
    else:
        print("Models chưa được train! Hãy chạy: python train_model.py")
