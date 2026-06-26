"""
generate_eda_plots.py - Tạo biểu đồ EDA phục vụ báo cáo thực tập (Hình 4.4 và Hình 4.5)
Đọc dữ liệu từ student_data.csv và xuất ảnh đồ họa sang thư mục docs/ và app/static/img/
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Sử dụng non-GUI backend
import matplotlib.pyplot as plt
import seaborn as sns

# Thiết lập style thẩm mỹ cao cho Matplotlib/Seaborn
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'DejaVu Sans', 'Liberation Sans'],
    'axes.edgecolor': '#cccccc',
    'axes.linewidth': 0.8,
    'xtick.color': '#333333',
    'ytick.color': '#333333',
    'text.color': '#333333',
    'figure.titlesize': 14,
    'figure.titleweight': 'bold',
})

# Đường dẫn tệp tin
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(script_dir, 'app', 'ml', 'data', 'student_data.csv')
docs_dir = os.path.join(script_dir, 'docs')
static_img_dir = os.path.join(script_dir, 'app', 'static', 'img')

os.makedirs(docs_dir, exist_ok=True)
os.makedirs(static_img_dir, exist_ok=True)

# 1. Nạp dữ liệu
if not os.path.exists(csv_path):
    raise FileNotFoundError(f"Không tìm thấy file dữ liệu tại {csv_path}. Hãy chạy seed.py hoặc train_model.py trước.")

df = pd.read_csv(csv_path)
print(f"[*] Đã nạp bộ dữ liệu {df.shape[0]} sinh viên, bắt đầu vẽ biểu đồ...")

# 2. VẼ HÌNH 4.4: BIỂU ĐỒ PHÂN PHỐI DỮ LIỆU HỌC TẬP (HISTOGRAM & BAR PLOT)
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle("Hình 4.4. Biểu đồ phân phối dữ liệu học tập của sinh viên", fontsize=16, fontweight='bold', y=0.98)

# Bảng dịch tên cột sang tiếng Việt để vẽ nhãn trục
vietnamese_labels = {
    'final_score': 'Điểm cuối kỳ',
    'attendance_rate': 'Tỷ lệ chuyên cần (%)',
    'study_hours': 'Giờ tự học/tuần',
    'avg_assignment_score': 'Điểm bài tập trung bình',
    'midterm_score': 'Điểm thi giữa kỳ',
    'grade': 'Xếp loại học tập'
}

# Vẽ phân phối Điểm cuối kỳ
sns.histplot(df['final_score'], kde=True, ax=axes[0, 0], color='#1f77b4', bins=15)
axes[0, 0].set_title('Phân phối Điểm Cuối Kỳ', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Điểm cuối kỳ')
axes[0, 0].set_ylabel('Số lượng sinh viên')

# Vẽ phân phối Tỷ lệ chuyên cần
sns.histplot(df['attendance_rate'], kde=True, ax=axes[0, 1], color='#2ca02c', bins=15)
axes[0, 1].set_title('Phân phối Tỷ Lệ Chuyên Cần', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Chuyên cần (%)')
axes[0, 1].set_ylabel('Số lượng sinh viên')

# Vẽ phân phối Giờ tự học
sns.histplot(df['study_hours'], kde=True, ax=axes[0, 2], color='#ff7f0e', bins=15)
axes[0, 2].set_title('Phân phối Số Giờ Tự Học/Tuần', fontsize=12, fontweight='bold')
axes[0, 2].set_xlabel('Số giờ học (giờ)')
axes[0, 2].set_ylabel('Số lượng sinh viên')

# Vẽ phân phối Điểm bài tập trung bình
sns.histplot(df['avg_assignment_score'], kde=True, ax=axes[1, 0], color='#9467bd', bins=15)
axes[1, 0].set_title('Phân phối Điểm Bài Tập TB', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Điểm bài tập')
axes[1, 0].set_ylabel('Số lượng sinh viên')

# Vẽ phân phối Điểm giữa kỳ
sns.histplot(df['midterm_score'], kde=True, ax=axes[1, 1], color='#d62728', bins=15)
axes[1, 1].set_title('Phân phối Điểm Giữa Kỳ', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Điểm giữa kỳ')
axes[1, 1].set_ylabel('Số lượng sinh viên')

# Vẽ phân phối Xếp loại học tập (Grade - A, B, C, D, F)
grade_order = ['A', 'B', 'C', 'D', 'F']
grade_counts = df['grade'].value_counts().reindex(grade_order).fillna(0)
sns.barplot(x=grade_counts.index, y=grade_counts.values, ax=axes[1, 2], palette='viridis', hue=grade_counts.index, legend=False)
axes[1, 2].set_title('Phân phối Xếp Loại Học Lực', fontsize=12, fontweight='bold')
axes[1, 2].set_xlabel('Xếp loại chữ')
axes[1, 2].set_ylabel('Số lượng sinh viên')
for i, val in enumerate(grade_counts.values):
    axes[1, 2].text(i, val + 1, str(int(val)), ha='center', fontweight='bold', color='#333333')

plt.tight_layout(rect=[0, 0, 1, 0.96])

# Lưu Hình 4.4
fig_4_4_docs = os.path.join(docs_dir, 'fig_4_4_data_distribution.png')
fig_4_4_static = os.path.join(static_img_dir, 'fig_4_4_data_distribution.png')
plt.savefig(fig_4_4_docs, dpi=150, bbox_inches='tight')
plt.savefig(fig_4_4_static, dpi=150, bbox_inches='tight')
plt.close(fig)
print("[✓] Đã tạo thành công Hình 4.4 (Biểu đồ phân phối dữ liệu)")


# 3. VẼ HÌNH 4.5: MA TRẬN TƯƠNG QUAN GIỮA CÁC THUỘC TÍNH (HEATMAP CORRELATION MATRIX)
# Chỉ tính tương quan giữa các cột số
numerical_cols = [
    'avg_assignment_score', 'avg_quiz_score', 'midterm_score',
    'attendance_rate', 'assignment_submission_rate', 'login_frequency',
    'study_hours', 'previous_gpa', 'num_courses', 'final_score'
]
corr_matrix = df[numerical_cols].corr()

# Tạo nhãn hiển thị tiếng Việt trên sơ đồ
friendly_names = [
    'Điểm bài tập TB', 'Điểm Quiz TB', 'Điểm giữa kỳ',
    'Chuyên cần (%)', 'Nộp bài (%)', 'Đăng nhập/tuần',
    'Giờ tự học/tuần', 'GPA kỳ trước', 'Số môn học', 'Điểm cuối kỳ'
]

fig, ax = plt.subplots(figsize=(11, 9))
sns.heatmap(
    corr_matrix,
    annot=True,
    fmt=".2f",
    cmap="RdBu_r",
    center=0,
    square=True,
    linewidths=.5,
    cbar_kws={"shrink": .8, "label": "Hệ số tương quan Pearson"},
    xticklabels=friendly_names,
    yticklabels=friendly_names,
    ax=ax
)

ax.set_title("Hình 4.5. Ma trận tương quan giữa các thuộc tính học tập", fontsize=14, fontweight='bold', pad=15)
plt.xticks(rotation=45, ha='right', fontsize=10)
plt.yticks(rotation=0, fontsize=10)
plt.tight_layout()

# Lưu Hình 4.5
fig_4_5_docs = os.path.join(docs_dir, 'fig_4_5_correlation_matrix.png')
fig_4_5_static = os.path.join(static_img_dir, 'fig_4_5_correlation_matrix.png')
plt.savefig(fig_4_5_docs, dpi=150, bbox_inches='tight')
plt.savefig(fig_4_5_static, dpi=150, bbox_inches='tight')
plt.close(fig)
print("[✓] Đã tạo thành công Hình 4.5 (Ma trận tương quan Heatmap)")

print("[*] Hoàn tất tiến trình vẽ sơ đồ EDA!")
