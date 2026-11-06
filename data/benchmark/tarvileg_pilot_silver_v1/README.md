# TARViLeg Pilot Silver v1

**Đã đóng phiên bản để chạy đánh giá trong pool cố định. Chất lượng nhãn: silver tự động, chưa có người/chuyên gia xác nhận.**

- 30 câu, 300 cặp, 271 đoạn duy nhất; 10 ứng viên/câu.
- Topical: đủ 30 câu, nhãn 0/1/2 bảo toàn từ cross-encoder + heuristic nguồn.
- 22 câu có target at một ngày theo giả định as-of ngày đăng.
- Temporal ranking chính: **4 câu** đáp ứng target/pool/gold đã định nghĩa. Các câu khác vẫn còn trong dữ liệu, lý do ở eligibility.jsonl. Không xem subset này là đủ để tuyên bố tổng quát hóa.
- Temporal valid/invalid/unknown: {'unknown': 153, 'valid': 97, 'invalid': 50}.
- Split: pilot_dev cho mọi câu; không có held-out test hoặc Q2 trong version này.

Đọc PROTOCOL.md trước khi chạy. corpus.jsonl chỉ chứa ứng viên, không phải corpus đầy đủ 172.400 đoạn. Nhãn temporal đo tương thích metadata; quy định hiệu lực một phần chưa được thẩm định ở cấp đoạn giữ unknown. Không diễn giải kết quả là tư vấn áp dụng pháp luật.

## Sử dụng

```bash
python3 scripts/evaluate_frozen_benchmark.py --benchmark data/benchmark/tarvileg_pilot_silver_v1 --rankings path/to/rankings.jsonl --output path/to/scores.json
```

Rankings JSONL cần đủ một dòng/câu: query_id và ranking là danh sách chunk_id theo thứ tự. Tất cả ID phải nằm trong pool tương ứng. Có thể gửi ranking rỗng; không được bỏ dòng câu khó. Lệnh chạy từ TARViLeg, output phải là đường dẫn mới.

qrels_topical.tsv dùng đủ 300 cặp. qrels_temporal.tsv chỉ xuất các câu đủ điều kiện chính; unknown không bị đổi thành zero. Dùng evaluator kèm theo để giữ đúng denominators và exclusions.

## Truy vết và giới hạn

manifest.json hash mọi artifact và liên kết hash corpus/nguồn. source_corpus.jsonl giữ metadata trước hiệu chỉnh; metadata_review.json ghi bằng chứng sửa. Nhãn nội dung tự động chưa được thẩm định lại toàn bộ. Không có chỉ số đồng thuận người gán nhãn. Đã biết khác biệt giữa mô tả nguồn auto-promotion và script lịch sử. Không dùng bảng paper cũ làm số liệu của version này.

Freeze là khóa nội dung/phép đo, không biến nhãn silver thành gold. Khi có annotation người, xuất version mới kèm bằng chứng và người duyệt, không sửa version này tại chỗ.
