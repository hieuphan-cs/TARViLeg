# Duyệt thời điểm — 5 câu đầu (lượt 01)

Ngày chuẩn bị: 04/11/2026. Trạng thái: **đề xuất AI, chờ bạn duyệt**.

Chọn 5 query ID nhỏ nhất trong pilot_v0_1, không chọn theo kết quả retrieval. Mỗi câu có bản gốc đầy đủ bên dưới.

## Cách trả lời

- **A — Đồng ý quy ước:** dùng ngày đề xuất để tra cứu as-of ngày metadata của trang nguồn.
- **B — Chưa xác định:** giữ câu cho topical; chờ thông tin trước khi gán thời điểm sự kiện.
- **C — Cần sửa:** ghi cách hiểu hoặc mốc thời gian khác cùng lý do/bằng chứng.

Ví dụ phản hồi: `1 B; 2 B; 3 A; 4 A; 5 chưa rõ`.

A xác nhận cách định nghĩa nhiệm vụ benchmark; không xác nhận ngày sự kiện hoặc tính áp dụng pháp luật. Chưa có quyết định người duyệt nào được ghi nhận. Đây là duyệt có gợi ý AI, không phải chấm mù.

## Lưu ý về nguồn thời gian

Cả 5 source_published_at trong dữ liệu khớp datePublished trong JSON-LD trang nguồn. Ngày ở tiêu đề hiển thị khác ngày metadata ở 4/5 câu; thời gian hiển thị khác ở cả 5. Chưa kết luận ý nghĩa của sự khác biệt. JSON-LD có chuỗi ngày không chuẩn ISO; chuỗi gốc và phép chuẩn hóa được giữ trong source_checks.jsonl.

Đề xuất dưới đây tiếp tục sử dụng metadata cho giả định as-of để nhất quán với silver v1. Mọi ngày sự kiện thực tế vẫn chưa xác định. Các nhận xét là phân tích câu hỏi, chưa phải kết luận về quyền/nghĩa vụ hay quy định áp dụng.

| STT | ID | Nội dung | Mốc as-of đề xuất | Quyết định của bạn |
|---|---|---|---|---|
| 1 | 84901 | Nhà thầu nước ngoài cung cấp dịch vụ nổ mìn | 2026-03-23 | Chờ duyệt |
| 2 | 85203 | Tiếp tục hưởng phụ cấp sau khi chuyển về xã | 2026-04-04 | Chờ duyệt |
| 3 | 85231 | Tiêu chuẩn chuyên môn của người làm kế toán | 2026-04-06 | Chờ duyệt |
| 4 | 85366 | Điều kiện thăng hạng giáo viên THCS tính tới nay | 2026-04-09 | Chờ duyệt |
| 5 | 87484 | Tiền sử dụng đất khi xin chuyển thêm 200 m² | 2026-04-15 | Chờ duyệt |

## 1. Nhà thầu nước ngoài cung cấp dịch vụ nổ mìn — 84901

Nguồn: [Nhà thầu nước ngoài cung cấp dịch vụ nổ mìn](https://chinhsachonline.chinhphu.vn/can-cu-xac-dinh-tu-cach-hop-le-cua-nha-thau-nuoc-ngoai-84901.htm).

**Câu hỏi trong dữ liệu:**

Chủ đầu tư là một công ty Việt Nam tổ chức mời thầu gói thầu cung cấp dịch vụ nổ mìn phục vụ hoạt động tìm kiếm, thăm dò, khai thác dầu khí tại thềm lục địa Việt Nam. Hồ sơ mời thầu yêu cầu nhà thầu phải được pháp luật cho phép tham gia chào thầu và cung cấp dịch vụ nổ mìn. Gói thầu được gửi đến một số nhà thầu trong và ngoài nước. Đến thời hạn đóng thầu, có cả nhà thầu trong nước và pháp nhân nước ngoài nộp hồ sơ dự thầu. Sau khi đánh giá hồ sơ pháp lý, chủ đầu tư xác định nhà thầu nước ngoài đủ tư cách tham gia và tiến hành mở hồ sơ tài chính của nhà thầu này. Theo quy định của Luật Đầu tư số 61/2020/QH14 và Nghị định số 31/2021/NĐ-CP, dịch vụ nổ mìn là ngành nghề hạn chế tiếp cận thị trường đối với nhà đầu tư nước ngoài. Đồng thời, theo Luật số 42/2024/QH15 về quản lý, sử dụng vũ khí, vật liệu nổ và công cụ hỗ trợ, đây là ngành nghề kinh doanh có điều kiện. Tôi xin hỏi, pháp nhân nước ngoài có đủ tư cách hợp lệ để tham gia và chào thầu cung cấp dịch vụ nổ mìn trong trường hợp này không? Chủ đầu tư có thể căn cứ Luật Dầu khí để xác định nhà thầu nước ngoài đủ tư cách tham gia hay không? Việc hồ sơ mời thầu không viện dẫn Nghị định số 31/2021/NĐ-CP có phải là căn cứ để chủ đầu tư công nhận tư cách hợp lệ của nhà thầu nước ngoài không? Trường hợp nhà thầu nước ngoài cam kết sẽ chuyển giao toàn bộ hoặc thuê thầu phụ trong nước thực hiện dịch vụ nổ mìn thì có được xem là đáp ứng điều kiện pháp lý hay không? Nếu nhà thầu nước ngoài không đủ tư cách hợp lệ nhưng chủ đầu tư đã mở hồ sơ tài chính thì chủ đầu tư phải xử lý tình huống này như thế nào theo quy định pháp luật đấu thầu?

**Đang hỏi gì:** Xác định tư cách tham gia thầu của pháp nhân nước ngoài và cách xử lý khi chủ đầu tư đã mở hồ sơ tài chính.

**Chi tiết làm căn cứ:** `Đến thời hạn đóng thầu`; `chủ đầu tư đã mở hồ sơ tài chính`.

**Các mốc và vai trò:**

- Không có ngày cụ thể: Đóng thầu và đánh giá hồ sơ: có trình tự sự kiện, thiếu ngày.
- 2020, 2021, 2024: Năm trong số hiệu văn bản viện dẫn; không phải ngày tổ chức đấu thầu.

**Ngày metadata đang lưu:** `2026-03-23T14:38:11+07:00`; khớp JSON-LD `datePublished` khi kiểm tra.

**Thời gian trang đang hiển thị:** `10:04 24/03/2026`.

**Mốc đề xuất cho nhiệm vụ as-of:** `2026-03-23` — giả định chờ duyệt.

**Ngày sự kiện thực tế:** chưa xác định từ câu hỏi.

**Lý do:** Câu hỏi kể lại một cuộc đấu thầu đã diễn ra nhưng không cho ngày. Mốc ngày đăng chỉ phù hợp nếu chuyển thành nhiệm vụ tra cứu quy định as-of; chưa xác định được luật áp dụng cho cuộc đấu thầu thực tế.

**Thông tin còn thiếu:** Ngày đóng thầu, đánh giá/mở hồ sơ và phạm vi thời gian mà người hỏi muốn được giải đáp.

**Bạn duyệt:** Chấp nhận đánh giá theo quy định tại ngày metadata 23/03/2026, hay giữ chưa xác định cho tình huống đấu thầu thực tế?

- [ ] A — Đồng ý quy ước as-of.
- [ ] B — Giữ chưa xác định.
- [ ] C — Sửa: …

## 2. Tiếp tục hưởng phụ cấp sau khi chuyển về xã — 85203

Nguồn: [Tiếp tục hưởng phụ cấp sau khi chuyển về xã](https://chinhsachonline.chinhphu.vn/vien-chuc-bao-ve-thuc-vat-co-tiep-tuc-huong-phu-cap-nghe-sau-sap-xep-to-chuc-85203.htm).

**Câu hỏi trong dữ liệu:**

Tôi là Bảo vệ viên bảo vệ thực vật hạng III, mã số V.03.01.02. Ở cấp huyện, tôi được hưởng phụ cấp đặc thù 15%. Thực hiện chính quyền 2 cấp, tôi về xã làm ở Trung tâm Dịch vụ tổng hợp, vẫn làm chuyên môn như trước. Xin hỏi, tôi có được hưởng tiếp phụ cấp đặc thù 15% không?

**Đang hỏi gì:** Hỏi quyền tiếp tục hưởng phụ cấp nghề khi đã chuyển từ cấp huyện về Trung tâm Dịch vụ tổng hợp ở xã.

**Chi tiết làm căn cứ:** `tôi về xã làm ở Trung tâm Dịch vụ tổng hợp`; `tôi có được hưởng tiếp phụ cấp đặc thù 15% không`.

**Các mốc và vai trò:**

- Không có ngày cụ thể: Đã chuyển công tác; chưa có ngày bắt đầu và kỳ phụ cấp đang hỏi.

**Ngày metadata đang lưu:** `2026-04-04T12:45:48+07:00`; khớp JSON-LD `datePublished` khi kiểm tra.

**Thời gian trang đang hiển thị:** `09:02 05/04/2026`.

**Mốc đề xuất cho nhiệm vụ as-of:** `2026-04-04` — giả định chờ duyệt.

**Ngày sự kiện thực tế:** chưa xác định từ câu hỏi.

**Lý do:** Nhu cầu hỏi liên quan giai đoạn sau chuyển công tác. Không suy ra ngày chuyển từ cụm chính quyền 2 cấp. Có thể đặt câu hỏi tra cứu as-of ngày metadata, nhưng đây là quy ước bổ sung.

**Thông tin còn thiếu:** Ngày chuyển đơn vị và kỳ/tháng phụ cấp đang cần xem xét.

**Bạn duyệt:** Chấp nhận tra cứu as-of 04/04/2026, hay cần biết ngày chuyển đơn vị/kỳ phụ cấp trước?

- [ ] A — Đồng ý quy ước as-of.
- [ ] B — Giữ chưa xác định.
- [ ] C — Sửa: …

## 3. Tiêu chuẩn chuyên môn của người làm kế toán — 85231

Nguồn: [Tiêu chuẩn chuyên môn của người làm kế toán](https://chinhsachonline.chinhphu.vn/nguoi-lam-ke-toan-phai-dap-ung-tieu-chuan-gi-85231.htm).

**Câu hỏi trong dữ liệu:**

Tôi tốt nghiệp Học viện Tài chính, ngành Tài chính - Ngân hàng, chuyên ngành Ngân hàng. Theo hướng dẫn của Bộ Tài chính, một số ngành như Tài chính - Ngân hàng được xem là có liên quan đến lĩnh vực kế toán. Xin hỏi, với bằng cấp nêu trên, tôi có được xác định là đáp ứng tiêu chuẩn “có trình độ chuyên môn, nghiệp vụ về kế toán” theo quy định của pháp luật hiện hành hay không? Đối với quy định về người có trình độ chuyên môn, nghiệp vụ về kế toán, cá nhân chỉ cần đáp ứng một trong các tiêu chí được liệt kê (về bằng cấp, chứng chỉ) hay phải đồng thời đáp ứng tất cả các điều kiện này?

**Đang hỏi gì:** Hỏi bằng cấp đang có có đáp ứng tiêu chuẩn kế toán theo quy định hiện hành và các điều kiện có tính lựa chọn hay đồng thời.

**Chi tiết làm căn cứ:** `theo quy định của pháp luật hiện hành`.

**Các mốc và vai trò:**

- hiện hành: Nhu cầu hỏi ở thời điểm hiện tại của câu hỏi; văn bản câu hỏi không có ngày tuyệt đối.

**Ngày metadata đang lưu:** `2026-04-06T10:56:07+07:00`; khớp JSON-LD `datePublished` khi kiểm tra.

**Thời gian trang đang hiển thị:** `11:05 06/04/2026`.

**Mốc đề xuất cho nhiệm vụ as-of:** `2026-04-06` — giả định chờ duyệt.

**Ngày sự kiện thực tế:** chưa xác định từ câu hỏi.

**Lý do:** Cụm hiện hành hỗ trợ cách hiểu tra cứu tại thời điểm câu hỏi. Neo cụm này vào datePublished là một giả định minh bạch; ngày đó không được trích trực tiếp từ câu hỏi.

**Thông tin còn thiếu:** Không có ngày hỏi độc lập với các trường thời gian của trang nguồn.

**Bạn duyệt:** Đồng ý hiểu hiện hành là as-of 06/04/2026 theo metadata của trang nguồn?

- [ ] A — Đồng ý quy ước as-of.
- [ ] B — Giữ chưa xác định.
- [ ] C — Sửa: …

## 4. Điều kiện thăng hạng giáo viên THCS tính tới nay — 85366

Nguồn: [Điều kiện thăng hạng giáo viên THCS tính tới nay](https://chinhsachonline.chinhphu.vn/thoi-gian-duoc-tinh-de-xet-thang-hang-giao-vien-thcs-85366.htm).

**Câu hỏi trong dữ liệu:**

Tôi được tuyển dụng viên chức, mã số 15a202 năm 2015. Năm 2016, tôi chuyển sang chức danh Giáo viên THCS hạng III (mã số V.07.04.12). Năm 2022, tôi chuyển sang Giáo viên THCS hạng III (mã số V.07.04.32). Xin hỏi, tính tới nay tôi có đủ điều kiện để xét thăng hạng lên Giáo viên THCS hạng II không?

**Đang hỏi gì:** Hỏi điều kiện thăng hạng hiện tại, có xét lịch sử tuyển dụng và chuyển chức danh.

**Chi tiết làm căn cứ:** `năm 2015`; `Năm 2016`; `Năm 2022`; `tính tới nay`.

**Các mốc và vai trò:**

- 2015: Năm tuyển dụng viên chức.
- 2016: Năm chuyển chức danh giáo viên THCS hạng III, mã V.07.04.12.
- 2022: Năm chuyển sang mã V.07.04.32.
- tính tới nay: Mốc đánh giá điều kiện thăng hạng; chưa có ngày tuyệt đối trong câu.

**Ngày metadata đang lưu:** `2026-04-09T16:47:03+07:00`; khớp JSON-LD `datePublished` khi kiểm tra.

**Thời gian trang đang hiển thị:** `12:06 10/04/2026`.

**Mốc đề xuất cho nhiệm vụ as-of:** `2026-04-09` — giả định chờ duyệt.

**Ngày sự kiện thực tế:** chưa xác định từ câu hỏi.

**Lý do:** Không lấy 2015, 2016 hoặc 2022 làm duy nhất thời điểm đánh giá điều kiện hiện tại. Có thể neo tính tới nay vào ngày metadata, đồng thời giữ đầy đủ lịch sử; mốc hiện tại không thay thế việc xem các giai đoạn lịch sử khi cần.

**Thông tin còn thiếu:** Ngày hỏi thực tế; các ngày bắt đầu chi tiết nếu bài toán cần tính đủ thời gian công tác.

**Bạn duyệt:** Đồng ý đặt tính tới nay tại 09/04/2026 theo metadata, đồng thời giữ các năm 2015/2016/2022 làm lịch sử?

- [ ] A — Đồng ý quy ước as-of.
- [ ] B — Giữ chưa xác định.
- [ ] C — Sửa: …

## 5. Tiền sử dụng đất khi xin chuyển thêm 200 m² — 87484

Nguồn: [Tiền sử dụng đất khi xin chuyển thêm 200 m²](https://chinhsachonline.chinhphu.vn/can-cu-tinh-tien-su-dung-dat-khi-chuyen-muc-dich-sang-dat-o-87484.htm).

**Câu hỏi trong dữ liệu:**

Thửa đất của tôi có tổng diện tích 667 m², trong đó đã có 300 m² đất ở và 367 m² đất trồng cây lâu năm. Nay, tôi xin chuyển thêm 200 m² đất trồng cây lâu năm sang đất ở, trong khi hạn mức giao đất ở tại địa phương là 200 m². Theo tôi tham khảo quy định tại Nghị quyết số 254/2025/QH15 của Quốc hội và Nghị định số 50/2026/NĐ-CP của Chính phủ khi chuyển mục đích sử dụng đất thì đối với thửa đất có vườn, ao trong cùng thửa đất có đất ở, khi được phép chuyển sang đất ở thì tiền sử dụng đất được tính theo tỷ lệ (30%, 50%...) căn cứ hạn mức giao đất ở tại địa phương. Tôi xin hỏi, khi tính tiền sử dụng đất đối với 200 m² chuyển mục đích, toàn bộ diện tích này có được tính trong hạn mức (áp dụng mức 30%) hay phải trừ đi 300 m² đất ở đã được công nhận trước đó để xác định phần diện tích còn trong hạn mức?

**Đang hỏi gì:** Hỏi cách xác định phần diện tích trong hạn mức khi đang xin chuyển mục đích sử dụng đất.

**Chi tiết làm căn cứ:** `Nay, tôi xin chuyển thêm 200 m²`.

**Các mốc và vai trò:**

- Nay: Đang xin chuyển mục đích; chưa có ngày cụ thể.
- 2025, 2026: Năm trong số hiệu văn bản viện dẫn; không chứng minh ngày thực hiện thủ tục.

**Ngày metadata đang lưu:** `2026-04-15T16:56:28+07:00`; khớp JSON-LD `datePublished` khi kiểm tra.

**Thời gian trang đang hiển thị:** `07:01 16/04/2026`.

**Mốc đề xuất cho nhiệm vụ as-of:** `2026-04-15` — giả định chờ duyệt.

**Ngày sự kiện thực tế:** chưa xác định từ câu hỏi.

**Lý do:** Từ Nay hỗ trợ nhu cầu hỏi hiện tại. Tra cứu as-of ngày metadata là phương án benchmark có điều kiện; câu hỏi chưa cho ngày quyết định/hồ sơ để xác định thời điểm pháp lý của tình huống cụ thể.

**Thông tin còn thiếu:** Ngày nộp hồ sơ/quyết định hoặc thời điểm cụ thể mà người hỏi muốn xét.

**Bạn duyệt:** Chấp nhận tra cứu as-of 15/04/2026, hay giữ chưa xác định cho hồ sơ cụ thể?

- [ ] A — Đồng ý quy ước as-of.
- [ ] B — Giữ chưa xác định.
- [ ] C — Sửa: …

## Phạm vi file làm việc

- proposals.jsonl: đề xuất có cấu trúc; user_review đang null.
- query_snapshot.jsonl: đúng 5 câu gốc lấy từ pilot_v0_1.
- source_checks.jsonl: URL, hash HTML đã đọc và các trường thời gian quan sát được.
- manifest.json: nguồn, hash artifact và kết quả kiểm tra dữ liệu gốc giữ nguyên.
- Không file nào trong các gói pilot/silver đã khóa được sửa trong lượt chuẩn bị này.
- Sửa ô Markdown không tự cập nhật JSONL; phản hồi qua chat sẽ được ghi vào bản quyết định làm việc ở bước tiếp theo.
