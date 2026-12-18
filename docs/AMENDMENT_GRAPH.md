# Dựng đồ thị sửa đổi từ Colab bundle

Chạy trong thư mục `TARViLeg_v1.0.2`. Thư mục `data/colab_bundle/` nằm ngoài Git. Bản dữ liệu đang dùng có 93.331 văn bản, 3.116.805 đoạn và 434 câu hỏi với 3.837 cặp câu hỏi–đoạn.

| Tệp | Vai trò |
|---|---|
| `docs_meta.json.gz` | Xác định văn bản gốc, số hiệu, tên, loại và khoảng hiệu lực cấp văn bản. |
| `chunks_3M.jsonl.gz` | Cung cấp mã đoạn, chỉ số văn bản và nội dung để tìm lệnh sửa đổi. Ngày cấp đoạn đóng gói sẵn chỉ dùng khi đối chiếu. |
| `TARViLeg_benchmark.json` | Dùng sau khi dựng graph để đối chiếu nhãn tại `target_time`. |
| `doc_issue_dates.json.gz` | Ngày ban hành của từng văn bản, trích một lần từ `law_metadata.db`. Khi lệnh ghi "Quyết định số X ngày …", ngày này giúp chọn đúng văn bản giữa các văn bản trùng số. Không bắt buộc. |
| `doc_organs.json.gz` | Cơ quan ban hành của từng văn bản, dùng để phân biệt văn bản địa phương trùng số hiệu. Bundle không có trường này nên tệp được trích một lần từ trường `organ_names` của `corpus.json` (TDTU-ViLegalREB). Thiếu tệp này thì bộ dựng vẫn chạy nhưng bỏ qua nhiều lệnh của văn bản địa phương. |

```sh
python3 -B -m pipeline.benchmark.export_doc_organs   # một lần, cần corpus/corpus.json
python3 -B -m pipeline.benchmark.export_issue_dates --db corpus/law_metadata.db   # một lần
python3 -B -m unittest discover -s tests
python3 -B -m pipeline.benchmark.build_amendment_map
python3 -B -m pipeline.benchmark.audit_amendment_map
```

Lệnh dựng ghi `data/provision_amendments.json` sau khi xử lý xong. Dùng `--out` để thử với một đường dẫn khác. Lệnh kiểm tra đọc lại toàn bộ kho, xác minh mã đoạn, văn bản nguồn, ngày hiệu lực và xuất `results/amendment_audit.json`. Cả hai lệnh nhận `--bundle` để chọn thư mục dữ liệu.

Để so sánh với graph gốc của commit `106960d`, chạy thêm hai lệnh sau.

```sh
git show 106960d:data/provision_amendments.json > /tmp/tarvileg_original_graph.json
python3 -B -m pipeline.benchmark.audit_amendment_map --previous /tmp/tarvileg_original_graph.json
```

## Kết quả trên bản 434 câu

| Chỉ số | Graph gốc `106960d` | Graph dựng từ bundle |
|---|---:|---:|
| Văn bản gốc có liên kết sửa đổi | 6.293 | 3.260 |
| Đoạn có ngày kết thúc riêng do graph gán | 52.127 | 38.876 |
| Trong đó thuộc Điều 1 | 13.438 | 2.004 |
| Chuỗi sửa đổi theo điều | 17.670 | 11.427 |

So với graph gốc, bản này bỏ 32.077 mã đoạn, thêm 18.826 mã và đổi ngày kết thúc cho 627 mã có ở cả hai bản. Quy tắc mới yêu cầu tìm thấy đoạn đích cho lệnh kết thúc hiệu lực trước khi tạo liên kết. Sự khác biệt về số lượng chưa chứng minh mức tăng độ chính xác.

Graph gốc trong Git và khoảng hiệu lực đã đóng gói sẵn trong bundle có khác biệt. So trực tiếp với ngày trong `chunks_3M.jsonl.gz`, graph mới sẽ thay đổi khoảng hiệu lực của 46.414 đoạn. [Báo cáo kiểm tra](../results/amendment_audit.json) đánh dấu 169 trong 3.837 cặp thuộc 25 câu. Q63611 và Q67643 đều có một căn cứ duy nhất bị đánh dấu. Nhãn gốc chưa bị thay đổi.

Trong ví dụ ở mục 3.2.3 của báo cáo, graph gốc nối 9 đoạn của 40/2017/TT-BTC với 12/2025/TT-BTC. Bản hiện tại nối 19 đoạn với mốc 04/05/2025 và loại liên kết nhầm tới khoản 3 Điều 11 do câu điều kiện trong phần thi hành. Kết quả này chỉ áp dụng cho cặp văn bản được kiểm tra.

Khi chạy với `--previous`, trường `graph_review_sample` trong báo cáo kiểm tra có 300 mã đoạn được lấy mẫu với seed 42. Có 50 mã chung cùng ngày kết thúc, 100 mã chỉ có trong graph cũ, 100 mã chỉ có trong graph hiện tại và 50 mã chung khác ngày. Mẫu chưa được gán nhãn độc lập.

So với lần dựng trước khi thêm cơ quan ban hành, tách lệnh nhiều văn bản và lọc câu dẫn chiếu, graph thêm 867 mã đoạn, bỏ 109 mã và đổi ngày cho 32 mã; nhãn được đánh dấu trong báo cáo không đổi. Trong mẫu đọc tay 15 mã mới thêm, cả 15 đúng; trong 15 mã bị bỏ, 13 là liên kết sai: 10 trỏ tới văn bản cùng số nhưng là văn bản khác (8 của tỉnh khác), 3 sinh ra từ câu dẫn chiếu, 2 do tên tỉnh viết sai trong dữ liệu ("Vĩnh Phú") và đã được bổ sung. Mẫu nhỏ nên chỉ cho thấy xu hướng.

Đợt cải tiến tiếp theo (ngày ban hành trong trích dẫn, ký tự Ð, bản chép trùng, bãi bỏ chương có chủ ngữ) thêm 160 mã đoạn và không bỏ mã nào; nhãn được đánh dấu trong báo cáo vẫn không đổi. Phần lớn lệnh còn bị bỏ qua là do thiếu dữ liệu: khoảng 19.000 lệnh nêu văn bản gốc không có trong kho, phần lớn trong khoảng 8.200 lệnh "không xác định được văn bản gốc" cũng thuộc loại này (ví dụ Nghị định 17/2023/NĐ-CP, 158/2024/NĐ-CP), và khoảng 10.800 lệnh trỏ tới điều, khoản hoặc điểm mà kho không có (ví dụ Luật 64/2025/QH15 Điều 34 khoản 4 thiếu điểm đ).

## Cách đọc kết quả

- `doc_amendment_graph` ánh xạ văn bản gốc tới các văn bản sửa đổi.
- `provision_overrides` lưu ngày kết thúc sớm nhất và nguồn của từng thay đổi. Khoảng hiệu lực là `[effect_date, expire_date)`. Từ đúng ngày kết thúc, đoạn cũ bị loại.
- `non_expiring_annotations` lưu 7.754 liên kết thay đổi cụm từ hoặc một phần nội dung, 1.034 liên kết phụ lục, biểu mẫu và 64 đính chính. Các ghi chú này không tự đặt ngày hết hiệu lực cho đoạn.
- `individual_starts` lưu ngày hiệu lực riêng cùng mã đoạn chứa căn cứ cho 1.093 đoạn. Khi không có chỉ dẫn riêng đủ rõ, bộ dựng dùng ngày cấp văn bản.
- `article_amendment_chains` lưu các đoạn sửa đổi, thay thế và bổ sung theo điều. Bổ sung điều mới không làm hết hiệu lực điều được dùng để chỉ vị trí.
- `review` trong báo cáo liệt kê từng cặp nhãn gốc nằm ngoài khoảng hiệu lực mà graph mới suy ra. Mỗi mục có mã đoạn và nguồn để kiểm tra. Một cặp bị đánh dấu có thể cần sửa cách ghép văn bản, sửa nhãn hoặc chuyển trích dẫn sang đoạn mới.

## Phạm vi và giới hạn

Bộ phân tích khôi phục phân cấp từ mã đoạn và phần tiêu đề nối liền với nội dung. Khi văn bản sửa đổi nêu nhiều luật, bộ phân tích ưu tiên văn bản được nêu trong lệnh rồi mới xét tiêu đề khoản, điều, chương và văn bản. Với số hiệu địa phương trùng nhau, bộ phân tích xét lần lượt tỉnh được nêu ngay trong lệnh, cơ quan ban hành, tên địa phương trong tiêu đề và độ khớp tiêu đề, rồi bỏ qua khi vẫn không phân biệt được. Một tỉnh chỉ sửa văn bản của chính tỉnh đó; từ 01/07/2025, tỉnh sau sáp nhập được sửa văn bản của các tỉnh đã nhập vào (Nghị quyết 202/2025/QH15), và Thừa Thiên Huế được coi là Thành phố Huế. Văn bản không có ngày hiệu lực không được dùng làm văn bản gốc nên cũng không tham gia tra số hiệu. Kho có 50 văn bản bị chép hai lần (cùng số, tên, ngày và cơ quan ban hành nhưng khác mã); chỉ bản đầu được tra số hiệu và lệnh sửa đổi áp cho cả hai bản. Số hiệu gõ bằng ký tự Ð (eth, "QÐ-BTC") được coi như Đ. Câu "Thông tư này bãi bỏ Chương …" cũng được đọc là lệnh bãi bỏ chương. Khi một lệnh nêu nhiều văn bản ("Thay thế Điều 49 Nghị định số 59/2015/NĐ-CP và khoản 15 Điều 1 Nghị định số 42/2017/NĐ-CP"), mỗi văn bản nhận các điều khoản viết ngay trước nó; phần lịch sử ("được sửa đổi tại …") không được tính, và lệnh bị bỏ qua nếu còn số hiệu không tách được. Câu "các văn bản dẫn chiếu được sửa đổi, bổ sung hoặc thay thế thì áp dụng văn bản mới" trong phần thi hành không được coi là lệnh sửa đổi. Các lệnh sửa cụm từ hoặc gạch đầu dòng chỉ tác động một phần nên không tự động kết thúc cả đoạn.

Dữ liệu gộp có thể mất ranh giới giữa tiêu đề và nội dung. Khi lệnh sửa nằm trong tiêu đề chung của nhiều đoạn con, graph dùng đoạn con đầu tiên làm nguồn đại diện. Quy tắc về ngày riêng chỉ nhận diện ngày viết rõ kèm dẫn chiếu đến chính văn bản. Ghi chú hợp nhất chỉ được dùng khi xác định duy nhất văn bản và đoạn nguồn. Việc phục hồi hiệu lực sau tạm ngưng vẫn cần kiểm tra riêng. Các phép kiểm tra cấu trúc chưa đo độ chính xác pháp lý.

Việc dựng graph và kiểm tra chỉ đọc các tệp nguồn kể trên. Ngày hiệu lực đóng gói, nhãn benchmark và các kết quả truy xuất gốc được giữ nguyên.
