"""
evaluate.py - Đánh giá và trực quan hóa model cho ClassTools
Tạo: classification report, confusion matrix, feature importance, model comparison.
Lưu plots dưới dạng PNG.
"""

import os
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Backend không cần GUI
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    classification_report, confusion_matrix,
    ConfusionMatrixDisplay
)


def ensure_dir(directory):
    """Tạo thư mục nếu chưa tồn tại."""
    os.makedirs(directory, exist_ok=True)


def plot_confusion_matrix(y_test, y_pred, grade_names, save_path, model_name='Model'):
    """
    Vẽ và lưu confusion matrix.

    Args:
        y_test: Labels thực tế (encoded)
        y_pred: Labels dự đoán (encoded)
        grade_names: Tên các grade
        save_path: Đường dẫn lưu ảnh
        model_name: Tên model (hiển thị trên title)
    """
    ensure_dir(os.path.dirname(save_path))

    cm = confusion_matrix(y_test, y_pred)

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues',
        xticklabels=grade_names, yticklabels=grade_names,
        ax=ax, cbar_kws={'label': 'Count'}
    )
    ax.set_xlabel('Predicted Grade', fontsize=12)
    ax.set_ylabel('Actual Grade', fontsize=12)
    ax.set_title(f'Confusion Matrix - {model_name}', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  📊 Saved confusion matrix: {save_path}")


def plot_feature_importance(model, feature_names, save_path, model_name='Model', top_n=None):
    """
    Vẽ và lưu biểu đồ feature importance.

    Args:
        model: Model đã train (cần có feature_importances_ hoặc coef_)
        feature_names: Danh sách tên features
        save_path: Đường dẫn lưu ảnh
        model_name: Tên model
        top_n: Chỉ hiển thị top N features (None = tất cả)
    """
    ensure_dir(os.path.dirname(save_path))

    # Lấy feature importance
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        importance_label = 'Feature Importance'
    elif hasattr(model, 'coef_'):
        importances = np.mean(np.abs(model.coef_), axis=0)
        importance_label = 'Mean |Coefficient|'
    else:
        print(f"  ⚠️ Model {model_name} không hỗ trợ feature importance")
        return

    # Sắp xếp
    indices = np.argsort(importances)[::-1]
    if top_n:
        indices = indices[:top_n]

    sorted_names = [feature_names[i] for i in indices]
    sorted_importances = importances[indices]

    # Vẽ biểu đồ
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(sorted_names)))
    bars = ax.barh(range(len(sorted_names)), sorted_importances, color=colors)

    ax.set_yticks(range(len(sorted_names)))
    ax.set_yticklabels(sorted_names, fontsize=10)
    ax.set_xlabel(importance_label, fontsize=12)
    ax.set_title(f'Feature Importance - {model_name}', fontsize=14, fontweight='bold')
    ax.invert_yaxis()  # Feature quan trọng nhất ở trên

    # Thêm giá trị trên thanh
    for bar, val in zip(bars, sorted_importances):
        ax.text(bar.get_width() + 0.002, bar.get_y() + bar.get_height() / 2,
                f'{val:.3f}', va='center', fontsize=9)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  📊 Saved feature importance: {save_path}")


def plot_model_comparison(results, save_path):
    """
    Vẽ biểu đồ so sánh các model.

    Args:
        results: Dict kết quả từ train_all_models
        save_path: Đường dẫn lưu ảnh
    """
    ensure_dir(os.path.dirname(save_path))

    model_names = list(results.keys())
    metrics = ['accuracy', 'precision', 'recall', 'f1']
    metric_labels = ['Accuracy', 'Precision', 'Recall', 'F1 Score']

    fig, ax = plt.subplots(figsize=(12, 6))

    x = np.arange(len(model_names))
    width = 0.2

    colors = ['#2196F3', '#4CAF50', '#FF9800', '#E91E63']

    for i, (metric, label, color) in enumerate(zip(metrics, metric_labels, colors)):
        values = [results[name][metric] for name in model_names]
        bars = ax.bar(x + i * width, values, width, label=label, color=color, alpha=0.85)
        # Thêm giá trị trên cột
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
                    f'{val:.3f}', ha='center', va='bottom', fontsize=8)

    ax.set_ylabel('Score', fontsize=12)
    ax.set_title('Model Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(model_names, fontsize=11)
    ax.legend(loc='lower right', fontsize=10)
    ax.set_ylim(0, 1.1)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  📊 Saved model comparison: {save_path}")


def plot_grade_distribution(y_test, y_pred, grade_names, save_path, model_name='Model'):
    """
    Vẽ phân phối grade thực tế vs dự đoán.

    Args:
        y_test: Labels thực tế (encoded)
        y_pred: Labels dự đoán (encoded)
        grade_names: Tên các grade
        save_path: Đường dẫn lưu ảnh
    """
    ensure_dir(os.path.dirname(save_path))

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Actual distribution
    actual_counts = np.bincount(y_test, minlength=len(grade_names))
    axes[0].bar(grade_names, actual_counts, color='#2196F3', alpha=0.8)
    axes[0].set_title('Actual Grade Distribution', fontsize=12, fontweight='bold')
    axes[0].set_xlabel('Grade')
    axes[0].set_ylabel('Count')
    for i, v in enumerate(actual_counts):
        axes[0].text(i, v + 0.5, str(v), ha='center', fontsize=10)

    # Predicted distribution
    pred_counts = np.bincount(y_pred, minlength=len(grade_names))
    axes[1].bar(grade_names, pred_counts, color='#4CAF50', alpha=0.8)
    axes[1].set_title('Predicted Grade Distribution', fontsize=12, fontweight='bold')
    axes[1].set_xlabel('Grade')
    axes[1].set_ylabel('Count')
    for i, v in enumerate(pred_counts):
        axes[1].text(i, v + 0.5, str(v), ha='center', fontsize=10)

    plt.suptitle(f'Grade Distribution - {model_name}', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  📊 Saved grade distribution: {save_path}")


def evaluate_all(results, grade_names, feature_names, save_dir):
    """
    Chạy tất cả evaluation và lưu kết quả.

    Args:
        results: Dict kết quả từ train_all_models
        grade_names: Danh sách tên grade
        feature_names: Danh sách tên features
        save_dir: Thư mục lưu plots (e.g., app/static/img/)

    Returns:
        Dict chứa tất cả metrics
    """
    ensure_dir(save_dir)
    all_metrics = {}

    print("\n" + "=" * 70)
    print("ĐÁNH GIÁ VÀ TRỰC QUAN HÓA")
    print("=" * 70)

    # Tìm best model
    best_name = max(results, key=lambda k: results[k]['f1'])

    for name, res in results.items():
        print(f"\n--- {name} ---")

        y_test = res.get('y_test')
        y_pred = res.get('y_pred')
        model = res.get('model')

        if y_test is None or y_pred is None:
            # Nếu không có y_test trong results, bỏ qua plots cần y_test
            print(f"  ⚠️ Thiếu y_test/y_pred cho {name}, bỏ qua plots chi tiết.")
            continue

        # Classification report
        report = classification_report(y_test, y_pred, target_names=grade_names, zero_division=0)
        print(f"\nClassification Report - {name}:\n{report}")

        # Confusion matrix
        cm_path = os.path.join(save_dir, f'confusion_matrix_{name.lower()}.png')
        plot_confusion_matrix(y_test, y_pred, grade_names, cm_path, name)

        # Feature importance
        fi_path = os.path.join(save_dir, f'feature_importance_{name.lower()}.png')
        plot_feature_importance(model, feature_names, fi_path, name)

        # Grade distribution (chỉ cho best model)
        if name == best_name:
            gd_path = os.path.join(save_dir, f'grade_distribution_{name.lower()}.png')
            plot_grade_distribution(y_test, y_pred, grade_names, gd_path, name)

        all_metrics[name] = {
            'accuracy': float(res['accuracy']),
            'precision': float(res['precision']),
            'recall': float(res['recall']),
            'f1': float(res['f1']),
            'classification_report': report,
        }

    # Model comparison chart
    comparison_path = os.path.join(save_dir, 'model_comparison.png')
    plot_model_comparison(results, comparison_path)

    # Lưu metrics vào JSON
    metrics_path = os.path.join(save_dir, 'evaluation_metrics.json')
    # Cần làm sạch metrics trước khi lưu JSON (bỏ numpy types)
    clean_metrics = json.loads(json.dumps(all_metrics, default=str))
    with open(metrics_path, 'w', encoding='utf-8') as f:
        json.dump(clean_metrics, f, indent=2, ensure_ascii=False)
    print(f"\n  📄 Saved metrics: {metrics_path}")

    print(f"\n✅ Tất cả plots đã được lưu vào: {save_dir}")
    return all_metrics


# ============================================================================
# Test trực tiếp
# ============================================================================
if __name__ == '__main__':
    print("evaluate.py - Cần được gọi từ train_model.py với kết quả training.")
    print("Sử dụng: evaluate_all(results, grade_names, feature_names, save_dir)")
