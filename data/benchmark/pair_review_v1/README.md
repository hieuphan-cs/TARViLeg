# Kiểm định 300 cặp TARViLeg — working v1

**Hoàn tất lượt AI ngày 06/11/2026: 300/300 cặp đã được đọc, ghi nhãn đề xuất và bằng chứng. Mọi quyết định người chấm vẫn pending.**

- [Báo cáo kết quả và giới hạn](AI_REVIEW_REPORT.md): 179 đề xuất mức 0, 82 mức 1, 39 mức 2; không phải gold chuyên gia.
- [Những việc cần xử lý trước khi chốt](CAN_XU_LY_TRUOC_KHI_CHOT.md): 129 khác biệt nhãn cũ, 12 nhóm ứng viên tương đương, 2 nhóm metadata mâu thuẫn và 10 câu cần rà độ phủ.
- [300 phiếu có gợi ý/bằng chứng](REVIEW_ASSISTED.md).
- [300 phiếu không hiển thị nhãn](REVIEW_WITHOUT_LABELS.md).
- [Quy tắc chấm và phạm vi](RUBRIC.md).

cases.jsonl giữ câu hỏi/phạm vi thời gian đã duyệt và đoạn đầy đủ, không có nhãn cũ/điểm/hạng/answers. ai_topical_review.jsonl là đề xuất mới nhất; ai_review_batches giữ lượt đầu, context_revisions.jsonl ghi 1 bổ sung ngữ cảnh. combined_suggestions.jsonl giữ nội dung và tương thích metadata riêng.

review_template.jsonl có 300 quyết định người chấm còn null. prior_labels.jsonl là silver cũ để đối chiếu sau lượt đầu. comparison.jsonl và review_queue.jsonl là dữ liệu điều phối, không phải kết quả accuracy hay adjudication.

Các nhãn temporal 93 valid/49 invalid/158 unknown chỉ mô tả tương thích metadata. Chưa gộp/xóa ứng viên, sửa nguồn, phát hành qrels/gold hoặc chạy retrieval. deduplication_plan.json chỉ là đề xuất; 12 slot cần bổ sung nếu áp dụng để giữ protocol 10 ứng viên/câu.

Lượt này do assistant hiện tại thực hiện, không gọi API mô hình khác. Assistant có ngữ cảnh chat trước đó nên không nhận là annotator mù độc lập hay hai model đồng thuận.
