"""
train.py - Huấn luyện models cho ClassTools
Huấn luyện 3 classifier: RandomForest, GradientBoosting, LogisticRegression
+ 1 regressor (RandomForest) để dự đoán điểm số.
Sử dụng GridSearchCV để tìm hyperparameters tốt nhất.
"""

import numpy as np
import os
import json
import time
import joblib
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    classification_report, confusion_matrix
)

# Thử import XGBoost, fallback sang GradientBoosting
try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
    print("[train] XGBoost available ✓")
except ImportError:
    HAS_XGBOOST = False
    print("[train] XGBoost not found, sử dụng GradientBoostingClassifier thay thế.")


def get_models_and_params():
    """
    Trả về dict các model và param_grid cho GridSearchCV.
    Giữ param grid nhỏ để training nhanh.
    """
    models = {}

    # 1. Random Forest
    models['RandomForest'] = {
        'model': RandomForestClassifier(random_state=42, n_jobs=-1),
        'params': {
            'n_estimators': [100, 200],
            'max_depth': [10, 20, None],
            'min_samples_split': [2, 5],
            'min_samples_leaf': [1, 2],
        }
    }

    # 2. Gradient Boosting (XGBoost hoặc sklearn)
    if HAS_XGBOOST:
        models['GradientBoosting'] = {
            'model': XGBClassifier(
                random_state=42,
                eval_metric='mlogloss',
                use_label_encoder=False,
                n_jobs=-1
            ),
            'params': {
                'n_estimators': [100, 200],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.05, 0.1],
            }
        }
    else:
        models['GradientBoosting'] = {
            'model': GradientBoostingClassifier(random_state=42),
            'params': {
                'n_estimators': [100, 200],
                'max_depth': [3, 5],
                'learning_rate': [0.05, 0.1],
                'min_samples_split': [2, 5],
            }
        }

    # 3. Logistic Regression
    models['LogisticRegression'] = {
        'model': LogisticRegression(
            random_state=42,
            max_iter=1000
        ),
        'params': {
            'C': [0.1, 1.0, 10.0],
            'solver': ['lbfgs'],
        }
    }

    return models


def train_all_models(X_train, y_train, X_test, y_test, grade_names, cv=5):
    """
    Huấn luyện tất cả models với GridSearchCV.

    Args:
        X_train, y_train: Dữ liệu training
        X_test, y_test: Dữ liệu test
        grade_names: Danh sách tên grade
        cv: Số fold cross-validation

    Returns:
        dict chứa kết quả cho từng model
    """
    models_config = get_models_and_params()
    results = {}

    print("\n" + "=" * 70)
    print("HUẤN LUYỆN MODELS")
    print("=" * 70)

    for name, config in models_config.items():
        print(f"\n{'─' * 50}")
        print(f"📊 Training: {name}")
        print(f"{'─' * 50}")

        start_time = time.time()

        # GridSearchCV
        grid_search = GridSearchCV(
            estimator=config['model'],
            param_grid=config['params'],
            cv=cv,
            scoring='f1_weighted',
            n_jobs=-1,
            verbose=0,
            refit=True
        )

        grid_search.fit(X_train, y_train)
        elapsed = time.time() - start_time

        # Best model
        best_model = grid_search.best_estimator_
        best_params = grid_search.best_params_
        cv_score = grid_search.best_score_

        # Evaluate trên test set
        y_pred = best_model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        cm = confusion_matrix(y_test, y_pred)
        report = classification_report(y_test, y_pred, target_names=grade_names, zero_division=0)

        # Cross-validation scores
        cv_scores = cross_val_score(best_model, X_train, y_train, cv=cv, scoring='accuracy')

        # Lưu kết quả
        results[name] = {
            'model': best_model,
            'best_params': best_params,
            'cv_score': cv_score,
            'cv_scores_mean': cv_scores.mean(),
            'cv_scores_std': cv_scores.std(),
            'accuracy': acc,
            'precision': prec,
            'recall': rec,
            'f1': f1,
            'confusion_matrix': cm,
            'classification_report': report,
            'y_pred': y_pred,
            'training_time': elapsed,
        }

        # In kết quả
        print(f"  ⏱️  Thời gian training: {elapsed:.1f}s")
        print(f"  🎯 Best params: {best_params}")
        print(f"  📈 CV Score (F1 weighted): {cv_score:.4f}")
        print(f"  📈 CV Accuracy: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
        print(f"  ✅ Test Accuracy: {acc:.4f}")
        print(f"  📊 Test F1 (weighted): {f1:.4f}")
        print(f"  📊 Precision: {prec:.4f}, Recall: {rec:.4f}")

    return results


def train_regressor(X_train, y_train_scores, X_test, y_test_scores):
    """
    Huấn luyện RandomForestRegressor để dự đoán điểm số (0-10).
    Dùng kèm classifier để có predicted_score.

    Returns:
        dict chứa regressor model và metrics
    """
    print(f"\n{'─' * 50}")
    print("📊 Training Regressor (RandomForest) cho điểm số")
    print(f"{'─' * 50}")

    if y_train_scores is None:
        print("  ⚠️ Không có dữ liệu điểm số, bỏ qua regressor.")
        return None

    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

    regressor = RandomForestRegressor(
        n_estimators=200,
        max_depth=20,
        min_samples_split=2,
        random_state=42,
        n_jobs=-1
    )
    regressor.fit(X_train, y_train_scores)

    y_pred_scores = regressor.predict(X_test)
    mse = mean_squared_error(y_test_scores, y_pred_scores)
    mae = mean_absolute_error(y_test_scores, y_pred_scores)
    r2 = r2_score(y_test_scores, y_pred_scores)

    print(f"  📈 R² Score: {r2:.4f}")
    print(f"  📉 MSE: {mse:.4f}, MAE: {mae:.4f}")
    print(f"  📉 RMSE: {np.sqrt(mse):.4f}")

    return {
        'model': regressor,
        'mse': mse,
        'mae': mae,
        'rmse': np.sqrt(mse),
        'r2': r2,
    }


def print_comparison_table(results):
    """In bảng so sánh các model."""
    print("\n" + "=" * 70)
    print("SO SÁNH CÁC MODELS")
    print("=" * 70)

    header = f"{'Model':<22} {'Accuracy':>10} {'F1':>10} {'Precision':>10} {'Recall':>10} {'Time(s)':>10}"
    print(header)
    print("─" * 72)

    for name, res in results.items():
        row = f"{name:<22} {res['accuracy']:>10.4f} {res['f1']:>10.4f} {res['precision']:>10.4f} {res['recall']:>10.4f} {res['training_time']:>10.1f}"
        print(row)

    # Tìm best model
    best_name = max(results, key=lambda k: results[k]['f1'])
    print(f"\n🏆 Best Model: {best_name} (F1={results[best_name]['f1']:.4f})")
    return best_name


def save_best_model(results, regressor_result, scaler, label_encoder,
                    feature_names, save_dir):
    """
    Lưu best model, scaler, label_encoder, và metadata.

    Args:
        results: Dict kết quả từ train_all_models
        regressor_result: Dict kết quả từ train_regressor
        scaler: StandardScaler đã fit
        label_encoder: LabelEncoder đã fit
        feature_names: Danh sách tên features
        save_dir: Thư mục lưu models
    """
    os.makedirs(save_dir, exist_ok=True)

    # Tìm best model
    best_name = max(results, key=lambda k: results[k]['f1'])
    best_model = results[best_name]['model']

    print(f"\n[train] Đang lưu models vào: {save_dir}")

    # Lưu best classifier
    classifier_path = os.path.join(save_dir, 'best_classifier.joblib')
    joblib.dump(best_model, classifier_path)
    print(f"  ✅ Saved: best_classifier.joblib ({best_name})")

    # Lưu regressor
    if regressor_result:
        regressor_path = os.path.join(save_dir, 'regressor.joblib')
        joblib.dump(regressor_result['model'], regressor_path)
        print(f"  ✅ Saved: regressor.joblib")

    # Lưu scaler
    scaler_path = os.path.join(save_dir, 'scaler.joblib')
    joblib.dump(scaler, scaler_path)
    print(f"  ✅ Saved: scaler.joblib")

    # Lưu label encoder
    encoder_path = os.path.join(save_dir, 'label_encoder.joblib')
    joblib.dump(label_encoder, encoder_path)
    print(f"  ✅ Saved: label_encoder.joblib")

    # Lưu metadata (metrics + thông tin model)
    metrics = {
        'best_model_name': best_name,
        'feature_names': feature_names,
        'grade_names': list(label_encoder.classes_),
        'models': {}
    }

    for name, res in results.items():
        metrics['models'][name] = {
            'accuracy': float(res['accuracy']),
            'precision': float(res['precision']),
            'recall': float(res['recall']),
            'f1': float(res['f1']),
            'cv_score': float(res['cv_score']),
            'cv_accuracy_mean': float(res['cv_scores_mean']),
            'cv_accuracy_std': float(res['cv_scores_std']),
            'best_params': {k: (int(v) if isinstance(v, np.integer) else
                               float(v) if isinstance(v, np.floating) else v)
                           for k, v in res['best_params'].items()},
            'training_time': float(res['training_time']),
        }

    if regressor_result:
        metrics['regressor'] = {
            'mse': float(regressor_result['mse']),
            'mae': float(regressor_result['mae']),
            'rmse': float(regressor_result['rmse']),
            'r2': float(regressor_result['r2']),
        }

    metrics_path = os.path.join(save_dir, 'training_metrics.json')
    with open(metrics_path, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"  ✅ Saved: training_metrics.json")

    return best_name, metrics
