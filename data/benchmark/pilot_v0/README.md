# Pilot benchmark TARViLeg — bản chuẩn bị kiểm định

Trạng thái: **draft_needs_adjudication**. Có 30 câu, 300 cặp và 271 đoạn duy nhất trong snapshot ứng viên. Corpus đầy đủ được tham chiếu bằng đường dẫn và SHA-256 trong `manifest.json`, không được thay bằng snapshot này khi chạy full-corpus retrieval.

Đã kiểm tra: ID, cặp không trùng, text, metadata giữa annotation/corpus, nhãn giữa TSV/CSV, fingerprint corpus và tính ổn định file nguồn trong lần chuẩn bị.

Chưa kiểm định nhãn/ngày đích bằng người; chưa chạy phương pháp truy hồi, chưa tạo qrels chính thức hoặc số liệu paper.

| File | Mục đích |
|---|---|
| `queries.jsonl` | Câu gốc và nguồn; ngày đang có là proxy chưa thẩm định |
| `corpus_candidates.jsonl` | Nội dung của các đoạn trong pool, giữ metadata gốc |
| `candidate_pools.jsonl` | 10 ứng viên/câu của pilot; không phải corpus đầy đủ |
| `judgments_suggested.jsonl` | Nhãn tự động và phép kiểm tra khoảng ngày, không phải gold |
| `review_queries.jsonl` | Chỗ ghi quyết định thời gian; hiện toàn bộ pending |
| `review_pairs.jsonl` | Chỗ ghi nhãn đã thẩm định; hiện toàn bộ pending; thứ tự xáo cố định |
| `source_answers.jsonl` | Câu trả lời nguồn để tham khảo gán nhãn; không cấp cho retriever |
| `pool_provenance.jsonl` | Nguồn tạo pool lịch sử; không cho người chấm xem trước lượt chấm độc lập |
| `audit_issues.jsonl`, `audit_summary.json` | Chi tiết và thống kê kiểm tra |
| `REVIEW_QUEUE.md` | Danh sách đọc để bắt đầu rà soát |

Ưu tiên 17 cặp có nhãn liên quan nhưng chẩn đoán khoảng ngày không xác nhận tương thích; sau đó kiểm định tất cả câu/cặp. Giữ riêng topical label (0/1/2) và temporal label (valid/invalid/unknown); không đổi nhãn nội dung thành 0 chỉ vì hết hiệu lực.

File quyết định JSONL là nơi lưu quyết định; đánh dấu trong MD không tự cập nhật chúng. Chỉ đặt `review_status=approved` khi đã có reviewer, bằng chứng và giá trị nhãn/thời gian hợp lệ. Chưa có exporter hoặc evaluator cho quyết định cuối cùng trong bản chuẩn bị này.
