# Final Qrels v1

Nhãn topical và temporal cuối cùng cho benchmark TARViLeg.

## Nguồn nhãn (Topical)

| Nguồn | Số cặp |
|-------|--------|
| Quyết định người dùng (priority_pairs_batch_01) | 5 |
| AI review (ai_topical_review.jsonl) | 282 |
| Bổ sung coverage_final_v1 | 2 |
| Mặc định 0 (không có nhãn) | 13 |

## Phân bố nhãn Topical

| Mức | Số cặp |
|-----|--------|
| 0 (không liên quan) | 189 |
| 1 (hỗ trợ gián tiếp) | 75 |
| 2 (trực tiếp trả lời) | 38 |

Tổng: 302 cặp

## Human Verified: 5/300 cặp

## Quy tắc merge

1. Nếu có quyết định người (`user_decisions_v1.jsonl`): dùng quyết định người
2. Nếu không: dùng nhãn AI từ `ai_topical_review.jsonl`
3. Evidence bổ sung bước 1: nhãn đề xuất riêng, nguồn `coverage_final_v1`

## Temporal Qrels

Giữ nguyên từ `tarvileg_pilot_silver_v1`:
- Valid: 97, Invalid: 50, Unknown: 153

Tạo: 2026-11-06T13:52:16.883261+00:00
