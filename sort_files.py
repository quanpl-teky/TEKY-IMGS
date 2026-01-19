"""
TOOL QUẢN LÝ VÀ PHÂN LOẠI FILE ẢNH TỰ ĐỘNG
------------------------------------------
Chức năng:
1. Quét thư mục IMG-QUIZ.
2. Di chuyển file vào thư mục con Course/HP{x} dựa trên tên file (ví dụ: KPRBAI2025.2.1... -> KPRBAI2025/HP2).
3. Tạo file log Excel cho mỗi lần chạy (kèm timestamp).
4. Cập nhật thông tin vào file tổng 'image-link-github.xlsx' để tracking.

Hướng dẫn chạy:
1. Cài đặt thư viện cần thiết:
   pip install pandas openpyxl
2. Đặt file này cùng cấp HOẶC bên trong thư mục 'IMG-QUIZ'.
3. Chạy lệnh: python3 sort_files.py
"""
import os
import shutil
import pandas as pd
from datetime import datetime

def organize_files_by_prefix(root_folder_name):
    """
    Di chuyển các file trong thư mục gốc vào các thư mục con Course/HP{x}
    dựa trên cấu trúc tên file: Course.HP.STT.Name...
    """
    
    # Kiểm tra xem thư mục gốc có tồn tại không
    if not os.path.exists(root_folder_name):
        print(f"Lỗi: Thư mục '{root_folder_name}' không tồn tại.")
        return

    # Lấy danh sách tất cả các file và thư mục trong thư mục gốc
    items = os.listdir(root_folder_name)

    count_moved = 0
    moved_files_log = [] # Danh sách lưu thông tin các file đã di chuyển

    for filename in items:
        # Tạo đường dẫn đầy đủ đến file
        source_path = os.path.join(root_folder_name, filename)

        # Chỉ xử lý nếu đây là file (bỏ qua các thư mục đã tạo trước đó)
        if os.path.isfile(source_path):
            # Tách tên file dựa trên dấu chấm đầu tiên
            # Ví dụ mới: "KPRBAI2025.2.1.WeDo..." -> parts[0]="KPRBAI2025", parts[1]="2"
            parts = filename.split('.')
            
            # Kiểm tra format mới: Course.HP.STT... (ít nhất 3 phần)
            # Và parts[1] phải là số (HP)
            if len(parts) > 2 and parts[1].isdigit():
                course = parts[0]
                prefix = parts[1] # HP (ví dụ: 2)
                stt = parts[2]    # STT (ví dụ: 1)

                # Tạo tên thư mục đích: HP + số (ví dụ: HP1, HP2)
                target_hp_folder = f"HP{prefix}"
                
                # Đường dẫn đích: IMG-QUIZ / Course / HPx
                target_folder_path = os.path.join(root_folder_name, course, target_hp_folder)

                # Tạo thư mục đích nếu chưa tồn tại (tự động tạo cả thư mục cha Course nếu thiếu)
                if not os.path.exists(target_folder_path):
                    os.makedirs(target_folder_path)
                    print(f"[INFO] Đã tạo mới thư mục: {course}/{target_hp_folder}")

                # Đường dẫn đích của file
                destination_path = os.path.join(target_folder_path, filename)

                # Thực hiện di chuyển file
                try:
                    # Kiểm tra nếu file đã tồn tại ở đích để tránh lỗi ghi đè
                    if not os.path.exists(destination_path):
                        shutil.move(source_path, destination_path)
                        print(f"[MOVE] Đã chuyển '{filename}' -> '{course}/{target_hp_folder}/'")
                        
                        # --- THU THẬP THÔNG TIN LOG ---
                        # Link Github cập nhật thêm Course vào đường dẫn
                        github_link = f"https://raw.githubusercontent.com/quanpl-teky/IMG-KPRBAI2025/refs/heads/main/{course}/HP{prefix}/{filename}"
                        
                        moved_files_log.append({
                            "Course": course,
                            "HP": prefix,
                            "STT": stt,
                            "Name (Github)": filename,
                            "Link Github": github_link,
                            "TimeStamp": datetime.now().strftime("%d/%m/%Y")
                        })
                        count_moved += 1
                    else:
                        print(f"[SKIP] File '{filename}' đã tồn tại trong '{course}/{target_hp_folder}'. Bỏ qua.")
                except Exception as e:
                    print(f"[ERROR] Không thể chuyển file '{filename}': {e}")
            
            else:
                # File không đúng định dạng mới, bỏ qua
                pass

    print("-" * 30)
    print(f"Hoàn tất! Đã di chuyển tổng cộng {count_moved} file.")
    
    # --- XỬ LÝ GHI FILE EXCEL ---
    if moved_files_log:
        df_new = pd.DataFrame(moved_files_log)
        
        # 1. Tạo file log cho lần chạy này (có timestamp)
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_log_name = f"log_run_{timestamp_str}.xlsx"
        run_log_path = os.path.join(root_folder_name, run_log_name)
        df_new.to_excel(run_log_path, index=False)
        print(f"[LOG] Đã tạo file log chi tiết: {run_log_name}")

        # 2. Update vào file tổng (image-link-github.xlsx)
        master_file_name = "image-link-github.xlsx"
        master_file_path = os.path.join(root_folder_name, master_file_name)
        
        if os.path.exists(master_file_path):
            try:
                # Đọc file cũ và nối thêm dữ liệu mới
                df_old = pd.read_excel(master_file_path)
                df_combined = pd.concat([df_old, df_new], ignore_index=True)
                df_combined.to_excel(master_file_path, index=False)
                print(f"[TRACKING] Đã cập nhật thêm {len(df_new)} dòng vào file '{master_file_name}'")
            except Exception as e:
                print(f"[ERROR] Không thể đọc/ghi file tổng: {e}")
        else:
            # Tạo mới nếu chưa tồn tại
            df_new.to_excel(master_file_path, index=False)
            print(f"[TRACKING] Đã tạo mới file tổng '{master_file_name}'")
    else:
        print("[INFO] Không có file nào được di chuyển, không tạo log.")

# --- CẤU HÌNH VÀ CHẠY ---
if __name__ == "__main__":
    print("=" * 60)
    print("   TOOL TỰ ĐỘNG PHÂN LOẠI FILE VÀ TẠO LOG EXCEL")
    print("=" * 60)

    # Xác định thư mục cần xử lý
    current_directory = os.getcwd()
    target_folder_name = "IMG-QUIZ"
    
    # Kiểm tra: Nếu có thư mục IMG-QUIZ con thì dùng nó (trường hợp script để ngoài)
    potential_path = os.path.join(current_directory, target_folder_name)
    if os.path.exists(potential_path) and os.path.isdir(potential_path):
        full_path = potential_path
    else:
        # Nếu không, dùng chính thư mục hiện tại (trường hợp script để trong)
        full_path = current_directory

    print(f"Đang xử lý thư mục: {full_path}")
    organize_files_by_prefix(full_path)
