# Hướng Dẫn Chạy & Mở Cloudflare Tunnel Cho TARViLeg AI (Gemma 4)

Không cần tạo tài khoản GitHub, không cần cấu hình Vercel phức tạp! Bạn có thể khởi chạy ứng dụng trực tiếp trên máy của mình và nhận ngay một đường link public HTTPS thông qua **Cloudflare Tunnel (TryCloudflare)** để truy cập từ điện thoại hoặc chia sẻ cho mọi người dùng thử ngay lập tức.

---

## ⚡ Cách Chạy Nhanh Nhất (1 Click)

File thực thi `cloudflared.exe` đã được tích hợp sẵn ngay trong thư mục dự án.

### Cách 1: Chạy bằng file `.bat` (Khuyên dùng)
Bạn chỉ cần mở thư mục `d:\TARViLeg` và **click đúp vào file**:
```
run_tunnel.bat
```
Hoặc mở Command Prompt / Terminal và gõ:
```cmd
run_tunnel.bat
```

### Cách 2: Chạy bằng PowerShell
Mở PowerShell tại thư mục `d:\TARViLeg` và chạy:
```powershell
.\run_tunnel.ps1
```

---

## 🌐 Điều Gì Sẽ Diễn Ra?

1. **Khởi động Backend & Frontend**: Script sẽ tự động chạy máy chủ `server.py` trên cổng `8000` bằng môi trường Python `.venv` có sẵn, tải sẵn 6.590 điều khoản pháp lý và thuật toán **TARViLeg**.
2. **Kích hoạt Cloudflare Quick Tunnel**: `cloudflared.exe` sẽ tự động tạo một đường hầm bảo mật ra mạng lưới Cloudflare toàn cầu.
3. **Hiển thị Link Public**: Trên màn hình console sẽ xuất hiện dòng:
   ```text
   +--------------------------------------------------------------------------------------------+
   |  Your quick Tunnel has been created! Visit it at:                                          |
   |  https://xxxxxxxxxxxxxx.trycloudflare.com                                                  |
   +--------------------------------------------------------------------------------------------+
   ```
4. **Trải nghiệm ngay**: Bạn chỉ cần copy link `https://...trycloudflare.com` đó dán vào trình duyệt máy tính, điện thoại hoặc gửi cho bất kỳ ai để chat với TARViLeg AI!

---

## ⚙️ Cấu Hình API Key Google AI Studio

- Khi mở giao diện web trên trình duyệt, nhấn nút **"Cài đặt AI Studio"** (góc trên bên phải).
- Dán API Key của bạn (lấy miễn phí tại [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)).
- Chọn mô hình **Gemma 4**:
  - `gemma-4-26b-a4b-it` (Mặc định: MoE siêu tốc, phản hồi mượt mà)
  - `gemma-4-31b-it` (Dense: Năng lực suy luận chuyên sâu)
- Nhấn **"Lưu cấu hình"**. Key sẽ được lưu an toàn trên trình duyệt của bạn (hoặc bạn có thể tạo file `.env` với dòng `GEMINI_API_KEY=AIzaSy...` ở thư mục gốc để máy chủ tự động nhận).

---

## 🛑 Dừng Ứng Dụng
Khi không sử dụng nữa, bạn chỉ cần nhấn tổ hợp phím **`Ctrl + C`** trong cửa sổ terminal, script sẽ tự động đóng đường hầm Cloudflare và giải phóng cổng 8000.

