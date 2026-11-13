import os
import sys
import time
import subprocess
import threading
import re
import webbrowser
from pathlib import Path

# Setup encoding
if sys.platform == "win32":
    try:
        os.system("chcp 65001 > nul")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent
CLOUDFLARED_PATH = ROOT_DIR / "cloudflared.exe"
URL_FILE = ROOT_DIR / "TUNNEL_URL.txt"
PORT = 8000

print("\n" + "=" * 76)
print("  ⚖️  TARViLeg AI: TRỢ LÝ PHÁP LUẬT NHẬN THỨC THỜI GIAN (GEMMA 4)")
print("  Khởi chạy máy chủ cục bộ và kết nối Cloudflare Tunnel...")
print("=" * 76 + "\n")

# 1. Start backend server in a background thread
import server

def start_http_server():
    try:
        server.run(port=PORT)
    except Exception as e:
        print(f"[Lỗi Server]: {e}")

server_thread = threading.Thread(target=start_http_server, daemon=True)
server_thread.start()
time.sleep(1.5)

# 2. Check cloudflared.exe
if not CLOUDFLARED_PATH.exists():
    print(f"\n[LỖI] Không tìm thấy file cloudflared.exe tại: {CLOUDFLARED_PATH}")
    print("Vui lòng đảm bảo file cloudflared.exe nằm ở thư mục gốc của dự án.\n")
    sys.exit(1)

# 3. Launch Cloudflare Tunnel
print("[Cloudflare] Đang khởi tạo Quick Tunnel ra mạng toàn cầu (TryCloudflare)...")
proc = subprocess.Popen(
    [str(CLOUDFLARED_PATH), "tunnel", "--url", f"http://127.0.0.1:{PORT}"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
    errors="replace"
)

url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
tunnel_url = None

try:
    for line in iter(proc.stdout.readline, ""):
        line_clean = line.strip()
        if not line_clean:
            continue

        # Detect the public tunnel link
        match = url_pattern.search(line_clean)
        if match and not tunnel_url:
            tunnel_url = match.group(0)
            
            # Save link to file for easy copy
            try:
                with open(URL_FILE, "w", encoding="utf-8") as f:
                    f.write(tunnel_url + "\n")
            except Exception:
                pass

            print("\n" + "#" * 76)
            print("🚀 ĐƯỜNG LINK PUBLIC CỦA BẠN ĐÃ SẴN SÀNG:")
            print(f"👉  {tunnel_url}  👈")
            print("#" * 76)
            print("  • Bất kỳ ai trên thế giới hoặc trên điện thoại đều có thể truy cập link này!")
            print("  • Link cũng đã được lưu tại file: TUNNEL_URL.txt")
            print("  • Nhấn Ctrl + C để dừng đường hầm khi dùng xong.\n")

            # Try to open in browser automatically
            try:
                webbrowser.open(tunnel_url)
            except Exception:
                pass

        # Print relevant status or errors
        if "Registered tunnel connection" in line_clean:
            print(f"  [✓] {line_clean}")
        elif "error" in line_clean.lower() or "fail" in line_clean.lower():
            if not "context canceled" in line_clean:
                print(f"  [!] {line_clean}")

except KeyboardInterrupt:
    print("\n\nĐang tắt Cloudflare Tunnel và máy chủ...")
finally:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()
    print("Đã dừng hoàn tất.")

