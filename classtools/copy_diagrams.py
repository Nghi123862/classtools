import os
import shutil

src_dir = r"C:\Users\nghi\.gemini\antigravity\brain\63edab91-c509-4e6a-9cc2-99073b3ae3df"
dst_dir = r"d:\do an tot nghiep\classtools\docs"

os.makedirs(dst_dir, exist_ok=True)

files_to_copy = {
    "fig_4_1_mvc_architecture_1782019008405.png": "fig_4_1_mvc_architecture.png",
    "fig_4_2_prediction_dataflow_1782019022275.png": "fig_4_2_prediction_dataflow.png",
    "fig_4_3_database_erd_1782019038501.png": "fig_4_3_database_erd.png"
}

print("[*] Đang sao chép các tệp sơ đồ vào thư mục dự án...")
copied_count = 0

for src_name, dst_name in files_to_copy.items():
    src_path = os.path.join(src_dir, src_name)
    dst_path = os.path.join(dst_dir, dst_name)
    if os.path.exists(src_path):
        shutil.copy(src_path, dst_path)
        print(f"  [✓] Đã sao chép: {dst_name} -> {dst_path}")
        copied_count += 1
    else:
        print(f"  [x] Không tìm thấy tệp nguồn: {src_name}")

if copied_count == len(files_to_copy):
    print("[✓] THÀNH CÔNG: Tất cả sơ đồ đã được sao chép vào thư mục classtools/docs/")
else:
    print(f"[!] CẢNH BÁO: Chỉ sao chép được {copied_count}/{len(files_to_copy)} tệp.")
