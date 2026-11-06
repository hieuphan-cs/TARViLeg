# TARViLeg Pilot Silver v1 — protocol đã chốt

Ngày chốt: 04/11/2026. Loại: **frozen silver**, mục đích phát triển và thực nghiệm thăm dò; annotation nội dung tự động, chưa có người/chuyên gia xác nhận. Version có checksum, không sửa tại chỗ.

## Phạm vi nhiệm vụ

- Xếp hạng **10 đoạn ứng viên cố định cho mỗi câu**. Bộ topical có 30 câu, 300 cặp, 271 đoạn duy nhất. Pool được tạo trong đợt trước bằng BM25, E5 và citation; không tái tạo pool trong lần đóng gói này.
- Không diễn giải điểm số là hiệu năng tìm kiếm trên toàn bộ 172.400 đoạn luật. Corpus đầy đủ được liên kết bằng hash; corpus.jsonl trong gói chỉ là 271 đoạn của pool.
- Có hai phép đánh giá: liên quan nội dung và liên quan nội dung kết hợp **tương thích khoảng ngày metadata**. Phép thứ hai không xác nhận đầy đủ quy định áp dụng cho một vụ việc.
- Mọi câu thuộc split `pilot_dev`. Không chia 30 câu đã xem thành test độc lập và không dùng tên held-out test. Q2 chưa được đưa vào phiên bản này.

## Nguồn và độ tin cậy nhãn

Nhãn nội dung 0/1/2 được bảo toàn từ đợt cross-encoder + heuristic trước đây. `label_origin=source_crossencoder_heuristic`, `reviewer_kind=automated`, `human_verified=false`. Bản đóng gói không nhận đã đọc và thẩm định lại nội dung pháp lý của toàn bộ 300 cặp.

0 = không liên quan theo hệ gán nhãn nguồn; 1 = liên quan một phần; 2 = trực tiếp/đủ theo hệ gán nhãn nguồn. Gold dùng trong công thức dưới đây có nghĩa **reference judgments của bản silver**, không phải chứng nhận gold chuyên gia. Không ép mỗi câu có nhãn 2 hoặc tự nâng nhãn để cải thiện phân phối.

Manifest nguồn có mô tả auto-promotion không khớp script nguồn hiện tại. Gói giữ nguyên nhãn hiện có và ghi rõ chưa tái dựng hoàn toàn lần gán nhãn lịch sử. Không gọi kết quả xuất hiện tại là tái lập chính xác thuật toán gán nhãn cũ.

## Thời điểm đích

Tất cả 30 câu được kiểm tra phạm vi bằng AI và có nhận xét riêng. Có 22 câu được biểu diễn bằng phép `at` một ngày; ngày đó là **giả định nhiệm vụ hỏi as-of ngày đăng**, không phải ngày sự kiện đã xác nhận. Giả định được ghi ngay trong `target_time.source`; evaluator không tự trích ngày.

8 câu còn lại được giữ cho topical và phân tích riêng: câu cả năm, câu từ một mốc, câu nhiều sự kiện hoặc không đủ thông tin để chọn một thời điểm. Không ép chúng thành instant. Thời điểm được cấp cho retriever theo cùng một cấu hình, không dùng answer hoặc judgments làm đầu vào.

## Metadata và tương thích khoảng ngày

- Quy ước benchmark: `[effect_date,expire_date)`. Đây là định nghĩa của phép đo trên metadata đã đóng phiên bản, không phải khẳng định mọi nguồn dùng cùng quy ước ngày kết thúc.
- Thiếu ngày bắt đầu, ngày sai hoặc khoảng rỗng/đảo: `unknown`.
- Có trạng thái hết hiệu lực toàn bộ nhưng thiếu ngày kết thúc: `unknown` cho tới khi có hiệu chỉnh nguồn.
- Với ngày bắt đầu hợp lệ và đầu mút kết thúc rỗng, chỉ cho phép open end khi trạng thái nguồn là `Còn hiệu lực`. Đây vẫn là giả định metadata được lưu trong evidence, không chứng minh không có sửa đổi sau đó.
- Hiệu lực một phần/đình chỉ mà không đủ khoảng ở cấp đoạn: `unknown`. Không dùng khoảng cấp văn bản để nhận đoạn valid. Ngày nằm ngoài một khoảng đầy đủ có thể được ghi invalid cho nhiệm vụ khoảng ngày, với cờ pháp lý riêng.
- Văn bản sửa đổi có ngày bắt đầu được bổ sung từ trang chính thức; sự tồn tại của văn bản sửa đổi về sau không tự là ngày hết hiệu lực toàn bộ. Những quy định chưa giải được để unknown.
- Hiệu chỉnh nằm trong `metadata_review.json` và corpus snapshot mới; `source_corpus.jsonl` giữ raw. Không sửa corpus lớn ở thư mục cha. 24/2004/QĐ-BTNMT và 50/2017/QĐ-UBND Đồng Tháp được giữ unknown ở các cặp liên quan, không tự chế ngày.

`temporal_label` chỉ nhận `valid/invalid/unknown` với ý nghĩa **metadata interval compatibility**. `applicability_status=not_adjudicated` được giữ riêng. Trong phiên bản bảo thủ này, các trường hợp hết hiệu lực một phần cần duyệt cấp quy định được để unknown dù khoảng cấp văn bản bao trùm thời điểm.

## Chọn tập tính metric

Topical tính trên đủ 30 câu. `topical_label >= 1` là relevance nhị phân.

Temporal ranking chính chỉ tính trên câu có `target_time=at` một ngày, toàn bộ 10 ứng viên có temporal judgment xác định và ít nhất một đoạn vừa liên quan vừa valid. Danh sách câu không đạt cùng lý do được lưu trong `eligibility.jsonl`; không xóa câu khỏi corpus hay topical và không biến unknown thành invalid.

Nếu tập temporal đủ điều kiện quá nhỏ, báo đúng số câu và xem đây là kiểm thử/thăm dò. Không nới luật loại unknown hoặc chọn câu dựa trên kết quả phương pháp để tạo lợi thế.

## Metric

Macro average theo câu; đầu ra thang 0–1, khi đưa vào bảng phần trăm nhân 100 đúng một lần. Mỗi metric có `n` và `excluded`.

- Hit@1/3: có ít nhất một đoạn đạt điều kiện trong top-k.
- Recall@3: số đoạn đạt điều kiện trong top-3 / tổng số reference positives đạt cùng điều kiện trong pool.
- MRR@5: nghịch đảo hạng đoạn đầu tiên đạt điều kiện trong top-5; không có thì 0.
- Graded NDCG@5: gain `2^label - 1`, discount `log2(rank+1)`; temporal gain chỉ giữ topical grade của đoạn valid. IDCG được tính từ cùng bộ gain trong pool. Reference không có positive thì Recall/NDCG không xác định, không gán 1.
- ConfirmedTemporal@3: số đoạn valid trong top-3 / 3; Unknown@3: số unknown / 3; ReturnedCoverage@3: số đoạn trả về trong top-3 / 3. Cả ba không thưởng cho kết quả rỗng. Hai diagnostic temporal chỉ tính với câu có mốc `at` được biểu diễn; unknown vẫn được báo.

Danh sách ranking là thứ tự cuối cùng; trường hợp hòa điểm phải được phương pháp xử lý cố định (ví dụ chunk_id). Evaluator từ chối query thiếu/thừa/trùng, ID lặp, ID ngoài pool và judgments thiếu. Có thể gửi ranking rỗng để biểu thị không trả kết quả.

## Baseline và thực nghiệm

Mọi phương pháp dùng cùng pool, câu hỏi, snapshot và điều kiện thời gian. BM25 phải được fit trên tập văn bản được mô tả rõ; nếu fit trên 271 đoạn thì ghi đúng scope. Dense phải có encoder thực và revision; không gọi lexical overlap là dense. Alpha hoặc prompt chỉ chọn trên dev, không diễn giải pilot này như kiểm tra tổng quát độc lập.

Tệp answer/citation/reference judgments chỉ phục vụ annotation/evaluation; không cung cấp cho retriever. Những điểm nghiên cứu trong bảng paper cũ không được dùng làm kết quả của version này.

## Lệnh sử dụng

Từ thư mục TARViLeg:

```bash
python3 scripts/freeze_benchmark.py
python3 scripts/evaluate_frozen_benchmark.py --benchmark data/benchmark/tarvileg_pilot_silver_v1 --rankings path/to/rankings.jsonl --output path/to/scores.json
```

Lệnh freeze đã chạy cho version v1 nên sẽ từ chối ghi đè. Lần phát hành khác phải chỉ định `--output` mới. Định dạng rankings:

```json
{"query_id":"88528","ranking":["chunk_id_1","chunk_id_2"]}
```

Phải có đủ một dòng cho mỗi câu trong queries.jsonl. Chuỗi chunk_id ở ví dụ chỉ minh họa cú pháp; khi chạy dùng ID thực trong pool. Validation và smoke test được lưu riêng; không phải kết quả baseline khoa học.

## Điều kiện nâng lên gold hoặc benchmark nghiên cứu lớn hơn

Version silver này chốt được dữ liệu và phép đo để chạy thăm dò. Muốn gọi là gold đã kiểm định: cần xác nhận nội dung/thời gian bởi người, lưu người duyệt và bằng chứng, giải quyết bất đồng và hiệu lực cấp Điều/Khoản. Muốn đánh giá toàn corpus: cần protocol pooling/judgments và chạy truy hồi toàn corpus thực tế. Các bước đó không được nhận là đã hoàn thành chỉ vì manifest có trạng thái frozen.
