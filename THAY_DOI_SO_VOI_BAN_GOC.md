# DANH SÁCH THAY ĐỔI SO VỚI BẢN GỐC (PHIÊN BẢN v0.1.0)
Dự án: TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents

Tài liệu này ghi nhận toàn bộ các chỉnh sửa trên mã nguồn so với bản gốc của dự án tại phiên bản nộp v0.1.0 (commit 0719a02).

---

## 1. File prompt trích xuất thời gian: data/extract/prompt/extract.md

### Bản gốc:
- Trường hợp B (hướng dẫn thủ tục hành chính, giải quyết quyền lợi): Quy định nếu không có ngày đăng bài (published_at) thì gán mốc thời gian insert_time = null. Quy tắc này làm gần 60% số câu hỏi cào từ trang web chính sách bị mất mốc thời gian tra cứu luật.
- Trường hợp A (đánh giá hành vi quá khứ): Thiếu từ khóa nhận diện các câu hỏi về xử lý kỷ luật cán bộ, sa thải hoặc chế tài vi phạm.
- Trường hợp C (câu hỏi lý thuyết): Mặc định gán insert_time = null.

### Bản đã chỉnh sửa:
- Sửa quy tắc Trường hợp B: Nếu thiếu ngày đăng bài nhưng câu hỏi có nêu một sự việc cụ thể (ví dụ: ngày lập biên bản vi phạm, ngày xảy ra tai nạn, ngày tuyên án), hệ thống sẽ lấy chính mốc ngày của sự việc đó làm mốc thời gian tra cứu luật (insert_time) thay vì để trống (null).
- Bổ sung cho Trường hợp A: Thêm dấu hiệu nhận diện "...đơn vị xử lý kỷ luật/chế tài đối với sự việc đó như thế nào?", quy định rõ lấy theo mốc thời gian của hành vi vi phạm trọng tâm.
- Sửa quy tắc Trường hợp C: Nếu có ngày đăng câu hỏi thì lấy ngày đăng làm mốc thời gian hiệu lực tra cứu thay vì mặc định để trống.

---

## 2. File mã nguồn trích xuất: data/extract/extract.py

### Bản gốc:
- Cố định mô hình gemini-3.8-flash (thường xuyên bị lỗi quá tải máy chủ 503 và dính trần giới hạn lượt gọi theo ngày của Google).
- Không có cơ chế dự phòng: Nếu mô hình gặp lỗi thì toàn bộ chương trình dừng lại.
- Không tự động nạp file cấu hình môi trường .env.
- Thời gian chờ cố định giữa các lần thử lại là 2 giây.

### Bản đã chỉnh sửa:
- Đổi mô hình chính sang gemini-3.1-flash-lite (hạn mức miễn phí 1.500 lượt gọi/ngày thay vì 20 lượt/ngày, tốc độ phản hồi nhanh ~0.8 giây/câu).
- Thêm danh sách mô hình dự phòng tự động chuyển đổi: gemini-3.1-flash-lite, gemini-3.5-flash-lite, gemini-3.5-flash, gemini-3-flash-preview.
- Thêm cơ chế tự động loại bỏ mô hình lỗi: Khi gặp lỗi 404 hoặc lỗi hết hạn ngạch ngày, hệ thống tự động gạt bỏ mô hình đó khỏi danh sách trong suốt phiên chạy, không mất 3 lần thử lại vô ích.
- Nạp tự động file môi trường .env: Hỗ trợ đọc cả hai biến GOOGLE_API_KEY và GEMINI_API_KEY.
- Thêm thời gian chờ an toàn: Tự động giãn cách tối thiểu 5 giây khi gặp lỗi nghẽn lượt gọi theo phút (lỗi 429).

---

## 3. File mã nguồn chuyển đổi câu hỏi: data/transform/transform.py

### Bản gốc:
- Cố định mô hình gemini-2.5-flash (mô hình này đã bị Google khai tử, trả về lỗi không tìm thấy 404 NOT_FOUND).
- Không có danh sách mô hình dự phòng.
- Không tự động nạp file .env.

### Bản đã chỉnh sửa:
- Đổi mô hình chính sang gemini-3.1-flash-lite.
- Bổ sung danh sách mô hình dự phòng, cơ chế tự động loại bỏ mô hình lỗi, tự nạp file .env và thời gian giãn cách thử lại đồng bộ với file extract.py.

---

## 4. File mã nguồn thẩm định dữ liệu: data/review/review.py

### Bản gốc:
- Cố định mô hình gemini-2.5-flash (bị lỗi 404).
- Chưa có mô hình dự phòng và cơ chế xử lý hạn ngạch API.

### Bản đã chỉnh sửa:
- Đổi mô hình chính sang gemini-3.1-flash-lite.
- Bổ sung danh sách mô hình dự phòng, cơ chế tự động loại bỏ mô hình lỗi và tự nạp file .env.

---

## 5. File tự động hóa quy trình: data/test_set/process_test_set_pipeline.py (File tạo mới)

### Bản gốc:
- Chưa có mã nguồn tự động kết nối giữa hai bước trích xuất (Extract) và chuyển đổi (Transform).
- Tập dữ liệu kiểm thử benchmark_test_set.json mới chỉ lấy trực tiếp câu hỏi thô Q1 và tách năm bằng regex, chưa qua bước xử lý chuẩn hóa bằng mô hình ngôn ngữ lớn.

### Bản đã chỉnh sửa (Tính năng của file mới):
- Tự động hóa toàn trình: Đọc câu hỏi gốc Q1 -> gọi bước Extract lấy mốc thời gian t_q và các cụm từ chỉ thời gian -> truyền vào bước Transform để sinh câu hỏi mới Q2.
- Bảo toàn mốc thời gian pháp lý: Truyền danh sách mốc thời gian đã trích xuất vào ràng buộc của bước Transform, bắt buộc câu hỏi viết lại Q2 phải giữ nguyên 100% các mốc thời gian gốc.
- Điểm lưu tiến trình tự động (Checkpoint): Tự động ghi đĩa vào file data/test_set/benchmark_test_set_processed.json ngay sau khi mỗi câu hoàn thành. Nếu tiến trình bị gián đoạn do rớt mạng hoặc tắt máy, khi chạy lại chương trình sẽ tự động quét và bỏ qua các câu đã làm xong.
- Điều tiết nhịp độ gọi API: Giãn cách 2 giây giữa các lượt gọi để không vượt quá trần 15 lượt gọi/phút của gói miễn phí.
