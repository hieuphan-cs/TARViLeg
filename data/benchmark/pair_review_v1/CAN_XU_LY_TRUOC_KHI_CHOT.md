# Việc cần xử lý trước khi chốt nhãn

Đây là danh sách điều phối sau lượt AI, không phải quyết định người chấm. Mọi cặp vẫn chờ annotation/adjudication.

## 1. Năm cặp cần xem ngữ cảnh/metadata trước

| Mã cặp | Vấn đề | Bước xử lý |
|---|---|---|
| P158, P160 | Cùng khoản về nghỉ dưỡng thai nhưng ngày ban hành, ngày kết thúc và trạng thái khác nhau giữa bản sao. | Kiểm tra bản gốc/thay thế và quy ước đầu mút, không chọn bản có lợi cho phương pháp. |
| P204 | Đoạn con mất chủ thể; AI dùng điểm a cùng khoản trong corpus đầy đủ để đề xuất 0. | Đối chiếu nguồn gốc và xem cách bổ sung ngữ cảnh cha; người chấm xác nhận hoặc sửa. |
| P227, P228 | Cùng điều thi hành nhưng trạng thái hết hiệu lực một phần/còn hiệu lực khác nhau. | Xác minh thay đổi hiệu lực cấp quy định và provenance hai bản. |

## 2. Mười hai nhóm đề xuất alias và bổ sung lại pool

Chưa áp dụng alias. Nếu đồng ý chuẩn hóa, phải tạo version mới, giữ ánh xạ ID và bổ sung ứng viên để giữ đúng protocol; không chỉ bỏ hàng và giữ nguyên tên pool 10.

| Câu | Các mã cặp tương đương | Văn bản |
|---|---|---|
| 5 | P042, P044 | 50/2026/NĐ-CP |
| 5 | P045, P050 | 254/2025/QH15 |
| 5 | P046, P048 | 50/2026/NĐ-CP |
| 6 | P054, P058 | 06/2026/TT-BGDĐT |
| 7 | P061, P066 | 06/2026/TT-BGDĐT |
| 7 | P062, P064 | 06/2026/TT-BGDĐT |
| 7 | P065, P067 | 06/2026/TT-BGDĐT |
| 15 | P141, P146 | 50/2026/NĐ-CP |
| 20 | P193, P198 | 50/2026/NĐ-CP |
| 27 | P261, P268 | 66/2026/NĐ-CP |
| 28 | P271, P280 | 95/2026/NĐ-CP |
| 30 | P293, P298 | 185/2026/NĐ-CP |

## 3. Khác biệt nhãn và độ phủ

- Có 129 khác biệt mức nhãn, trong đó 85 khác nhau về liên quan/không liên quan. Cần adjudication theo câu hỏi, đoạn và bằng chứng, không tự chọn nhãn AI vì model được xem là mạnh hơn.
- 10 câu chưa có AI grade 2 cần xem lại pool, thiếu ngữ cảnh/citation hoặc rubric; không ép nâng mức và không xóa câu chỉ để tăng điểm.
- Giữ topical và temporal riêng; unknown thời gian không tự làm topical thành 0.
- Trường hợp bổ sung pool hoặc ngữ cảnh phải gán nhãn lại dữ liệu mới và kiểm tra nguồn/ID/metadata, rồi mới đóng release.
- Muốn nhãn do người kiểm định, người chấm cần quyết định có bằng chứng. Nếu dùng gợi ý này, ghi đúng là lượt có hỗ trợ AI, không nhận hai người/model độc lập đã đồng thuận.

## 4. Một số khác biệt để bắt đầu đối chiếu

| Mã | Câu | Nhãn cũ | AI đề xuất | Trích đoạn/rationale rút gọn |
|---|---|---|---|
| P013 | 2 | 0 | 1 | Có mức phụ cấp và nhóm đơn vị bảo vệ thực vật, nhưng chưa giải quyết chuyển sang Trung tâm Dịch vụ tổng hợp hoặc đối chiếu mã chức danh mới. |
| P020 | 2 | 1 | 0 | Mốc hưởng phụ cấp chuyển tiếp của kiểm lâm không giải quyết việc chuyển đơn vị của bảo vệ viên thực vật. |
| P023 | 3 | 0 | 1 | Điều kiện dự thi chứng chỉ kế toán/kiểm toán liên quan bằng ngành Ngân hàng, nhưng không đồng nhất với điều kiện được xem là có chuyên môn kế toán hiện tại. |
| P024 | 3 | 0 | 1 | Điều kiện chứng chỉ của viên chức kế toán liên quan tiêu chuẩn nghề, nhưng phạm vi hẹp hơn câu hỏi và không trực tiếp phân loại bằng Ngân hàng. |
| P029 | 3 | 1 | 0 | Nhiệm vụ tổ chức thi của tổ chức nghề nghiệp không quy định tiêu chuẩn của cá nhân làm kế toán. |
| P030 | 3 | 2 | 0 | Ngữ cảnh Điều 23 quy định tiêu chuẩn thành viên Ban kiểm soát quỹ tín dụng, không phải người làm kế toán nói chung. |
| P031 | 4 | 1 | 0 | Phạm vi giáo viên tiểu học khác giáo viên THCS trong câu hỏi. |
| P033 | 4 | 0 | 2 | Có điều kiện thời gian giữ hạng THCS và thành tích xét thăng hạng, hỗ trợ trực tiếp việc kiểm tra điều kiện; đoạn gộp dấu sửa đổi cần đối chiếu phiên bản. |
| P034 | 4 | 1 | 0 | Điều kiện của giáo viên tiểu học không phải chức danh THCS được hỏi. |
| P072 | 8 | 1 | 0 | Quy định mục đích thức ăn/dược liệu và phế liệu không phù hợp sản phẩm gỗ cắt theo yêu cầu đang hỏi. |
| P074 | 8 | 0 | 1 | Định nghĩa nguyên liệu gỗ hỗ trợ phân biệt dạng sản phẩm ban đầu, nhưng không quy định thuế hoặc phân loại công đoạn cắt của trường hợp cụ thể. |
| P075 | 8 | 0 | 2 | Định nghĩa trực tiếp bao gồm cắt/cưa/xẻ và điều kiện chưa thay đổi bản chất, hỗ trợ tiểu nhu cầu xác định sơ chế; cần kiểm tra quan hệ giữa định nghĩa lâm nghiệp và quy định thuế. |

Danh sách đầy đủ ở comparison.jsonl và review_queue.jsonl. Các khác biệt trên chưa phải lỗi đã được xác nhận.
