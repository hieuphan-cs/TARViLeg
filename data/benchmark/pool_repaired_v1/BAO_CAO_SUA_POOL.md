# Kết quả xử lý pool ngày 06/11/2026

Đã hoàn tất đợt sửa cấu trúc và metadata có đủ căn cứ. **Bản mới vẫn là dữ liệu làm việc có gợi ý AI; chưa phải benchmark gold đã chốt.**

| Việc | Kết quả |
|---|---|
| Phạm vi thời gian người dùng đã duyệt | Giữ nguyên 30/30 câu |
| Ứng viên trùng đã gộp | 13 lượt trong pool, 12 alias ID duy nhất |
| Đoạn bù và đọc lại bằng AI | 13/13, có quote và hash trường hợp |
| Kích thước sau sửa | 30 câu × 10 ứng viên = 300 cặp; 271 đoạn duy nhất |
| Metadata 56/2017 | Chuẩn hóa hai bản sao, rồi gộp |
| Metadata 50/2026/TT-BTC | Giữ hai quan sát nguồn, trạng thái unknown, chờ lịch sử sửa đổi |
| Câu về trọng số | Có thêm Khoản 16 Điều 2 **quy chế kèm theo**, phân biệt với Điều 2 của thông tư ban hành |
| Câu còn thiếu đoạn mức 2 theo AI | 9: 1/2/7/9/19/21/24/26/30 |
| Corpus và benchmark trước | SHA-256 không đổi; 128 file benchmark trước được bảo toàn |
| Kiểm định nhãn người/chuyên gia | Chưa có quyết định cặp được xác nhận |

**Chưa có kết quả retrieval mới.** BM25 ở đợt này chỉ dùng chọn ứng viên để bù pool. Không suy từ số nhãn hoặc số câu có chứng cứ sang cải thiện Hit/Recall/MRR/NDCG. Các nhãn topical đề xuất hiện là 184/77/39 ở mức 0/1/2; bất đồng với nhãn silver cũ chưa đồng nghĩa lỗi đã được xác nhận.

Nguồn sửa metadata 56/2017: [Sở Tư pháp Cần Thơ, phần dẫn hiệu lực và danh sách bãi bỏ tại Điều 29](https://pbgdpl.cantho.gov.vn/thong-tu-so-252025tt-byt-huong-dan-luat-bao-hiem-xa-hoi-luat-an-toan-ve-sinh-lao-dong-ve-linh-vuc-y-te-va-luat-kham-benh-chua-benh). Đây là bài chính thức dẫn quy định, không phải bản ký gốc đã đọc. Theo quy ước khoảng nửa mở, mốc bãi bỏ 01/07/2025 được lưu là end=2025-07-01, không phải 30/06/2025.

Nguồn 50/2026/TT-BTC: [Cổng văn bản Chính phủ](https://vanban.chinhphu.vn/?docid=218092&pageid=27160). Metadata trang xác nhận ngày ban hành/bắt đầu, chưa đủ để chọn giữa hai trạng thái mâu thuẫn hoặc xác nhận từng khoản còn hiệu lực.

Nguồn tuyển sinh: [Công báo Thông tư 06/2026/TT-BGDĐT](https://congbao.chinhphu.vn/van-ban/thong-tu-so-06-2026-tt-bgddt-469029/63036.htm), PDF đã lưu hash, trích theo Điều/Khoản của quy chế. Đã xem ảnh các trang PDF 1/4/8/13 để đối chiếu thông tin ban hành, trọng số, phương thức và phần ngưỡng đầu vào. Toàn bộ 118 khoản được trích bằng công cụ; không nhận tất cả đã được thẩm định pháp lý. Bản PDF khác ở cổng văn bản có một số ngày/số hiệu hiện trên ảnh nhưng thiếu trong lớp text; không coi riêng lỗi trích text là bằng chứng PDF dự thảo.

Việc tiếp theo theo thứ tự:

1. Rà chứng cứ cho 9 câu trong `CAN_BO_SUNG_CHUNG_CU.md`. Mọi bổ sung tiếp theo phải có phiên bản pool/provenance và review mới; không đổi nhãn hoặc chọn tài liệu dựa vào điểm TARViLeg.
2. Xác minh lịch sử sửa đổi của 50/2026/TT-BTC, đặc biệt trạng thái ở cấp đoạn; chưa rõ thì tiếp tục unknown.
3. Adjudicate nhãn theo phiếu, với người chấm và bằng chứng được ghi rõ. Có thể dùng thêm model mạnh để hỗ trợ, nhưng không ghi thành chuyên gia/người duyệt hoặc đồng thuận độc lập nếu chưa thực hiện.
4. Đóng protocol/qrels/eligibility phiên bản mới rồi chạy các baseline trên đúng cùng dữ liệu, lưu config/ranking/metric. Mở rộng tập temporal và test riêng trước kết luận nghiên cứu.
