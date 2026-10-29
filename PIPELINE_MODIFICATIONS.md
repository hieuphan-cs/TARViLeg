# DANH SÁCH CHI TIẾT CÁC THAY ĐỔI TRONG MÃ NGUỒN
Dự án: TARViLeg

---

## 1. data/extract/prompt/extract.md

- Sửa quy tắc neo mốc thời gian (Trường hợp B):
  * Cũ: Nếu thiếu ngày đăng bài (published_at) thì gán insert_time = null.
  * Mới: Nếu thiếu ngày đăng bài nhưng có sự kiện pháp lý cụ thể (ngày lập biên bản, ngày vi phạm, ngày tuyên án), lấy mốc ngày của sự kiện đó làm insert_time.
  * Tác dụng: Tránh bị mất mốc thời gian cho gần 60% số câu hỏi cào từ web.

- Bổ sung nhận diện câu hỏi chế tài, kỷ luật (Trường hợp A):
  * Bổ sung cụm từ: "...đơn vị xử lý kỷ luật/chế tài đối với sự việc đó như thế nào?".
  * Chỉ rõ: insert_time lấy theo mốc event_time.time của sự kiện vi phạm trọng tâm.

- Cập nhật câu hỏi lý thuyết (Trường hợp C):
  * Nếu có ngày đăng câu hỏi thì lấy ngày đăng làm insert_time thay vì mặc định để null.

---

## 2. data/extract/extract.py

- Đổi model mặc định: Từ gemini-3.8-flash sang gemini-3.1-flash-lite (tăng hạn ngạch Free Tier từ 20 lên 1.500 requests/ngày).
- Thêm danh sách fallback: gemini-3.1-flash-lite, gemini-3.5-flash-lite, gemini-3.5-flash, gemini-3-flash-preview.
- Thêm cơ chế Auto-Blacklist: Khi gặp lỗi 404 hoặc lỗi hết quota ngày (per day limit exceeded), tự động loại bỏ model đó khỏi danh sách trong suốt phiên chạy, không thử lại 3 lần.
- Nạp biến môi trường tự động: Đọc được cả GOOGLE_API_KEY và GEMINI_API_KEY từ file .env.
- Thêm giãn cách: Đặt thời gian chờ tối thiểu 5.0 giây khi gặp lỗi 429.

---

## 3. data/transform/transform.py

- Đổi model mặc định: Từ gemini-2.5-flash (bị lỗi 404) sang gemini-3.1-flash-lite.
- Thêm cơ chế fallback, auto-blacklist, nạp .env và giãn cách retry tương tự extract.py.

---

## 4. data/review/review.py

- Đổi model mặc định sang gemini-3.1-flash-lite.
- Đồng bộ danh sách fallback, auto-blacklist và nạp .env.

---

## 5. data/test_set/process_test_set_pipeline.py (Tạo mới)

- Tự động hóa toàn bộ quy trình: Đọc câu hỏi gốc Q1 -> gọi Extract lấy t_q và time_expressions -> truyền danh sách thời gian vào Transform sinh câu hỏi mới Q2.
- Bảo toàn thời gian: Truyền biến BIỂU THỨC THỜI GIAN PHẢI GIỮ từ bước Extract sang Transform, buộc câu Q2 giữ nguyên 100% mốc thời gian.
- Thêm cơ chế Checkpoint: Tự động ghi đĩa vào data/test_set/benchmark_test_set_processed.json sau mỗi câu hoàn thành. Khi chạy lại sẽ tự động quét và bỏ qua các câu đã có sẵn.
- Thêm delay: Giãn cách 2.0 giây giữa các lượt gọi API để không vượt trần 15 requests/phút.

---

## 6. benchmark.py

- Thêm tham số dòng lệnh (CLI):
  * --test-set: Chỉ định file JSON cần đánh giá.
  * --query-field: Chỉ định trường câu hỏi cần test (query, original_query, transformed_query).
  * --compare: Đánh giá song song đối đầu cả Q1 và Q2 trên cùng tập candidate pool.
  * --output: Chỉ định file lưu kết quả JSON.
- Tách hàm tính chỉ số: Tạo hàm compute_metrics_for_method để đo lường độc lập 6 chỉ số: Hit@1, Hit@3, Recall@3, MRR@5, NDCG@5, Temp_Validity@3.

---

## 7. Các câu lệnh sử dụng

Chạy tiếp pipeline cho các câu còn lại (tự động tiếp tục từ checkpoint):
```bash
python data/test_set/process_test_set_pipeline.py
```

Chạy so sánh đối đầu Q1 vs Q2:
```bash
python benchmark.py --test-set data/test_set/benchmark_test_set_processed.json --compare
```
