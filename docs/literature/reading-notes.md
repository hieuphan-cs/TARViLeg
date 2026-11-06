# Ghi chú đọc nghiên cứu cho TARViLeg

Ngày đọc: 03/11/2026. Phạm vi: temporal retrieval, legal retrieval benchmarks, dense/hybrid retrieval và query expansion. Mỗi mục tách nội dung nguồn với **suy luận áp dụng**. Không có thí nghiệm TARViLeg mới được chạy trong đợt đọc này.

## P01. TimelyRAG

**Metadata:** Nam và cộng sự, 2026; arXiv:2609.11572v1. Chưa xác nhận Findings EMNLP 2026 từ proceedings. [Toàn văn](https://arxiv.org/html/2609.11572v1), [repo tác giả](https://github.com/kaist-dmlab/TimelyRAG).

**Đã đọc:** §3–5, phần giới hạn và các mục phụ lục liên quan.

**Nội dung nguồn:** Xử lý các phiên bản tài liệu giữ nhiều nội dung cũ nhưng thay đổi điều khoản. Framework lấy ứng viên bằng retriever nền, rồi rerank theo khoảng cách thời gian và mức tương thích; có cân bằng tín hiệu theo query, xử lý granularity và fallback. Đánh giá retrieval/generation, ablation và độ nhạy candidate pool trên TimelyQABench cùng dữ liệu bổ sung.

**Suy luận áp dụng:** Cần so sánh rất sát với scoring khoảng hiệu lực của TARViLeg. Chỉ dùng một temporal gate không mặc nhiên tái lập TimelyRAG; không thể mặc định tên này nghĩa là BM25+Dense. Các cơ chế xử lý thời gian thiếu và trọng số phải được mô tả riêng.

## P02. TimeR4

**Metadata:** Qian và cộng sự, EMNLP 2024, tr. 6942–6952; DOI `10.18653/v1/2024.emnlp-main.394`. [Bản công bố](https://aclanthology.org/2024.emnlp-main.394/), [toàn văn](https://aclanthology.org/2024.emnlp-main.394.pdf).

**Đã đọc:** §4–5 và Limitations.

**Nội dung nguồn:** Retrieve–rewrite–retrieve–rerank cho QA trên temporal knowledge graph. Retrieval nền cung cấp thông tin để làm rõ thời gian; retriever được huấn luyện với tín hiệu thời gian và rerank fact theo ràng buộc. Thực nghiệm trên MultiTQ và TimeQuestions; giới hạn gồm truy hồi fact phức tạp và chuẩn hóa định dạng đáp án.

**Suy luận áp dụng:** Tách đánh giá hiểu thời gian khỏi đánh giá ranking. Rewrite để giải quyết ràng buộc thời gian khác Q2 paraphrase dùng kiểm tra độ nhạy. Không nhận kết quả trên fact của graph là bằng chứng về đoạn luật Việt Nam hoặc pháp luật áp dụng.

## P03. Time-Based Language Models

**Metadata:** Xiaoyan Li; W. Bruce Croft, CIKM 2003, tr. 469–475; DOI `10.1145/956863.956951`. [Toàn văn tác giả](https://ciir.cs.umass.edu/pubfiles/ir-277.pdf), [publisher](https://doi.org/10.1145/956863.956951).

**Đã đọc:** §3.3, §4 và §6.

**Nội dung nguồn:** Đưa thời gian vào prior của document trong query-likelihood/relevance language models. Phân biệt query ưu tiên gần đây và query hướng tới giai đoạn quá khứ; thực nghiệm dùng các nhóm TREC title queries tương ứng. Thời gian liên quan đến ngày tạo tài liệu, không phải mô hình đầy đủ về khoảng hiệu lực pháp luật.

**Suy luận áp dụng:** Dùng làm nguồn cho baseline thiên về recency. Nếu áp dụng decay lên BM25 thì ghi là baseline điều chỉnh từ ý tưởng của bài; không gọi đó là tái lập nguyên phương pháp Li–Croft. Văn bản mới nhất không mặc nhiên phù hợp một sự kiện quá khứ.

## P04. TREC-COVID

**Metadata:** Voorhees và cộng sự; SIGIR Forum 54(1), DOI `10.1145/3451964.3451965`. NIST ghi công bố năm 2021; footer số tạp chí ghi June 2020. [NIST](https://www.nist.gov/publications/trec-covid-constructing-pandemic-information-retrieval-test-collection), [toàn văn](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=930360).

**Đã đọc:** §2–4, đặc biệt Documents, Relevance Judgments và Challenges.

**Nội dung nguồn:** Test collection gồm documents, topics và judgments. Corpus thay đổi qua các round; judgment gắn với phiên bản được chấm. Chuyên gia đánh relevance từ pooled runs. Bài phân tích bất định do nhãn thiếu, tài liệu đổi nội dung và sự khác nhau giữa assessors.

**Suy luận áp dụng:** Gold của TARViLeg cần gắn với phiên bản query/chunk/thời điểm. Khi đổi dữ liệu phải xét lại judgments. Kế thừa cách tổ chức và kiểm soát phiên bản, không nhận TREC-COVID là mô hình hiệu lực pháp luật hoặc nguồn của temporal scoring hiện tại.

## P05. LegalBench-RAG

**Metadata:** Nicholas Pipitone; Ghita Houir Alami, arXiv 2024; `2408.10343`. Chưa xác nhận venue phản biện. [Toàn văn v1](https://arxiv.org/html/2408.10343v1), [repo tác giả](https://github.com/zeroentropy-ai/legalbenchrag).

**Đã đọc:** §3.1–3.5, §4–5 và code metric chính thức.

**Nội dung nguồn:** Truy hồi snippet từ hợp đồng/chính sách; chứng cứ được ánh xạ về file và vị trí ký tự. Kế thừa nhiều dataset pháp lý, có kiểm tra thủ công và một số bước hỗ trợ bằng LLM. Evaluation xem độ chính xác/bao phủ của các span; có giới hạn về gold thuộc một tài liệu. Abstract ghi 6.858 QA nhưng §3.3 ghi 6.889.

**Suy luận áp dụng:** Truy vết gold về đoạn nguồn và định danh ổn định; citation không tự chứng minh relevance đầy đủ. Không buộc TARViLeg đổi sang metric ký tự, cũng không suy ra chất lượng xử lý hiệu lực hay paraphrase từ bài này.

## P06. LeCaRDv2

**Metadata:** Haitao Li và cộng sự, SIGIR 2024, tr. 2251–2260; DOI `10.1145/3626772.3657887`. [Publisher](https://doi.org/10.1145/3626772.3657887), [preprint v1 đã đọc](https://arxiv.org/html/2310.17609v1), [repo](https://github.com/THUIR/LeCaRDv2).

**Đã đọc:** §3.1–3.7 và §4 của preprint; chưa đối chiếu toàn bộ bản proceedings.

**Nội dung nguồn:** Case-to-case retrieval tiếng Trung, khác truy hồi đoạn quy phạm. Pooling nhiều tín hiệu để chuyên gia chấm relevance; có tiêu chí và kiểm tra đồng thuận. Thực nghiệm retrieval trên corpus, đồng thời cung cấp pool cho ranking. Nhãn từ pooling không mặc nhiên bao phủ mọi case liên quan.

**Suy luận áp dụng:** Phân biệt ba tập: corpus tìm kiếm, pool để annotation, pool đầu vào reranking. Không lấy kết quả 25 ứng viên của TARViLeg làm hiệu quả toàn corpus. Có thể học cách chọn distractor và hướng dẫn gán nhãn, không sao chép metric/cutoff hoặc nhận đã giải quyết temporal validity.

## P07. A Summary of the ALQAC 2025 Competition

**Metadata:** Do và cộng sự, KSE 2025, tr. 477–482; DOI `10.1109/KSE68178.2025.11309650`. [Publisher](https://doi.org/10.1109/KSE68178.2025.11309650), [proceedings chính thức](https://kse2025.kse-conferences.org/wp-content/uploads/sites/10/2025/10/kse-2025-proceedings.pdf).

**Đã đọc:** Toàn bộ sáu trang; PDF trang 502–507, đánh số từ 1.

**Nội dung nguồn:** Tách retrieval Điều luật và QA thành task riêng. Retrieval dùng cặp law/article ID và macro-F2; relevance xét khả năng dùng Điều để trả lời. Quy trình dữ liệu có guideline, review và kiểm tra chuyên gia. Table II có thống kê public-test max/average chưa nhất quán.

**Suy luận áp dụng:** Cần tiêu chí nhãn và trạng thái thẩm định rõ; sửa exact matching Điều và chuẩn hóa ID. Không gọi mọi nhãn tự động là expert-validated. Điểm leaderboard không so trực tiếp với TARViLeg vì đơn vị, corpus và metric khác nhau.

## P08. ViLegalExpert

**Metadata:** Dat Tien Nguyen và cộng sự, arXiv:2609.39189v1, 30/09/2026; chưa xác nhận venue phản biện. [Metadata](https://arxiv.org/abs/2609.39189), [toàn văn](https://arxiv.org/pdf/2609.39189).

**Đã đọc:** §3–6 và các bảng dataset/results.

**Nội dung nguồn:** Benchmark tiếng Việt từ tư vấn thực tế, nối câu hỏi với chứng cứ được tác giả mô tả là có chuyên gia kiểm tra. Tách retrieval, extractive QA và abstractive QA. Bản v1 có số QA không nhất quán giữa abstract, bảng và nội dung; nhãn “BM25 (Dense)” cũng chưa giải thích đủ implementation.

**Suy luận áp dụng:** Đây là nghiên cứu gần đề tài cần đối chiếu khi viết research gap; không khẳng định chưa có benchmark từ câu hỏi pháp luật thực tế. Không sao chép bảng điểm hoặc thống kê chưa đối chiếu artifact; khác biệt về target time và validity phải được kiểm chứng cụ thể.

## P09. Reciprocal Rank Fusion

**Metadata:** Cormack; Clarke; Büttcher, SIGIR 2009, tr. 758–759; DOI `10.1145/1571941.1572114`. [Toàn văn tác giả](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf).

**Đã đọc:** Cả hai trang, §1–2 và Tables 1–3.

**Nội dung nguồn:** Fusion bằng tổng `1 / (k + rank)` trên các ranking. Hợp nhất thứ hạng nên không cần đưa raw scores về cùng thang. Bài chọn `k=60` qua pilot; thực nghiệm có các trường hợp phương pháp khác nhỉnh hơn. Không đánh giá legal validity.

**Suy luận áp dụng:** Baseline RRF cần hai ranking đúng, candidate cutoff và xử lý hòa điểm/tài liệu vắng mặt rõ. `k=60` không bảo đảm hơn từng retriever trên TARViLeg. Phải chốt BM25 và dense trước khi diễn giải kết quả hybrid.

## P10. Sentence-BERT

**Metadata:** Nils Reimers; Iryna Gurevych, EMNLP-IJCNLP 2019, tr. 3982–3992; DOI `10.18653/v1/D19-1410`. [Metadata](https://aclanthology.org/D19-1410/), [toàn văn](https://aclanthology.org/D19-1410.pdf).

**Đã đọc:** §3–7, model/training, evaluation, ablation và efficiency.

**Nội dung nguồn:** Encoder chia sẻ trọng số và pooling tạo vector câu để so sánh bằng cosine. Thử nghiệm semantic similarity và transfer; kết quả khác miền cho thấy embedding không bảo đảm tổng quát hóa. Bài không xác nhận model phù hợp tiếng Việt hoặc hiệu lực pháp luật.

**Suy luận áp dụng:** Dense baseline cần ghi encoder/checkpoint, pooling, normalization và similarity. Token/ngram overlap không phải dense embedding. Cosine cao giữa Q1–Q2 không đủ xác nhận giữ đúng chủ thể, tình tiết, con số và quan hệ thời gian.

## P11. BEIR

**Metadata:** Thakur và cộng sự, NeurIPS Datasets and Benchmarks 2021. [Proceedings](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html), [toàn văn](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/65b9eea6e1cc6bb9f0cd2a47751a186f-Paper-round2.pdf).

**Đã đọc:** §3–6, §8, Tables 1–4.

**Nội dung nguồn:** Đánh giá zero-shot retrieval trên nhiều dataset và kiến trúc; chuẩn hóa corpus–queries–qrels, dùng nDCG@10. Phân tích selection bias do nhãn chưa đầy đủ, gồm chấm bổ sung kết quả retrieval. Giới hạn bao phủ ngôn ngữ và văn bản dài được nêu rõ.

**Suy luận áp dụng:** Chưa được chấm khác không liên quan; gold ít không mặc nhiên đầy đủ. Cố định tập đánh giá, preprocessing và cấu hình retriever trước so sánh. BM25 cần chỉ mục/thống kê tương ứng. DOI arXiv của BEIR không phải DOI proceedings; không gán thêm thông tin xuất bản chưa xác minh.

## P12. Query2doc

**Metadata:** Liang Wang; Nan Yang; Furu Wei, EMNLP 2023, tr. 9414–9423; DOI `10.18653/v1/2023.emnlp-main.585`. [Metadata](https://aclanthology.org/2023.emnlp-main.585/), [toàn văn](https://aclanthology.org/2023.emnlp-main.585.pdf).

**Đã đọc:** §2–4 và Limitations.

**Nội dung nguồn:** LLM sinh pseudo-document rồi nối với query, nhằm bổ sung tín hiệu truy hồi. So sánh sparse/dense trên MS MARCO, TREC DL và một số tập BEIR; lợi ích không đồng đều. Case analysis cho thấy nội dung sinh có thể sai thực tế; mở rộng query và gọi LLM tăng độ trễ.

**Suy luận áp dụng:** Query expansion nhằm cải thiện retrieval khác Q2 paraphrase để đánh giá. Không đưa tri thức pháp lý hoặc ngày mới vào Q2 rồi vẫn xem là cùng information need. Bài không chứng minh paraphrase loại được contamination hoặc bảo toàn toàn bộ tình tiết.

## Nguồn bổ sung: thuật ngữ temporal database

Đọc có giới hạn §2.1, §2.2 và §2.7 của *Proposed Temporal Database Concepts—May 1993*, Jensen (editor) và cộng sự. [Bản tác giả](https://rts.cs.arizona.edu/pubs/1993_jensenITDw.pdf).

Valid time mô tả lúc fact đúng trong thực tại được mô hình hóa; transaction time mô tả lúc fact được lưu trong database. Vì vậy, ngày ban hành không tự là transaction time. Đây là kiểm tra thuật ngữ, không phải đánh giá thuật toán truy hồi hay mô hình pháp lý đầy đủ.

## Những điểm cần hiệu chỉnh trong REFERENCES.md cũ

Các mục dưới đây là kết quả đối chiếu; file cũ chưa bị sửa.

| Khẳng định cũ | Cách sử dụng sau kiểm tra |
|---|---|
| Mọi tài liệu đã được xác thực 100% | Bỏ mức chắc chắn tuyệt đối; mỗi claim cần nguồn và mức kiểm tra riêng. |
| TimelyRAG là Findings EMNLP 2026 | Xác nhận được preprint P01; chưa xác nhận venue từ proceedings. |
| TimelyRAG mặc định là BM25+Dense+temporal gate | Đối chiếu framework gốc P01; baseline rút gọn phải ghi là adaptation. |
| Phiên bản văn bản giữ 95–99% nội dung | Chưa xác minh được tỷ lệ này; không dùng làm số liệu. |
| TimeR4 giảm triệt để temporal hallucination | P02 không cho phép kết luận loại bỏ mọi lỗi thời gian. |
| promulgation_date là transaction time | Không đúng định nghĩa database; xem nguồn thuật ngữ bổ sung. |
| Có paper là có implementation tương ứng trong src/ | Phải kiểm tra đúng commit; đường dẫn lịch sử không xác nhận source hiện tại. |
| LegalBench là nguồn trực tiếp của HNR@1 | Đợt đọc này chưa xác nhận attribution đó; không trích như đã kiểm chứng. |

Các quan hệ kế thừa BM25+, MiniLM, BiTimeBERT, COLIEE và LegalBench trong file cũ chưa được kiểm tra đầy đủ ở đợt này. Không xem danh mục hiện tại là xác nhận thay cho việc đọc và đối chiếu từng công trình.

## Tổng hợp cho công việc tiếp theo

Đây là đề xuất của người đọc cho TARViLeg, không phải kết quả thực nghiệm:

1. Chốt task và đơn vị retrieval, tránh đánh đồng retrieval, reranking và QA.
2. Đóng phiên bản query–target time–chunk–judgments và có trạng thái kiểm định nhãn.
3. Giữ topical relevance và temporal compatibility đủ tách biệt để phân tích lỗi.
4. Chỉ gọi là tái lập baseline khi cơ chế và điều kiện khớp nguồn; nếu điều chỉnh, công khai phần điều chỉnh.
5. Kiểm định Q1–Q2 trước khi diễn giải chênh lệch điểm là ảnh hưởng của cách diễn đạt.
6. Báo cả trường hợp temporal scoring làm tốt hơn và làm kém đi sau khi có dữ liệu hợp lệ.
7. Số liệu của paper khác chỉ dùng để hiểu bài đó; không dùng làm kết quả hoặc mức kỳ vọng của TARViLeg.
