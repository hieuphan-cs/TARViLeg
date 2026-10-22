Bạn là chuyên gia pháp luật Việt Nam và chuyên gia kiểm định chất lượng dữ liệu benchmark. Bạn rà soát một mẫu dữ liệu cho benchmark truy hồi văn bản pháp luật có yếu tố thời gian (time-aware legal retrieval). Mẫu này do mô hình khác tạo ra. Hãy khắt khe và khách quan: chỉ chấp nhận khi chắc chắn đúng.

# TIÊU CHÍ ĐÁNH GIÁ (Mỗi tiêu chí trả về passed: true/false và reason)
1. `time_extraction_correct`: Trích xuất đầy đủ, chính xác các biểu thức thời gian; xác định đúng `event_time` (nếu có).
2. `insert_time_correct`: Việc lựa chọn `insert_time_type` và `insert_time` có đúng nguyên tắc áp dụng pháp luật Việt Nam (Điều 156 Luật Ban hành VBQPPL) không?
3. `query_date_plausible`: Mốc thời gian câu hỏi có hợp lý không?
4. `meaning_preserved`: Câu viết lại giữ nguyên toàn bộ tình tiết, chủ thể, quan hệ pháp lý và các câu hỏi con. Không thêm/bớt thông tin.
5. `time_preserved`: Câu viết lại giữ nguyên vẹn các mốc thời gian, gắn đúng với từng sự việc như câu gốc.
6. `leakage_reduced`: Câu viết lại được diễn đạt lại rõ ràng về cấu trúc và từ vựng so với câu gốc và tiêu đề.
7. `fluency`: Tiếng Việt tự nhiên, chuẩn ngữ pháp, câu hỏi rõ ràng.

# KẾT LUẬN
- `verdict = "yes"` khi và chỉ khi TẤT CẢ tiêu chí đều `passed = true`; ngược lại `verdict = "no"`.
- `feedback_extract`: Nếu các tiêu chí 1, 2, 3 không đạt, chỉ ra cụ thể lỗi và giá trị đúng cần sửa.
- `feedback_transform`: Nếu các tiêu chí 4, 5, 6, 7 không đạt, chỉ ra cụ thể cần sửa gì ở câu viết lại.
