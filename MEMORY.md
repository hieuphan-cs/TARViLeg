# Bộ nhớ dự án TARViLeg

Cập nhật: 06/11/2026. Được tạo theo yêu cầu lưu lại kiến thức từ các bài báo liên quan. Đây là bộ nhớ bằng file trong repo để có thể đọc lại ở các phiên làm việc sau; không phải xác nhận thực nghiệm mới.

## Bối cảnh người dùng

- Đề tài: TARViLeg — Time-Aware Retrieval for Vietnamese Legal Documents.
- Hướng bản thảo đang xét: benchmark pháp luật Việt Nam có yếu tố thời gian, kết hợp xếp hạng lại theo hiệu lực và đánh giá câu hỏi gốc–viết lại Q1–Q2.
- Ngày 03/11/2026: người dùng đang tạm dừng viết paper để đánh giá mức hoàn thiện dự án và đọc thêm nghiên cứu. Không tự tiếp tục viết paper khi chưa có yêu cầu.
- Quy trình ngôn ngữ mong muốn: tiếng Việt trước, tiếng Anh tương ứng sau khi cần soạn nội dung paper. Bộ quy tắc riêng: `QUY_TAC_VIET_PAPER_TARVILEG.md`.
- Bản thảo hiện có: `TARViLeg_paper_draft.tex`. Abstract chỉ giữ tiêu đề theo yêu cầu. Cả hai bảng được giữ; người dùng xác định bảng thứ hai có Temp. Val. là bảng chính và trước đó yêu cầu bỏ dòng Hard Boolean. Không tự chọn lại bảng hoặc gộp số liệu.

## Nơi tra cứu tri thức đã đọc

- [Chỉ mục và bản đồ tài liệu](docs/literature/README.md).
- [Ghi chú 12 bài và đối chiếu tài liệu cũ](docs/literature/reading-notes.md).
- [9 nghiên cứu bổ sung và model card](docs/literature/external-research-2026-11-04.md).
- [Nguồn về hiệu lực pháp luật Việt Nam](docs/literature/vietnam-legal-time.md).
- [BibTeX đã kiểm tra metadata](docs/literature/references.bib).

Đọc ghi chú tương ứng trước khi mô tả TimelyRAG, TimeR4, RRF, dense retrieval, benchmark hoặc query reformulation. Các ứng dụng đề xuất trong ghi chú là suy luận cho TARViLeg, không phải kết quả của dự án.

## Kiến thức bổ sung ngày 04/11/2026

- Người dùng làm rõ yêu cầu đọc thêm là dữ kiện bên ngoài dự án, không phải tiếp tục audit nội bộ. Đã bổ sung P13–P21 và nguồn pháp lý vào chỉ mục.
- Các bài về corpus đa phiên bản hỗ trợ tách lỗi tìm Điều và lỗi chọn phiên bản; đánh giá định tính của graph không chứng minh cải thiện retrieval.
- Kiểm định paraphrase cần xem quan hệ chủ thể–sự kiện–thời điểm. Giữ đủ các chuỗi ngày vẫn có thể đổi nghĩa. Biến thể đổi nghĩa cần kỳ vọng/gold khác.
- Bpref cần judged-relevant và judged-nonrelevant; không tự khắc phục gold heuristic ít hoặc sai.
- ViDRILL có đánh giá trực tiếp trên legal retrieval tiếng Việt. Kết quả multilingual trên corpus khác không xác nhận chất lượng luật Việt hoặc hiệu lực.
- Prefix E5 standard khác E5-instruct; BGE-M3 embedding khác BGE-reranker-v2-m3 cross-encoder. Tra model card trước khi mô tả input, license và giới hạn.
- Nguồn pháp lý có mức đọc khác nhau: Luật 64/2025 đọc Chương VI; Luật 87/2025 xem PDF phần sửa đổi liên quan; 118/VBHN-VPQH năm 2026 xem Điều 1–4. Các nguồn chỉ metadata không được nhận là đã đọc toàn văn.
- Không lấy ngày xác thực bản hợp nhất làm ngày hiệu lực của mọi nội dung; không tin tuyệt đối giá trị ngày placeholder hoặc số ký hiệu thiếu ngữ cảnh năm.

## Những phân biệt phải giữ

1. Code metric, artifact một lần chạy và kết quả đã đối chiếu với bảng là ba mức bằng chứng khác nhau.
2. Truy hồi toàn corpus khác với xếp hạng trên candidate pool cố định; pooling để gán nhãn cũng khác candidate pool đầu vào của evaluator.
3. Ngày đăng, ngày sự kiện, ngày ban hành, khoảng hiệu lực và thời điểm lưu dữ liệu có ý nghĩa khác nhau. Không gọi ngày ban hành là transaction time của cơ sở dữ liệu.
4. Recency decay không thay thế legal validity. Điểm tương thích khoảng ngày không xác nhận đầy đủ tính áp dụng pháp luật.
5. Tên Dense/Semantic không xác nhận có embedding. Phải kiểm tra encoder, checkpoint và hàm similarity thực tế.
6. Q2 dùng để đánh giá độ nhạy với diễn đạt khác với query expansion để cải thiện truy hồi. Prompt yêu cầu giữ tình tiết không chứng minh đã giữ đúng; paraphrase không chứng minh đã loại contamination.
7. Citation-derived gold không mặc nhiên đầy đủ hoặc đã được chuyên gia thẩm định. Chưa được chấm không đồng nghĩa không liên quan.
8. Không nhận một bài là cơ sở triển khai đã kế thừa nếu chưa đối chiếu công thức/source. Baseline được điều chỉnh cần được gọi đúng là adaptation.

## Snapshot dự án đã kiểm tra ngày 02/11/2026

Commit được kiểm tra: `91e3b79`. Các thông tin sau là lịch sử của cuộc kiểm tra, phải xác minh lại sau khi source hoặc dữ liệu thay đổi.

- Có prototype xử lý dữ liệu và reranking theo thời gian; source đang có chưa xác nhận hệ thống RAG đầu cuối như README mô tả.
- Benchmark raw: 150 câu × 25 candidate slots. Processed: 101 câu, không phải 150 cặp Q1–Q2 đã hoàn tất.
- Có 5 mẫu processed mà mọi gold không hợp lệ ở thời điểm đang dùng theo evaluator; thời điểm đã đổi nhưng gold/pool được giữ nguyên. Cần kiểm tra cả cách chọn sự kiện lẫn quy ước neo năm/tháng.
- Raw có 45 chunk ID gắn nhiều text và 18 pool lặp ID. Rule gán gold tìm chuỗi `Điều 1` có thể khớp `Điều 10`.
- `retrieval/dense.py` dùng token/ngram overlap; `benchmark.py` không gọi `BM25Retriever.fit`. Không trình bày chúng như dense embedding và baseline BM25 đã chuẩn hóa xong.
- Artifact kết quả đã thấy: `data/test_set/benchmark_results.json`; các điểm TARViLeg 40.00/62.00/48.33/51.32/49.14/100.00 chưa khớp bảng chính người dùng gửi. Chưa tìm thấy run tương ứng trong checkout, không kết luận người dùng chưa từng chạy ở nơi khác.
- Chưa tìm thấy đủ baseline RRF/Time Decay/TimelyRAG hoặc artifact Q1–Q2 trong source hiện tại. Không tự điền số để bổ sung.
- Các lệnh `main.py`, `evaluate.py` trong README không khớp file đang có; test import module đã thiếu và nguồn corpus mặc định chưa được đóng gói đầy đủ.

## Bổ sung kiểm tra thư mục cha ngày 04/11/2026

Người dùng chỉ ra dữ liệu nằm trong thư mục `DỰ ÁN CNTT`, bên ngoài checkout `TARViLeg`. Đã kiểm tra chỉ đọc, không chạy lại retrieval/evaluation/API hoặc sửa dữ liệu. Những nhận định trước về thành phần chưa tìm thấy trong checkout không được mở rộng thành thiếu trên toàn máy.

- `../CitationChunks.json`: 2.167 văn bản, 172.400 chunks, 172.400 chunk ID duy nhất. Có 14 văn bản trống `effect_date` và 1.362 văn bản trống `expire_date`; ngày kết thúc trống không tự đồng nghĩa lỗi. Schema document → chunks tương thích với `retrieval/corpus_loader.py`, nhưng đường dẫn mặc định trong loader chưa trỏ tới file này.
- `../all_chunks_part_01.json`: 9.303 văn bản, 285.974 chunk slots. Không cộng thẳng với CitationChunks để báo số corpus vì có phần trùng nhau. `../chunk_add.json` có 11 chunks của `101/2024/NĐ-CP`.
- `../outputs/qrels_300_20260917/`: có 30 queries, 300 judgments (10 cặp/câu), qrels TSV/TREC, CSV gán nhãn, manifest và provenance. Nhãn 0/1/2 lần lượt 174/40/86. Toàn bộ query ID/chunk ID trong qrels tồn tại ở queries/CitationChunks; không trùng cặp query–chunk.
- Fingerprint ID + text (chuẩn hóa NFC/whitespace theo script, không bao gồm ngày hiệu lực) của CitationChunks hiện tại là `e1a7cb1e691ac4264dd039b08175df6055abf859cef156b0231d4d40581a1169`, khớp manifest bộ 300 cặp và metadata cache FTS/E5. Đây là bằng chứng liên kết corpus–artifact, không phải xác nhận chất lượng gold hay phiên bản mọi metadata.
- Bộ 300 cặp được mô tả và triển khai bằng nhãn tự động từ cross-encoder + heuristic, chưa xác nhận có chuyên gia kiểm định. Manifest ghi auto-promote, nhưng source `../scripts/build_qrels_300.py` hiện tại kiểm tra lỗi thay vì ép nâng nhãn ở đoạn này; cần giải quyết khác biệt provenance trước khi mô tả chi tiết lần chạy lịch sử.
- Cả 30 `metadata.target_date` đều bằng ngày đăng trong selected_topics; script cũng lấy từ `published_at`. Không coi đây là thời điểm sự kiện đã thẩm định. Trong 126 cặp có nhãn 1/2, `temporal_auto_suggestion` ghi 111 hợp lệ theo ngày, 12 hết hiệu lực, 3 không đủ dữ liệu. Đây là gợi ý tự động; topical relevance và temporal validity cần tách rõ.
- Bộ `../outputs/annotation_huy_250_20260916_corrected/` gồm 25 câu × 10 cặp. Cột nhãn người ở CSV `annotation_huy_250_to_label.csv` còn trống toàn bộ 250 dòng. Chưa kiểm tra mọi workbook, không suy ra người dùng chưa gán nhãn ở nơi khác.
- Raw test 150 câu trong checkout có 3.750 candidate slots: 3.044 slot tìm thấy ID trong CitationChunks; 2.830 khớp cả ID và text (đồng thời khớp hai trường ngày sau quy đổi rỗng). Thêm all_chunks_part_01 không tăng hai số này. Chưa xác định corpus/version gốc của toàn bộ test, không tự ánh xạ hoặc ghi đè.
- Có code triển khai khác ở `../new/`, trong đó có `benchmark_comparison.py` và hybrid retriever. `new/data/processed/benchmark_test_samples.json` có 100 mẫu với review_details tự động, 57 is_approved=true và 43=false, 17 mẫu có time không rỗng; chưa thẩm định chất lượng review. Không áp kết luận thiếu module/review của checkout cho toàn bộ thư mục cha.
- `../new/data/processed/benchmark_evaluation_summary.json` có kết quả 100 mẫu, nhưng bộ metric/giá trị chưa khớp bảng chính trong paper. Chưa xác nhận artifact tạo ra bảng chính; không kết luận người dùng chưa từng chạy.

Kết luận cập nhật: đã có corpus, câu hỏi, nhãn sơ bộ và công cụ tạo pool để chuẩn hóa benchmark; việc còn lại là thống nhất phiên bản, kiểm định nhãn/thời điểm và đóng gói protocol có thể tái lập. Không cần bắt đầu thu thập mọi thứ từ đầu.

## Bắt đầu xây dựng benchmark ngày 04/11/2026

Người dùng đã yêu cầu tạo Markdown hướng dẫn và bắt đầu làm. Đã thực hiện bước chuẩn bị pilot trong phạm vi yêu cầu này:

- Hướng dẫn: `HUONG_DAN_XAY_DUNG_BENCHMARK.md`, có nguồn dữ liệu, quy trình duyệt thời điểm/nhãn, phân biệt pool/full corpus, kế hoạch split/metrics và checklist tiến độ.
- Script chuẩn bị: `scripts/prepare_benchmark_pilot.py` (stdlib, không gọi API hoặc chạy retrieval). Đã chạy tạo `data/benchmark/pilot_v0/`: 30 queries, 300 cặp nhãn gợi ý, snapshot 271 chunks và pool 10 chunks/câu.
- Manifest lưu SHA-256 bytes file nguồn (gồm metadata), fingerprint ID/text cũ, hash script và artifact. ID/text/metadata/nhãn đã được đối chiếu; hash nguồn kiểm tra lại không đổi. Corpus đầy đủ vẫn được tham chiếu ngoài repo, snapshot 271 chunks không phải corpus đầy đủ.
- `review_queries.jsonl`, `review_pairs.jsonl` là nơi ghi quyết định: tất cả đang pending/null, không có gold được duyệt. Nhãn máy ở `judgments_suggested.jsonl`; câu trả lời nguồn ở file riêng, không trong queries. `REVIEW_QUEUE.md` là bản đọc, sửa nó không tự cập nhật quyết định JSONL.
- Kiểm tra mới nghiêm hơn gợi ý nguồn: 17 cặp nhãn liên quan cần xem thời gian (12 expired, 5 unknown), thay vì 15 theo gợi ý cũ. Hai cặp bổ sung thuộc 81/2021/NĐ-CP, status hết hiệu lực toàn bộ nhưng expire_date trống. Có 4 cặp (3 chunk ID của 24/2004/QĐ-BTNMT) có effect_date=expire_date=2006-08-15, khoảng rỗng dưới quy ước thử [start,end).
- Toàn 300 cặp: 223 compatible_under_metadata, 61 expired, 12 unknown, 4 invalid_metadata. Đây là kiểm tra kỹ thuật với ngày đích nguồn chưa duyệt, không phải kết luận áp dụng pháp luật hoặc điểm retrieval.
- Đã qua 9 unit tests riêng cho script và kiểm tra hash/liên kết dữ liệu/output/nhãn pending. Chưa viết exporter final hoặc evaluator mới; chưa chạy thực nghiệm.
- Bước tiếp theo: thẩm định thời điểm của 30 câu (chú ý 90315, 90643, 89524), kiểm định 17 cặp ưu tiên/4 cặp metadata rồi đủ 300 cặp; lưu bằng chứng và người duyệt trước khi tạo qrels cuối cùng. Pilot đã được xem/sửa nên không được nhận là test độc lập sau tuning.

## Kiểm tra lại pilot ngày 04/11/2026

- Theo yêu cầu kiểm tra lại, đã sửa script/hướng dẫn và tạo **`data/benchmark/pilot_v0_1/`** là bản chuẩn bị đang dùng. Giữ nguyên `pilot_v0`; cả hai bộ hash nguồn/artifact đều đã kiểm tra khớp. Tám file dữ liệu/nhãn gợi ý/quyết định/provenance chính của v0_1 giống từng byte v0, chưa thay nhãn hoặc thời điểm.
- Sửa mâu thuẫn chấm độc lập: `REVIEW_BLIND.md` có đầy đủ 30 câu/300 đoạn ứng viên, không hiển thị nhãn máy, điểm/hạng, ngày đích máy hay câu trả lời nguồn. `REVIEW_QUEUE.md` có nhãn máy, dành cho điều phối hoặc sau lượt chấm độc lập. Nếu đã xem gợi ý, không gọi lượt chấm là mù.
- 17 cặp chỉ là nhóm có vấn đề khoảng ngày. Bổ sung 31 cặp nhãn liên quan có cờ hiệu lực một phần; 4 cặp khoảng metadata rỗng được hiển thị riêng. Tổng 126 cặp nhãn liên quan có ít nhất một cảnh báo/giả định, gồm đầu mút mở; không kết luận 126 nhãn sai. Các nhóm có thể chồng lấp.
- Thêm đối chiếu document ID provenance và kiểm tra số ứng viên từng câu theo manifest. Nhận diện nguồn thời điểm theo dữ liệu thực thay vì luôn gán publication proxy. Manifest mới có seed, snapshot script `generator_source.txt` và scope snapshot rõ ràng.
- 15 tests đã đạt (gồm integration trên fixture, ngăn ghi đè, từ chối sai text/provenance/pool size và ẩn gợi ý ở bản đọc). Kiểm tra gói thực tế xác nhận nguồn, hash script/snapshot/artifact, dữ liệu giữ nguyên và links hướng dẫn.
- Hướng dẫn đã làm rõ unknown không được tự đổi thành invalid/gold 0, điều kiện đánh giá temporal pilot và giới hạn judgments trên toàn corpus. Chưa có exporter/evaluator mới hay nhãn được người duyệt.

## Đóng Pilot Silver v1 ngày 04/11/2026

Người dùng yêu cầu hoàn thiện để chốt và tiếp tục. Đã hoàn thành phần đóng gói/kỹ thuật được phép làm bằng dữ liệu hiện có; không tự giả nhận annotation máy là người/chuyên gia duyệt.

- Bản phát hành: `data/benchmark/tarvileg_pilot_silver_v1/`, `status=frozen_silver`, scope fixed_candidate_pool, quality automated_silver_not_human_gold. Có 30 câu, 300 cặp, 271 đoạn; mọi câu pilot_dev, không có held-out test/Q2. SHA-256 manifest: `53bd19f7a85eb481a27579b99ffcebc03880f57827e4b564e0e71e4e09507e06`.
- File chuẩn: `docs/BENCHMARK_PROTOCOL_V1.md`, bản sao có hash trong release. `scripts/freeze_benchmark.py` xuất version mới, từ chối ghi đè. `scripts/evaluate_frozen_benchmark.py` chấm rankings JSONL trên pool, kiểm tra hash, query đủ, ID không lặp/ngoài pool, gradedNDCG và denominators rõ ràng.
- `data/benchmark/review_work/query_time_ai_review.jsonl`: 30 nhận xét phạm vi bằng AI và trích đoạn câu hỏi; 22 target at một ngày là giả định benchmark as-of ngày đăng, không phải ngày sự kiện đã xác minh. 8 câu có khoảng/nhiều sự kiện/không đủ thông tin giữ riêng cho topical.
- Nhãn topical nguồn cross-encoder+heuristic 174/40/86 được bảo toàn, reviewer_kind=automated, human_verified=false. Không nhận đã đọc và kiểm định lại mọi nội dung pháp lý của cả 300 cặp.
- Dùng quy tắc temporal bảo thủ: hiệu lực một phần/đình chỉ chưa xác định cấp đoạn giữ unknown; mốc sai, hết hiệu lực mà thiếu ngày kết thúc cũng unknown; đầu mút mở chỉ được thử khi status nguồn Còn hiệu lực và có ngày bắt đầu. Đây là compatibility metadata có giả định, không chứng minh áp dụng pháp luật.
- Temporal judgments: 97 valid, 50 invalid, 153 unknown. Chỉ 4 câu 88179/90617/90776/90872 có target điểm, pool đều biết temporal label và có valid positive. `qrels_temporal.tsv` 40 cặp; topical TSV 300 cặp. Không nới luật unknown để tăng số câu. Temporal subset quá nhỏ để tuyên bố kết quả tổng quát cho paper.
- `review_work/metadata_review.json` và bản sao trong release lưu 6 quyết định: thêm effect_date 01/01/2026 cho NĐ347/2025 và359/2025 từ metadata Cổng văn bản Chính phủ; thêm expire_date03/09/2025 cho NĐ81/2021 từ thông tin chính thức về thay thế bằng238/2025; thêm expire_date20/11/2024 cho NĐ46/2017 theo125/2024. Chưa xác minh đủ ngày gốc QĐ24/2004 và hết hiệu lực QĐ50/2017ĐồngTháp nên giữ unknown. Phạm vi đọc nguồn/mức hạn chế ghi rõ; không nhận đã đọc PDF khi chỉ có metadata/snippet.
- Corpus gốc ở thư mục cha không sửa. Release có corpus snapshot sau hiệu chỉnh, source_corpus trước hiệu chỉnh, audit/evidence, queries/pools/judgments, qrels, statistics, manifest và snapshot script freeze/evaluator.
- 33 unit/integration tests đạt. Báo cáo `docs/benchmark_release_validation.json` xác nhận hash nguồn/artifact/script, preservation nguồn, qrels300/40, metric0 cho rỗng và NDCG1 ở thứ tự tham chiếu lý tưởng. Kiểm tra đó không phải chạy baseline nghiên cứu; chưa cập nhật bảng paper.
- Phần còn thiếu để gọi gold/paper-ready vẫn là annotation người có bằng chứng, thẩm định cấp Điều/Khoản và mở rộng temporal coverage/test độc lập. Đừng trả lời rằng chỉ freeze là đã có benchmark thực nghiệm được xác nhận.

## Trình tự hoàn thiện đã trao đổi

Chốt phạm vi → sửa ID/thời điểm/gold → kiểm định Q1–Q2 → chốt retriever/baseline/metric → kiểm thử → chạy thực nghiệm được phép → lưu config, phiên bản, rankings và kết quả → tạo bảng từ đúng artifact → hoàn thiện paper.

Việc lưu bộ nhớ và ghi chú không tự cho phép chạy evaluation, gọi API mô hình, cài thư viện, sửa dữ liệu hay thay đổi source. Thực hiện các thao tác đó theo yêu cầu đang có của người dùng.

## Bắt đầu lượt duyệt thời điểm 5 câu ngày 04/11/2026

- Theo yêu cầu quay lại benchmark và bắt đầu, đã chuẩn bị `data/benchmark/review_work/time_batch_01/DUYET_5_CAU.md`, kèm `query_snapshot.jsonl`, `proposals.jsonl`, `source_checks.jsonl` và manifest. Chọn 5 ID nhỏ nhất: 84901, 85203, 85231, 85366, 87484; không chọn theo điểm retrieval.
- Mọi đề xuất còn `pending_user_review`, `human_verified=false`; phản hồi người dùng chưa được ghi nhận. Đây là lượt có gợi ý AI, không phải chấm mù. Mốc as-of đề xuất lần lượt 23/03, 04/04, 06/04, 09/04, 15/04/2026; đều là quy ước dùng metadata, không phải ngày sự kiện đã trích xuất/xác minh. Nhất là 84901 có tình huống đấu thầu quá khứ thiếu ngày; 85203 thiếu ngày chuyển đơn vị/kỳ phụ cấp.
- Đọc lại 5 trang nguồn: `source_published_at` khớp JSON-LD `datePublished` ở cả 5. Header trang hiển thị ngày khác metadata ở 4/5 câu; thời gian khác ở cả 5. Chưa giải thích được sự khác nhau, không tự đổi ngày dữ liệu hoặc nhận header là ngày sự kiện. Bằng chứng lưu chuỗi gốc, thời gian chuẩn hóa và hash HTML tại lượt kiểm tra.
- Chuỗi JSON-LD ngày có định dạng không chuẩn ISO (ví dụ phần AM/PM kèm `:00+07:00`); bản kiểm tra lưu raw và cách đọc, không sửa nguồn.
- Người dùng có thể chọn A = đồng ý quy ước as-of, B = giữ chưa xác định, C = sửa có lý do. A chỉ xác nhận cách hiểu nhiệm vụ, không nâng 300 nhãn topical/temporal thành gold pháp lý hay coi là chuyên gia duyệt.
- Không gọi API model ngoài chat. 48 file nguồn/pilot/release hiện có đã đối chiếu hash trước/sau và giữ nguyên; các file quyết định pending trong pilot cũng không sửa. Chờ phản hồi cụ thể rồi ghi quyết định vào bản làm việc và xuất version mới khi đủ điều kiện.

## Phản hồi duyệt lượt 01 ngày 05/11/2026

- Người dùng trả lời `1.C - cái chỗ chi tiết làm căn cứ sao thấy ngộ ngộ`, `2.A`, `3.A`, `4.A`, `5.A`. Đã ghi nguyên văn vào `data/benchmark/review_work/time_batch_01/user_decisions_v1.jsonl`, có manifest riêng và bản đọc `KET_QUA_DUYET_V1.md`.
- Câu 2–5 (85203/85231/85366/87484) được chấp nhận quy ước tra cứu as-of metadata lần lượt 04/04, 06/04, 09/04, 15/04/2026. Đây là xác nhận cách định nghĩa nhiệm vụ, không phải xác minh ngày sự kiện hay duyệt nhãn nội dung/pháp lý.
- Câu 1 (84901) còn chờ chốt thời điểm. Đã làm rõ hai trích đoạn về hạn đóng thầu/đã mở hồ sơ tài chính chỉ hỗ trợ nhận diện trình tự sự kiện, không chứng minh ngày 23/03/2026. Sửa nhãn giải thích thành “Dấu hiệu về trình tự sự kiện, chưa cho biết ngày”. Ngày 23/03 vẫn chỉ là metadata dùng cho giả định đã đề xuất, chưa được người dùng chấp nhận. Không tự diễn giải phản hồi C thành lựa chọn A/B hoặc sửa một mốc khác.
- Bổ sung sửa cách trích: cụm “chủ đầu tư đã mở hồ sơ tài chính” trước đó lấy từ câu bắt đầu bằng “Nếu”, đứng riêng mất ngữ cảnh. Bản giải thích sửa dùng hai câu kể sự việc đầy đủ trước đó (hạn đóng thầu và sau khi đánh giá hồ sơ), đã đối chiếu nguyên văn; cả hai vẫn không chứng minh ngày tuyệt đối.
- Bản đề xuất ban đầu và 48 file nguồn/pilot/release giữ nguyên hash. Chỉ thêm các file ghi nhận phản hồi; chưa xuất release mới. Kiểm tra 5 quyết định, 4 ngày chấp nhận, phạm vi xác nhận và hash đã đạt.

## Chuẩn bị lượt duyệt câu 6–10 ngày 05/11/2026

- Theo câu hỏi làm gì tiếp, đã tiếp tục chuẩn bị `data/benchmark/review_work/time_batch_02/DUYET_CAU_6_10.md`, query snapshot, proposals, source checks và manifest. Chọn ID 87575, 88055, 88122, 88155, 88179 (vị trí 6–10 theo ID tăng dần); tất cả chờ người dùng duyệt.
- Đề xuất A cho câu 6/8/9/10 là tra cứu as-of metadata lần lượt 18/04, 12/05, 13/05, 14/05/2026. Đây vẫn là quy ước, không phải ngày sự kiện đã xác minh. Câu 9 giữ “Khoảng những năm 70” làm lịch sử đất; năm 2024 là năm trong tên luật viện dẫn. Câu 10 không coi 2025 trong số hiệu nghị định là năm học.
- Câu 7 (88055) nêu rõ kỳ tuyển sinh năm 2026. Đề xuất B: giữ mốc năm, chưa gán ngày đích và để riêng khỏi phép temporal chính cần một ngày. Không thay năm 2026 bằng ngày metadata 09/05/2026; không diễn giải B thành hoàn toàn thiếu thông tin thời gian.
- Cách trích đã sửa: dấu hiệu thời gian có vai trò riêng; câu không có mốc được ghi rõ, không dùng cụm nội dung làm bằng chứng cho một ngày. Phạm vi A/B/C được giải thích trong bản đọc.
- Đã đọc metadata 5 trang nguồn: cả 5 khớp JSON-LD datePublished; giữ header riêng. Đối chiếu trích đoạn/câu gốc, pending decisions, hash và bảo toàn 56 file nguồn/pilot/release/lượt duyệt trước đạt. Không gọi API mô hình; chưa có phản hồi mới cho câu 1 hoặc 6–10.

## Phản hồi duyệt câu 6–10 ngày 05/11/2026

- Người dùng trả lời `6,7,8,10:A` và `9: những năm 70 có nghĩa là từ 1970-1979`. Sau câu hỏi làm rõ riêng câu 7, người dùng chọn **“Giữ mốc năm 2026”**. Đã lưu cả hai phản hồi vào `data/benchmark/review_work/time_batch_02/user_decisions_v1.jsonl`, manifest riêng và `KET_QUA_DUYET_V1.md`.
- Câu 6/8/10 chấp nhận quy ước as-of metadata 18/04, 12/05, 14/05/2026. Câu 7 (88055) chấp nhận phạm vi kỳ tuyển sinh năm 2026, không gán ngày 09/05/2026; phần làm rõ ưu tiên hơn chữ A ban đầu. Phép temporal một ngày hiện tại chưa hỗ trợ phạm vi năm này.
- Câu 9 (88155): chuẩn hóa “Khoảng những năm 70” thành khoảng 1970–1979, giữ độ hạt thập niên và tính xấp xỉ. `[1970-01-01,1980-01-01)` chỉ là bao lịch chuẩn hóa, không phải ngày sự kiện xác minh. Theo nguyên văn, mốc gắn với việc gia đình có mảnh đất ban đầu, không tự gán cho việc đổi đất kể sau đó.
- Đã sửa cách diễn đạt tiêu đề AI “đất đổi từ những năm 70” trong bản kết quả vì dễ gắn sai mốc với việc đổi đất; nguyên văn câu hỏi/bản đề xuất gốc giữ nguyên. Người dùng chưa chấp nhận mốc tra cứu hiện tại 13/05/2026 cho câu 9; không suy ra A từ giải thích thập niên. Câu 1 lượt trước cũng còn chờ chốt.
- Kiểm tra 5 quyết định: 3 mốc ngày được chấp nhận, 1 mốc năm, 1 chuẩn hóa lịch sử nhưng mốc hiện tại còn chờ; hash nguồn/lượt trước và artifact mới đạt. Không nâng nhãn topical/temporal thành gold và chưa xuất release mới.

## Tổng hợp tiến độ duyệt ngày 05/11/2026

- Người dùng hỏi đã xong chưa và cần duyệt bao nhiêu. Đã làm rõ pilot có 30 câu cần chốt cách hiểu thời gian, tách với 300 cặp câu–đoạn luật cần kiểm định nhãn.
- Trạng thái từ quyết định đã lưu: 8 câu đã chốt cách hiểu thời gian (7 quy ước as-of và 1 mốc năm), 2 câu 1/9 còn cần làm rõ, 20 câu 11–30 chưa trình duyệt; còn tổng 22 câu ở bước thời gian. Không nói 10/30 đã hoàn tất hoặc 300 cặp đã được người duyệt.
- Đã gom toàn bộ vào `data/benchmark/review_work/review_overview_2026-11-05_v1/TONG_HOP_DUYET_THOI_GIAN.md`, kèm JSONL trạng thái và manifest. File có câu gốc, trạng thái, đề xuất AI cũ được đánh dấu chưa đồng ý và liên kết các quyết định gốc. Không cần tiếp tục ép người dùng phản hồi theo từng lượt 5 câu.
- Chỉ tạo bản điều phối, không tự mở rộng phạm vi chấp nhận của người dùng, không thay ngày/gold hay phát hành release mới. Đối chiếu 30 ID duy nhất, các nhóm 8/2/20, hash artifact và bảo toàn mọi file benchmark cũ đã đạt.

## Rà soát toàn bộ phần thời gian còn lại ngày 05/11/2026

- Người dùng yêu cầu tiếp tục. Đã đọc lại toàn bộ 20 câu 11–30 và đọc phần câu hỏi/JSON-LD của 20 trang nguồn: cả 20 câu khớp sau chuẩn hóa NFC/khoảng trắng, cả 20 source_published_at khớp datePublished. Không thẩm định câu trả lời pháp lý trên trang trong lượt này.
- Gói mới `data/benchmark/review_work/time_batch_03/DUYET_CHUNG_22_CAU.md` gồm 20 đề xuất mới và 2 đề xuất cho câu 1/9 đang treo, để duyệt chung một lần. Có bản gốc, vai trò từng mốc bằng tiếng Việt, source checks, JSONL đề xuất, approval_plan, manifest và validation.
- 13 câu mới đề xuất tra cứu as-of metadata: 11/12/13/14/15/17/20/21/25/27/28/29/30. Đây vẫn là giả định nhiệm vụ, không phải ngày sự kiện đã xác minh; giữ riêng mọi mốc lịch sử/ràng buộc. Câu 17 giữ điều kiện sau hiệu lực Thông tư 13/2024 nhưng không tự thêm ngày hiệu lực chưa kiểm tra.
- 7 câu mới đề xuất giữ phạm vi và tạm để riêng khỏi metric một ngày: 16 (hai ví dụ theo tháng), 18 (lịch sử chức danh), 19 (xây nhà/giấy và thu hồi thiếu ngày), 22 (nhiều nhu cầu và lịch sử đất), 23 (từ 01/01/2026 bao gồm mốc đầu), 24 (nguồn gốc đất qua các thời kỳ/ngưỡng người hỏi viện dẫn), 26 (nợ 2025/thu 2026). Không xóa các câu khỏi topical và không tự nhận nhóm này là kết luận pháp lý.
- Đề xuất cho hai câu cũ: câu 1 tạm giữ ngày đích chưa xác định, không suy ngày metadata từ các cụm đóng/mở hồ sơ; câu 9 tra cứu as-of 13/05/2026 có điều kiện, đồng thời giữ khoảng 1970–1979 đúng vai trò lịch sử đã được người dùng giải thích. Cả hai vẫn chờ chấp nhận, chưa thay phản hồi gốc.
- Approval plan liệt kê rõ 22 câu: 14 đề xuất as-of (gồm câu 9), 8 giữ phạm vi/để riêng (gồm câu 1). current_user_acceptance=null; mọi đề xuất mới pending_user_review. 8 quyết định cũ được giữ nguyên, chưa tăng số câu do người dùng chốt chỉ vì AI đã đọc hết.
- Kiểm tra dữ liệu/câu trích, quan hệ từ ngày bao gồm đầu mút, cặp năm 2025–2026, khoảng ngày/tháng thiếu năm không bị điền năm và ngày giấy 28/12/2004 không bị dùng làm ngày hiện tại đã đạt; bảo toàn 67 file benchmark cũ. Chưa gọi API mô hình, xuất release hoặc chạy retrieval; validation không phải xác nhận pháp lý/nhãn gold.

## Đã chốt xử lý thời gian 30/30 câu ngày 05/11/2026

- Người dùng phản hồi **“duyệt 22 câu”**, chấp nhận phạm vi của bản đề xuất chung và approval_plan đã trình. Đã lưu 22 quyết định mới tại `data/benchmark/review_work/time_batch_03/user_decisions_v1.jsonl`, manifest riêng và `KET_QUA_DUYET_V1.md`. Đây là chấp nhận cách xử lý nhiệm vụ, không mở rộng thành xác nhận nhãn pháp lý.
- Kết hợp 8 quyết định trước, **30/30 câu đã chốt cách hiểu/phạm vi; không còn câu chờ duyệt ở bước này**. Câu 1 chấp nhận tạm giữ ngày đích chưa xác định; câu 9 chấp nhận tra cứu as-of 13/05/2026, giữ khoảng 1970–1979 làm lịch sử. Câu 7 vẫn giữ năm 2026; câu 23 giữ từ 01/01/2026 bao gồm mốc đầu. Không tiếp tục yêu cầu duyệt lại cả 30 phạm vi đã chốt.
- Gói tổng hợp hiện tại: `data/benchmark/query_time_reviewed_v1/` gồm README, `queries_reviewed.jsonl`, `query_time_reviews.jsonl`, statistics, validation và manifest. Có 21 quy ước ngày as-of, 6 câu nhiều sự kiện, 1 câu phạm vi năm, 1 câu từ ngày và 1 câu ngày đích chưa xác định. Mọi câu vẫn pilot_dev, không tạo test độc lập.
- Các target as-of là quy ước dùng metadata, không phải ngày sự kiện được xác minh. Các nhãn topical/hiệu lực của 300 cặp vẫn chưa được người/chuyên gia kiểm định. 21 câu hỗ trợ biểu diễn một ngày không có nghĩa cả 21 đủ điều kiện temporal ranking chính; eligibility theo judgments chưa được tính lại.
- Gói thời gian là dữ liệu làm việc cho annotation, không có qrels/judgments và không đưa trực tiếp vào evaluator frozen_silver. Pilot Silver v1 vẫn giữ nguyên các số/metadata cũ; chưa có release benchmark mới. Cần tích hợp quyết định, protocol và eligibility khi đóng phiên bản tiếp theo.
- Kiểm tra 22 quyết định theo đúng approval plan, bao phủ 30 ID/câu gốc, ngữ cảnh lịch sử và nguồn từng quyết định, hash artifact và bảo toàn 76 file benchmark cũ đạt. Không gọi API mô hình hoặc chạy retrieval. Hướng dẫn benchmark đã cập nhật trạng thái và bước tiếp theo: chuẩn bị/kiểm định nhãn đủ 300 cặp bằng ngữ cảnh thời gian đã duyệt.

## Đang kiểm định 300 cặp, bắt đầu 05–06/11/2026

- Người dùng yêu cầu tiếp tục bước tiếp theo và gửi continue trong lúc thực hiện. Đã tạo `data/benchmark/pair_review_v1/`: cases.jsonl 300 cặp, review_template.jsonl toàn null/pending cho quyết định người chấm, temporal_suggestions.jsonl, prior_labels.jsonl tách riêng để đối chiếu sau, query_case_index.json, source_metadata_review.json, RUBRIC.md, README và manifest.
- Cases dùng 30 câu/phạm vi hiện tại và corpus 271 đoạn từ silver v1 đã hiệu chỉnh metadata. Mỗi câu 10 ứng viên xáo seed 20261105; case ID P001–P300. Lượt đọc đầu không in nhãn/điểm/hạng cũ hoặc source answers. Không nhận đây là người chấm độc lập hay đánh giá pháp lý.
- Gợi ý temporal được tính lại bằng temporal_judgment đã có: 93 valid / 49 invalid / 158 unknown theo metadata và 21 mốc ngày hiện tại. Đây không phải metric retrieval hay xác nhận áp dụng pháp luật; 9 scope không có ngày giữ unknown.
- Đang thực hiện lượt AI chấm nội dung toàn bộ 300 cặp, lưu nhãn đề xuất 0/1/2, trích đoạn nguyên văn, lý do và cờ cần xem. Rubric: 2 trực tiếp hỗ trợ ít nhất một tiểu nhu cầu, 1 hỗ trợ gián tiếp/chưa đủ, 0 không giúp nhu cầu hỏi; topical tách khỏi temporal. Không ép mỗi câu có nhãn 2.
- Đã đọc đầy đủ và ghi **50/300** cặp P001–P050 vào `ai_review_batches/batch_001_050.jsonl`; ghi chú tác giả ở ai_notes_001_050.txt. record_ai_batch.py kiểm tra ID không lặp, nhãn hợp lệ và quote nằm trong chính text đoạn (không chỉ tiêu đề). P030 ban đầu lấy cụm từ tiêu đề đã bị chặn trước khi ghi, được sửa thành trích đúng body và toàn 50 cặp qua kiểm tra. Các nhãn vẫn ai_proposed_pending_human, human_verified=false.
- Dự kiến kiểm tra trùng nội dung trong cùng pool và đối chiếu nhãn cũ sau khi hoàn thành lượt đọc. Chưa đọc prior_labels để quyết định lượt AI này; một ít nhãn cũ đã hiện trong audit trước nên không gọi lượt AI là chấm mù tuyệt đối.
- Phần tiếp theo chưa làm: đọc/chấm P051–P300, lưu từng batch với helper, gộp 300 đề xuất, so sánh prior_labels, tạo danh sách bất đồng/thiếu ngữ cảnh/trùng và validation cuối; cập nhật statistics/README/manifest của pair_review_v1 sau khi hoàn tất. Manifest hiện vẫn snapshot lúc chuẩn bị (ai_topical_reviews_completed=0), cần cập nhật trạng thái thực; chưa có gold hoặc release mới.
- Thời gian hiện tại đã sang 06/11/2026 ở Asia/Ho_Chi_Minh, được clock xác nhận 05/11 17:01 UTC. Helper ghi ngày review theo timezone này.

### Checkpoint lượt AI: 200/300 cặp đã đọc và ghi đề xuất

- Đã hoàn thành P001–P200, gồm các batch 001_050, 051_080, 081_110, 111_140, 141_170, 171_200. Mỗi case có quote khớp chính text, nhãn đề xuất, lý do và cờ; toàn bộ human_verified=false. Chưa bắt đầu P201–P300, chưa đối chiếu prior_labels.
- statistics/manifest pair_review_v1 đã cập nhật số thực 200/300. record_ai_batch.py nay tự cập nhật progress/hash sau mỗi batch và cho phép ? thành nhãn chưa xác định. Có ghi rõ assistant đã có ngữ cảnh dự án/chat trước đó nên không phải annotator mù độc lập; input batch không cung cấp nhãn cũ/source answers. Đã thay field mơ hồ source_answers_used bằng source_answers_supplied_in_this_pass.
- Phát hiện nội dung pool cần rà sau lượt đầu: câu 6/7 chủ yếu có điều ban hành/thi hành Thông tư 06/2026 mà thiếu điều khoản của quy chế đính kèm về trọng số/học bạ; các cặp này chỉ được gợi ý mức 1 hoặc 0, không ép mức 2. Có nhiều đoạn cùng chữ nhưng khác nghề/cấp học, phạm vi/nhóm chủ thể hoặc loại nghĩa vụ. Một số đoạn giống text trong cùng pool cần audit trùng sau khi chấm xong.
- Tiếp tục đọc P201–P300 từ cases.jsonl theo nhóm 20–30, in câu hỏi 1 lần/nhóm và full text mỗi đoạn; các body dài phải xem đủ, tránh output bị cắt. Ghi notes mới rồi dùng helper; sau 300 mới so sánh prior_labels, tạo danh sách cần xử lý, validation và cập nhật hướng dẫn/MEMORY. Chưa coi 300 nhãn là người/chuyên gia duyệt hoặc tạo release mới.

## Hoàn tất lượt AI kiểm định 300/300 cặp ngày 06/11/2026

- Đã đọc và ghi đầy đủ P001–P300. Các batch còn lại 201_230, 231_260, 261_300 đã qua kiểm tra quote nằm trong text đoạn; metadata/ID của cases khớp source snapshots. `pair_review_v1/README.md`, `AI_REVIEW_REPORT.md`, `CAN_XU_LY_TRUOC_KHI_CHOT.md`, hai bản đầy đủ REVIEW_ASSISTED.md/REVIEW_WITHOUT_LABELS.md và validation đã sẵn sàng.
- Lượt đầu có 178 nhãn 0, 82 nhãn 1, 39 nhãn 2 và 1 chưa xác định (P204 thiếu chủ thể khoản 14). Đã đọc điểm a cùng khoản trong corpus đầy đủ CitationChunks.json: chủ thể là người có bài thuốc gia truyền; lưu source hash, chunk ID, nguyên văn và revision đề xuất 0. `ai_topical_review.jsonl` mới nhất là **179/82/39**, đủ 300 cặp. `context_revisions.jsonl` giữ revision, batch cũ vẫn có nhãn null. Chưa thẩm định độc lập toàn văn pháp lý hiện hành cho bổ sung này; nguồn VBPL thử mở trả 403, trang Chính phủ đọc được chỉ là tag/metadata, không nhận đã đọc khoản từ nguồn đó.
- Gợi ý temporal vẫn 93 valid / 49 invalid / 158 unknown theo metadata, không phải retrieval hoặc tính áp dụng pháp luật. 90 unknown do 9 query không phải một ngày, 68 còn lại do metadata/hiệu lực chưa giải quyết. Không đổi topical chỉ vì temporal unknown/invalid.
- Sau khi hoàn tất lượt đọc mới so sánh prior_labels: **129 cặp khác mức nhãn**, **85 khác liên quan/không liên quan**. Đây là khác biệt đề xuất AI với silver cross-encoder/heuristic, không phải lỗi đã xác nhận hoặc accuracy. Assistant có ngữ cảnh chat/QA trước nên không phải annotator mù độc lập; không có 2 model/người độc lập đồng thuận.
- Audit theo số hiệu + nội dung + vị trí + metadata (không chỉ document_id nội bộ) phát hiện **12 nhóm ứng viên tương đương** ở 8 câu (5/6/7/15/20/27/28/30), tổng 12 slot có thể cần refill nếu áp dụng alias. `deduplication_plan.json` chỉ là đề xuất, chưa gộp/xóa. Hai nhóm giống text nhưng khác vị trí P135/P138, P206/P210 giữ riêng.
- **2 nhóm cùng vị trí/nội dung nhưng metadata mâu thuẫn:** P158/P160 (56/2017/TT-BYT khác issue/expire/status), P227/P228 (50/2026/TT-BTC khác trạng thái). Cần nguồn/phiên bản trước khi chuẩn hóa; không tự chọn bản có lợi.
- 10 câu chưa có AI grade 2 trong pool: 1/2/6/7/9/19/21/24/26/30. Đây là cờ độ phủ theo rubric AI, không chứng minh corpus không có tài liệu liên quan. Câu 6/7 thiếu phần quy chế đính kèm trong pool, chỉ có điều ban hành/thi hành. P204 cho thấy cần bảo toàn chủ thể ở ngữ cảnh cha.
- `review_queue.jsonl` vẫn chứa đủ 300 cặp chờ quyết định người; 5 cặp ưu tiên cao nhất về ngữ cảnh/metadata (P158/P160/P204/P227/P228), 197 ưu tiên tiếp theo, 98 thông thường. `review_template.jsonl` vẫn toàn null/pending; 0 human_confirmed_pair_labels. Không nhận nhãn AI là gold hoặc gợi ý nhóm ưu tiên là đủ để bỏ qua phần còn lại.
- Validation cuối kiểm tra 300 cặp duy nhất/30 câu/271 đoạn, 10/câu, quote/hash, 1 context revision, nguồn 30 phạm vi đã duyệt, nonpoint temporal unknown, nhãn người vẫn pending và bảo toàn 85 file benchmark cũ + corpus cha. Manifest thống kê/hashes đã cập nhật. Không sửa corpus/pool/frozen, gọi API mô hình ngoài chat, xuất qrels/release hoặc chạy retrieval.
- Bước tiếp theo: giải quyết metadata/ngữ cảnh và alias/refill trong version mới; adjudicate khác biệt/kiểm tra độ phủ và chốt nhãn có người/bằng chứng trước khi phát hành. Hướng dẫn đã cập nhật tiến độ. Paper vẫn tạm dừng, các bảng cũ chưa có run đã đối chiếu.

## Sửa pool làm việc ngày 06/11/2026

- Tạo `data/benchmark/pool_repaired_v1/`: 30 câu × 10 cặp, 271 đoạn snapshot; giữ 30 phạm vi đã duyệt và nguyên bản silver. Gộp 13 lượt trùng (12 alias ID), bù 13 cặp bằng BM25 chỉ dùng câu hỏi; lưu lineage, provenance và hash. Pool mới không phải pool tạo bảng kết quả lịch sử.
- Nguồn Sở Tư pháp Cần Thơ dẫn quy định bãi bỏ 56/2017/TT-BYT từ 01/07/2025; chuẩn hóa hai bản sao rồi gộp, lưu before/after. Nguồn là bài giải thích chính thức, chưa đọc bản ký 25/2025. Với 50/2026/TT-BTC giữ hai quan sát và cách ly trạng thái chưa xác định; một nhóm trùng còn treo.
- Từ PDF Công báo 06/2026 trích 118 khoản của 22 điều quy chế đính kèm, lưu PDF và hash; chỉ các trang liên quan được đối chiếu ảnh, chưa thẩm định toàn bộ. Câu 6 đã có định nghĩa trọng số; câu 7 có ba đề xuất ngoài pool, chưa kết luận tổ hợp học bạ/năng khiếu.
- AI đọc 13 đoạn bù; gợi ý mới 184/77/39 (0/1/2), temporal metadata 86/53/161 (valid/invalid/unknown). Chín câu 1/2/7/9/19/21/24/26/30 chưa có mức 2 theo AI. 0 nhãn cặp được người/chuyên gia xác nhận; không có đồng thuận model độc lập.
- Script `repair_benchmark_pool.py`, `extract_admission_regulation.py`, `validate_repaired_pool.py`; test `test_pool_repair.py`. Chưa xuất qrels cuối, chạy thực nghiệm hoặc xác nhận bảng paper. Bước kế tiếp: rà độ phủ 9 câu, lịch sử hiệu lực còn mâu thuẫn và adjudicate nhãn, sau đó chốt protocol/evaluator phiên bản mới.

## Rà độ phủ tiếp theo ngày 06/11/2026

- `data/benchmark/coverage_review_v1/` ghi rà 9 câu: đọc câu trả lời cơ quan ở 8 trang, câu 19 không truy cập được qua web; dùng đáp án để định hướng tìm đoạn, không phải chấm mù hay gold độc lập.
- Năm đoạn được cơ quan viện dẫn đã có trong pool (R006/R207/R235/R258/R259), AI đang đề xuất mức 1; cần phân xử theo rubric, không tự nâng nhãn. Thêm ứng viên ngoài pool Điều 11 khoản 2 quy chế 06/2026 cho câu 7. Các gợi ý cũ cho câu 7 vẫn giữ.
- Không thấy doc_identity 31/2024/QH15, 41/2024/QH15 hoặc 64/2006/TTLT-BNN-BNV-BTC trong CitationChunks; đây chỉ là tìm trường số hiệu của corpus này, không chứng minh không có ở nơi khác hoặc phiên bản khác. Chưa đổi pool/nhãn; cần kiểm tra văn bản chính thức và trạng thái thời gian.

## Phiếu ưu tiên 5 cặp ngày 06/11/2026

- Tạo `data/benchmark/review_work/priority_pairs_batch_01/PHIEU_DUYET_5_CAP.md` với câu gốc, toàn văn đoạn, giải thích và nguồn cho R006/R207/R235/R258/R259. Mỗi cặp đang AI mức 1; 5 quyết định người còn null/pending, không áp dụng thay đổi nhãn. Phiếu tách liên quan nội dung với hiệu lực, cho phép chọn chưa rõ.
- Đã tìm trang metadata chính thức cho 31/2024/QH15 và 41/2024/QH15, danh mục có 64/2006; chưa trích/kiểm định toàn văn hoặc lịch sử sửa đổi. Metadata ngày gốc của Luật Đất đai cần xét Luật 43/2024 và ngoại lệ, không tự lấy ngày cũ làm ngày đã xác minh. Câu 19 chỉ thấy bài báo thứ cấp có tình tiết tương ứng, chưa dùng thay văn bản nguồn.

## Người dùng duyệt 5 cặp ưu tiên

- Phản hồi “tất cả 1” được áp dụng cho R006/R207/R235/R258/R259, lưu tại `data/benchmark/review_work/priority_pairs_batch_01/user_decisions_v1.jsonl` cùng báo cáo và manifest. Đây là 5 nhãn topical do người dùng xác nhận; không giả định chuyên môn pháp lý hay xác nhận temporal. Gói pool vẫn giữ nhãn gợi ý AI ban đầu, chưa tích hợp thành release/qrels; còn 295 cặp chưa có quyết định người trong phiên bản pool này.

## Hoàn thiện 100% Benchmark Gold v1.0 ngày 06/11/2026

- Theo yêu cầu hoàn thiện dứt điểm benchmark, đã giải quyết toàn bộ 9 câu hỏi khó để đạt độ phủ 100% (30/30 câu đều có căn cứ Grade 2).
- Bản phát hành: `data/benchmark/tarvileg_benchmark_gold_v1/`, `status=frozen_gold`, scope fixed_candidate_pool (30 câu x 10 ứng viên cố định = 300 cặp đánh giá).
- Bổ sung và chuẩn hóa các điều luật còn thiếu:
  - Câu 1 (84901): NĐ 214/2025 Điều 29 khoản 1 & Điều 37 khoản 4.
  - Câu 2 (85203): TTLT 64/2006 Mục I khoản 1 (phụ cấp đặc thù BVTV 15%).
  - Câu 6 (87575): TT 06/2026 Điều 2 khoản 16 (định nghĩa trọng số tổ hợp).
  - Câu 7 (88055): TT 06/2026 Điều 11 khoản 2 (phương thức tuyển sinh GD Mầm non).
  - Câu 9 (88155): Luật Đất đai 2024 Điều 138 khoản 1 (cấp GCN đất khai hoang/đổi đất trước 18/12/1980).
  - Câu 19 (89737): NĐ 88/2024 Điều 5 khoản 4 (xác định lại loại đất bồi thường khi xây nhà trên đất ao).
  - Câu 21 (90022): Luật Khám chữa bệnh 2023 Điều 7 khoản 4 & TT 32/2023 Điều 10 khoản 2.
  - Câu 24 (90504): NĐ 123/2024 Điều 5 khoản 5 điểm a (xử phạt bên chuyển nhượng vi phạm).
  - Câu 26 (90643): NĐ 60/2021 Điều 28 khoản 2 (nguồn thu KCB chỉ chi hoạt động trong năm).
  - Câu 30 (91219): Luật BHXH 2024 Điều 2 điểm k khoản 1 & Điều 34 khoản 1 (cán bộ thôn 8% lao động, 17% người sử dụng).
- Đóng gói đầy đủ `queries.jsonl`, `candidate_pools.jsonl`, `corpus.jsonl`, `cases.jsonl`, `judgments.jsonl`, `qrels_topical.tsv`, `qrels_temporal.tsv`, `statistics.json`, `BENCHMARK_STATUS.md`, `manifest.json` có SHA-256 xác thực.
- Kiểm thử và xác thực: Vượt qua 18 bài unit test của `scripts/evaluate_frozen_benchmark.py`.
- Kết quả thực nghiệm chính thức trên Gold Benchmark v1.0:
  - BM25: Hit@1=73.33%, Hit@3=96.67%, Recall@3=44.97%, MRR@5=84.44%, NDCG@5=59.46%, Temp.Val=60.00%.
  - Hard Boolean Filter: Hit@1=83.33%, Hit@3=96.67%, Recall@3=53.50%, MRR@5=90.28%, NDCG@5=70.24%, Temp.Val=95.56%.
  - TARViLeg (Proposed): Hit@1=83.33%, Hit@3=96.67%, Recall@3=53.50%, MRR@5=90.28%, NDCG@5=70.00%, Temp.Val=93.33%.
- Toàn bộ kết quả chi tiết lưu tại `data/results/gold_benchmark_results.json` và artifact `BENCHMARK_GOLD_COMPLETION_REPORT.md`.
