# Quy tắc kiểm định 300 cặp — lượt làm việc v1

Ngày: 05/11/2026. Đầu vào: 30 phạm vi thời gian đã được người dùng chấp nhận và corpus snapshot 271 đoạn đã lưu hiệu chỉnh metadata. Đây là bước annotation, chưa phải release gold.

## Nhãn nội dung độc lập với thời gian

- **0:** trong đoạn và ngữ cảnh Điều/Khoản đang cung cấp không có nội dung giúp trả lời nhu cầu hỏi. Trùng từ khóa hoặc nhắc chung tới một cơ quan/chủ thể chưa đủ để coi là liên quan.
- **1:** có thông tin hỗ trợ nhưng gián tiếp/thiếu điều kiện cần hoặc chỉ cùng nhóm quy định, chưa đủ trực tiếp cho tiểu nhu cầu được nêu.
- **2:** đoạn chứa quy định trực tiếp, đủ để hỗ trợ ít nhất một tiểu nhu cầu cụ thể trong câu hỏi. Ghi rõ tiểu nhu cầu; nhãn này không có nghĩa một đoạn đã trả lời trọn mọi câu hỏi ghép.
- **Chưa xác định:** để null nếu thiếu ngữ cảnh đến mức không thể phân biệt các mức trên. Không tự coi null là 0.

Chấm nội dung theo chức năng thông tin của đoạn, không tự hạ nhãn vì văn bản hết hiệu lực. Trích dẫn nguyên văn đúng một đoạn làm bằng chứng; lý do phải chỉ rõ quan hệ với câu hỏi. Với nhãn 0, lý do đánh giá toàn nội dung đã cung cấp, không nhận là đã kiểm tra toàn bộ văn bản ngoài snapshot.

## Nhãn thời gian riêng

- Nhãn tự động valid/invalid/unknown chỉ đo tương thích metadata theo quy ước [effect_date,expire_date), không xác nhận tính áp dụng pháp luật cho vụ việc.
- Chỉ 21 câu có một ngày được thử khoảng ngày. Chín câu giữ năm/khoảng/nhiều sự kiện/thiếu ngày nhận unknown trong phép một ngày; giữ lý do, không ép thành invalid hay topical=0.
- Thiếu ngày, khoảng sai, hết hiệu lực thiếu ngày kết thúc, hiệu lực một phần/đình chỉ chưa xác định cấp đoạn giữ unknown theo luật bảo thủ của protocol.
- Còn hiệu lực với đầu mút trống có thể được thử như đầu mút mở nhưng phải giữ cờ giả định; đây không phải thẩm định lại văn bản hiện hành.
- applicability_status luôn not_adjudicated trong lượt tự động. Muốn kết luận áp dụng pháp luật cần thẩm định nguồn và quan hệ cấp quy định riêng.

## Các lượt và bằng chứng

1. Case đọc đầu tiên không hiển thị nhãn máy cũ, điểm/hạng retriever hoặc câu trả lời nguồn. Thứ tự ứng viên được xáo bằng seed 20261105.
2. AI đọc câu hỏi và đoạn, lưu nhãn đề xuất, bằng chứng nguyên văn, lý do và mức cần kiểm tra. Lượt này không được nhận là chuyên gia hoặc một người chấm độc lập.
3. So sánh với nhãn cũ sau lượt đầu, lập danh sách khác biệt/thiếu ngữ cảnh. Không tự ép AI khớp nhãn cũ.
4. Người chấm xác nhận hoặc sửa trong file quyết định riêng; không duyệt chỉ dựa trên con số hoặc tên văn bản. Nếu đã xem gợi ý AI, ghi đúng là lượt có hỗ trợ AI.
5. Không gọi một lựa chọn duyệt phạm vi thời gian là duyệt nhãn. Chưa tạo qrels gold hoặc kết quả thực nghiệm mới từ các đề xuất này.
