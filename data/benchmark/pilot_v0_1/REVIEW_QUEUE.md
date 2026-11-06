# Phân tích lỗi và điều phối kiểm định pilot TARViLeg

Đây là kết quả kiểm tra dữ liệu tự động, chưa phải gold hay kết luận áp dụng pháp luật.

**Có nhãn máy: không đưa file này cho người chấm trước lượt chấm độc lập. Dùng REVIEW_BLIND.md cho lượt đó.**

Quyết định chính thức ghi vào `review_queries.jsonl` và `review_pairs.jsonl`; file MD này chỉ để đọc.

## Ưu tiên: nhãn liên quan nhưng cần kiểm tra thời gian

Ngày dưới đây vẫn là ngày từ nguồn, chưa được thẩm định là thời điểm đích.

| Query | Chunk | Nhãn máy | Chẩn đoán khoảng ngày |
|---|---|---:|---|
| 85231 | `tt_6bc37e853410d237d7c75fd9f320d540_qdinh_sec2_a23_c2_pc` | 2 | expired |
| 87484 | `nd_1cf2e72da88b7b7b3811bbff656652c0_ch2_sec1_a5_c2_pa` | 1 | expired |
| 88122 | `nd_42c327264be29d4388ee48278090efde_a1_c1_pa` | 2 | unknown |
| 88122 | `nd_42c327264be29d4388ee48278090efde_a1_c1_pb` | 2 | unknown |
| 88179 | `nd_6ee6c4e128ba8acfd6f9dd1826b49b04_ch4_sec1_a18_c4` | 2 | unknown |
| 89524 | `nd_1d5c2f800ebe7c31855c24b447c124e3_ch2_a6_c4` | 2 | expired |
| 89737 | `nd_1be1d3585339395d7ec7cd2ae567050b_ch2_a4_c1` | 2 | expired |
| 89737 | `nd_1be1d3585339395d7ec7cd2ae567050b_ch2_a5_c2_pa` | 2 | expired |
| 89937 | `luat_5a0106854919f861e9d637c3615f5a5f_ch2_sec5_a48_c2` | 1 | expired |
| 89937 | `nd_1cf2e72da88b7b7b3811bbff656652c0_ch2_sec1_a5_c2_pa` | 1 | expired |
| 90033 | `luat_5a0106854919f861e9d637c3615f5a5f_ch2_sec5_a47_c2_p` | 1 | expired |
| 90033 | `luat_5a0106854919f861e9d637c3615f5a5f_ch2_sec5_a48_c2` | 1 | expired |
| 90643 | `nd_1eec6ca92a05d8c23aa35a888d8a44ef_ch2_a5_c2_pd` | 2 | unknown |
| 90643 | `tt_5c4a9376dad43085dfde8eb8f0b661e4_ch1_a1_c1_pc` | 2 | expired |
| 90776 | `nd_6ee6c4e128ba8acfd6f9dd1826b49b04_ch4_sec1_a16_c1_pc` | 1 | unknown |
| 91219 | `nd_1d5c2f800ebe7c31855c24b447c124e3_ch3_a13_c1_pa` | 2 | expired |
| 91219 | `nq_8cb6d0a6f8784fabbbf221108823e1b4_a6_c2` | 1 | expired |

## Nhãn liên quan cần kiểm tra ở cấp quy định

Nhóm này có cờ hiệu lực một phần/đình chỉ; tương thích khoảng ngày cấp văn bản chưa xác nhận hiệu lực của đoạn.

| Query | Chunk | Nhãn máy | Cờ cần xem |
|---|---|---:|---|
| 85366 | `tt_5fe4a865eb4398e12ffc965f1873d769_ch1_a1_c2` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88122 | `luat_89486eaa1245cd8945d89d6ab1bf15d8_ch1_a5_c1` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88122 | `luat_89486eaa1245cd8945d89d6ab1bf15d8_ch2_a9_c2_pd` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88122 | `luat_89486eaa1245cd8945d89d6ab1bf15d8_ch2_a9_c5` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88155 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c1` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88155 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c2` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88155 | `nd_59399a5b3f2ee2f440cf4a10f69a7cb1_ch2_sec1_a5_ph` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88155 | `nd_59399a5b3f2ee2f440cf4a10f69a7cb1_ch2_sec1_a5_pi` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88528 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec5_a25_c1_pb` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88528 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec5_a26_c1` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88528 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec5_a26_c3` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 88528 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec5_a26_c4` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89649 | `tt_1d45c4f9bdb8e17929fbcc423544cb9e_a2_c3` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89649 | `tt_1d45c4f9bdb8e17929fbcc423544cb9e_a2_c4` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89649 | `tt_1d45c4f9bdb8e17929fbcc423544cb9e_a3_c4` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89649 | `tt_1d45c4f9bdb8e17929fbcc423544cb9e_a4_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89649 | `tt_294b47f4bc7fde9412de45a30734a8f0_ch1_a1_c1` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89649 | `tt_294b47f4bc7fde9412de45a30734a8f0_ch1_a1_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89737 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c1` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89737 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89737 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c5` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 89937 | `qd_6db20d590fadeb7e1e80491d275b0dcc_ch2_a11_c2_pa` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 90022 | `tt_3f49c979821b67a1a09c558d7ada8b06_qdinh_ch3_a10_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 90643 | `nd_8086f106d38776d22b03b992e0db3176_ch2_sec1_a11_c3` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 90643 | `nd_8086f106d38776d22b03b992e0db3176_ch3_sec1_a28_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 90643 | `nd_8086f106d38776d22b03b992e0db3176_ch4_a32_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 91094 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c5` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 91094 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec4_a19_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 91094 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec4_a20_c1_pb` | 1 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 91094 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec4_a22_c2` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |
| 91094 | `nd_53bacbc407f094cbfbd001e50c0e5ede_ch2_sec4_a22_c4` | 2 | partial_validity_requires_provision_review, open_end_assumption_unverified |

## Khoảng metadata không dương, gồm cả nhãn 0

| Query | Chunk | Bắt đầu | Kết thúc |
|---|---|---|---|
| 89937 | `qd_25b598b34b0de222de7f96b3a36ee14e_a3_c5_pe` | 2006-08-15 | 2006-08-15 |
| 90504 | `qd_25b598b34b0de222de7f96b3a36ee14e_a3_c3_pe` | 2006-08-15 | 2006-08-15 |
| 90504 | `qd_25b598b34b0de222de7f96b3a36ee14e_a3_c4_pb` | 2006-08-15 | 2006-08-15 |
| 91094 | `qd_25b598b34b0de222de7f96b3a36ee14e_a3_c4_pb` | 2006-08-15 | 2006-08-15 |

Tổng số cặp nhãn liên quan có ít nhất một cảnh báo hoặc giả định thời gian: 126. Các nhóm có thể chồng lấp; không cộng số nhóm thành tổng.
Mọi câu và cặp đều chờ kiểm định; các bảng trên chỉ giúp điều phối ưu tiên.


## Toàn bộ câu hỏi cần xác định thời điểm

### Câu 84901

Chủ đầu tư là một công ty Việt Nam tổ chức mời thầu gói thầu cung cấp dịch vụ nổ mìn phục vụ hoạt động tìm kiếm, thăm dò, khai thác dầu khí tại thềm lục địa Việt Nam. Hồ sơ mời thầu yêu cầu nhà thầu phải được pháp luật cho phép tham gia chào thầu và cung cấp dịch vụ nổ mìn. Gói thầu được gửi đến một số nhà thầu trong và ngoài nước. Đến thời hạn đóng thầu, có cả nhà thầu trong nước và pháp nhân nước ngoài nộp hồ sơ dự thầu. Sau khi đánh giá hồ sơ pháp lý, chủ đầu tư xác định nhà thầu nước ngoài đủ tư cách tham gia và tiến hành mở hồ sơ tài chính của nhà thầu này. Theo quy định của Luật Đầu tư số 61/2020/QH14 và Nghị định số 31/2021/NĐ-CP, dịch vụ nổ mìn là ngành nghề hạn chế tiếp cận thị trường đối với nhà đầu tư nước ngoài. Đồng thời, theo Luật số 42/2024/QH15 về quản lý, sử dụng vũ khí, vật liệu nổ và công cụ hỗ trợ, đây là ngành nghề kinh doanh có điều kiện. Tôi xin hỏi, pháp nhân nước ngoài có đủ tư cách hợp lệ để tham gia và chào thầu cung cấp dịch vụ nổ mìn trong trường hợp này không? Chủ đầu tư có thể căn cứ Luật Dầu khí để xác định nhà thầu nước ngoài đủ tư cách tham gia hay không? Việc hồ sơ mời thầu không viện dẫn Nghị định số 31/2021/NĐ-CP có phải là căn cứ để chủ đầu tư công nhận tư cách hợp lệ của nhà thầu nước ngoài không? Trường hợp nhà thầu nước ngoài cam kết sẽ chuyển giao toàn bộ hoặc thuê thầu phụ trong nước thực hiện dịch vụ nổ mìn thì có được xem là đáp ứng điều kiện pháp lý hay không? Nếu nhà thầu nước ngoài không đủ tư cách hợp lệ nhưng chủ đầu tư đã mở hồ sơ tài chính thì chủ đầu tư phải xử lý tình huống này như thế nào theo quy định pháp luật đấu thầu?

- Ngày đăng: `2026-03-23T14:38:11+07:00`.
- Ngày đích trong nguồn: `2026-03-23`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `61/2020`: à thầu này. Theo quy định của Luật Đầu tư số 61/2020/QH14 và Nghị định số 31/2021/NĐ-CP, dịch vụ nổ mìn là ngành nghề
  - Chuỗi thời gian `31/2021`:  Luật Đầu tư số 61/2020/QH14 và Nghị định số 31/2021/NĐ-CP, dịch vụ nổ mìn là ngành nghề hạn chế tiếp cận thị trường 
  - Chuỗi thời gian `42/2024`: à đầu tư nước ngoài. Đồng thời, theo Luật số 42/2024/QH15 về quản lý, sử dụng vũ khí, vật liệu nổ và công cụ hỗ trợ, 
  - Chuỗi thời gian `31/2021`: c hồ sơ mời thầu không viện dẫn Nghị định số 31/2021/NĐ-CP có phải là căn cứ để chủ đầu tư công nhận tư cách hợp lệ c

### Câu 85203

Tôi là Bảo vệ viên bảo vệ thực vật hạng III, mã số V.03.01.02. Ở cấp huyện, tôi được hưởng phụ cấp đặc thù 15%. Thực hiện chính quyền 2 cấp, tôi về xã làm ở Trung tâm Dịch vụ tổng hợp, vẫn làm chuyên môn như trước. Xin hỏi, tôi có được hưởng tiếp phụ cấp đặc thù 15% không?

- Ngày đăng: `2026-04-04T12:45:48+07:00`.
- Ngày đích trong nguồn: `2026-04-04`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 85231

Tôi tốt nghiệp Học viện Tài chính, ngành Tài chính - Ngân hàng, chuyên ngành Ngân hàng. Theo hướng dẫn của Bộ Tài chính, một số ngành như Tài chính - Ngân hàng được xem là có liên quan đến lĩnh vực kế toán. Xin hỏi, với bằng cấp nêu trên, tôi có được xác định là đáp ứng tiêu chuẩn “có trình độ chuyên môn, nghiệp vụ về kế toán” theo quy định của pháp luật hiện hành hay không? Đối với quy định về người có trình độ chuyên môn, nghiệp vụ về kế toán, cá nhân chỉ cần đáp ứng một trong các tiêu chí được liệt kê (về bằng cấp, chứng chỉ) hay phải đồng thời đáp ứng tất cả các điều kiện này?

- Ngày đăng: `2026-04-06T10:56:07+07:00`.
- Ngày đích trong nguồn: `2026-04-06`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 85366

Tôi được tuyển dụng viên chức, mã số 15a202 năm 2015. Năm 2016, tôi chuyển sang chức danh Giáo viên THCS hạng III (mã số V.07.04.12). Năm 2022, tôi chuyển sang Giáo viên THCS hạng III (mã số V.07.04.32). Xin hỏi, tính tới nay tôi có đủ điều kiện để xét thăng hạng lên Giáo viên THCS hạng II không?

- Ngày đăng: `2026-04-09T16:47:03+07:00`.
- Ngày đích trong nguồn: `2026-04-09`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2015`:  được tuyển dụng viên chức, mã số 15a202 năm 2015. Năm 2016, tôi chuyển sang chức danh Giáo viên THCS hạng III (mã
  - Chuỗi thời gian `2016`: n dụng viên chức, mã số 15a202 năm 2015. Năm 2016, tôi chuyển sang chức danh Giáo viên THCS hạng III (mã số V.07.0
  - Chuỗi thời gian `2022`: o viên THCS hạng III (mã số V.07.04.12). Năm 2022, tôi chuyển sang Giáo viên THCS hạng III (mã số V.07.04.32). Xin

### Câu 87484

Thửa đất của tôi có tổng diện tích 667 m², trong đó đã có 300 m² đất ở và 367 m² đất trồng cây lâu năm. Nay, tôi xin chuyển thêm 200 m² đất trồng cây lâu năm sang đất ở, trong khi hạn mức giao đất ở tại địa phương là 200 m². Theo tôi tham khảo quy định tại Nghị quyết số 254/2025/QH15 của Quốc hội và Nghị định số 50/2026/NĐ-CP của Chính phủ khi chuyển mục đích sử dụng đất thì đối với thửa đất có vườn, ao trong cùng thửa đất có đất ở, khi được phép chuyển sang đất ở thì tiền sử dụng đất được tính theo tỷ lệ (30%, 50%...) căn cứ hạn mức giao đất ở tại địa phương. Tôi xin hỏi, khi tính tiền sử dụng đất đối với 200 m² chuyển mục đích, toàn bộ diện tích này có được tính trong hạn mức (áp dụng mức 30%) hay phải trừ đi 300 m² đất ở đã được công nhận trước đó để xác định phần diện tích còn trong hạn mức?

- Ngày đăng: `2026-04-15T16:56:28+07:00`.
- Ngày đích trong nguồn: `2026-04-15`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2025`: tôi tham khảo quy định tại Nghị quyết số 254/2025/QH15 của Quốc hội và Nghị định số 50/2026/NĐ-CP của Chính phủ kh
  - Chuỗi thời gian `50/2026`: ố 254/2025/QH15 của Quốc hội và Nghị định số 50/2026/NĐ-CP của Chính phủ khi chuyển mục đích sử dụng đất thì đối với 

### Câu 87575

Tôi xin hỏi, quy định về “trọng số” trong tổ hợp xét tuyển đại học được hiểu như thế nào?

- Ngày đăng: `2026-04-18T20:34:43+07:00`.
- Ngày đích trong nguồn: `2026-04-18`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 88055

Tôi xin hỏi, năm 2026, ngành Giáo dục Mầm non có xét tuyển bằng học bạ hay không? Nếu có, thí sinh có thể đăng ký xét tuyển theo tổ hợp gồm 2 môn học bạ kết hợp với 1 môn thi năng khiếu không?

- Ngày đăng: `2026-05-09T17:37:11+07:00`.
- Ngày đích trong nguồn: `2026-05-09`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2026`: Tôi xin hỏi, năm 2026, ngành Giáo dục Mầm non có xét tuyển bằng học bạ hay không? Nếu 

### Câu 88122

Công ty tôi có ngành nghề chính là bán buôn gỗ cây, gỗ chế biến có nguồn gốc hợp pháp. Công ty mua gỗ thô từ các chủ rừng, sau đó xử lý cắt tạo thành sản phẩm kích thước theo yêu cầu của khách hàng. Xin hỏi, sản phẩm công ty của tôi sản xuất có thuộc đối tượng sản phẩm khác từ gỗ áp dụng thuế suất 10% không, hay sản phẩm thuộc đối tượng sơ chế thông thường và không chịu thuế?

- Ngày đăng: `2026-05-12T17:19:51+07:00`.
- Ngày đích trong nguồn: `2026-05-12`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 88155

Khoảng những năm 70 gia đình tôi có một mảnh đất (giáp tỉnh lộ 419 hiện nay). UBND xã đã vận động gia đình tôi đổi đất và mảnh đất được cấp cho gia đình bà Th (gia đình có công với cách mạng), còn xã cấp cho gia đình tôi mảnh đất ở trong xóm. Quá trình đổi đất đã diễn ra từ rất lâu và gia đình tôi cũng không còn lưu giữ bất kỳ giấy tờ gì thể hiện việc đổi đất này. Sự việc được hàng xóm xung quanh và các bậc cao niên trong xóm hiện nay còn sống biết và có thể làm chứng. Phần đất do UBND xã cấp đổi được gia đình tôi sử dụng vào việc làm nhà ở, làm vườn trồng cây hằng năm và lâu năm. Đất sử dụng ổn định, không có tranh chấp. Xin hỏi, gia đình tôi có đủ điều kiện để cấp Giấy chứng nhận lần đầu không? Nếu đủ thì thuộc điều khoản nào của Luật Đất đai 2024?

- Ngày đăng: `2026-05-13T17:18:31+07:00`.
- Ngày đích trong nguồn: `2026-05-13`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2024`: đủ thì thuộc điều khoản nào của Luật Đất đai 2024?

### Câu 88179

Tôi xin hỏi, học sinh cấp THPT thường trú ở xã đặc biệt khó khăn vùng bãi ngang nhưng học ở xã thuận lợi thì có được hưởng chính sách hỗ trợ chi phí học tập theo Nghị định số 238/2025/NĐ-CP không?

- Ngày đăng: `2026-05-14T12:49:38+07:00`.
- Ngày đích trong nguồn: `2026-05-14`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2025`: hỗ trợ chi phí học tập theo Nghị định số 238/2025/NĐ-CP không?

### Câu 88224

Phụ lục hợp đồng lao động có thỏa thuận bổ sung, thưởng hiệu quả công việc, căn cứ vào chỉ tiêu được giao và đánh giá KPI hằng tháng; mức tiền làm cơ sở để xét thưởng hiệu quả công việc: 3.060.000 đồng/tháng. Tôi xin hỏi, số tiền này có phải đóng BHXH không?

- Ngày đăng: `2026-05-15T22:27:12+07:00`.
- Ngày đích trong nguồn: `2026-05-15`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 88528

Gia đình tôi đang sử dụng hợp pháp một thửa đất ở nhưng không đăng ký hộ khẩu/cư trú tại địa chỉ này. Khi Nhà nước thu hồi toàn bộ diện tích đất để thực hiện dự án khu dân cư đô thị, gia đình tôi được bồi thường bằng đất tái định cư theo quy định tại khoản 4 Điều 111 Luật Đất đai và đã có quyết định giao đất tái định cư. Tuy nhiên, số tiền bồi thường về đất ở thấp hơn tiền sử dụng đất phải nộp đối với lô đất tái định cư được giao. Gia đình tôi có nhu cầu ghi nợ phần chênh lệch tiền sử dụng đất. Tôi xin hỏi, việc không có hộ khẩu/cư trú tại nơi có đất bị thu hồi có ảnh hưởng đến quyền được ghi nợ hay không?

- Ngày đăng: `2026-05-28T09:18:12+07:00`.
- Ngày đích trong nguồn: `2026-05-28`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 88638

Tôi ký hợp đồng lao động vị trí lái xe theo Nghị định số 111/2022/NĐ-CP từ tháng 01/2026. Tôi xin hỏi, lái xe có được áp dụng hệ số lương nhóm ngạch nhân viên theo bảng lương thừa hành, phục vụ áp dụng chung cho cơ quan Nhà nước và đơn vị sự nghiệp theo Nghị định số 204/2004/NĐ-CP không (cụ thể bắt đầu từ ngạch lương là 2,05/mức lương cơ sở/tháng + phụ cấp)? Và có phù hợp với vị trí việc làm lái xe bố trí không là công chức theo Nghị định số 361/2025/NĐ-CP không? Lái xe có được áp dụng lương theo thoả thuận cụ thể là 1,5/mức lương tối thiểu vùng/tháng + phụ cấp để phù hợp với định hướng tiến tới bãi bỏ mức lương cơ sở và áp dụng mức lương theo vị trí việc làm hằng năm tăng từ 6-7% lương không? Theo quy định hiện hành thì trường hợp nào áp dụng phù hợp, đúng quy định nhất đối với đối với lái xe ký hợp đồng lao động theo Nghị định số 111/2022/NĐ-CP hiện nay?

- Ngày đăng: `2026-06-01T22:26:12+07:00`.
- Ngày đích trong nguồn: `2026-06-01`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2022`: lao động vị trí lái xe theo Nghị định số 111/2022/NĐ-CP từ tháng 01/2026. Tôi xin hỏi, lái xe có được áp dụng hệ s
  - Chuỗi thời gian `tháng 01/2026`: í lái xe theo Nghị định số 111/2022/NĐ-CP từ tháng 01/2026. Tôi xin hỏi, lái xe có được áp dụng hệ số lương nhóm ngạch nhân
  - Chuỗi thời gian `2004`: ớc và đơn vị sự nghiệp theo Nghị định số 204/2004/NĐ-CP không (cụ thể bắt đầu từ ngạch lương là 2,05/mức lương cơ 
  - Chuỗi thời gian `2025`: trí không là công chức theo Nghị định số 361/2025/NĐ-CP không? Lái xe có được áp dụng lương theo thoả thuận cụ thể
  - Chuỗi thời gian `2022`: e ký hợp đồng lao động theo Nghị định số 111/2022/NĐ-CP hiện nay?

### Câu 89020

Tôi là chủ hộ kinh doanh tạp hóa, doanh thu khoảng 500 triệu đồng/năm, nộp thuế theo phương pháp kê khai (06 tháng 01 lần). Xin hỏi, tôi có phải đóng BHXH bắt buộc không?

- Ngày đăng: `2026-06-15T14:20:32+07:00`.
- Ngày đích trong nguồn: `2026-06-15`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 89214

Tôi nộp hồ sơ xin chuyển mục đích sử dụng đất và được cán bộ Phòng Kinh tế xã cho biết, hiện chưa biết sẽ xác định hạn mức giao đất tại địa phương là hạn mức giao đất tối thiểu hay hạn mức tối đa (theo Quyết định số 61/2024/QĐ-UBND) để thực hiện việc giảm tiền sử dụng đất. Tôi xin hỏi, vậy hạn mức giao đất ở được xác định như thế nào?

- Ngày đăng: `2026-06-22T09:34:57+07:00`.
- Ngày đích trong nguồn: `2026-06-22`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `61/2024`: thiểu hay hạn mức tối đa (theo Quyết định số 61/2024/QĐ-UBND) để thực hiện việc giảm tiền sử dụng đất. Tôi xin hỏi, v

### Câu 89524

Điều 46 Luật BHXH 2024 quy định, thời gian nghỉ dưỡng sức, phục hồi sức khỏe tối đa đối với người lao động sức khỏe chưa phục hồi sau thời gian ốm đau do phẫu thuật là 07 ngày. Tôi xin hỏi, vậy trường hợp nào được xác định là có phẫu thuật, trong quá trình người lao động điều trị bệnh mà trong năm có phẫu thuật (từ ngày 01/10 đến 31/12) hay người lao động phải phẫu thuật tại thời điểm nghỉ ốm đủ 30 ngày? Ví dụ 1: Tháng 01/2026, người lao động A nghỉ ốm đau 20 ngày do phải phẫu thuật viêm ruột thừa. Tháng 02/2026, đi tái khám viêm ruột thừa được cho nghỉ thêm 10 ngày. Người lao động đã nghỉ đủ 30 ngày nên công ty xét dưỡng sức cho người lao động. Ví dụ 2: Tháng 02/2026, người lao động B nghỉ ốm đau 25 ngày do bị tai nạn phải phẫu thuật. Tháng 3/2026, người lao động bị tăng huyết áp, đi khám được nghỉ ngoại trú 05 ngày. Người lao động đã nghỉ đủ 30 ngày nên công ty xét dưỡng sức cho người lao động. Vậy, người lao động A và B có được nghỉ dưỡng sức 07 ngày không?

- Ngày đăng: `2026-07-02T12:16:23+07:00`.
- Ngày đích trong nguồn: `2026-07-02`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2024`: Điều 46 Luật BHXH 2024 quy định, thời gian nghỉ dưỡng sức, phục hồi sức khỏe tối đa đối
  - Chuỗi thời gian `Tháng 01/2026`: t tại thời điểm nghỉ ốm đủ 30 ngày? Ví dụ 1: Tháng 01/2026, người lao động A nghỉ ốm đau 20 ngày do phải phẫu thuật viêm ru
  - Chuỗi thời gian `Tháng 02/2026`: u 20 ngày do phải phẫu thuật viêm ruột thừa. Tháng 02/2026, đi tái khám viêm ruột thừa được cho nghỉ thêm 10 ngày. Người la
  - Chuỗi thời gian `Tháng 02/2026`: y xét dưỡng sức cho người lao động. Ví dụ 2: Tháng 02/2026, người lao động B nghỉ ốm đau 25 ngày do bị tai nạn phải phẫu th
  - Chuỗi thời gian `Tháng 3/2026`: m đau 25 ngày do bị tai nạn phải phẫu thuật. Tháng 3/2026, người lao động bị tăng huyết áp, đi khám được nghỉ ngoại trú 05

### Câu 89649

Tôi xin hỏi, sau khi Thông tư số 13/2024/TT-BGDĐT có hiệu lực, trường hợp giáo viên xét thăng hạng chức danh nghề nghiệp Giáo viên THCS hạng II (V.07.04.31), nếu đã có bằng thạc sĩ thì cần có thời gian giữ chức danh nghề nghiệp Giáo viên THCS hạng III bao nhiêu năm?

- Ngày đăng: `2026-07-06T17:37:47+07:00`.
- Ngày đích trong nguồn: `2026-07-06`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `13/2024`: Tôi xin hỏi, sau khi Thông tư số 13/2024/TT-BGDĐT có hiệu lực, trường hợp giáo viên xét thăng hạng chức d

### Câu 89671

Tôi được tuyển dụng viên chức năm 2010, bổ nhiệm ngạch Giáo viên tiểu học chính, mã số 15a.204 vào tháng 11/2011. Tháng 12/2016, tôi được UBND quận bổ nhiệm chức danh nghề nghiệp Giáo viên tiểu học hạng III, mã số V.07.03.08. Tháng 9/2023, tôi được UBND quận bổ nhiệm vào chức danh nghề nghiệp Giáo viên tiểu học hạng III, mã số V.07.03.29 (thời điểm này tôi đủ điều kiện chức danh Giáo viên tiểu học hạng II nhưng chỉ được chuyển sang hạng III mới). Tôi đã có đủ điều kiện xét chuyển chức danh Giáo viên tiểu học hạng II theo Thông tư số 08/2023-BGDĐT. Xin hỏi, nếu nộp hồ sơ xét chuyển chức danh nghề nghiệp thì thời gian giữ chức danh nghề nghiệp sẽ được tính từ thời điểm nào?

- Ngày đăng: `2026-07-07T09:37:39+07:00`.
- Ngày đích trong nguồn: `2026-07-07`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2010`: Tôi được tuyển dụng viên chức năm 2010, bổ nhiệm ngạch Giáo viên tiểu học chính, mã số 15a.204 vào thán
  - Chuỗi thời gian `tháng 11/2011`:  Giáo viên tiểu học chính, mã số 15a.204 vào tháng 11/2011. Tháng 12/2016, tôi được UBND quận bổ nhiệm chức danh nghề nghiệ
  - Chuỗi thời gian `Tháng 12/2016`:  học chính, mã số 15a.204 vào tháng 11/2011. Tháng 12/2016, tôi được UBND quận bổ nhiệm chức danh nghề nghiệp Giáo viên tiể
  - Chuỗi thời gian `Tháng 9/2023`: áo viên tiểu học hạng III, mã số V.07.03.08. Tháng 9/2023, tôi được UBND quận bổ nhiệm vào chức danh nghề nghiệp Giáo viên
  - Chuỗi thời gian `08/2023`:  Giáo viên tiểu học hạng II theo Thông tư số 08/2023-BGDĐT. Xin hỏi, nếu nộp hồ sơ xét chuyển chức danh nghề nghiệp t

### Câu 89737

Gia đình tôi có 1 thửa đất ao sử dụng lâu dài, không có tranh chấp, được UBND cấp huyện cấp Giấy chứng nhận quyền sử dụng đất nuôi trồng thủy sản năm 2007. Năm 2004, gia đình tôi bắt đầu san lấp, cải tạo và xây nhà ở kiên cố trên đất này, không bị cơ quan nào xử lý về vi phạm hành chính, không có tranh chấp gì xung quanh mảnh đất này và nhà tôi đang ở. Tôi xin hỏi, chính quyền ra thông báo thu hồi đất vì mục đích phát triển kinh tế thì gia đình tôi có được bồi thường đất ở và nhà ở không?

- Ngày đăng: `2026-07-09T08:36:35+07:00`.
- Ngày đích trong nguồn: `2026-07-09`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2007`: ận quyền sử dụng đất nuôi trồng thủy sản năm 2007. Năm 2004, gia đình tôi bắt đầu san lấp, cải tạo và xây nhà ở ki
  - Chuỗi thời gian `2004`: ử dụng đất nuôi trồng thủy sản năm 2007. Năm 2004, gia đình tôi bắt đầu san lấp, cải tạo và xây nhà ở kiên cố trên

### Câu 89937

Năm 1988, bố mẹ tôi được ông bà nội cho thửa đất diện tích 1.757 m2 và đã xây dựng nhà ở ổn định tại đây. Đến tháng 11/1998, theo quy định tại Nghị định số 60/CP, bố mẹ tôi được cấp 02 giấy chứng nhận (GCN) riêng biệt trên cùng một khu đất: GCN thứ nhất: Quyền sở hữu nhà ở và quyền sử dụng đất ở đối với thửa đất số 1111 (diện tích 100 m2 đất ở và nhà cấp 4). GCN thứ hai: Quyền sử dụng đất đối với thửa đất số 1112 (diện tích 1.657 m2 đất trồng cây lâu năm). Đáng chú ý, trên sơ đồ của thửa đất này có thể hiện vị trí của thửa 1111 và có ghi chú chữ "Thổ cư". Đến năm 2004, bố mẹ tặng cho tôi 184 m2 đất (tách ra từ thửa đất trồng cây lâu năm số 1112 nêu trên). Thửa đất mới này được UBND quận cấp GCN ngày 28/12/2004, ký hiệu thửa số 183, tờ bản đồ số 65. Hiện nay, tôi có nhu cầu chuyển mục đích sử dụng đất từ đất trồng cây lâu năm sang đất ở đối với thửa đất số 183 này. Tôi xin hỏi, trường hợp của tôi có thuộc đối tượng được giảm tiền chuyển mục đích sử dụng đất theo quy định tại điểm c khoản 2 Điều 10 Nghị quyết số 254/2025/QH15 và Nghị định số 50/2026/NĐ-CP hay không?

- Ngày đăng: `2026-07-15T15:15:04+07:00`.
- Ngày đích trong nguồn: `2026-07-15`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `1988`: Năm 1988, bố mẹ tôi được ông bà nội cho thửa đất diện tích 1.757 m2 và đã
  - Chuỗi thời gian `tháng 11/1998`: m2 và đã xây dựng nhà ở ổn định tại đây. Đến tháng 11/1998, theo quy định tại Nghị định số 60/CP, bố mẹ tôi được cấp 02 giấ
  - Chuỗi thời gian `2004`: hửa 1111 và có ghi chú chữ "Thổ cư". Đến năm 2004, bố mẹ tặng cho tôi 184 m2 đất (tách ra từ thửa đất trồng cây lâ
  - Chuỗi thời gian `28/12/2004`: Thửa đất mới này được UBND quận cấp GCN ngày 28/12/2004, ký hiệu thửa số 183, tờ bản đồ số 65. Hiện nay, tôi có nhu cầu 
  - Chuỗi thời gian `2025`: tại điểm c khoản 2 Điều 10 Nghị quyết số 254/2025/QH15 và Nghị định số 50/2026/NĐ-CP hay không?
  - Chuỗi thời gian `50/2026`:  Nghị quyết số 254/2025/QH15 và Nghị định số 50/2026/NĐ-CP hay không?

### Câu 90022

Tôi có chứng chỉ hành nghề năm 2023, chuyên môn là bác sĩ đa khoa, bác sĩ nội trú chuyên ngành nội tiết. Phạm vi hoạt động chuyên môn là khám bệnh, chữa bệnh chuyên khoa nội tiết. Xin hỏi, tôi muốn ký thêm các chuyên khoa khác có được không? Có được kê toa tim mạch, thận, tiêu hoá kèm bệnh lý nội tiết không? Nếu không được thì tôi cần bổ sung những gì?

- Ngày đăng: `2026-07-17T12:51:42+07:00`.
- Ngày đích trong nguồn: `2026-07-17`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2023`: Tôi có chứng chỉ hành nghề năm 2023, chuyên môn là bác sĩ đa khoa, bác sĩ nội trú chuyên ngành nội t

### Câu 90033

Gia đình tôi khai hoang, sử dụng ổn định và xây dựng nhà ở trên thửa đất từ năm 1996 đến nay, không có tranh chấp. Năm 2003, Nhà nước cấp Giấy chứng nhận quyền sử dụng đất với diện tích 200 m² đất ở theo hạn mức. Trên Giấy chứng nhận có ghi chú phần diện tích còn lại là “đất trống cùng thửa”. Qua các giai đoạn đo đạc, lập bản đồ và cơ sở dữ liệu địa chính, thửa đất được thể hiện như sau: Theo bản đồ 64/CP đã được duyệt, thửa đất thuộc loại đất hoang đồi; theo bản đồ 60/CP (chưa được duyệt), diện tích gia đình tôi quản lý, sử dụng khoảng 2.500 m²; theo cơ sở dữ liệu địa chính được duyệt năm 2013, diện tích sử dụng thể hiện khoảng 3.500 m². Hiện nay, theo quy hoạch phân khu chi tiết, khoảng 2.500 m² phù hợp quy hoạch đất ở; phần diện tích còn lại quy hoạch đất lâm nghiệp và đất giáo dục. Nay gia đình tôi có nhu cầu đăng ký, cấp Giấy chứng nhận đối với phần diện tích đất trồng cây lâu năm tăng thêm so với Giấy chứng nhận đã cấp trước đây. Tôi xin hỏi, diện tích đất trồng cây lâu năm tăng thêm nêu trên được thực hiện theo thủ tục cấp đổi, xác định tăng diện tích trên Giấy chứng nhận đã cấp; hay phải tách thửa và cấp Giấy chứng nhận mới riêng biệt? Trường hợp sử dụng đất ổn định từ năm 1996 đến nay, đã được thể hiện qua các thời kỳ bản đồ và cơ sở dữ liệu địa chính, thì khi đăng ký cấp Giấy chứng nhận phần diện tích tăng thêm có bị xử phạt vi phạm hành chính hay không? Phần diện tích đất trồng cây lâu năm nêu trên có được xác định là đất vườn cùng thửa đất ở, có nguồn gốc sử dụng ổn định cùng khuôn viên nhà ở hay không?

- Ngày đăng: `2026-07-17T17:02:58+07:00`.
- Ngày đích trong nguồn: `2026-07-17`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `1996`:  định và xây dựng nhà ở trên thửa đất từ năm 1996 đến nay, không có tranh chấp. Năm 2003, Nhà nước cấp Giấy chứng 
  - Chuỗi thời gian `2003`: ừ năm 1996 đến nay, không có tranh chấp. Năm 2003, Nhà nước cấp Giấy chứng nhận quyền sử dụng đất với diện tích 20
  - Chuỗi thời gian `2013`:  theo cơ sở dữ liệu địa chính được duyệt năm 2013, diện tích sử dụng thể hiện khoảng 3.500 m². Hiện nay, theo quy 
  - Chuỗi thời gian `1996`:  biệt? Trường hợp sử dụng đất ổn định từ năm 1996 đến nay, đã được thể hiện qua các thời kỳ bản đồ và cơ sở dữ liệ

### Câu 90315

Đề nghị cơ quan có thẩm quyền hướng dẫn BHXH bắt buộc cho chủ hộ kinh doanh và người lao động từ ngày 01/01/2026.

- Ngày đăng: `2026-07-27T12:10:50+07:00`.
- Ngày đích trong nguồn: `2026-07-27`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `01/01/2026`:  chủ hộ kinh doanh và người lao động từ ngày 01/01/2026.

### Câu 90504

Tôi có 350 m² đất, được cấp Giấy chứng nhận năm 2010, mục đích sử dụng đất trồng cây lâu năm, nguồn gốc nhận chuyển nhượng từ người khác và được ghi nhận nguồn gốc: Nhận chuyển nhượng được công nhận như giao đất không thu tiền sử dụng đất. Theo hiện trạng, trên đất có 01 căn nhà diện tích khoảng 50 m² do chủ sử dụng trước xây dựng khoảng năm 2005 (trước thời điểm tôi nhận chuyển nhượng). Giấy chứng nhận của chủ trước được cấp năm 1997. Nay tôi làm thủ tục đăng ký biến động để được công nhận phần diện tích 50 m² đang sử dụng làm đất ở theo quy định đối với trường hợp sử dụng đất không đúng mục đích nhưng đã được Nhà nước công nhận quyền sử dụng đất trước ngày 01/7/2014. Tôi xin hỏi, sau khi được công nhận mục đích sử dụng đất đối với phần diện tích 50 m² nêu trên thì nguồn gốc sử dụng đất của phần diện tích này trên Giấy chứng nhận được xác định là: nhận chuyển nhượng được công nhận như giao đất có thu tiền sử dụng đất hay công nhận quyền sử dụng đất như giao đất có thu tiền sử dụng đất? Trường hợp phần đất ở do chủ sử dụng trước xây dựng vi phạm nhưng tôi là người nhận chuyển nhượng hợp pháp sau đó thì việc xác định nguồn gốc sử dụng đất có căn cứ theo nguồn gốc của người đang sử dụng đất hay theo hiện trạng vi phạm trước đây?

- Ngày đăng: `2026-08-02T17:01:55+07:00`.
- Ngày đích trong nguồn: `2026-08-02`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2010`:  có 350 m² đất, được cấp Giấy chứng nhận năm 2010, mục đích sử dụng đất trồng cây lâu năm, nguồn gốc nhận chuyển n
  - Chuỗi thời gian `2005`:  m² do chủ sử dụng trước xây dựng khoảng năm 2005 (trước thời điểm tôi nhận chuyển nhượng). Giấy chứng nhận của ch
  - Chuỗi thời gian `1997`: . Giấy chứng nhận của chủ trước được cấp năm 1997. Nay tôi làm thủ tục đăng ký biến động để được công nhận phần di
  - Chuỗi thời gian `01/7/2014`:  nước công nhận quyền sử dụng đất trước ngày 01/7/2014. Tôi xin hỏi, sau khi được công nhận mục đích sử dụng đất đối vớ

### Câu 90617

Do đơn hàng không có nên công ty tôi cho người lao động nghỉ phép năm theo từng xưởng. Một số người đã nghỉ hết phép năm nên được thông báo là đi làm. Tôi xin hỏi, nếu người lao động đi khám bệnh, có chứng từ hợp lệ thì có được cơ quan BHXH giải quyết chế độ ốm đau vào ngày công ty sắp xếp nghỉ phép năm cho những người còn phép năm không?

- Ngày đăng: `2026-08-06T11:47:54+07:00`.
- Ngày đích trong nguồn: `2026-08-06`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 90643

Tôi công tác tại trung tâm y tế khu vực (đơn vị sự nghiệp công lập nhóm 3 theo Nghị định số 60/2021/NĐ-CP). Trong năm 2025, do nguồn thu không bảo đảm (thu không đủ bù chi), đơn vị phát sinh một số khoản chi có tính chất tiền lương (phẫu thuật, thủ thuật, tiền trực) và sửa chữa, mua sắm vật tư thiết yếu phục vụ khám chữa bệnh nhưng chưa có nguồn chi trả, đang hạch toán treo trên TK 334 và TK 331. Tôi xin hỏi, đơn vị có được sử dụng nguồn thu từ hoạt động khám chữa bệnh của năm 2026 để chi trả cho các khoản nợ treo nêu trên hay không? Nếu được thì căn cứ theo văn bản quy định nào?

- Ngày đăng: `2026-08-07T09:39:49+07:00`.
- Ngày đích trong nguồn: `2026-08-07`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `60/2021`:  sự nghiệp công lập nhóm 3 theo Nghị định số 60/2021/NĐ-CP). Trong năm 2025, do nguồn thu không bảo đảm (thu không đủ
  - Chuỗi thời gian `2025`:  theo Nghị định số 60/2021/NĐ-CP). Trong năm 2025, do nguồn thu không bảo đảm (thu không đủ bù chi), đơn vị phát s
  - Chuỗi thời gian `2026`: guồn thu từ hoạt động khám chữa bệnh của năm 2026 để chi trả cho các khoản nợ treo nêu trên hay không? Nếu được th

### Câu 90776

Tôi xin hỏi, học sinh ở thôn đặc biệt khó khăn nhưng học tại điểm trường không thuộc vùng đặc biệt khó khăn thì có được hỗ trợ chi phí học tập theo khoản 4 Điều 17 Nghị định số 238/2025/NĐ-CP không?

- Ngày đăng: `2026-08-12T09:20:50+07:00`.
- Ngày đích trong nguồn: `2026-08-12`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2025`: ọc tập theo khoản 4 Điều 17 Nghị định số 238/2025/NĐ-CP không?

### Câu 90872

Tôi xin hỏi, các trường trung cấp và cao đẳng thuộc khối văn hóa, nghệ thuật và du lịch có được xác định là trường năng khiếu không, có thuộc đối tượng áp dụng các quy định dành cho trường năng khiếu theo các văn bản pháp luật hiện hành không? Tôi đề nghị được giải đáp căn cứ pháp lý xác định loại hình trường năng khiếu và hướng dẫn việc áp dụng đối với các cơ sở giáo dục nghề nghiệp thuộc lĩnh vực văn hóa, nghệ thuật và du lịch.

- Ngày đăng: `2026-08-14T17:32:52+07:00`.
- Ngày đích trong nguồn: `2026-08-14`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.


### Câu 91094

Giấy chứng nhận quyền sử dụng 3.000 m2 đất trồng cây lâu năm được cấp trước khi kết hôn ghi tên cá nhân chồng tôi. Hiện nay phần đất này bị nhà nước thu hồi. Chồng tôi là công chức, được xác nhận là không thuộc đối tượng trực tiếp sản xuất nông nghiệp theo khoản 1 Điều 22 Nghị định số 88/2024/NĐ-CP, nhưng tôi đang trực tiếp canh tác trên mảnh đất nông nghiệp nêu trên, được xác nhận là nhân khẩu trực tiếp sản xuất nông nghiệp và đang sử dụng đất nông nghiệp có thu nhập từ sản xuất nông nghiệp trên đất đó. Xin hỏi, tôi có được hưởng chính sách hỗ trợ đào tạo, chuyển đổi nghề và tìm kiếm việc làm cho hộ gia đình, cá nhân khi nhà nước thu hồi đất hay không? Nếu được hỗ trợ thì diện tích tính hỗ trợ là toàn bộ diện tích hay chỉ tính hỗ trợ bằng 50% diện tích đất nông nghiệp bị thu hồi (tính theo tỷ lệ % của số nhân khẩu trực tiếp sản xuất nông nghiệp)?

- Ngày đăng: `2026-08-22T10:32:43+07:00`.
- Ngày đích trong nguồn: `2026-08-22`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `88/2024`: ông nghiệp theo khoản 1 Điều 22 Nghị định số 88/2024/NĐ-CP, nhưng tôi đang trực tiếp canh tác trên mảnh đất nông nghi

### Câu 91219

Tôi là người hoạt động không chuyên trách ở thôn, thuộc đối tượng tham gia BHXH bắt buộc theo quy định của pháp luật. Hiện nay, cán bộ không chuyên trách ở thôn trên địa bàn tỉnh được yêu cầu phải tự đóng toàn bộ mức đóng BHXH bắt buộc là 25%. Điều 34 Luật BHXH năm 2024 quy định người sử dụng lao động hằng tháng phải đóng 3% vào quỹ ốm đau, thai sản, 14% vào quỹ hưu trí và tử tuất, tổng 17%. Như vậy, người lao động đóng 8%, người sử dụng lao động đóng 17%. Khoản 4 Điều 13 Luật BHXH năm 2024 quy định người sử dụng lao động có trách nhiệm: Đóng phần BHXH thuộc trách nhiệm của mình theo Điều 34, chỉ được trích 8% từ tiền lương của người lao động để nộp cùng lúc vào quỹ BHXH. Tôi cho rằng nếu buộc người hoạt động không chuyên trách tự đóng toàn bộ BHXH thì bản chất là chuyển toàn bộ nghĩa vụ tài chính của người sử dụng lao động sang người lao động, trái với cơ chế đóng BHXH bắt buộc do Quốc hội quy định. Tôi xin hỏi, việc địa phương tôi quy định người hoạt động không chuyên trách đóng 25% BHXH có đúng không?

- Ngày đăng: `2026-08-27T08:48:15+07:00`.
- Ngày đích trong nguồn: `2026-08-27`; trạng thái: chưa thẩm định.
- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.

  - Chuỗi thời gian `2024`:  BHXH bắt buộc là 25%. Điều 34 Luật BHXH năm 2024 quy định người sử dụng lao động hằng tháng phải đóng 3% vào quỹ 
  - Chuỗi thời gian `2024`: động đóng 17%. Khoản 4 Điều 13 Luật BHXH năm 2024 quy định người sử dụng lao động có trách nhiệm: Đóng phần BHXH t
