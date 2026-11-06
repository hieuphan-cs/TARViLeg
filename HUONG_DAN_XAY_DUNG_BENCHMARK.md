# Cách xây dựng benchmark TARViLeg

Cập nhật: 06/11/2026. Trạng thái: **đã duyệt phạm vi thời gian 30/30 câu, sửa pool làm việc và hoàn tất gợi ý AI cho 300 cặp; nhãn cặp còn chờ người chấm/adjudication**. Pilot Silver v1 và công cụ chấm điểm được giữ nguyên.

## Bản pool làm việc mới nhất

- [Báo cáo sửa pool](data/benchmark/pool_repaired_v1/BAO_CAO_SUA_POOL.md): đã gộp 13 lượt trùng, bù 13 cặp, giữ 30 câu × 10 ứng viên và đọc lại các đoạn bù bằng AI. Bản này chưa phải gold hay kết quả thực nghiệm.
- [Chín câu cần rà độ phủ](data/benchmark/pool_repaired_v1/CAN_BO_SUNG_CHUNG_CU.md): 1/2/7/9/19/21/24/26/30 chưa có đề xuất AI mức 2 trong pool mới. Câu 7 có ba đề xuất nguồn ngoài pool để xem tiếp.
- Còn một nhóm metadata mâu thuẫn của 50/2026/TT-BTC; giữ unknown. Nhãn cặp đều chưa được người/chuyên gia xác nhận. Bản silver và hướng dẫn evaluator bên dưới mô tả phiên bản cũ.

## Lượt kiểm định 300 cặp trước khi sửa pool

- [Báo cáo lượt AI](data/benchmark/pair_review_v1/AI_REVIEW_REPORT.md): 300 cặp đã được đọc và lưu bằng chứng; đề xuất mới nhất gồm 179 mức 0, 82 mức 1, 39 mức 2. Đây không phải nhãn gold đã được người/chuyên gia xác nhận.
- [Những việc cần xử lý trước khi chốt](data/benchmark/pair_review_v1/CAN_XU_LY_TRUOC_KHI_CHOT.md): 129 khác biệt với nhãn cũ (85 khác liên quan/không liên quan), 12 nhóm ứng viên tương đương, 2 nhóm metadata mâu thuẫn và 10 câu cần rà độ phủ đoạn trực tiếp. Khác biệt chưa mặc nhiên là lỗi được xác nhận.
- [300 phiếu có gợi ý và bằng chứng](data/benchmark/pair_review_v1/REVIEW_ASSISTED.md) và [300 phiếu không hiển thị nhãn](data/benchmark/pair_review_v1/REVIEW_WITHOUT_LABELS.md) dùng cùng ngữ cảnh thời gian đã duyệt. Nếu đã xem gợi ý, ghi đúng là lượt có hỗ trợ AI.
- `review_template.jsonl` trong gói có 300 quyết định còn null/pending; sao thành file quyết định phiên bản riêng khi ghi annotation người. Tại thời điểm lập gói này chưa áp dụng alias/đổi pool/metadata; các thay đổi sau đó nằm trong pool_repaired_v1. Chưa xuất qrels mới.

## Bản câu hỏi để tiếp tục kiểm định nhãn

- [Phạm vi thời gian đã duyệt v1](data/benchmark/query_time_reviewed_v1/README.md): 30 câu, 21 mốc tra cứu giả định theo metadata và 9 câu giữ phạm vi năm/khoảng/nhiều sự kiện hoặc ngày chưa xác định. Đã lưu đầy đủ các quyết định người dùng, gồm phản hồi “duyệt 22 câu”.
- `queries_reviewed.jsonl` trong gói này là ngữ cảnh thời gian cho bước kiểm định nhãn tiếp theo. Câu 7 giữ năm tuyển sinh 2026; câu 9 giữ lịch sử khoảng 1970–1979 riêng với mốc tra cứu 13/05/2026; câu 23 giữ từ 01/01/2026 trở đi.
- Đây là duyệt quy ước/phạm vi nhiệm vụ có gợi ý AI, không xác nhận nhãn liên quan hay tính áp dụng pháp luật của các đoạn. Gói chưa có judgments/qrels và chưa thay release đã khóa.
- Lượt AI đã kiểm định nội dung và tương thích metadata của 300 cặp ở gói phía trên. Bước còn lại là xử lý vấn đề dữ liệu và quyết định nhãn có bằng chứng, rồi tích hợp vào release có protocol/eligibility nhất quán. Không yêu cầu duyệt lại toàn bộ 30 phạm vi đã chốt.

## Bản đang dùng để chạy đánh giá

- [TARViLeg Pilot Silver v1](data/benchmark/tarvileg_pilot_silver_v1/README.md): 30 câu, 300 cặp, 271 đoạn duy nhất, 10 ứng viên/câu; phạm vi fixed candidate pool, split pilot_dev.
- [Protocol đã chốt](docs/BENCHMARK_PROTOCOL_V1.md) và bản sao được hash trong release: định nghĩa target, nhãn, exclusions và metric.
- [Báo cáo kiểm tra bản phát hành](docs/benchmark_release_validation.json): 33 tests đạt; hash, qrels và kiểm tra metric rỗng/thứ tự tham chiếu đều đạt. Đây chưa phải thực nghiệm retriever.
- Đã rà phạm vi thời gian của đủ 30 câu bằng AI; 22 câu có một ngày theo giả định as-of ngày đăng, 8 câu giữ quan hệ thời gian phức tạp/không đủ thông tin. Nhãn nội dung vẫn được giữ đúng nguồn tự động; không nhận đã thẩm định lại toàn bộ nội dung pháp lý.
- Sau xử lý unknown/hiệu lực một phần theo quy tắc bảo thủ, **4 câu đủ điều kiện temporal ranking chính**: 88179, 90617, 90776, 90872. Topical vẫn tính trên đủ 30 câu. Quy mô temporal này chỉ phục vụ kiểm thử/thăm dò; chưa đủ để đưa ra kết luận tổng quát cho paper.
- Có 4 hiệu chỉnh trường ngày với nguồn chính thức trong `metadata_review.json` của release. Không ghi đè corpus nguồn; trường hợp chưa xác minh giữ unknown. Tổng judgments temporal: 97 valid / 50 invalid / 153 unknown; nhãn chỉ mô tả tương thích metadata, không kết luận áp dụng pháp luật.

Chạy từ TARViLeg:

```bash
python3 scripts/evaluate_frozen_benchmark.py --benchmark data/benchmark/tarvileg_pilot_silver_v1 --rankings path/to/rankings.jsonl --output path/to/scores.json
```

Tệp rankings có đủ 30 dòng `query_id` và `ranking` (danh sách chunk ID thật trong pool). `qrels_topical.tsv` có 300 cặp; `qrels_temporal.tsv` có 40 cặp của 4 câu đủ điều kiện, không tự đổi unknown thành 0. Không sửa release tại chỗ; dùng version mới khi có annotation hoặc metadata khác.

Các phần bên dưới ghi lại quy trình chuẩn bị/kiểm định pilot. Những bước cần người duyệt và gold vẫn còn hiệu lực; việc đóng silver không thay thế chúng.

Bản làm việc để tiếp tục annotation: **`pool_repaired_v1`**; `pilot_v0_1` là gói chuẩn bị trước đó. `pilot_v0` là bản chuẩn bị đầu tiên, giữ nguyên để đối chiếu; `pilot_v0_1` sửa cách điều phối và trình bày kiểm định, không phải bản gold đã duyệt. Gói silver đã phát hành ở đường dẫn phía trên.

## 1. Mục tiêu và phạm vi

Với một câu hỏi pháp luật Việt Nam và thời điểm/khoảng thời gian được xác định từ nhu cầu hỏi, đánh giá hệ thống có tìm được đoạn luật liên quan và tương thích về thời gian hay không.

Tách hai chế độ:

- **Pilot xếp hạng trong pool cố định:** dùng 30 câu, mỗi câu 10 ứng viên sẵn có để kiểm định dữ liệu và thử protocol. Điểm của chế độ này chỉ mô tả xếp hạng trong pool.
- **Truy hồi toàn corpus:** mục tiêu của bản mở rộng là tìm trên corpus đã đóng phiên bản. Pool dùng để gán nhãn không giới hạn tập tài liệu mà retriever được tìm. Chỉ báo cáo kết quả toàn corpus khi thực sự chạy chế độ này.

30 câu pilot được dùng để sửa quy trình và kiểm tra dữ liệu. Sau khi dùng chúng để thiết kế/tuning phương pháp, không gọi chúng là test độc lập. Việc người gán nhãn đọc dữ liệu tự nó không phải tuning; cần phân biệt hai hoạt động. Chưa ấn định số câu test cuối cùng trước khi biết độ bao phủ và chất lượng nhãn.

## 2. Chọn dữ liệu xuất phát

Đường dẫn tương đối trong tài liệu tính từ thư mục `TARViLeg`, trừ đường dẫn trong manifest được tính từ thư mục chứa manifest.

| Thành phần | Nguồn | Vai trò |
|---|---|---|
| Corpus | `../CitationChunks.json` | 2.167 văn bản, 172.400 đoạn; nguồn chính cho pilot |
| Câu hỏi | `../outputs/qrels_300_20260917/queries_30.jsonl` | 30 câu hỏi gốc |
| Nhãn sơ bộ | `../outputs/qrels_300_20260917/qrels_test.tsv` | 300 cặp, nhãn máy 0/1/2 |
| Ngữ cảnh nhãn | `annotation_300_labeled.csv`, `selected_topics.json` cùng thư mục nguồn | Text, ngày, câu trả lời nguồn và URL |
| Nguồn tạo pool | `pool_provenance.json`, `manifest.json` cùng thư mục nguồn | BM25, E5, citation và thông tin lần tạo |

Chưa gộp `all_chunks_part_01.json`, test 150 câu trong checkout hoặc dữ liệu trong `../new/`: chúng có phạm vi/phiên bản khác nhau. Bộ 150 câu cần xử lý riêng những candidate không khớp ID/text với corpus.

Fingerprint ID + text cũ không bao gồm metadata ngày. Bản chuẩn bị mới lưu thêm SHA-256 toàn file để phát hiện thay đổi metadata.

## 3. Những việc đã thực hiện

- [x] Chọn bộ 30 câu–300 cặp làm pilot.
- [x] Đối chiếu ID câu/đoạn, cặp trùng, nội dung và metadata giữa corpus và annotation.
- [x] Kiểm tra nhãn TSV khớp CSV và fingerprint corpus khớp manifest nguồn.
- [x] Tạo bản chuẩn bị tại [`data/benchmark/pilot_v0_1/`](data/benchmark/pilot_v0_1/README.md).
- [x] Lưu hash các file nguồn, thông tin tạo pool và câu trả lời nguồn riêng.
- [x] Tách nhãn tự động khỏi file quyết định thẩm định.
- [x] Tạo [phiếu đọc độc lập](data/benchmark/pilot_v0_1/REVIEW_BLIND.md), không hiển thị nhãn máy/điểm/hạng/câu trả lời nguồn.
- [x] Tách [phân tích lỗi có nhãn máy](data/benchmark/pilot_v0_1/REVIEW_QUEUE.md) cho người điều phối hoặc lượt đối chiếu sau đó.
- [x] Lưu bản script đã tạo gói và bổ sung kiểm tra số ứng viên từng câu, document ID trong provenance.
- [x] Rà phạm vi thời gian 30 câu bằng AI, ghi giả định as-of và lý do giữ các câu phức tạp riêng.
- [x] Đóng `tarvileg_pilot_silver_v1`, xuất qrels silver và evaluator có kiểm tra toàn vẹn.
- [x] Người dùng duyệt cách hiểu/phạm vi và quy ước thời gian của đủ 30 câu; lưu [gói tổng hợp](data/benchmark/query_time_reviewed_v1/README.md). Các ngày as-of vẫn là giả định nhiệm vụ, không phải ngày sự kiện đã xác minh.
- [x] Chuẩn bị 300 phiếu và hoàn tất lượt AI đọc/chấm có bằng chứng; đối chiếu nhãn cũ, ngữ cảnh thiếu và trùng lặp tại [pair_review_v1](data/benchmark/pair_review_v1/README.md).
- [ ] Thẩm định nhãn nội dung và thời gian của đủ 300 cặp.
- [ ] Giải quyết mâu thuẫn metadata và provenance; mở rộng pool nếu thiếu bằng chứng.
- [ ] Đóng phiên bản pilot đã duyệt, rồi xây dựng tập phát triển/test mở rộng.
- [ ] Hoàn thiện evaluator/baseline, chạy và lưu thực nghiệm.

## 4. Bước 1 — Chuẩn bị và kiểm tra tính nhất quán

Script dùng thư viện chuẩn Python, đọc dữ liệu local và tạo một thư mục đầu ra mới:

```bash
python3 scripts/prepare_benchmark_pilot.py
```

Lệnh mặc định đã chạy, nên thư mục `pilot_v0_1` hiện tồn tại. Script từ chối ghi đè để bảo vệ công việc rà soát. Khi cần chuẩn bị lại từ nguồn mới:

```bash
python3 scripts/prepare_benchmark_pilot.py --output data/benchmark/pilot_v1
```

Các lựa chọn `--corpus` và `--source-dir` cho phép chỉ định nguồn rõ ràng. Chưa nối script này với `benchmark.py` cũ, vì protocol và cách xử lý thời gian cần được chốt trước.

Kết quả kiểm tra hiện tại:

| Mục | Kết quả |
|---|---:|
| Câu hỏi / cặp / đoạn duy nhất trong pool | 30 / 300 / 271 |
| Nhãn máy 0 / 1 / 2 | 174 / 40 / 86 |
| Nhãn liên quan có vấn đề khoảng ngày | 17 cặp |
| Trong 17 cặp: ngoài khoảng ngày / chưa xác định | 12 / 5 |
| Nhãn liên quan thuộc văn bản hiệu lực một phần | 31 cặp |
| Nhãn liên quan có ít nhất một cảnh báo/giả định thời gian | 126 cặp |
| Cặp có ngày bắt đầu bằng ngày kết thúc | 4 |
| Câu có ngày đích đã thẩm định | 0 |
| Cặp có nhãn đã thẩm định | 0 |

Đây là số liệu kiểm tra dữ liệu, không phải Hit/Recall/MRR/NDCG hoặc kết quả so sánh phương pháp. 271 đoạn chỉ là snapshot các ứng viên trong pilot; corpus truy hồi đầy đủ vẫn có 172.400 đoạn.

17 cặp chỉ là nhóm có vấn đề khoảng ngày, không phải toàn bộ công việc kiểm định. Nhóm 31 cặp cần xem Điều/Khoản dù khoảng ngày cấp văn bản có vẻ tương thích. Con số 126 bao gồm giả định đầu mút mở khi thiếu ngày kết thúc; không có nghĩa 126 nhãn sai. Các nhóm có thể chồng lấp, không cộng chúng thành tổng. Tất cả 300 cặp vẫn cần chấm.

## 5. Bước 2 — Xác định đúng thời điểm của từng câu

Ghi quyết định vào `data/benchmark/pilot_v0_1/review_queries.jsonl`.

Người chấm độc lập bắt đầu ở [`REVIEW_BLIND.md`](data/benchmark/pilot_v0_1/REVIEW_BLIND.md). Không đưa `REVIEW_QUEUE.md`, nhãn gợi ý hoặc provenance cho họ trước lượt này. Nếu người chấm đã xem gợi ý, ghi rõ annotation có hỗ trợ máy; bản đọc đã ẩn gợi ý không xóa được ảnh hưởng của việc đã xem trước.

1. Đọc câu hỏi và xác định **sự kiện hoặc thủ tục mà người hỏi muốn giải quyết**.
2. Liệt kê thời điểm trong câu, phân biệt ngày sự kiện, ngày đăng và năm trong số hiệu văn bản.
3. Chọn điểm thời gian, khoảng thời gian hoặc quan hệ trước/sau phù hợp. Không tự biến một năm thành ngày 01/01 nếu điều đó thay đổi ý nghĩa.
4. Ghi trích đoạn làm bằng chứng và lý do chọn. Nếu câu nói “hiện nay” mà không có ngày sự kiện, chỉ dùng ngày đăng khi đã xác nhận giả định đó phù hợp với nhiệm vụ.
5. Câu có nhiều sự kiện hoặc nhiều thời kỳ: giữ cấu trúc thời gian đầy đủ; nếu pilot chỉ hỗ trợ một thời điểm thì đánh dấu ngoài phạm vi/tách câu có lưu quan hệ nguồn, không âm thầm ép về một ngày.
6. Đặt `review_status=approved` chỉ sau khi có người duyệt, quyết định phạm vi và bằng chứng. Trường chưa rõ để `null`/pending.

Các trường `target_time`: `operator` (at/during/before/after), `start`, `end`, `precision` (day/month/year), `source` và `evidence_quote`. Nếu chọn khoảng thời gian, protocol phải ghi rõ yêu cầu hiệu lực toàn khoảng hay có giao nhau; chưa dùng evaluator điểm thời gian cho các câu này.

Ví dụ cần bắt đầu xem:

- **90315:** câu nêu “từ ngày 01/01/2026”, trong khi ngày đích nguồn là 27/07/2026. Cần xem đây là mốc bắt đầu áp dụng hay câu hỏi tại một ngày; chưa tự đổi sang phép `at`.
- **90643:** câu hỏi về khoản chi năm 2025 và nguồn thu năm 2026; ngày đăng 07/08/2026 không giải quyết đầy đủ quan hệ hai thời kỳ.
- **89524:** có nhiều ví dụ nghỉ ốm/phẫu thuật vào các tháng khác nhau; cần xác định nhu cầu hỏi chung hay từng tình huống.

Đây là nhận xét từ văn bản câu hỏi, chưa phải xác nhận nội dung pháp luật.

## 6. Bước 3 — Thẩm định đoạn luật và nhãn

Đầu vào hiện tại ở [pair_review_v1](data/benchmark/pair_review_v1/README.md). Khi ghi quyết định người chấm, sao `review_template.jsonl` thành file phiên bản riêng và giữ nguồn/bằng chứng; không ghi đè nhãn đề xuất hoặc bản lịch sử trong `pilot_v0_1`.

### 6.1. Hai loại nhãn riêng

| Trường | Giá trị | Ý nghĩa |
|---|---|---|
| `topical_label` | 0 | Không giúp trả lời nhu cầu hỏi |
| `topical_label` | 1 | Liên quan một phần, thiếu điều kiện hoặc chỉ trả lời một phần |
| `topical_label` | 2 | Trực tiếp và đủ nội dung để hỗ trợ phần câu hỏi đang xét |
| `temporal_label` | valid | Tương thích với thời gian đã duyệt theo phạm vi metadata/nguồn được xác nhận |
| `temporal_label` | invalid | Không tương thích theo phạm vi đã định nghĩa và có bằng chứng |
| `temporal_label` | unknown | Thiếu dữ liệu hoặc chưa giải quyết được quan hệ thời gian |

Một đoạn đúng chủ đề nhưng hết hiệu lực có thể mang `topical_label=2`, `temporal_label=invalid`. Không xóa thông tin nội dung bằng cách tự đổi topical label thành 0. Không coi nhãn chưa chấm là 0.

### 6.2. Quy trình chấm

1. Duyệt thời điểm câu hỏi trước khi chốt nhãn temporal.
2. Xem câu hỏi, đoạn luật, Điều/Khoản và ngữ cảnh cần thiết; giữ liên kết tới văn bản gốc.
3. Chấm lượt đầu độc lập với điểm retriever và nhãn máy, dùng `REVIEW_BLIND.md` để đọc nội dung. `review_pairs.jsonl` không chứa nhãn gợi ý, có thứ tự xáo cố định. `REVIEW_QUEUE.md`, `judgments_suggested.jsonl` và provenance chỉ dùng khi đối chiếu sau lượt đầu hoặc bởi người điều phối riêng.
4. Có thể dùng câu trả lời nguồn để tìm bằng chứng sau khi đọc độc lập; citation là gợi ý, không tự xác nhận gold đầy đủ.
5. Lưu reviewer, URL/trích đoạn bằng chứng, lý do và trạng thái duyệt. Reviewer có thể là người xây dựng bộ dữ liệu; không gọi là chuyên gia pháp lý nếu chưa có sự tham gia đó. Phân biệt lượt gợi ý bằng AI và lượt xác nhận của người.
6. Với pilot nhỏ, ưu tiên hai người chấm độc lập cả 300 cặp nếu có nhân lực; lưu hai bộ nhãn và cách xử lý bất đồng. Nếu chỉ một người chấm, ghi đúng giới hạn này.
7. Không ép mỗi câu phải có một nhãn 2. Nếu chưa tìm thấy đoạn đủ tốt, mở rộng pool, sửa phạm vi câu hỏi hoặc giữ trạng thái chưa trả lời được kèm lý do.

### 6.3. Quy tắc metadata thời gian

- Phép kiểm tra tự động hiện thử khoảng `[effect_date, expire_date)`. Đây là quy ước kỹ thuật chẩn đoán, cần xác minh ý nghĩa ngày nguồn trước khi dùng trong evaluator cuối cùng.
- Thiếu ngày bắt đầu không được tự cho là hợp lệ với mọi thời điểm.
- Ngày kết thúc trống chỉ được thử như đầu mút mở có gắn cờ; không chứng minh văn bản đang áp dụng.
- “Hết hiệu lực toàn bộ” nhưng không có ngày kết thúc phải được rà soát.
- Hiệu lực một phần, đình chỉ, chuyển tiếp hoặc hồi tố cần xem ở cấp quy định và nguồn tương ứng. Metadata cấp văn bản không tự giải quyết các trường hợp này.
- Mọi sửa metadata ghi thành bản hiệu chỉnh có nguồn, giá trị trước/sau và người duyệt; tạo phiên bản corpus mới thay vì ghi đè âm thầm.

## 7. Bước 4 — Đóng gói bản đã duyệt

Chỉ tạo qrels chính thức sau khi có quy trình kiểm tra quyết định duyệt. Bản chuẩn bị hiện chưa có exporter final, chưa được dùng như gold.

Bản phát hành cần có:

- Corpus version + checksum toàn nội dung/metadata; ID ổn định cho từng phiên bản đoạn.
- Queries gốc và thời điểm đã duyệt, thông tin nguồn, phạm vi và `group_id`.
- Nhãn nội dung, nhãn temporal, trạng thái judgment và bằng chứng riêng; xuất qrels đúng định nghĩa task.
- Protocol: phạm vi truy hồi, pool xây như thế nào, luật nhãn, cách xử lý unknown, độ hạt thời gian và metrics.
- Danh sách loại/tách/sửa câu cùng lý do; thống kê trước và sau xử lý.
- Chia tập theo nhóm câu gốc: mọi paraphrase Q1–Q2 của cùng câu ở cùng split; kiểm tra câu gần trùng và câu cùng vụ việc giữa các split. Không dùng test để chọn alpha/prompt/baseline.
- Version manifest, script tạo dữ liệu, seed, cấu hình và nguồn có thể truy vết. Kiểm tra quyền phân phối và dữ liệu cá nhân khi chuẩn bị phát hành công khai.

Sau pilot, mở rộng qua nhiều chủ đề, thời kỳ và trường hợp đổi hiệu lực. Không chỉ chọn câu mà phương pháp đề xuất làm tốt. Pool cần nhiều retriever và bằng chứng citation; bổ sung judgment cho kết quả mới khi cần, không mặc định tài liệu ngoài pool là không liên quan.

## 8. Bước 5 — Chốt protocol đánh giá rồi mới chạy

Đề xuất cho bản hỗ trợ **một thời điểm đã duyệt**, còn phải hiện thực và kiểm thử:

Với pilot pool cố định, bản đánh giá temporal chính cần câu hỏi đã duyệt thời điểm và judgments temporal đã xác định cho toàn bộ pool của câu đó. Các câu còn unknown được báo số lượng và phân tích riêng; không tự đổi unknown thành nhãn invalid hoặc 0. Với truy hồi toàn corpus, phải bổ sung judgment cho kết quả mới hoặc công bố rõ mức judgments chưa đầy đủ, tỷ lệ top-k đã được chấm và quy ước metric; chưa coi bộ 300 cặp là gold đầy đủ cho toàn corpus.

- Báo cáo riêng topical retrieval và time-aware retrieval. Topical relevance nhị phân dùng nhãn >= 1; time-aware relevance thêm điều kiện temporal=valid.
- `Hit@k`: có ít nhất một đoạn đạt điều kiện trong top-k. `MRR@5`: nghịch đảo hạng đoạn đầu tiên đạt điều kiện, bằng 0 nếu không có trong top-5.
- `Recall@3`: số đoạn đạt điều kiện trong top-3 chia số gold đạt **cùng điều kiện**. Với judgments chưa đầy đủ, gọi rõ đây là recall trên tập đã được chấm.
- `NDCG@5`: dùng gain `2^label - 1`; bản temporal chỉ giữ gain của đoạn đã duyệt valid. IDCG phải được tạo từ cùng tập gain. Không lẫn kết quả binary NDCG cũ với graded NDCG mới.
- `TemporalValidity@3`: số kết quả được xác nhận tương thích / 3; báo thêm Unknown@3 và tỷ lệ trả đủ kết quả. Thiếu kết quả không được nhận 100% valid. Nếu chọn mẫu số khác phải đặt tên/định nghĩa rõ và dùng thống nhất.
- Không có gold đạt điều kiện: đánh dấu các metric cần mẫu số gold là không xác định, báo số lượng và phân tích riêng; không âm thầm loại câu hoặc cho điểm 1.
- Khử ID lặp trong một ranking theo quy tắc cố định; query không có thời điểm đã duyệt không thuộc đánh giá temporal chính. Không gọi unknown là bằng chứng invalid.
- Mọi phương pháp dùng cùng corpus, queries, judgments, độ sâu và điều kiện đầu vào. Các baseline nhận thời gian phải được mô tả rõ; câu trả lời nguồn và gold không được đưa vào retriever.
- BM25 phải fit trên đúng corpus; dense phải dùng encoder thực; RRF và temporal reranking có cấu hình riêng. Chỉ ghi tên baseline paper khi đã đối chiếu implementation.
- Lưu config, commit/hash script, model/revision, preprocessing, rankings từng câu, metric từng câu và tổng hợp. Tạo bảng paper từ artifact đã đối chiếu; chưa nối hai bảng cũ vào pilot này.

Khi có Q2, chỉ giữ cặp đã xác nhận cùng nhu cầu và cùng thời gian; nếu đổi nghĩa phải xử lý nhãn riêng. So sánh Q1–Q2 theo cặp, dùng cùng pool nếu đánh giá sensitivity trong pool. Thống kê bất định/resampling phải theo nhóm câu, không xem paraphrase là các mẫu độc lập.

## 9. Công việc tiếp theo theo thứ tự

1. Xử lý [danh sách cần làm trước khi chốt](data/benchmark/pair_review_v1/CAN_XU_LY_TRUOC_KHI_CHOT.md): ngữ cảnh/metadata, 12 nhóm đề xuất alias và độ phủ. Nếu chuẩn hóa pool phải giữ mapping, bổ sung ứng viên và tạo version mới; không âm thầm đổi bộ đã khóa.
2. Người chấm/adjudicator xác nhận hoặc sửa nhãn từ [300 phiếu](data/benchmark/pair_review_v1/REVIEW_ASSISTED.md), hoặc chấm lượt không hiển thị nhãn trước khi đối chiếu nếu chưa tiếp xúc gợi ý. Nội dung và thời gian giữ riêng; lưu nguồn/bằng chứng và bất đồng. 300 nhãn người hiện vẫn pending, không tự chuyển thành approved từ lượt duyệt phạm vi thời gian.
3. Làm rõ ghi chú auto-promotion trong manifest lịch sử không khớp đoạn xử lý trong script nguồn hiện tại. Lưu nhãn hiện tại là nhãn máy chưa duyệt; không khẳng định đã tái lập lần tạo cũ.
4. Viết bộ kiểm tra/export quyết định đã duyệt, rồi phát hành `pilot_v1` với corpus/query/judgment version khớp nhau.
5. Mở rộng pool và dữ liệu; chốt split, hoàn thiện evaluator/baseline, sau đó chạy thực nghiệm.

## 10. Tài liệu nền đã lưu

- [Ghi chú test collection, pooling và judgments](docs/literature/reading-notes.md): P04–P07, P11.
- [Ghi chú kiểm định câu viết lại và nhãn thiếu](docs/literature/external-research-2026-11-04.md): P16–P18.
- [Ghi chú về thời gian và metadata pháp luật](docs/literature/vietnam-legal-time.md).

Các bước ở đây là protocol đề xuất cho TARViLeg và kết quả kiểm tra file local. Không thay thế việc thẩm định nguồn pháp luật, không tự chứng minh phương pháp truy hồi hiệu quả.
