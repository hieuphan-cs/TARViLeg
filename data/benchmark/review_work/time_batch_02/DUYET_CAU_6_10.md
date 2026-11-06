# Duyệt thời điểm — câu 6–10 (lượt 02)

Ngày chuẩn bị: 05/11/2026. Tất cả là **đề xuất AI, chờ người dùng duyệt**. Chọn vị trí 6–10 theo query ID tăng dần, không chọn theo điểm retrieval.

Lượt trước: câu 2–5 đã được đồng ý quy ước as-of; câu 1 còn chờ chốt. Xem [kết quả lượt 01](../time_batch_01/KET_QUA_DUYET_V1.md).

## Cách duyệt

- **A:** đồng ý dùng ngày metadata làm mốc tra cứu giả định.
- **B:** giữ không có một ngày đích cụ thể để chấm temporal chính; nếu câu có mốc năm thì vẫn lưu mốc năm đó.
- **C:** cần sửa, ghi lý do/cách hiểu khác.
- Ví dụ cú pháp: `6 A; 7 B; 8 A; 9 A; 10 A`. Đây là ví dụ và đề xuất AI, chưa phải phản hồi đã nhận.

## Tóm tắt đề xuất

| Câu | ID | Nội dung | Đề xuất để bạn duyệt |
|---|---|---|---|
| 6 | 87575 | Trọng số trong tổ hợp xét tuyển đại học | A — tra cứu tại 2026-04-18 theo giả định metadata |
| 7 | 88055 | Xét học bạ ngành Giáo dục Mầm non năm 2026 | B — giữ kỳ tuyển sinh 2026, chưa gán ngày đích |
| 8 | 88122 | Thuế GTGT đối với sản phẩm gỗ | A — tra cứu tại 2026-05-12 theo giả định metadata |
| 9 | 88155 | Cấp giấy chứng nhận lần đầu cho đất đổi từ những năm 70 | A — tra cứu tại 2026-05-13 theo giả định metadata |
| 10 | 88179 | Hỗ trợ học sinh vùng khó khăn học ở nơi khác | A — tra cứu tại 2026-05-14 theo giả định metadata |

Ngày metadata khớp JSON-LD datePublished của cả 5 trang tại lượt kiểm tra. Thời gian ở header trang có thể khác metadata; các quan sát được giữ riêng. Chưa suy ra ngày sự kiện từ các trường thời gian của trang.

Phân biệt: trích đoạn nội dung/sự kiện giúp hiểu câu hỏi; chỉ trích đoạn thời gian phù hợp mới hỗ trợ mốc thời gian. Câu không có dấu hiệu thời gian được ghi rõ, không dùng một cụm nội dung làm bằng chứng cho ngày metadata.

## Câu 6: Trọng số trong tổ hợp xét tuyển đại học — 87575

Nguồn: [Trọng số trong tổ hợp xét tuyển đại học](https://chinhsachonline.chinhphu.vn/bo-gddt-giai-thich-quy-dinh-trong-so-trong-xet-tuyen-dai-hoc-87575.htm).

**Câu hỏi đầy đủ trong dữ liệu:**

Tôi xin hỏi, quy định về “trọng số” trong tổ hợp xét tuyển đại học được hiểu như thế nào?

**Nhu cầu hỏi:** Hiểu ý nghĩa quy định về trọng số trong tổ hợp xét tuyển.

**Dấu hiệu thời gian và vai trò:**

- Câu hỏi không nêu mốc thời gian rõ ràng; không trích nội dung khác để chứng minh một ngày.

**Ngày metadata nguồn:** `2026-04-18T20:34:43+07:00`.

**Thời gian trang đang hiển thị:** `09:02 19/04/2026`.

**Đề xuất:** A — tra cứu tại `2026-04-18` theo quy ước metadata.

**Lý do:** Câu hỏi không nêu năm tuyển sinh hoặc ngày cần xét. Mốc 18/04/2026 chỉ là quy ước tra cứu tại ngày metadata của trang; không phải thời điểm trích được từ câu.

**Thông tin còn thiếu:** Năm/kỳ tuyển sinh mà người hỏi muốn xét.

**Phản hồi của bạn:** chờ duyệt.

## Câu 7: Xét học bạ ngành Giáo dục Mầm non năm 2026 — 88055

Nguồn: [Xét học bạ ngành Giáo dục Mầm non năm 2026](https://chinhsachonline.chinhphu.vn/tuyen-sinh-2026-nganh-giao-duc-mam-non-co-xet-hoc-ba-88055.htm).

**Câu hỏi đầy đủ trong dữ liệu:**

Tôi xin hỏi, năm 2026, ngành Giáo dục Mầm non có xét tuyển bằng học bạ hay không? Nếu có, thí sinh có thể đăng ký xét tuyển theo tổ hợp gồm 2 môn học bạ kết hợp với 1 môn thi năng khiếu không?

**Nhu cầu hỏi:** Hỏi phương thức xét tuyển và tổ hợp có môn năng khiếu trong kỳ tuyển sinh 2026.

**Dấu hiệu thời gian và vai trò:**

- `năm 2026` — vai trò: `explicit_admissions_year_not_single_day`; không chứng minh ngày tuyệt đối.

**Ngày metadata nguồn:** `2026-05-09T17:37:11+07:00`.

**Thời gian trang đang hiển thị:** `09:02 10/05/2026`.

**Đề xuất:** B — giữ kỳ tuyển sinh 2026, chưa gán một ngày đích; để riêng khỏi phép temporal cần một ngày.

**Lý do:** Năm 2026 được nêu trực tiếp, gắn với kỳ tuyển sinh. Không thay nó bằng ngày đăng 09/05/2026. Giữ câu trong nhóm có mốc năm để phân tích riêng và topical; phép temporal chính hiện tại chỉ hỗ trợ một ngày nên chưa đưa câu này vào phép đó. Chưa khẳng định một quy định phải có hiệu lực ở mọi ngày trong năm.

**Thông tin còn thiếu:** Nếu bắt buộc có một ngày: cần câu hỏi chỉ rõ đợt/mốc xét tuyển; không tự suy từ metadata.

**Phản hồi của bạn:** chờ duyệt.

## Câu 8: Thuế GTGT đối với sản phẩm gỗ — 88122

Nguồn: [Thuế GTGT đối với sản phẩm gỗ](https://chinhsachonline.chinhphu.vn/chinh-sach-thue-gia-tri-gia-tang-doi-voi-san-pham-go-88122.htm).

**Câu hỏi đầy đủ trong dữ liệu:**

Công ty tôi có ngành nghề chính là bán buôn gỗ cây, gỗ chế biến có nguồn gốc hợp pháp. Công ty mua gỗ thô từ các chủ rừng, sau đó xử lý cắt tạo thành sản phẩm kích thước theo yêu cầu của khách hàng. Xin hỏi, sản phẩm công ty của tôi sản xuất có thuộc đối tượng sản phẩm khác từ gỗ áp dụng thuế suất 10% không, hay sản phẩm thuộc đối tượng sơ chế thông thường và không chịu thuế?

**Nhu cầu hỏi:** Phân loại sản phẩm gỗ của doanh nghiệp để tra cứu quy định thuế.

**Dấu hiệu thời gian và vai trò:**

- Câu hỏi không nêu mốc thời gian rõ ràng; không trích nội dung khác để chứng minh một ngày.

**Ngày metadata nguồn:** `2026-05-12T17:19:51+07:00`.

**Thời gian trang đang hiển thị:** `09:03 13/05/2026`.

**Đề xuất:** A — tra cứu tại `2026-05-12` theo quy ước metadata.

**Lý do:** Câu hỏi mô tả hoạt động mua, cắt gỗ nhưng không cho ngày giao dịch/kỳ thuế. Đề xuất 12/05/2026 cho nhiệm vụ tra cứu as-of metadata. Muốn xét giao dịch cụ thể cần thông tin thời gian bổ sung.

**Thông tin còn thiếu:** Ngày giao dịch hoặc kỳ thuế cần xem xét nếu đánh giá tình huống thực tế.

**Phản hồi của bạn:** chờ duyệt.

## Câu 9: Cấp giấy chứng nhận lần đầu cho đất đổi từ những năm 70 — 88155

Nguồn: [Cấp giấy chứng nhận lần đầu cho đất đổi từ những năm 70](https://chinhsachonline.chinhphu.vn/tham-quyen-thu-tuc-cap-giay-chung-nhan-lan-dau-doi-voi-dat-khong-co-giay-to-88155.htm).

**Câu hỏi đầy đủ trong dữ liệu:**

Khoảng những năm 70 gia đình tôi có một mảnh đất (giáp tỉnh lộ 419 hiện nay). UBND xã đã vận động gia đình tôi đổi đất và mảnh đất được cấp cho gia đình bà Th (gia đình có công với cách mạng), còn xã cấp cho gia đình tôi mảnh đất ở trong xóm. Quá trình đổi đất đã diễn ra từ rất lâu và gia đình tôi cũng không còn lưu giữ bất kỳ giấy tờ gì thể hiện việc đổi đất này. Sự việc được hàng xóm xung quanh và các bậc cao niên trong xóm hiện nay còn sống biết và có thể làm chứng. Phần đất do UBND xã cấp đổi được gia đình tôi sử dụng vào việc làm nhà ở, làm vườn trồng cây hằng năm và lâu năm. Đất sử dụng ổn định, không có tranh chấp. Xin hỏi, gia đình tôi có đủ điều kiện để cấp Giấy chứng nhận lần đầu không? Nếu đủ thì thuộc điều khoản nào của Luật Đất đai 2024?

**Nhu cầu hỏi:** Hỏi điều kiện cấp giấy chứng nhận lần đầu với lịch sử đất do xã cấp đổi, đang sử dụng ổn định và không còn giấy tờ.

**Dấu hiệu thời gian và vai trò:**

- `Khoảng những năm 70` — vai trò: `historical_land_event_approximate_decade_not_current_target`; không chứng minh ngày tuyệt đối.
- `Luật Đất đai 2024` — vai trò: `cited_law_year_not_event_date`; không chứng minh ngày tuyệt đối.

**Ngày metadata nguồn:** `2026-05-13T17:18:31+07:00`.

**Thời gian trang đang hiển thị:** `08:02 14/05/2026`.

**Đề xuất:** A — tra cứu tại `2026-05-13` theo quy ước metadata.

**Lý do:** Giữ mốc những năm 70 gắn với lịch sử đất. Năm 2024 thuộc tên luật được người hỏi viện dẫn. Đề xuất 13/05/2026 chỉ cho nhiệm vụ tra cứu điều kiện tại ngày metadata; không thay thế lịch sử đất hoặc xác minh tính áp dụng pháp luật.

**Thông tin còn thiếu:** Ngày người hỏi muốn xét điều kiện; mốc và hồ sơ lịch sử đất khi cần đánh giá tình huống cụ thể.

**Phản hồi của bạn:** chờ duyệt.

## Câu 10: Hỗ trợ học sinh vùng khó khăn học ở nơi khác — 88179

Nguồn: [Hỗ trợ học sinh vùng khó khăn học ở nơi khác](https://chinhsachonline.chinhphu.vn/hoc-sinh-vung-kho-khan-hoc-o-noi-khac-co-duoc-ho-tro-88179.htm).

**Câu hỏi đầy đủ trong dữ liệu:**

Tôi xin hỏi, học sinh cấp THPT thường trú ở xã đặc biệt khó khăn vùng bãi ngang nhưng học ở xã thuận lợi thì có được hưởng chính sách hỗ trợ chi phí học tập theo Nghị định số 238/2025/NĐ-CP không?

**Nhu cầu hỏi:** Hỏi điều kiện hỗ trợ chi phí học tập khi nơi thường trú và nơi học khác nhau.

**Dấu hiệu thời gian và vai trò:**

- `Nghị định số 238/2025/NĐ-CP` — vai trò: `cited_document_year_not_school_year`; không chứng minh ngày tuyệt đối.

**Ngày metadata nguồn:** `2026-05-14T12:49:38+07:00`.

**Thời gian trang đang hiển thị:** `14:08 14/05/2026`.

**Đề xuất:** A — tra cứu tại `2026-05-14` theo quy ước metadata.

**Lý do:** 2025 là năm trong số hiệu nghị định, không phải bằng chứng về năm học của học sinh. Đề xuất 14/05/2026 làm mốc tra cứu theo metadata; chưa xác định năm học hoặc thời gian hưởng chính sách thực tế.

**Thông tin còn thiếu:** Năm học và thời gian đề nghị hỗ trợ nếu cần xét trường hợp cụ thể.

**Phản hồi của bạn:** chờ duyệt.

## Phạm vi và truy vết

- proposals.jsonl chứa đề xuất có cấu trúc; tất cả user_review còn null.
- query_snapshot.jsonl giữ đúng 5 câu từ pilot_v0_1.
- source_checks.jsonl lưu nguồn, chuỗi datePublished gốc, bản chuẩn hóa, header và hash HTML lúc đọc.
- manifest.json lưu hash artifact và kết quả kiểm tra các dữ liệu/lượt duyệt trước được giữ nguyên.
- Chấp nhận A chỉ xác nhận quy ước nhiệm vụ. B ở câu 7 không xóa mốc năm 2026, cũng không đồng nghĩa dữ liệu không có thông tin thời gian.
- Sửa Markdown không tự cập nhật quyết định JSONL. Phản hồi qua chat sẽ được lưu thành phiên bản quyết định riêng.
