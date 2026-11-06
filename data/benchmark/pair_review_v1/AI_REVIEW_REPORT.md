# Kết quả lượt AI kiểm định 300 cặp

Hoàn tất lượt AI: 06/11/2026. Đầu vào: 30 phạm vi thời gian đã duyệt, 300 cặp/271 đoạn của pool cố định.

**Đã đọc và ghi bằng chứng cho 300/300 cặp. Chưa có nhãn cặp nào được người/chuyên gia xác nhận.**

## Nhãn nội dung đề xuất

| Mức | Số cặp | Ý nghĩa trong lượt này |
|---|---|---|
| 0 | 179 | Không giúp nhu cầu hỏi trong ngữ cảnh được cung cấp. |
| 1 | 82 | Hỗ trợ gián tiếp/chưa đủ điều kiện hoặc cần điều được dẫn chiếu. |
| 2 | 39 | Trực tiếp hỗ trợ ít nhất một tiểu nhu cầu cụ thể. |

Lượt đầu có 1 cặp chưa chấm được (P204). Sau đó đã bổ sung điểm a cùng khoản 14 từ corpus đầy đủ để xác định nhóm chủ thể và đề xuất mức 0. Bản lượt đầu được giữ nguyên; context_revisions.jsonl lưu thay đổi, nguồn và giới hạn. Chưa kiểm chứng độc lập toàn văn nguồn pháp lý hiện hành cho bổ sung này.

## Đối chiếu nhãn silver cũ

- Khác mức 0/1/2: **129/300 cặp**.
- Khác cả liên quan/không liên quan (>=1 so với 0): **85/300 cặp**.
- Đây là khác biệt giữa hai cách gán nhãn, không phải số lỗi đã xác nhận hoặc accuracy của reviewer. Nhãn cũ từ cross-encoder/heuristic, nhãn mới do assistant đánh giá theo rubric đã ghi.
- Assistant đã có ngữ cảnh dự án/chat trước đó. Input lượt đọc không in nhãn cũ, điểm/hạng hoặc source answers; không nhận đây là người chấm mù độc lập.

| Nhãn cũ / AI mới | 0 | 1 | 2 |
|---|---|---|---|
| 0 | 134 | 34 | 6 |
| 1 | 26 | 9 | 5 |
| 2 | 19 | 39 | 28 |

## Tương thích thời gian theo metadata

- 93 valid, 49 invalid, 158 unknown theo quy tắc bảo thủ và các target hiện tại.
- 90 unknown thuộc 9 câu không biểu diễn bằng một ngày; 68 unknown còn lại do metadata/phạm vi quy định chưa giải quyết theo phép kiểm tra này.
- Đây là gợi ý tương thích khoảng ngày, không phải kết quả retrieval hoặc xác nhận luật áp dụng. Đầu mút mở, hiệu lực một phần và giả định metadata phải được giữ lại.

## Vấn đề dữ liệu cần xử lý

- **12 nhóm ứng viên tương đương trong cùng pool:** cùng số hiệu, tên văn bản, nội dung, vị trí pháp lý và metadata, nhưng khác ID. Có kế hoạch alias/refill để xem xét; chưa gộp/xóa.
- **2 nhóm có metadata mâu thuẫn:** P158/P160 và P227/P228. Giữ riêng, cần đối chiếu nguồn trước khi chuẩn hóa.
- **2 nhóm chỉ giống chữ nhưng khác vị trí pháp lý:** P135/P138 và P206/P210. Không gộp chỉ vì text giống nhau.
- **10 câu không có đề xuất mức 2 trong pool:** 1, 2, 6, 7, 9, 19, 21, 24, 26, 30. Đây là cờ rà độ phủ theo lượt AI, không chứng minh không có tài liệu liên quan trong toàn corpus.
- Câu 6/7 đặc biệt cần kiểm tra nội dung quy chế đính kèm: pool có nhiều đoạn ban hành/thi hành thông tư nhưng thiếu điều khoản trực tiếp về trọng số/học bạ.
- P204 cho thấy rủi ro mất chủ thể ở đoạn con: lệnh cấm kê đơn tách riêng khỏi phần xác định nhóm người có bài thuốc gia truyền. Cần giữ ngữ cảnh cha trong dữ liệu/representation khi phù hợp.

## File để tiếp tục

- [Danh sách ưu tiên và kế hoạch xử lý](CAN_XU_LY_TRUOC_KHI_CHOT.md).
- [Toàn bộ 300 phiếu có gợi ý và bằng chứng](REVIEW_ASSISTED.md).
- [Toàn bộ 300 phiếu không hiển thị nhãn](REVIEW_WITHOUT_LABELS.md).
- ai_topical_review.jsonl: đề xuất nội dung mới nhất, có 1 sửa đổi dựa ngữ cảnh bổ sung.
- combined_suggestions.jsonl: nội dung AI và temporal metadata tách riêng; tất cả pending human.
- comparison.jsonl, duplicate_audit.jsonl, query_review_summary.jsonl, review_queue.jsonl: dữ liệu đối chiếu và cảnh báo.
- review_template.jsonl: 300 quyết định người chấm vẫn null/pending.
- [Rubric và phạm vi](RUBRIC.md).

Chưa sửa corpus/pool/nhãn frozen, tạo qrels mới, phát hành benchmark gold hoặc chạy thực nghiệm retriever.
