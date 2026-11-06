# Đợt đọc bổ sung: dữ kiện bên ngoài TARViLeg

Ngày kiểm tra: 04/11/2026. Bổ sung 9 công trình vào 12 bài của đợt trước. Đây là khảo sát có chọn lọc, không phải tổng quan hệ thống hay bằng chứng đã tái lập kết quả. Các đề xuất áp dụng là suy luận của người đọc.

Phần pháp lý Việt Nam được ghi riêng tại [vietnam-legal-time.md](vietnam-legal-time.md). Metadata trích dẫn của các bài dưới đây được thêm vào `references.bib`.

## P13. SAT-Graph RAG

**Metadata:** Hudson de Martim, JURIX 2025, tr. 282–287; DOI `10.3233/FAIA251598`. Tên bản xuất bản: *An Ontology-Driven Graph RAG for Legal Norms: A Hierarchical, Temporal, and Deterministic Approach*. [Publisher](https://journals.sagepub.com/doi/10.3233/FAIA251598).

**Đã đọc:** §3.1–3.4, §4 Proof-of-Concept và §5.

**Nguồn:** Phân biệt thực thể luật, thành phần cấu trúc và phiên bản. Action sửa đổi liên kết nguồn thay đổi với phiên bản kết thúc và phiên bản mới; phần không đổi có thể tái sử dụng. Minh họa truy vấn văn bản tại thời điểm và lịch sử sửa đổi.

**Giới hạn:** Proof-of-concept định tính trên Hiến pháp Brazil; chưa có benchmark định lượng lớn.

**Suy luận TARViLeg:** Phân biệt ID Điều/Khoản với ID phiên bản và nguồn sửa đổi. Không nhận thêm graph là sẽ tăng retrieval metric. Tên preprint dùng “Structural”, khác “Hierarchical” của bản xuất bản.

## P14. Temporal Misgrounding / FiscalQA Pro

**Metadata:** Rose Cymbler; Daniel Guez; Laurent Fabre, arXiv:2608.09393v1, 10/08/2026. *Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law*. [Metadata](https://arxiv.org/abs/2608.09393), [toàn văn](https://arxiv.org/html/2608.09393v1).

**Đã đọc:** §3–7, §9 và Appendix D.

**Nguồn:** Nghiên cứu lấy đúng Điều nhưng sai phiên bản. So sánh corpus hiện hành với corpus đa phiên bản; tách oracle-article khỏi truy hồi đầu cuối và kiểm tra provenance.

**Giới hạn:** Cách chọn câu hỏi tạo stress test; chưa đại diện toàn bộ legal QA. Encoder cuối chưa công bố trọng số. Tác giả báo accepted tại AI4Law workshop ICML 2026, chưa xác minh listing độc lập; không ghi là ICML main track.

**Suy luận TARViLeg:** Chấm riêng độ đúng Điều và phiên bản; mô tả điều kiện tạo temporal negatives. Không chuyển điểm stress test thành kỳ vọng cho dự án.

## P15. TIDE

**Metadata:** Mahbub E Sobhani và cộng sự, arXiv:2608.08512v3, 25/08/2026. *Time Present and Time Past: Benchmarking Large Language Models on Temporally Evolving Document Understanding*. [Metadata](https://arxiv.org/abs/2608.08512), [toàn văn v3](https://arxiv.org/html/2608.08512v3).

**Đã đọc:** §2–4, Limitations, Appendix A.3/A.8.6.

**Nguồn:** Nối điều khoản hải quan Bangladesh thành chuỗi thay đổi; QA có chứng cứ về clause/file và kiểm tra chuyên gia. Task gồm chọn phiên bản, quan hệ thời gian, sắp sự kiện và phát hiện context sai. Tách closed-book, gold context và retrieval.

**Giới hạn:** Một miền/ngôn ngữ–lịch; giả định về tiền huấn luyện khó kiểm chứng. Retriever chính chỉ semantic, chưa temporal reranking. Chưa xác nhận venue phản biện.

**Suy luận TARViLeg:** Đánh giá cả khả năng nhận ra chứng cứ sai thời điểm. Phân biệt thiếu chứng cứ với đọc sai chứng cứ; không dùng QA metric thay retrieval metric.

## P16. CheckList

**Metadata:** Ribeiro; Wu; Guestrin; Singh, ACL 2020, tr. 4902–4912; DOI `10.18653/v1/2020.acl-main.442`. *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*. [Metadata](https://aclanthology.org/2020.acl-main.442/), [toàn văn](https://aclanthology.org/2020.acl-main.442.pdf).

**Đã đọc:** §2.1–2.2, §4.1–4.2, §5, Tables 1–3.

**Nguồn:** Ma trận năng lực × loại test gồm minimum functionality, invariance và directional expectation. Invariance dành cho biến đổi bảo toàn nhãn; directional test dành cho thay đổi cần làm đổi đầu ra. Thực nghiệm trên nhiều nhiệm vụ NLP.

**Giới hạn:** Bổ sung kiểm thử hành vi cho benchmark, không tự xác nhận nhãn, versioning hoặc tính đúng đắn pháp lý.

**Suy luận TARViLeg:** Tách Q2 paraphrase giữ nghĩa với biến thể đổi sự kiện/thời gian. Chỉ nhóm giữ nghĩa mới được dùng chung gold sau kiểm định. Kiểm tra event–time binding và toán tử, không chỉ tập chuỗi ngày.

## P17. PAWS

**Metadata:** Yuan Zhang; Jason Baldridge; Luheng He, NAACL 2019, tr. 1298–1308; DOI `10.18653/v1/N19-1131`. *PAWS: Paraphrase Adversaries from Word Scrambling*. [Metadata](https://aclanthology.org/N19-1131/), [toàn văn](https://aclanthology.org/N19-1131.pdf).

**Đã đọc:** §3–4, §6.1, §7 và các bảng annotation/evaluation.

**Nguồn:** Tạo cặp câu overlap cao bằng hoán đổi và back-translation rồi chấm nghĩa/độ trôi chảy. Ví dụ cho thấy giữ các ngày, địa điểm nhưng đổi quan hệ giữa chúng có thể đổi nghĩa. Evaluation cho thấy mô hình có thể nhầm các cặp này.

**Giới hạn:** Tiếng Anh, Quora/Wikipedia; không xác nhận tương đương pháp lý tiếng Việt hoặc loại contamination.

**Suy luận TARViLeg:** Kiểm tra vai trò chủ thể, phủ định, lượng từ và sự kiện gắn với từng ngày. Có thể dùng biến thể sai một quan hệ làm bài kiểm định chất lượng, không trộn chúng vào Q2 giữ nghĩa.

## P18. Retrieval Evaluation with Incomplete Information

**Metadata:** Chris Buckley; Ellen M. Voorhees, SIGIR 2004, tr. 25–32; DOI `10.1145/1008992.1009000`. [NIST](https://www.nist.gov/publications/retrieval-evaluation-incomplete-information), [toàn văn](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=150469).

**Đã đọc:** §2–6, đặc biệt giảm judgments, corpus thiếu và giới hạn bpref.

**Nguồn:** Nghiên cứu độ ổn định thứ tự hệ thống khi thiếu judgments trên TREC. Bpref so thứ tự judged-relevant với judged-nonrelevant và bỏ qua unjudged; có lợi trong nhiều điều kiện lấy mẫu nhãn.

**Giới hạn:** Bpref thường quá thô khi chỉ có một–hai relevant. Không bảo đảm xử lý mọi thiên lệch pooling hoặc nhãn sai.

**Suy luận TARViLeg:** Lưu riêng nhãn chưa chấm và đã chấm không liên quan. Không thay toàn bộ metric bằng bpref khi chỉ có citation-derived positives; cần thẩm định bổ sung và phân tích độ nhạy với judgments.

## P19. ViDRILL

**Metadata:** Dien X. Tran; Tai D. Truong; Kien C. Nguyen, VLSP 2025, tr. 120–126. *ViDRILL: A Multi-Stage Retrieval Framework for Vietnamese Legal Document Search*. ACL chưa cung cấp DOI. [Metadata](https://aclanthology.org/2025.vlsp-1.17/), [toàn văn](https://aclanthology.org/2025.vlsp-1.17.pdf).

**Đã đọc:** §3–8, dataset, method, experiments và discussion.

**Nguồn:** Truy hồi Điều luật tiếng Việt trên DRiLL 2025; phối hợp BM25, dense và cross-encoder, nhiều mức chunk cùng hard negatives. Phân tích cho thấy trade-off giữa recall, threshold và noise khi thêm retriever.

**Giới hạn:** Không đánh giá hiệu lực theo thời gian; metric/tập dữ liệu khác TARViLeg.

**Suy luận TARViLeg:** Là nguồn gần ngôn ngữ và miền để đối chiếu kiến trúc lexical–dense–rerank. Cần đo candidate recall trước rerank. Không dùng nguyên threshold, kích thước chunk hoặc điểm leaderboard làm kỳ vọng; ký tự khác token.

## P20. M3-Embedding / BGE-M3

**Metadata:** Jianlyu Chen và cộng sự, Findings ACL 2024, tr. 2318–2335; DOI `10.18653/v1/2024.findings-acl.137`. [Metadata](https://aclanthology.org/2024.findings-acl.137/), [toàn văn](https://aclanthology.org/2024.findings-acl.137.pdf).

**Đã đọc:** §3–4 và Limitations.

**Nguồn:** Một encoder cung cấp dense, learned sparse và multi-vector; self-knowledge distillation phối hợp tín hiệu. Evaluation gồm multilingual và long-document retrieval. MKQA có query tiếng Việt nhưng corpus đích là Wikipedia tiếng Anh.

**Giới hạn:** Kết quả đa ngữ không xác nhận retrieval pháp luật tiếng Việt hay temporal validity.

**Suy luận TARViLeg:** Nêu rõ dùng dense-only hay kết hợp đầu ra; learned sparse không phải BM25. Hỗ trợ đa ngữ và input dài là lý do để cân nhắc đánh giá, chưa phải bằng chứng tốt nhất cho dự án. Metadata ACL dùng “Jianlyu”; PDF in “Jianlv”.

## P21. Multilingual E5 technical report

**Metadata:** Liang Wang và cộng sự, arXiv:2402.05672, 2024; DOI `10.48550/arXiv.2402.05672`. *Multilingual E5 Text Embeddings: A Technical Report*. [Metadata](https://arxiv.org/abs/2402.05672), [toàn văn v1](https://arxiv.org/html/2402.05672v1).

**Đã đọc:** §2–3 và Appendix A; không có mục Limitations riêng.

**Nguồn:** Contrastive pretraining rồi supervised fine-tuning với hard negatives/distillation. So sánh kích thước encoder và bản instruct qua retrieval/bitext benchmarks. Bản instruct có dữ liệu kèm mô tả nhiệm vụ.

**Giới hạn:** Các phép đo không xác nhận truy hồi luật Việt hoặc chọn phiên bản. Model card lưu ý ngôn ngữ ít tài nguyên và truncate input dài.

**Suy luận TARViLeg:** Ghi checkpoint, prefix, pooling, normalization và truncation. Không giả định instruct luôn hơn standard. Cần kiểm tra căn cứ pháp lý có bị cắt khỏi biểu diễn hay không.

## Model card bổ sung: điều kiện dùng mô hình

Đây là metadata kỹ thuật kiểm tra ngày 04/11/2026, không phải thí nghiệm mới. Chưa tải hoặc chạy các mô hình.

| Checkpoint | License ghi trong card | Vector / input | Quy tắc đầu vào |
|---|---|---|---|
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | MIT | 1024 chiều; tối đa 8192 token | Không cần instruction prefix cho query |
| [intfloat/multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) | MIT | 1024 chiều; tối đa 512 token | `query: ` và `passage: `, kể cả ngoài tiếng Anh |
| [intfloat/multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | MIT | 1024 chiều; tối đa 512 token | Query có `Instruct: {task}\nQuery: {query}`; passage không thêm instruction |
| [BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3) | Apache-2.0 | Cross-encoder, nhận cặp query–passage và trả score | Model khác BGE-M3 embedding; chưa chốt giới hạn vận hành từ card |

Giới hạn input là khả năng được công bố, không phải khuyến nghị luôn dùng tối đa. Giới hạn khi triển khai còn phụ thuộc wrapper/cấu hình. Điểm sigmoid của reranker không mặc nhiên là xác suất relevance đã hiệu chuẩn.

## Điều đã hiểu rõ hơn sau đợt đọc

Các ý sau là tổng hợp đề xuất cho TARViLeg:

1. Tách lỗi tìm Điều, chọn phiên bản, trích xuất thời gian và sử dụng chứng cứ. Một điểm cuối không cho biết lỗi phát sinh ở tầng nào.
2. Định danh ổn định cho thành phần luật cần đi cùng định danh phiên bản và provenance.
3. Q2 giữ nghĩa và biến thể làm đổi kỳ vọng phải là hai nhóm dữ liệu riêng.
4. Xác nhận quan hệ chủ thể–hành vi–thời điểm; kiểm tra chuỗi ngày chỉ là một bước kiểm tra hình thức.
5. Kiểm tra độ phủ candidate và judgments trước diễn giải sự hơn kém của reranker.
6. Đánh giá tiếng Việt, đánh giá legal domain và đánh giá temporal validity là ba loại bằng chứng khác nhau.
7. Có nguồn gần bài toán không có nghĩa TARViLeg đã kế thừa hoặc tái lập phương pháp đó; cần đối chiếu implementation và protocol.

## Phần chưa được xác minh trong đợt này

- Chưa chứng minh Q2 của TARViLeg loại được contamination; không có claim như vậy được xác nhận từ P13–P21.
- Chưa chọn được mô hình tốt nhất cho dữ liệu TARViLeg vì chưa chạy phép so sánh tương ứng.
- Chưa xác nhận venue phản biện cho TIDE; workshop của FiscalQA chỉ được ghi theo thông báo của tác giả.
- Chưa khảo sát toàn bộ quy định pháp luật chuyên ngành về áp dụng theo thời gian.
