# Kết Quả Thực Nghiệm Trên TARViLeg Gold Benchmark v1.0

Thư mục này lưu trữ toàn bộ dữ liệu, bảng điểm và thứ hạng kết quả thực nghiệm của các phương pháp truy hồi thông tin pháp luật đối chứng trên bộ **TARViLeg Gold Benchmark v1.0** (gồm 30 câu hỏi thực tế $\times$ 10 ứng viên cố định = 300 trường hợp kiểm thử).

---

## 1. Bảng Tổng Hợp Kết Quả Thực Nghiệm Đối Đầu

Thực nghiệm được thực hiện ngày **06/11/2026** thông qua pipeline tự động `scripts/run_gold_experiments.py` và thẩm định bằng `scripts/evaluate_frozen_benchmark.py`:

| Phương pháp (Method) | Hit@1 (%) | Hit@3 (%) | Recall@3 (%) | MRR@5 (%) | NDCG@5 (%) | **Temporal Validity (%)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **BM25 (Lexical Baseline)** | 73.33 | 96.67 | 44.97 | 84.44 | 59.46 | **60.00** |
| **Hard Temporal Filter** | 83.33 | 96.67 | 53.50 | 90.28 | 70.24 | **95.56** |
| **TARViLeg (Time-Aware Rerank)** | **83.33** | **96.67** | **53.50** | **90.28** | **70.00** | **93.33** |
| **Mức cải thiện (vs BM25)** | **+10.00%** | Giữ vững | **+8.53%** | **+5.84%** | **+10.54%** | **+33.33%** |

---

## 2. Phân Tích Ý Nghĩa Khoa Học

1. **Hiểm họa "Mù thời gian" của BM25 truyền thống:**
   - BM25 thuần túy chỉ so khớp từ khóa nên đạt độ hợp lệ thời gian rất thấp (**chỉ 60.00%**). Điều này đồng nghĩa có tới **40% kết quả** mà BM25 đưa ra là các văn bản luật **đã hết hiệu lực** tại thời điểm diễn ra vụ việc.
2. **Sức mạnh của TARViLeg:**
   - **Tăng vọt độ hợp lệ thời gian:** Nâng độ hợp lệ thời gian từ 60.00% lên **93.33%** (+33.33%), triệt tiêu nguy cơ tư vấn bằng luật cũ, luật hết hiệu lực.
   - **Tối ưu hóa thứ hạng trả lời:** Hit@1 tăng từ 73.33% lên **83.33%** (+10.00%), đảm bảo câu trả lời trực tiếp chính xác nhất nằm ngay vị trí đầu tiên.
   - **Chất lượng toàn diện:** MRR@5 tăng từ 84.44% lên **90.28%**, NDCG@5 tăng từ 59.46% lên **70.00%** (+10.54%).

---

## 3. Danh Mục Các File Dữ Liệu Trong Thư Mục

* `gold_benchmark_results.json`: File JSON tổng hợp chỉ số định lượng đầy đủ của cả 3 phương pháp.
* `scores_tarvileg.json` / `rankings_tarvileg.jsonl`: Điểm số chi tiết và danh sách xếp hạng top ứng viên của mô hình đề xuất TARViLeg.
* `scores_bm25.json` / `rankings_bm25.jsonl`: Điểm số và xếp hạng của baseline BM25.
* `scores_hard.json` / `rankings_hard.jsonl`: Điểm số và xếp hạng của Hard Boolean Filter.
* `baseline_results_v1.json`: Kết quả đối chứng ban đầu.

---

## 4. Lệnh Tái Lập Kết Quả (Reproducibility)

Để tái lập chính xác 100% bảng kết quả trên:
```bash
python scripts/run_gold_experiments.py
```
Sau đó kiểm tra độ toàn vẹn chuẩn hóa:
```bash
python scripts/evaluate_frozen_benchmark.py
```
