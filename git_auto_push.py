"""
TOOL TỰ ĐỘNG PUSH CODE LÊN GITHUB
---------------------------------
Chức năng:
1. Tự động khởi tạo git (git init) nếu chưa có.
2. Cấu hình remote tới: https://github.com/quanpl-teky/TEKY-IMGS.git
3. Add tất cả các file, Commit và Push lên nhánh main.

Yêu cầu:
- Máy tính đã cài Git.
- Đã cấu hình tài khoản Git (git config user.name/email).
- Đã xác thực quyền truy cập Github (SSH key hoặc Token) để không phải nhập mật khẩu thủ công.
"""
import subprocess
import os
import sys
from datetime import datetime

# --- CẤU HÌNH ---
REMOTE_URL = "https://github.com/quanpl-teky/TEKY-IMGS.git"
BRANCH_NAME = "main"
COMMIT_MSG = f"Auto update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

def run_command(cmd, ignore_error=False):
    """Hàm chạy lệnh shell và in kết quả"""
    print(f"[EXEC] {cmd}")
    try:
        # Chạy lệnh và bắt output
        result = subprocess.run(
            cmd, 
            shell=True, 
            check=True, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            text=True
        )
        if result.stdout:
            print(result.stdout.strip())
        return True
    except subprocess.CalledProcessError as e:
        # Nếu lệnh lỗi
        err_msg = e.stderr.strip()
        if not ignore_error:
            print(f"[ERROR] Lệnh thất bại: {err_msg}")
        return False

def git_push_automation():
    print("=" * 60)
    print("   TOOL TỰ ĐỘNG PUSH GIT - TEKY IMGS")
    print("=" * 60)

    # 1. Kiểm tra và Khởi tạo Git
    if not os.path.exists(".git"):
        print("[INFO] Chưa tìm thấy git, đang khởi tạo...")
        run_command("git init")
    else:
        print("[INFO] Git đã được khởi tạo.")

    # 2. Đổi tên nhánh chính thành main (chuẩn mới của Github)
    run_command(f"git branch -M {BRANCH_NAME}")

    # 3. Cấu hình Remote
    # Kiểm tra xem remote origin đã tồn tại chưa
    check_remote = subprocess.run("git remote get-url origin", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    if check_remote.returncode == 0:
        # Nếu đã có, set lại url để đảm bảo đúng link yêu cầu
        print(f"[INFO] Cập nhật remote URL thành: {REMOTE_URL}")
        run_command(f"git remote set-url origin {REMOTE_URL}")
    else:
        # Nếu chưa có, thêm mới
        print(f"[INFO] Thêm mới remote origin: {REMOTE_URL}")
        run_command(f"git remote add origin {REMOTE_URL}")

    # 4. Add files
    print("[INFO] Đang thêm file vào staging area...")
    run_command("git add .")

    # 5. Kiểm tra trạng thái trước khi commit
    status_check = subprocess.run("git status --porcelain", shell=True, stdout=subprocess.PIPE, text=True)
    
    if not status_check.stdout.strip():
        print("[INFO] Không có thay đổi nào mới để commit.")
    else:
        # 6. Commit
        print(f"[INFO] Đang commit với message: '{COMMIT_MSG}'")
        if run_command(f'git commit -m "{COMMIT_MSG}"'):
            # 7. Push
            print(f"[INFO] Đang push lên nhánh {BRANCH_NAME}...")
            success = run_command(f"git push -u origin {BRANCH_NAME}")
            if success:
                print("-" * 30)
                print("✅ THÀNH CÔNG! Code đã được đẩy lên Github.")
            else:
                print("❌ THẤT BẠI! Vui lòng kiểm tra kết nối mạng hoặc quyền truy cập Github.")

if __name__ == "__main__":
    git_push_automation()