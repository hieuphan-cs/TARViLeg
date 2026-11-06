# TARViLeg — pool làm việc đã sửa v1

Ngày: 06/11/2026. Trạng thái: **working_pool_repaired_AI_proposed_pending_human**.

Đây là phiên bản làm việc để tiếp tục kiểm định: **30 câu, 300 cặp, 10 ứng viên/câu, 271 đoạn duy nhất**. Giữ nguyên 30 phạm vi thời gian đã được người dùng duyệt. Mọi câu vẫn thuộc `pilot_dev`.

## Thay đổi đã áp dụng

- Gộp **13 lượt ứng viên trùng trong pool** ở 9 câu: 5/6/7/15/16/20/27/28/30. Tương ứng 12 chunk ID alias duy nhất vì một alias xuất hiện ở cả câu 6 và 7. Điều kiện gộp gồm số hiệu, tiêu đề, toàn bộ đường dẫn pháp lý, loại node, body và metadata sau hiệu chỉnh; không chỉ so văn bản giống nhau.
- Bù **13 cặp** để mọi pool vẫn có 10 ID. Các chỗ thiếu trong văn bản ban hành Thông tư 06/2026 được tìm bằng BM25 trong toàn bộ 118 khoản trích từ 22 điều của quy chế đính kèm. Các chỗ khác dùng BM25 trên corpus nguồn 172.400 đoạn qua cache chỉ đọc. Đầu vào chọn đoạn bù chỉ là câu hỏi; không dùng câu trả lời, nhãn, lọc thời gian hoặc điểm của TARViLeg. Đây là thay đổi quy trình tạo pool, không tái tạo chính xác pool hay kết quả lịch sử.
- Thông tư 56/2017/TT-BYT: chuẩn hóa ngày ban hành thành 29/12/2017 và mốc hết hiệu lực thành 01/07/2025 theo cách biểu diễn `[start,end)`. Nguồn đối chiếu là bài phổ biến pháp luật của Sở Tư pháp Cần Thơ dẫn Điều 29 Thông tư 25/2025; chưa nhận đã đọc bản ký của Thông tư 25/2025. Hai bản sao sau chuẩn hóa đã được gộp. Ngày bắt đầu 01/03/2018 giữ từ nguồn cũ, không được xác minh lại ở lượt này.
- Thông tư 50/2026/TT-BTC: giữ cả hai quan sát nguồn nhưng để `effect_status=null`, có cờ mâu thuẫn; cổng văn bản xác nhận ngày ban hành/bắt đầu 13/05/2026, chưa đủ xác định lịch sử hiệu lực một phần. Đây là **1 nhóm metadata/trùng nội dung còn treo**, không chọn trạng thái có lợi rồi gộp.
- Hai nhóm cùng chữ nhưng khác vị trí pháp lý của lượt trước được giữ riêng. Ngữ cảnh bổ sung của P204 được giữ trong suggestions; chưa viết lại body của đoạn hoặc tự ghép ngữ cảnh vào đầu vào retriever.

## Nhãn và giới hạn

Đã mang sang gợi ý AI của các đoạn giữ lại và đọc/chấm 13 đoạn bù với quote nằm trong chính body. Có **184 nhãn 0, 77 nhãn 1, 39 nhãn 2**. Đây là đề xuất AI, **0 nhãn cặp được người/chuyên gia xác nhận**; không có đồng thuận hai model độc lập. Assistant đã có ngữ cảnh dự án và nhãn trước, nên không gọi đây là lượt chấm mù độc lập.

Tương thích metadata tính lại: **86 valid / 53 invalid / 161 unknown**. Những số này là phân bố nhãn, không phải điểm retrieval hoặc kết luận áp dụng pháp luật. Phạm vi năm/nhiều sự kiện/từ ngày/chưa rõ ngày vẫn unknown trong phép chấm một ngày.

Còn **9 câu chưa có gợi ý mức 2** trong pool: **1/2/7/9/19/21/24/26/30**. Câu 6 đã có định nghĩa trọng số trực tiếp. Không ép mỗi câu phải có mức 2; kết quả chưa có mức 2 chỉ báo cần rà độ phủ và nhãn. Câu 7 có thêm ba hướng chứng cứ ngoài pool tại `coverage_evidence_proposals.jsonl`; chúng chưa được đưa vào 300 cặp hoặc dùng chấm điểm.

Gói này chưa có qrels cuối, chưa được evaluator `frozen_silver` chấp nhận và chưa tạo bảng kết quả mới. Không trộn scores giữa pool này và bản cũ. Chẩn đoán hiện có vẫn chỉ nhận diện bốn câu 88179/90617/90776/90872 có mốc ngày, mọi temporal label được biết và ít nhất một AI-positive valid; đây chưa phải eligibility được người duyệt hay đủ quy mô kết luận paper.

## File để tiếp tục làm

| File | Công dụng |
|---|---|
| `BAO_CAO_SUA_POOL.md` | Kết quả sửa và việc còn lại |
| `CAN_BO_SUNG_CHUNG_CU.md` | Chín câu cần rà độ phủ, có câu gốc |
| `cases.jsonl`, `replacement_cases.jsonl` | 300 trường hợp hiện tại / 13 trường hợp bù |
| `suggestions.jsonl` | Gợi ý AI và temporal metadata, chưa phải gold |
| `human_review_template.jsonl` | 300 quyết định người còn null/pending |
| `lineage.jsonl`, `alias_groups.jsonl` | Đối chiếu R001–R300 với P001–P300, alias và nguyên nhân |
| `metadata_changes.jsonl`, `unresolved_metadata.jsonl` | Before/after, nguồn, nhóm chưa giải quyết |
| `refill_provenance.jsonl` | Query terms, nguồn tìm, hạng/điểm BM25 dùng bù |
| `query_review_summary.jsonl`, `coverage_queue.jsonl` | Chẩn đoán từng câu và hàng đợi độ phủ |
| `build_inputs.json`, `source_preservation.json` | Hash đầu vào, corpus đầy đủ và 128 file benchmark trước |
| `validation.json`, `manifest.json` | Kết quả kiểm tra và hash artifact |

PDF Công báo, HTML bằng chứng, bản trích 118 khoản và 13 nhận xét AI tác giả nằm ở `../repair_work_v1/`. Corpus đầy đủ là `../CitationChunks.json` tính từ thư mục repo; không gộp 118 khoản vào file corpus đầy đủ. Snapshot 271 đoạn không phải toàn bộ collection.

## Tái lập và kiểm tra

Chạy từ thư mục TARViLeg, với nguồn/cache đã đóng fingerprint:

```bash
python3 scripts/repair_benchmark_pool.py --output data/benchmark/pool_repaired_rebuild
python3 scripts/validate_repaired_pool.py
python3 -m unittest discover -s tests -p test_pool_repair.py -v
```

Builder từ chối ghi đè và lưu snapshot source. Validator mặc định kiểm tra bản `pool_repaired_v1`, gắn đúng 13 nhận xét AI đã lưu, giữ decisions người pending và cập nhật manifest. Khi kiểm tra bản tái lập ở thư mục khác, dùng `--folder` trỏ tới bản đó; không sửa nội dung hoặc mạo nhận các nhận xét là người duyệt. Các case bù được gắn hash nên thay query/passage/ID phải tạo lượt review mới.

Sau khi hoàn tất độ phủ, metadata và adjudication nhãn, cần một phiên bản benchmark mới có protocol, qrels, eligibility và evaluator thống nhất trước khi chạy thực nghiệm. Bản `tarvileg_pilot_silver_v1` và mọi artifact lịch sử được giữ nguyên.
