# Tài liệu nghiên cứu liên quan TARViLeg

Các đợt khảo sát: 03–04/11/2026. Đây là khảo sát có chọn lọc, không phải systematic review toàn bộ lĩnh vực hoặc xác nhận đã tìm mọi công trình mới nhất.

## Cách sử dụng

- `reading-notes.md`: 12 bài đã đọc các phần nội dung chính, ghi rõ phạm vi đọc, nguồn, cơ chế, giới hạn và suy luận áp dụng cho TARViLeg.
- `external-research-2026-11-04.md`: 9 công trình bổ sung (P13–P21), các model card và tổng hợp liên hệ với dự án.
- `vietnam-legal-time.md`: nguồn pháp lý Việt Nam, các phần đã đọc và giới hạn xác minh.
- `references.bib`: metadata của 21 công trình để dùng lại; preprint được ghi là preprint. File này chưa được nối vào bản thảo LaTeX hiện tại.
- `../../MEMORY.md`: bối cảnh và kết luận ngắn cần đọc lại khi tiếp tục dự án.

Nguồn chính là toàn văn từ ACL, NeurIPS, arXiv, NIST, tác giả và proceedings chính thức. Không dùng bài tóm tắt của bên thứ ba thay cho phương pháp gốc. "Đã đọc" nghĩa là đã kiểm tra các phần được liệt kê ở từng mục, không đồng nghĩa đã tái lập thí nghiệm hoặc kiểm định độc lập toàn bộ dữ liệu của tác giả.

## Bản đồ đọc

| ID | Bài | Trạng thái nguồn đã xác minh | Vai trò đối với TARViLeg |
|---|---|---|---|
| P01 | TimelyRAG | arXiv 2026; chưa xác nhận venue proceedings | Truy hồi tài liệu nhiều phiên bản và khoảng thời gian |
| P02 | TimeR4 | EMNLP 2024 | Hiểu ràng buộc thời gian, retrieve–rewrite–retrieve–rerank |
| P03 | Time-Based Language Models | CIKM 2003 | Baseline recency và giới hạn của nó |
| P04 | TREC-COVID | SIGIR Forum; NIST ghi công bố 2021 | Test collection, phiên bản và judgments chưa đầy đủ |
| P05 | LegalBench-RAG | arXiv 2024 | Định vị chứng cứ chính xác và đánh giá retrieval |
| P06 | LeCaRDv2 | SIGIR 2024; đã đọc preprint v1 | Pooling, annotation và phân biệt corpus với pool |
| P07 | A Summary of the ALQAC 2025 Competition | KSE 2025 | Retrieval Điều luật tiếng Việt và thẩm định nhãn |
| P08 | ViLegalExpert | arXiv 2026 | Benchmark từ tư vấn pháp luật Việt Nam thực tế |
| P09 | Reciprocal Rank Fusion | SIGIR 2009 | Fusion theo thứ hạng |
| P10 | Sentence-BERT | EMNLP-IJCNLP 2019 | Nền tảng biểu diễn dense và giới hạn chuyển miền |
| P11 | BEIR | NeurIPS Datasets and Benchmarks 2021 | Đánh giá khác miền và selection bias của judgments |
| P12 | Query2doc | EMNLP 2023 | Query expansion, khác với paraphrase benchmark |

Có thêm một nguồn thuật ngữ được đọc có giới hạn: glossary temporal database năm 1993, chỉ các mục valid time, transaction time và bitemporal relation. Nguồn này không được tính vào 12 bài trên.

### Đợt bổ sung 04/11/2026

| ID | Bài | Trạng thái nguồn đã xác minh | Vai trò |
|---|---|---|---|
| P13 | SAT-Graph RAG | JURIX 2025 | Phiên bản Điều/Khoản và provenance sửa đổi |
| P14 | Temporal Misgrounding / FiscalQA Pro | arXiv 2026; workshop theo thông báo tác giả | Đúng Điều nhưng sai phiên bản |
| P15 | TIDE | arXiv v3 năm 2026 | QA trên chuỗi văn bản thay đổi theo thời gian |
| P16 | CheckList | ACL 2020 | Invariance và thay đổi kỳ vọng |
| P17 | PAWS | NAACL 2019 | Overlap cao nhưng quan hệ ý nghĩa khác |
| P18 | Retrieval Evaluation with Incomplete Information | SIGIR 2004 | Thiếu judgments và giới hạn bpref |
| P19 | ViDRILL | VLSP 2025 | Retrieval pháp luật tiếng Việt trực tiếp |
| P20 | M3-Embedding | Findings ACL 2024 | Dense/sparse/multi-vector và giới hạn chuyển miền |
| P21 | Multilingual E5 technical report | arXiv 2024 | Dense baseline, prefix và truncation |

Model card và nguồn pháp lý là nguồn bổ sung, không tính như các paper phản biện mới. Những nguồn chỉ đọc được metadata/trích đoạn được ghi rõ trong file tương ứng.

## Đọc theo nhu cầu

- Sửa benchmark và gold: P04–P08, P11.
- Chốt temporal method và baseline: P01–P03.
- Chốt BM25/dense/hybrid: P09–P11; luôn đối chiếu implementation hiện tại.
- Kiểm định Q1–Q2: P12 để phân biệt mục tiêu; P04/P11 để giữ đúng information need và judgments.
- Viết Related Work: chọn bài theo vấn đề đang giải quyết, không đưa tất cả vào chỉ vì đã đọc.
- Hiệu lực một phần, hợp nhất và chất lượng metadata: `vietnam-legal-time.md`.
- Lineage và benchmark đa phiên bản: P13–P15.
- Kiểm định Q1–Q2 và judgments: P16–P18.
- Mô hình cho dense/reranking: P19–P21 và model card đi kèm.

## Quan hệ với REFERENCES.md cũ

Giữ nguyên `../../REFERENCES.md` để bảo toàn tài liệu có sẵn. Không xem lời khẳng định "xác thực 100%" trong file đó là bằng chứng. Các điểm cần hiệu chỉnh hoặc chưa được xác nhận được ghi riêng cuối `reading-notes.md`.

Khi bổ sung bài mới, ghi nguồn và phiên bản, phần đã đọc, nội dung tác giả báo cáo, giới hạn và phần áp dụng do người đọc suy luận. Không biến khuyến nghị thành kết quả đã đạt của TARViLeg.
