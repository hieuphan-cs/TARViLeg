# TARViLeg — phạm vi thời gian đã duyệt v1

Ngày tổng hợp: 05/11/2026. **30/30 câu đã có cách hiểu/xử lý thời gian được chủ dự án đồng ý, với gợi ý AI.**

- 21 câu: tra cứu tại ngày metadata theo quy ước as-of đã đồng ý; không nhận đó là ngày sự kiện được xác minh.
- 6 câu: giữ nhiều mốc/sự kiện và tạm để riêng khỏi phép temporal cần một ngày.
- 1 câu: giữ năm tuyển sinh 2026 (câu 7).
- 1 câu: giữ từ ngày 01/01/2026 trở đi, bao gồm mốc đầu (câu 23).
- 1 câu: giữ ngày đích chưa xác định và tạm để riêng (câu 1).

Đây là **gói câu hỏi/phạm vi thời gian để tiếp tục annotation**, chưa phải release benchmark mới hay gold pháp lý. Các 300 nhãn nội dung/cặp hiệu lực chưa được xác nhận bởi lượt duyệt này.

## Cách dùng ở bước tiếp theo

- queries_reviewed.jsonl giữ câu hỏi gốc và phạm vi thời gian hiện tại; query_time_reviews.jsonl giữ bằng chứng quyết định và ngữ cảnh thời gian.
- Dùng gói này làm ngữ cảnh khi kiểm định 300 cặp câu hỏi–đoạn luật. Chấm nội dung và tương thích thời gian thành các trường riêng, giữ unknown khi thiếu bằng chứng.
- Mọi câu vẫn ở pilot_dev. Các câu không có một ngày vẫn được giữ cho topical/phân tích, không biến mất khỏi dữ liệu.
- Mốc lịch sử vẫn giữ riêng, nhất là khoảng 1970–1979 ở câu 9; không gán thập niên đó thành ngày đổi đất hoặc ngày xét điều kiện hiện tại.
- 21 câu có mốc ngày chỉ đáp ứng phía biểu diễn câu hỏi. Số câu đủ điều kiện temporal ranking chính còn phụ thuộc judgments trong pool và phải tính lại khi phát hành.
- Gói này không có judgments/qrels và không đưa trực tiếp vào evaluator của frozen_silver. Khi tạo release sau phải tích hợp các quyết định này, cập nhật protocol và eligibility nhất quán.
- Pilot Silver v1 cùng dữ liệu/điểm trước đó được giữ nguyên; không ghép kết quả khác version.

## Trạng thái đủ 30 câu

| Câu | ID | Cách xử lý đã được đồng ý |
|---|---|---|
| 1 | 84901 | Ngày đích chưa xác định; tạm để riêng |
| 2 | 85203 | Tra cứu giả định tại 2026-04-04 |
| 3 | 85231 | Tra cứu giả định tại 2026-04-06 |
| 4 | 85366 | Tra cứu giả định tại 2026-04-09 |
| 5 | 87484 | Tra cứu giả định tại 2026-04-15 |
| 6 | 87575 | Tra cứu giả định tại 2026-04-18 |
| 7 | 88055 | Kỳ tuyển sinh năm 2026 |
| 8 | 88122 | Tra cứu giả định tại 2026-05-12 |
| 9 | 88155 | Tra cứu giả định tại 2026-05-13 |
| 10 | 88179 | Tra cứu giả định tại 2026-05-14 |
| 11 | 88224 | Tra cứu giả định tại 2026-05-15 |
| 12 | 88528 | Tra cứu giả định tại 2026-05-28 |
| 13 | 88638 | Tra cứu giả định tại 2026-06-01 |
| 14 | 89020 | Tra cứu giả định tại 2026-06-15 |
| 15 | 89214 | Tra cứu giả định tại 2026-06-22 |
| 16 | 89524 | Giữ nhiều mốc/sự kiện; tạm để riêng khỏi phép một ngày |
| 17 | 89649 | Tra cứu giả định tại 2026-07-06 |
| 18 | 89671 | Giữ nhiều mốc/sự kiện; tạm để riêng khỏi phép một ngày |
| 19 | 89737 | Giữ nhiều mốc/sự kiện; tạm để riêng khỏi phép một ngày |
| 20 | 89937 | Tra cứu giả định tại 2026-07-15 |
| 21 | 90022 | Tra cứu giả định tại 2026-07-17 |
| 22 | 90033 | Giữ nhiều mốc/sự kiện; tạm để riêng khỏi phép một ngày |
| 23 | 90315 | Từ 01/01/2026 trở đi, bao gồm mốc đầu |
| 24 | 90504 | Giữ nhiều mốc/sự kiện; tạm để riêng khỏi phép một ngày |
| 25 | 90617 | Tra cứu giả định tại 2026-08-06 |
| 26 | 90643 | Giữ nhiều mốc/sự kiện; tạm để riêng khỏi phép một ngày |
| 27 | 90776 | Tra cứu giả định tại 2026-08-12 |
| 28 | 90872 | Tra cứu giả định tại 2026-08-14 |
| 29 | 91094 | Tra cứu giả định tại 2026-08-22 |
| 30 | 91219 | Tra cứu giả định tại 2026-08-27 |

## Phạm vi xác nhận và truy vết

Quyết định người dùng xác nhận cách định nghĩa nhiệm vụ và cách xử lý câu hỏi. Không suy ra xác nhận chuyên gia, ngày sự kiện thực tế, độ đầy đủ citation hay hiệu lực cấp Điều/Khoản.

[Kết quả lượt 1](../review_work/time_batch_01/KET_QUA_DUYET_V1.md) · [Kết quả lượt 2](../review_work/time_batch_02/KET_QUA_DUYET_V1.md) · [Kết quả lượt 3](../review_work/time_batch_03/KET_QUA_DUYET_V1.md).

Mọi đường dẫn source/decision trong JSONL và manifest tính từ gốc repo, ngoại trừ đường dẫn time_review_record trong queries_reviewed.jsonl tính trong gói này.
