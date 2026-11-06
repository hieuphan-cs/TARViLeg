# Kết quả duyệt câu 6–10 — lượt phản hồi 1

Ngày ghi nhận: 05/11/2026. Phạm vi: cách hiểu thời gian và quy ước nhiệm vụ; không phải xác nhận nhãn pháp lý.

| Câu | ID | Kết quả đã ghi nhận | Phần còn chờ |
|---|---|---|---|
| 6 | 87575 | A — mốc tra cứu giả định 18/04/2026 | Không còn câu hỏi về quy ước ngày này |
| 7 | 88055 | Giữ kỳ tuyển sinh năm 2026, theo phản hồi làm rõ | Không gán ngày 09/05/2026; để riêng khỏi phép temporal cần một ngày |
| 8 | 88122 | A — mốc tra cứu giả định 12/05/2026 | Không còn câu hỏi về quy ước ngày này |
| 9 | 88155 | “Những năm 70” = khoảng 1970–1979 | Chưa chốt thời điểm đánh giá điều kiện cấp giấy chứng nhận hiện tại |
| 10 | 88179 | A — mốc tra cứu giả định 14/05/2026 | Không còn câu hỏi về quy ước ngày này |

## Câu 7 — lưu cả phản hồi ban đầu và phần làm rõ

Ban đầu người dùng ghi A cho câu 7. Khi được hỏi cụ thể giữa ngày metadata và mốc năm trong câu, người dùng chọn **“Giữ mốc năm 2026”**. Phản hồi làm rõ là quyết định hiện tại. Không ghi đây là chấp nhận ngày 09/05/2026; không xóa thông tin kỳ tuyển sinh 2026.

## Câu 9 — chuẩn hóa thập niên, giữ vai trò của sự kiện

Câu hỏi có đoạn:

> Khoảng những năm 70 gia đình tôi có một mảnh đất

Theo xác nhận người dùng, biểu thức được chuẩn hóa thành **khoảng 1970–1979**. Giữ từ “Khoảng” và độ hạt thập niên; không nhận đã biết ngày cụ thể. Nếu cần biểu diễn máy, bao lịch của thập niên là `[1970-01-01, 1980-01-01)`; hai đầu mút này là phép chuẩn hóa, không phải ngày sự kiện đã xảy ra.

Biểu thức trong nguyên văn gắn với việc gia đình có mảnh đất ban đầu. Câu sau kể xã vận động đổi đất nhưng không cho ngày đổi. Vì vậy không tự gán thập niên đã chuẩn hóa làm ngày đổi đất hay thời điểm đánh giá điều kiện cấp giấy chứng nhận.

Bản đề xuất trước có tiêu đề “đất đổi từ những năm 70”, dễ gắn nhầm mốc với việc đổi đất. Cách diễn đạt sửa là **“Cấp giấy chứng nhận với lịch sử đất được nhắc từ những năm 70”**. Phần này sửa cách giải thích của AI; nguyên văn câu hỏi được giữ nguyên.

Người dùng chưa xác nhận mốc tra cứu giả định 13/05/2026 cho câu 9. Phần đó còn chờ; không tự coi giải thích thập niên là lựa chọn A.

## Truy vết và phạm vi

- `user_decisions_v1.jsonl` lưu nguyên văn phản hồi và phần làm rõ câu 7.
- Bản đề xuất gốc: [DUYET_CAU_6_10.md](DUYET_CAU_6_10.md).
- `user_decisions_manifest_v1.json` ghi hash nguồn và file quyết định.
- Ba mốc ngày được chấp nhận là quy ước tra cứu tại metadata, không xác minh ngày sự kiện thực tế.
- Không có nhãn topical, hiệu lực cấp đoạn hoặc tính áp dụng pháp luật nào được duyệt trong lượt này.
- Chỉ ghi vào dữ liệu làm việc, chưa xuất release benchmark mới.
