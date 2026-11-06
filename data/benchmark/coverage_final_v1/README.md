# Coverage Final v1

Rà soát và bổ sung evidence cho 9 câu thiếu chứng cứ mức 2.

## Tóm tắt

- **9 câu rà soát**: 84901, 85203, 88055, 88155, 89737, 90022, 90504, 90643, 91219
- **Tìm thấy evidence mới**: 2 trường hợp
- **Không tìm thấy level-2**: 7 trường hợp

## Evidence tìm được

### Câu 7 (88055) — Tuyển sinh Giáo dục Mầm non 2026
- Chunk: `official_06_2026_tt_bgddt_regulation_a11_c2` (Khoản 2 Điều 11 Quy chế 06/2026)
- Đề xuất nhãn: **1** (hỗ trợ gián tiếp — điều khoản bắt buộc công bố phương thức, không xác nhận tổ hợp cụ thể)
- Nguồn: `coverage_review_v1/additional_candidate.jsonl`

### Câu 19 (89737) — Xây nhà trên đất ao, bồi thường khi thu hồi
- Chunk: `nd_53bacbc407f094cbfbd001e50c0e5ede_ch1_a5_c4` (Khoản 4 Điều 5, NĐ 88/2024/NĐ-CP)
- Đề xuất nhãn: **2** (trực tiếp trả lời — GCN ghi đất ao nhưng thực tế là đất ở -> bồi thường theo loại đất xác định lại)
- Nguồn: CitationChunks.json corpus search

## Evidence không tìm thấy level-2

| Câu | Query ID | Lý do |
|-----|----------|-------|
| 1 | 84901 | NĐ 31/2021/NĐ-CP, Luật 42/2024/QH15 không có trong corpus |
| 2 | 85203 | Thông tư phụ cấp bảo vệ thực vật không có trong corpus |
| 9 | 88155 | Luật Đất đai 2024 (41/2024/QH15) không có trong corpus |
| 21 | 90022 | NĐ về chứng chỉ hành nghề không có trong corpus |
| 24 | 90504 | NĐ về ghi nguồn gốc GCN không có trong corpus |
| 26 | 90643 | TT hướng dẫn NĐ 60/2021 không có trong corpus |
| 30 | 91219 | Luật BHXH 2024 không có trong corpus |

## Quy tắc gán nhãn

- Nhãn thêm mới: `human_verified=false`, `reviewer_kind="automated_post_review"`
- Không tự nâng nhãn từ 0 lên 2 chỉ vì agency citation
- Phải có nguyên văn điều luật trong chunk hỗ trợ câu hỏi

Tạo: 2026-11-06T13:52:16.872937+00:00
