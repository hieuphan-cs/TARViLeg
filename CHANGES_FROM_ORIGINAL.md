# DANH SÁCH THAY ĐỔI SO VỚI BẢN GỐC (COMMIT 0719a02)
Dự án: TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents

Tài liệu này ghi nhận toàn bộ các chỉnh sửa trên mã nguồn so với bản gốc của dự án tại commit `0719a02` (`v0.1.0: evalutate retrieval method on a 100 samples test set`).

---

## 1. data/extract/prompt/extract.md

### Bản gốc:
- Trường hợp B (thủ tục hành chính / quyền lợi): Quy định nếu không có ngày đăng bài (`published_at`) thì gán `insert_time = null`. Điều này khiến gần 60% câu hỏi cào từ web bị mất mốc thời gian.
- Trường hợp A (đánh giá hành vi quá khứ): Thiếu dấu hiệu nhận diện câu hỏi về xử lý kỷ luật cán bộ, sa thải, chế tài.
- Trường hợp C (câu hỏi lý thuyết): Mặc định gán `insert_time = null`.

### Bản chỉnh sửa:
- Sửa Trường hợp B: Nếu thiếu ngày đăng bài nhưng câu hỏi có nêu một sự kiện pháp lý cụ thể (ngày lập biên bản vi phạm, ngày xảy ra tai nạn, ngày tuyên án), lấy chính mốc ngày đó làm `insert_time` thay vì để `null`.
- Bổ sung Trường hợp A: Thêm cụm từ nhận diện *"...đơn vị xử lý kỷ luật/chế tài đối với sự việc đó như thế nào?"*, quy định rõ lấy theo mốc `event_time.time` của sự kiện vi phạm trọng tâm.
- Sửa Trường hợp C: Nếu có ngày đăng câu hỏi thì lấy ngày đăng làm `insert_time` thay vì mặc định để `null`.

---

## 2. data/extract/extract.py

### Bản gốc:
- Model cố định: `gemini-3.8-flash` (thường xuyên bị lỗi 503 UNAVAILABLE do quá tải và dính trần quota ngày của Google).
- Không có cơ chế dự phòng (fallback): Nếu model lỗi thì toàn bộ chương trình dừng.
- Không tự động nạp file `.env`.
- Delay cố định giữa các lần retry là 2.0s.

### Bản chỉnh sửa:
- Đổi model mặc định sang `gemini-3.1-flash-lite` (hạn ngạch Free Tier 1.500 requests/ngày thay vì 20 requests/ngày, tốc độ xử lý ~0.8s).
- Thêm danh sách fallback tự động: `["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3-flash-preview"]`.
- Thêm cơ chế Auto-Blacklist: Khi gặp lỗi 404 hoặc lỗi hết quota ngày (`per day limit exceeded`), tự động loại bỏ model đó khỏi danh sách trong suốt phiên chạy, không mất 3 lần thử lại vô ích.
- Nạp tự động file `.env`: Hỗ trợ đọc cả `GOOGLE_API_KEY` và `GEMINI_API_KEY`.
- Giãn cách an toàn: Đặt thời gian chờ tối thiểu 5.0 giây khi gặp mã lỗi 429.

---

## 3. data/transform/transform.py

### Bản gốc:
- Model cố định: `gemini-2.5-flash` (đã bị Google khai tử, trả về lỗi 404 NOT_FOUND).
- Không có danh sách model fallback.
- Không tự động nạp file `.env`.

### Bản chỉnh sửa:
- Đổi model mặc định sang `gemini-3.1-flash-lite`.
- Bổ sung danh sách fallback, cơ chế auto-blacklist, nạp file `.env` và giãn cách retry đồng bộ với `extract.py`.

---

## 4. data/review/review.py

### Bản gốc:
- Model cố định: `gemini-2.5-flash` (bị lỗi 404).
- Chưa có fallback và cơ chế xử lý quota.

### Bản chỉnh sửa:
- Đổi model mặc định sang `gemini-3.1-flash-lite`.
- Bổ sung fallback list, auto-blacklist và nạp file `.env`.

---

## 5. data/test_set/process_test_set_pipeline.py (File tạo mới)

### Bản gốc:
- Chưa có pipeline kết nối tự động giữa Extract và Transform.
- Tập test `benchmark_test_set.json` mới chỉ dùng trực tiếp câu hỏi gốc thô $Q_1$ và regex tách năm, chưa qua bước chuẩn hóa LLM.

### Bản chỉnh sửa (Tính năng của file mới):
- Tự động hóa toàn trình: Đọc $Q_1$ -> gọi Extract lấy $t_q$ và danh sách biểu thức thời gian -> truyền vào Transform sinh câu hỏi mới $Q_2$.
- Bảo toàn thời gian pháp lý: Truyền biến `BIỂU THỨC THỜI GIAN PHẢI GIỮ` từ Extract sang Transform, buộc câu hỏi $Q_2$ phải giữ nguyên 100% mốc thời gian gốc.
- Cơ chế Checkpoint: Tự động ghi đĩa vào `data/test_set/benchmark_test_set_processed.json` sau mỗi câu hoàn thành. Nếu tiến trình bị gián đoạn, khi chạy lại script sẽ tự động quét và bỏ qua các câu đã xử lý.
- Điều tiết nhịp độ (Pacing): Giãn cách 2.0 giây giữa các lượt gọi API để duy trì dưới ngưỡng 15 requests/phút.
