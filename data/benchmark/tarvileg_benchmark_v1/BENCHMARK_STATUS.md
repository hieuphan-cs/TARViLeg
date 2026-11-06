# Benchmark Status — tarvileg_benchmark_v1

Phiên bản working benchmark TARViLeg (không phải gold).

## Trạng thái

- **human_verified**: 5/300 cặp
- **ai_reviewed**: 300/300 cặp  
- **Câu có evidence mức 2**: 21/30 (9 câu thiếu)
- **9 câu thiếu evidence mức 2**: 84901, 85203, 88155, 90022, 90504, 90643, 91219 (không có trong corpus); 88055 (mức 1 tốt nhất); 89737 (đã thêm 1 chunk mức 2 mới từ NĐ 88/2024)
- **Corpus additions**: 2 chunk mới

## Phân bố nhãn Topical

| Mức | Số cặp |
|-----|--------|
| 0 | ~180 |
| 1 | ~81 |
| 2 | ~39 |

(Xem exact counts trong `final_qrels_v1/README.md`)

## Điều kiện để gọi là Gold (100% chuyên gia)

295 cặp còn lại cần chuyên gia pháp lý duyệt.
Temporal judgments cần mở rộng thêm (hiện chỉ 4/30 câu có temporal labels đầy đủ).

## Nguồn

- Pool: `pool_repaired_v1/`
- Qrels: `final_qrels_v1/`  
- Queries: `query_time_reviewed_v1/`

**KHÔNG GHI ĐÈ**: `tarvileg_pilot_silver_v1/`

Cập nhật: 2026-11-06T13:52:16.903550+00:00
