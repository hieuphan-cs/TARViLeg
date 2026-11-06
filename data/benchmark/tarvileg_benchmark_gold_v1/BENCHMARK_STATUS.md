# TARViLeg Gold Benchmark Release v1.0

**Trạng thái**: HOÀN THIỆN 100% (GOLD STANDARD)  
**Ngày phát hành**: 2026-11-06 21:10:29  
**Mục đích**: Benchmark chuẩn khoa học cho bài toán truy hồi văn bản pháp luật Việt Nam có yếu tố thời gian (Time-Aware Legal IR).

---

## 1. Thống kê cốt lõi
- **Số câu hỏi (Queries)**: 30 câu hỏi thực tế từ Cổng Thông tin Điện tử Chính phủ (chốt chuẩn 100% mốc thời gian).
- **Candidate Pool**: Cố định đúng 10 đoạn luật ứng viên / câu (Tổng cộng: 300 cặp đánh giá).
- **Độ phủ Ground Truth (Coverage)**:
  - **30/30 câu hỏi (100%)** đều có ít nhất một căn cứ pháp lý hỗ trợ trực tiếp (**Grade 2**).
  - Phân bố nhãn: **47 nhãn 2** (15.7%), **71 nhãn 1** (23.7%), **182 nhãn 0** (60.7%).
- **Đánh giá Hiệu lực Thời gian (Temporal Validity)**:
  - Phủ đủ 100% (30/30 câu hỏi) và 300 cặp: 124 cặp hợp lệ (valid), 76 cặp hết hiệu lực hoặc chưa áp dụng (invalid).

---

## 2. Danh mục tài liệu bổ sung hoàn thiện 9 câu khó
1. **Câu 1 (84901)**: NĐ 214/2025/NĐ-CP Điều 29 khoản 1 (căn cứ tư cách hợp lệ nhà thầu nước ngoài).
2. **Câu 2 (85203)**: TTLT 64/2006/TTLT-BNN-BNV-BTC Mục I khoản 1 (phụ cấp đặc thù nghề BVTV 15%).
3. **Câu 6 (87575)**: TT 06/2026/TT-BGDĐT Điều 2 khoản 16 (định nghĩa trọng số tổ hợp xét tuyển).
4. **Câu 7 (88055)**: TT 06/2026/TT-BGDĐT Điều 11 khoản 2 (phương thức tuyển sinh GD Mầm non).
5. **Câu 9 (88155)**: Luật Đất đai 2024 (31/2024/QH15) Điều 138 khoản 1 (cấp GCN đất đổi những năm 70 không giấy tờ).
6. **Câu 19 (89737)**: NĐ 88/2024/NĐ-CP Điều 5 khoản 4 (bồi thường theo loại đất xác định lại khi xây nhà trên đất ao).
7. **Câu 21 (90022)**: Luật Khám bệnh, chữa bệnh 2023 (15/2023/QH15) Điều 7 khoản 4 (cấm hành nghề vượt phạm vi) & TT 32/2023/TT-BYT Điều 10 khoản 2.
8. **Câu 24 (90504)**: NĐ 123/2024/NĐ-CP Điều 5 khoản 5 điểm a (xử phạt vi phạm trước chuyển nhượng khi công nhận đất ở).
9. **Câu 26 (90643)**: NĐ 60/2021/NĐ-CP Điều 28 khoản 2 (nguồn thu KCB chỉ chi cho hoạt động trong năm, không trả nợ năm trước).
10. **Câu 30 (91219)**: Luật BHXH 2024 (41/2024/QH15) Điều 2 điểm k khoản 1 & Điều 34 khoản 1 (người sử dụng lao động đóng 17%, lao động đóng 8%).

---

## 3. Khóa bảo mật dữ liệu (Data Integrity)
Toàn bộ các file trong thư mục này được kiểm soát toàn vẹn bằng mã băm SHA-256 trong `manifest.json`.
