# Quy tắc viết paper TARViLeg

Phiên bản: 1.0  
Ngày soạn: 02/11/2026  
Phạm vi: paper thực nghiệm về benchmark và truy hồi văn bản pháp luật Việt Nam có xét thời gian.  
Quy trình ngôn ngữ: soạn tiếng Việt trước, sau đó viết bản tiếng Anh tương ứng.

Bộ quy tắc này tổng hợp những cách trình bày hữu ích từ các bài có tác giả thuộc TDTU đã khảo sát, tài liệu TREC-COVID, bản MotifE do người dùng cung cấp và hướng dẫn viết bài của SIGIR/ARR. Đây là hướng dẫn làm việc cho TARViLeg, không phải quy định chính thức của TDTU. Yêu cầu về template, độ dài, ẩn danh và hồ sơ nộp bài phải kiểm tra theo đúng nơi nộp và thời điểm nộp.

## 1. Nguyên tắc sử dụng

Ba mức áp dụng:

- **Bắt buộc về tính đúng đắn:** không bịa số liệu, không gán sai đóng góp, mô tả đúng phương pháp và điều kiện đánh giá.
- **Mặc định biên tập:** cấu trúc, cách viết đoạn, bảng/hình và thứ tự soạn được đề xuất trong tài liệu này. Có thể điều chỉnh khi nội dung cần.
- **Theo nơi nộp:** định dạng, giới hạn từ/trang, cách trích dẫn, các mục bắt buộc và chính sách công bố.

Những gì xuất hiện trong một paper đã xuất bản không tự trở thành thực hành tối ưu. Cần đánh giá cả điểm mạnh và giới hạn trước khi áp dụng.

## 2. Phạm vi nghiên cứu và bằng chứng

### R01. Chốt phạm vi trước khi viết chi tiết

Viết một đoạn nội bộ trả lời bốn câu hỏi:

1. Bài giải quyết nhiệm vụ gì?
2. Đầu vào và đầu ra là gì?
3. Đóng góp được đánh giá trên dữ liệu nào?
4. Những khả năng nào nằm ngoài phạm vi thực nghiệm?

Với TARViLeg, phân biệt rõ đánh giá xếp hạng trên candidate pool cố định với tìm kiếm trên toàn corpus. Không dùng kết quả của pool 25 ứng viên để mô tả thành hiệu quả tìm kiếm trên toàn bộ kho văn bản.

Chỉ mô tả RAG generation, legal lineage hoặc so sánh nhiều giai đoạn như thành phần được đánh giá khi chúng thực sự tham gia lần chạy được báo cáo.

### R02. Mỗi tuyên bố quan trọng phải có bằng chứng tương ứng

Phân biệt ba loại bằng chứng:

- **Source:** xác nhận thuật toán hoặc thành phần có implementation.
- **Artifact thực nghiệm:** xác nhận kết quả của một lần chạy với dữ liệu và cấu hình cụ thể.
- **Phân tích:** giải thích điều kết quả cho phép kết luận và giới hạn của kết luận đó.

Có source chưa xác nhận được số liệu; có một bảng điểm chưa xác nhận được mọi khả năng của hệ thống.

Dùng bảng kiểm nội bộ khi soạn:

| Tuyên bố dự kiến | Bằng chứng cần có | Vị trí trong paper |
|---|---|---|
| Xây temporal test collection | Dữ liệu, quy trình xác lập nhãn, thống kê và kiểm tra chất lượng | Dataset |
| Kết hợp relevance và thời gian | Source đúng phiên bản, công thức khớp implementation | Method |
| Temporal scoring cải thiện retrieval | So sánh cùng retriever khi không/có temporal scoring | Results |
| Q2 bảo toàn ý nghĩa Q1 | Tiêu chí và kết quả kiểm tra tình tiết, thời gian | Dataset quality |

Trong bản nháp, dùng `[CẦN XÁC MINH: ...]` cho thông tin thiếu. Không tự điền số và không để nhãn này trong bản nộp.

### R03. Phân biệt đóng góp riêng với phần kế thừa

Một đóng góp cần nêu: **tạo ra hoặc phát hiện điều gì, khác gì với nghiên cứu trước và có giá trị gì cho nhiệm vụ đang xét**.

TARViLeg có thể tổ chức quanh ba nhóm, tùy bằng chứng cuối cùng:

- Tài nguyên: corpus, câu hỏi, temporal metadata, nhãn và giao thức đánh giá.
- Phương pháp: cách xác định thời gian hoặc kết hợp tín hiệu trong ranking.
- Phân tích: phát hiện về lỗi thời gian, tác động của Q1–Q2 hoặc hành vi reranking.

Số lượng 2–3 đóng góp là gợi ý biên tập. Không chia một thao tác thành nhiều đóng góp để tăng số lượng. Sử dụng Python, LLM, BM25 hoặc đặt tên một công thức chưa tự chứng minh tính mới.

Nếu kế thừa cách tổ chức test collection của TREC-COVID, cần trích dẫn nguồn đó và làm rõ phần điều chỉnh cho pháp luật Việt Nam. Không nhận cơ chế kế thừa là phát minh riêng.

### R04. Mọi mô tả phải gắn với cùng phiên bản nghiên cứu

Chốt một phiên bản source, dữ liệu và cấu hình cho kết quả chính. Không ghép công thức của PIT-CD lịch sử với bảng kết quả của weighted reranking hiện tại.

Nếu so sánh nhiều implementation, đặt tên riêng, mô tả riêng và ghi rõ cấu hình của từng phương pháp. Trong paper, chỉ dùng tên “dense retrieval” cho phương pháp có biểu diễn embedding thực sự; mô hình token/ngram overlap phải được gọi theo đúng cơ chế.

## 3. Văn phong và cấu trúc lập luận

### R05. Mỗi đoạn văn có một nhiệm vụ chính

Cấu trúc đoạn được ưu tiên:

> Câu chủ đề → giải thích hoặc bằng chứng → ý nghĩa đối với nghiên cứu.

Câu sau phải phát triển câu trước. Khi đổi nhiệm vụ, ví dụ từ mô tả dữ liệu sang nhận xét kết quả, nên chuyển đoạn.

Không kéo dài đoạn bằng những câu chung về sự phát triển của AI. Không lặp cùng một hạn chế ở nhiều đoạn mà không thêm thông tin.

### R06. Viết trực tiếp và nhất quán

- Dùng động từ cụ thể: xây dựng, trích xuất, gán nhãn, tính điểm, so sánh, đánh giá.
- Dùng “chúng tôi” / “we” để chỉ công việc của tác giả khi phù hợp.
- Mô tả công việc đã làm và kết quả quan sát được; tách rõ công việc dự kiến.
- Giữ nhất quán tên phương pháp, tên dataset, ký hiệu và cách viết thuật ngữ.
- Hạn chế câu dài chứa nhiều ý, các tính từ quảng bá và phần giải thích không phục vụ câu hỏi nghiên cứu.
- Đưa chi tiết đường dẫn, lệnh chạy và tên function vào phần tái lập hoặc phụ lục khi cần; phần chính giải thích thuật toán và giao thức.

Không dùng “first”, “novel”, “state-of-the-art”, “comprehensive” hoặc “robust” theo thói quen. Chỉ dùng khi có phạm vi và bằng chứng phù hợp. Với tiếng Anh, “statistically significant” phải gắn với kiểm định thống kê được mô tả.

## 4. Quy tắc cho từng phần của paper

### R07. Title phải phản ánh đúng đối tượng và phạm vi

Ưu tiên cấu trúc: **tên nghiên cứu + nhiệm vụ hoặc loại đóng góp + miền/ngôn ngữ**.

Tiêu đề làm việc:

- Tiếng Việt: *TARViLeg: Truy hồi văn bản pháp luật Việt Nam có xét thời gian*.
- Tiếng Anh: *TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents*.

Nếu benchmark trở thành đóng góp trung tâm, có thể điều chỉnh tiêu đề sau khi chốt nội dung. Không liệt kê mọi công nghệ trong tiêu đề và không tuyên bố vượt trội ngay trong tên bài.

### R08. Abstract phải có vấn đề, cách làm và phát hiện

Abstract trình bày theo năm bước:

1. Vấn đề cụ thể và lý do cần quan tâm.
2. Tài nguyên hoặc phương pháp được giới thiệu.
3. Cơ chế chính của hướng tiếp cận.
4. Phạm vi đánh giá và kết quả nổi bật đã xác minh.
5. Ý nghĩa của phát hiện trong phạm vi nghiên cứu.

Mặc định có thể nhắm khoảng 150–250 từ tiếng Anh để có bản nháp gọn; đây không phải yêu cầu chung cho mọi nơi nộp.

Không biến Abstract thành lời giới thiệu chung. Không đưa kết quả mong đợi thành kết quả đạt được. Nếu chưa chốt thực nghiệm, đánh dấu chỗ trống trong bản nháp và hoàn thiện sau.

Trong bản paper gửi người đọc, **Abstract luôn được đặt sau tiêu đề/thông tin tác giả và trước Introduction**, theo template. Khi hướng dẫn viết, phải đưa cả bản nháp Abstract, không bỏ qua mục này vì dự định hoàn thiện sau.

### R09. Introduction phải dẫn đến câu hỏi nghiên cứu và đóng góp

Trình tự lập luận được đề xuất:

1. Nêu nhu cầu truy hồi căn cứ pháp luật phù hợp thời gian.
2. Chỉ ra một tình huống cụ thể: văn bản gần nhau về nội dung nhưng khác hiệu lực.
3. Đối chiếu nghiên cứu trước để xác định khoảng trống đang xét.
4. Giới thiệu hướng tiếp cận của TARViLeg, bao gồm benchmark nếu đó là đóng góp chính.
5. Nêu các đóng góp cụ thể và phạm vi đánh giá.

Đây là trình tự ý, không bắt buộc đúng năm đoạn. Một ví dụ xuyên suốt có thể giúp mở bài, nhưng phải được kiểm chứng nếu dùng luật hoặc ngày hiệu lực thực tế. Ví dụ giả định phải ghi rõ là minh họa.

Không viết “chưa có benchmark pháp luật Việt Nam” khi đã có các tài nguyên như LegalSLM. Cần nêu khác biệt cụ thể về nhiệm vụ, temporal metadata, đơn vị retrieval hoặc cách đánh giá.

### R10. Related Work cần tổng hợp theo vấn đề

Các nhóm phù hợp với TARViLeg:

- Truy hồi và hỏi đáp pháp luật.
- Temporal retrieval và time-aware RAG.
- Benchmark pháp luật và xây dựng IR test collections.
- Query reformulation nếu đây là một phần được nghiên cứu.

Mỗi nhóm cần chỉ ra điều đã được giải quyết, giới hạn liên quan đến TARViLeg và mối quan hệ với cách tiếp cận của bài. Tránh viết thành danh sách “bài A làm X, bài B làm Y” mà không tổng hợp.

Dùng nguồn gốc của phương pháp hoặc tài nguyên khi có thể. Các bài thuộc TDTU chỉ nên được trích dẫn khi liên quan về nội dung; cùng affiliation không phải lý do đủ để đưa vào Related Work.

### R11. Task Definition phải thống nhất với evaluator

Định nghĩa tối thiểu:

- Câu hỏi `q` và thời điểm mục tiêu `t_q`.
- Corpus hoặc candidate set `C_q`.
- Đơn vị retrieval: văn bản, Điều, Khoản hay chunk.
- Danh sách kết quả được xếp hạng.
- Nhãn liên quan và tiêu chí tương thích thời gian.

Phân biệt ngày đăng câu hỏi, ngày sự kiện, ngày ban hành và ngày hiệu lực. Nêu rõ cách neo các từ “hiện nay”, “hiện hành”. Nếu chỉ có tháng hoặc năm, phải giải thích quy tắc xử lý độ chính xác thời gian.

Ghi rõ quy ước biên, ví dụ `[effect_date, expire_date)`, nếu đó là logic được sử dụng. Phân biệt dữ liệu ngày bị thiếu với trường hợp đã biết là không có cận kết thúc; không tự xem thiếu metadata là bằng chứng còn hiệu lực.

“Đúng theo khoảng ngày trong metadata” không đồng nghĩa “đúng toàn bộ về áp dụng pháp luật”. Các yếu tố chưa mô hình hóa như chuyển tiếp, hồi tố hoặc hiệu lực một phần cần được nêu đúng phạm vi.

### R12. Dataset phải đủ chi tiết để kiểm tra và tái dựng

Mô tả các nội dung sau theo mức độ liên quan:

1. Nguồn, phạm vi thời gian thu thập và phiên bản dữ liệu.
2. Tiêu chí chọn/loại câu hỏi và văn bản.
3. Chuẩn hóa, khử trùng lặp và cách định danh chunk.
4. Nguồn và cách xác lập metadata hiệu lực.
5. Cách xác định thời điểm mục tiêu của câu hỏi.
6. Cách tạo Q2, ràng buộc bảo toàn tình tiết và tiêu chí kiểm tra.
7. Cách gán gold và xây candidate, bao gồm các dạng distractor.
8. Vai trò thực tế của LLM và người thẩm định; cách xử lý bất đồng.
9. Thống kê số lượng, phân bố, dữ liệu thiếu và lỗi còn lại.
10. Split, phiên bản phát hành và điều kiện truy cập nếu có.

Phân biệt dữ liệu nguồn với tập cuối cùng được dùng để đánh giá. Không gọi nhãn heuristic hoặc LLM-generated là expert-validated nếu chưa có thẩm định tương ứng.

Q1 và Q2 là hai diễn đạt của cùng một mẫu; nếu dùng split, chúng phải ở cùng nhóm để tránh rò rỉ giữa các tập. Không tính chúng thành hai nhu cầu thông tin độc lập khi báo cáo kích thước.

Không mặc định candidate ngoài gold là đã được xác nhận không liên quan. Nêu mức độ đầy đủ của judgments và giới hạn của gold. Nếu đổi thời gian mục tiêu, cần kiểm tra lại sự phù hợp của gold.

Viết lại câu hỏi có thể giảm trùng lặp diễn đạt; không đủ để tuyên bố đã loại bỏ contamination từ dữ liệu tiền huấn luyện. Tuyên bố giảm lexical overlap cũng cần cách đo hoặc đánh giá tương ứng.

### R13. Method cần giải thích cả cách làm và lý do lựa chọn

Với mỗi thành phần, viết theo thứ tự: **mục đích → đầu vào → thao tác/công thức → đầu ra → bước sử dụng tiếp theo**.

- Định nghĩa ký hiệu trước hoặc ngay sau khi dùng lần đầu.
- Nêu thang điểm và cách chuẩn hóa trước khi fusion.
- Ghi rõ hướng của trọng số; không để cùng ký hiệu alpha lúc chỉ trọng số nội dung, lúc chỉ trọng số thời gian.
- Ghi đơn vị của temporal distance và decay, ví dụ ngày hoặc năm.
- Giải thích các trường hợp active, expired, future và unknown theo code thực tế.
- Phân biệt candidate generation, filtering, reranking và graph expansion nếu có.
- Chỉ đánh số những công thức cần dẫn lại; không thêm công thức để làm bài có vẻ phức tạp.

Một sơ đồ tổng thể giúp đọc luồng dữ liệu; pseudocode hữu ích nếu có nhiều nhánh hoặc thứ tự xử lý dễ nhầm. Cả hai phải khớp implementation được đánh giá.

### R14. Experimental Setup phải trả lời được câu hỏi nghiên cứu

Chọn câu hỏi nghiên cứu trước khi chọn bảng kết quả. Các hướng phù hợp:

- Temporal scoring ảnh hưởng thế nào so với cùng retriever không xét thời gian?
- Q1 và Q2 khác nhau ra sao về hiệu quả retrieval?
- Lỗi tập trung ở dạng câu hỏi hoặc metadata nào?

Ghi rõ dataset/split, candidate pool, retriever, model, tham số, cách chọn tham số, metric, cutoff và điều kiện chạy. Dùng development/validation để lựa chọn cấu hình và test để đánh giá cuối cùng. Không chọn cấu hình theo test rồi trình bày như đánh giá độc lập.

Khi so sánh thành phần, giữ nguyên các điều kiện còn lại. Nếu điều kiện khác nhau, giải thích và giới hạn kết luận. Phân biệt baseline tự chạy lại, baseline tái triển khai và kết quả trích từ paper khác.

Không có một số mẫu, số baseline hoặc mức metric tối thiểu áp dụng cho mọi paper. Quy mô và phép đánh giá cần đủ sức hỗ trợ tuyên bố của bài. Bộ quy tắc này không đưa Hard Boolean thành baseline của TARViLeg.

### R15. Results phải chính xác về số và mức kết luận

Mỗi bảng kết quả cần có một đoạn trả lời:

1. Phát hiện chính là gì?
2. Chênh lệch xuất hiện ở điều kiện hoặc metric nào?
3. Có trường hợp suy giảm hay đánh đổi không?
4. Phát hiện trả lời câu hỏi nghiên cứu nào?

Phân biệt metric dạng tỷ lệ `0–1` với phần trăm `0–100`. Phân biệt percentage points với relative improvement.

**Ví dụ minh họa, không phải kết quả TARViLeg:** từ 35% lên 40% là tăng **5 điểm phần trăm**, tương đương khoảng **14,29% tương đối**.

Ghi rõ macro-average theo câu hỏi, trung bình theo nhóm hay tổng hợp trên toàn mẫu. Với thành phần ngẫu nhiên, ưu tiên báo cáo nhiều lần chạy và độ biến thiên thay vì chỉ lấy lần tốt nhất; với pipeline xác định, không cần lặp seed một cách hình thức.

Nếu báo cáo kiểm định hoặc khoảng tin cậy, chọn phương pháp phù hợp với thiết kế và đơn vị mẫu. Khi phân tích Q1–Q2, cần tính đến việc hai câu thuộc cùng một nhóm. Không suy ra quan hệ nhân quả hoặc độ đúng pháp lý chỉ từ metric tăng.

### R16. Error Analysis phải bổ sung hiểu biết

Có thể phân nhóm:

- Chọn sai thời điểm mục tiêu.
- Thiếu hoặc sai metadata hiệu lực.
- Truy hồi đúng chủ đề nhưng sai giai đoạn.
- Reranking đẩy candidate đúng xuống thấp.
- Q2 thay đổi hoặc làm mất tình tiết.
- Ground truth chưa đầy đủ hoặc không nhất quán.

Nếu phân tích Top-1 trước/sau reranking, định nghĩa rõ “đúng” và đếm bốn nhóm: sai→đúng, đúng→sai, đúng→đúng, sai→sai. Lợi ích ròng theo số câu là số sai→đúng trừ số đúng→sai.

Case study cần có câu hỏi, thời gian mục tiêu, kết quả trước/sau, gold, metadata cần thiết và lời giải thích. Nêu tiêu chí chọn ví dụ và đưa cả trường hợp thất bại khi có. Các case minh họa không thay thế đánh giá tổng thể.

### R17. Discussion, Conclusion và Limitations có chức năng riêng

- **Discussion:** giải thích phát hiện, điều kiện hữu ích, đánh đổi và khả năng khái quát.
- **Conclusion:** trả lời ngắn gọn bài đã đóng góp và tìm ra điều gì; không thêm kết quả mới.
- **Limitations:** nêu những giả định, dữ liệu thiếu hoặc yếu tố có thể làm thay đổi cách hiểu kết quả.
- **Future work:** nêu hướng tiếp theo vừa sức; không trình bày tính năng dự kiến như đã hoàn thành.

Limitations của TARViLeg có thể liên quan đến gold heuristic, candidate pool giới hạn, chất lượng ngày hiệu lực, Q1–Q2 hoặc phạm vi pháp luật được xét. Chỉ nêu những giới hạn thực sự áp dụng cho phiên bản bài cuối.

Vị trí và việc bắt buộc tách riêng Limitations/Ethical Considerations phụ thuộc nơi nộp. Chẳng hạn ARR có yêu cầu riêng; không áp dụng máy móc cho mọi tạp chí.

## 5. Trình bày và khả năng kiểm chứng

### R18. Mỗi bảng và hình phải có một nhiệm vụ

| Thành phần | Thông tin nên thể hiện |
|---|---|
| Bảng dataset | Số lượng, đơn vị mẫu, phân bố và metadata |
| Bảng cấu hình | Model, trọng số, pool size, cutoff và điều kiện chạy |
| Bảng kết quả | Các phương pháp dưới cùng điều kiện đánh giá |
| Bảng case study | Bằng chứng cho một thay đổi thứ hạng hoặc nguồn lỗi |
| Hình pipeline | Dữ liệu đi qua các bước nào và phần nào là đóng góp |
| Biểu đồ phân tích | Một xu hướng hoặc sự khác biệt khó thấy trong bảng |

Quy tắc trình bày:

- Dẫn bảng/hình trong văn bản và giải thích phát hiện liên quan.
- Caption nêu đối tượng, điều kiện và đơn vị khi cần.
- Ghi cutoff, hướng tốt hơn `↑/↓`, cách tính gain và ý nghĩa dấu “—”.
- In đậm nhất quán, thường cho giá trị tốt nhất trong cùng cột/điều kiện.
- Giữ số chữ số thập phân hợp lý và thống nhất cho cùng metric.
- Không dùng màu làm phương tiện duy nhất để phân biệt nhóm.
- Không dùng screenshot terminal làm bảng kết quả chính.
- Tránh lặp cùng dữ liệu dưới cả bảng và biểu đồ nếu không thêm giá trị đọc.
- Kiểm tra bản PDF ở kích thước đọc thực tế để bảo đảm chữ và công thức rõ.

Vị trí caption, font và kích thước phải theo template; không lấy layout của một paper làm chuẩn chung cho mọi nơi nộp.

### R19. Phải đủ chi tiết để xác định lần chạy

Thông tin tái lập nên bao gồm:

- Commit hoặc phiên bản source.
- Phiên bản/hash dataset và split IDs.
- Gold, candidate pool và quy tắc đánh giá.
- Tên/revision model; model thực tế được dùng nếu có fallback.
- Prompt và tham số sinh dữ liệu nếu dùng LLM.
- Trọng số ranking, decay, seed và thư viện liên quan.
- Cấu hình tính toán và cách đo thời gian nếu báo cáo latency.
- Output từng câu hoặc artifact tổng hợp có thể đối chiếu.

Đưa chi tiết dài vào phụ lục hoặc repository; thông tin thiết yếu để hiểu phương pháp và đánh giá phải có trong bài chính. Không hứa công khai tài nguyên nếu chưa có kế hoạch và quyền chia sẻ phù hợp.

### R20. Trích dẫn phải đúng nguồn và đúng mệnh đề

- Kiểm tra tên bài, tác giả, năm, venue và DOI/URL.
- Phân biệt đã xuất bản, đã chấp nhận và preprint/bản thảo.
- Đọc phần liên quan trước khi dùng tài liệu để hỗ trợ một nhận định.
- Đặt citation gần mệnh đề được nguồn hỗ trợ.
- Trích dẫn nguồn khi kế thừa phương pháp, hình, dữ liệu hoặc giao thức.
- Diễn đạt lại bằng lời của mình; không chỉ thay vài từ trong câu gốc.
- Không dùng citation do AI gợi ý khi chưa xác minh.

MotifE là tài liệu người dùng cung cấp; không mặc định nó đã xuất bản khi chưa xác minh venue hoặc bản ghi công bố.

Với dữ liệu QA pháp luật, cần mô tả nguồn, điều kiện sử dụng/chia sẻ và cách xử lý thông tin nhận diện cá nhân nếu có. Khai báo hỗ trợ AI, đóng góp tác giả, funding và conflict of interest theo yêu cầu thực tế của nơi nộp.

## 6. Viết tiếng Việt rồi tiếng Anh

### R21. Hai bản phải giữ cùng nội dung khoa học

Thực hiện theo từng phần:

1. Soạn tiếng Việt để chốt ý và bằng chứng.
2. Rà soát thuật ngữ, số liệu và mức tuyên bố.
3. Viết tiếng Anh theo cùng lập luận, không dịch từng chữ máy móc.
4. Đối chiếu hai bản để phát hiện ý bị thêm, mất hoặc nói mạnh hơn.

Bản tiếng Anh không được tự thêm “novel”, “significant”, “comprehensive” hoặc “state-of-the-art”. Số liệu, ký hiệu và phạm vi phải giống nhau. Quy trình song ngữ phục vụ soạn thảo; bản nộp dùng ngôn ngữ và bố cục do nơi nộp quy định.

### R22. Dùng bảng thuật ngữ thống nhất

| Tiếng Việt | Tiếng Anh | Quy ước |
|---|---|---|
| Truy hồi | Retrieval | Dùng thống nhất trong ngữ cảnh IR |
| Mức độ liên quan nội dung | Topical relevance | Không đồng nhất với temporal compatibility |
| Thời điểm mục tiêu | Target time | Phân biệt với ngày đăng câu hỏi |
| Khoảng hiệu lực | Validity interval | Ghi quy ước biên |
| Tương thích thời gian | Temporal compatibility | Không tự diễn giải thành đúng pháp lý |
| Đoạn văn bản pháp luật | Legal passage | Phân biệt passage với document |
| Tập ứng viên | Candidate pool | Xác định nguồn và kích thước |
| Tái xếp hạng | Reranking | Dùng một cách viết thống nhất |
| Nhãn liên quan | Relevance judgment | Nêu nguồn và mức độ thẩm định |
| Câu hỏi viết lại | Reformulated question | Q2, thuộc cùng mẫu với Q1 |
| Điểm phần trăm | Percentage points | Viết tắt `pp` sau khi giải thích |

Các mẫu câu dưới đây là khung để điền bằng chứng thật:

**Mô tả mục đích**

- VI: Chúng tôi khảo sát ảnh hưởng của thông tin hiệu lực đối với thứ hạng các đoạn văn bản pháp luật.
- EN: We investigate how validity information affects the ranking of legal passages.

**Báo cáo kết quả**

- VI: Trên [tập đánh giá], phương pháp đạt [giá trị] [metric], chênh lệch [giá trị] điểm phần trăm so với [baseline].
- EN: On [evaluation set], the method achieves [value] on [metric], a difference of [value] percentage points from [baseline].

**Nêu giới hạn**

- VI: Kết quả được đo trên các candidate pool cố định và chưa xác nhận hiệu quả tìm kiếm trên toàn corpus.
- EN: The results are measured on fixed candidate pools and do not establish full-corpus retrieval performance.

## 7. Quy trình soạn và kiểm tra bản thảo

### R23. Phân biệt thứ tự trình bày với thứ tự hoàn thiện

**Thứ tự trình bày mặc định:**

```text
Title
Abstract
Keywords, nếu template sử dụng
1. Introduction
2. Related Work
3. Task Definition and Benchmark Construction
4. Time-Aware Retrieval Method
5. Experiments and Analysis
6. Discussion and Conclusion
Limitations và Ethical Considerations, theo yêu cầu nơi nộp
References
Appendix
```

Cấu trúc có thể điều chỉnh; không bắt buộc gộp Task Definition với Dataset hoặc Discussion với Conclusion.

**Thứ tự làm việc:**

1. Chốt phạm vi, câu hỏi nghiên cứu và bảng bằng chứng.
2. Tạo outline, tiêu đề và Abstract nháp.
3. Mô tả chính xác task, dữ liệu, phương pháp và giao thức đánh giá.
4. Điền kết quả đã xác nhận và phân tích lỗi.
5. Rà lại Introduction, đóng góp và Conclusion theo kết quả thực tế.
6. Hoàn thiện Abstract và tiêu đề.
7. Đối chiếu tiếng Việt–tiếng Anh, citation, số liệu và layout.

Khi trao đổi từng phần với người dùng, luôn hiển thị bản tiếng Việt trước rồi bản tiếng Anh tương ứng. Không đưa các thao tác chạy pipeline hoặc sửa code vào công việc viết bài nếu chưa có yêu cầu tương ứng.

### R24. Checklist trước khi chốt bản nộp

#### Nội dung khoa học

- [ ] Phạm vi bài và đơn vị retrieval được xác định rõ.
- [ ] Khoảng trống nghiên cứu có đối chiếu với công trình liên quan.
- [ ] Mỗi đóng góp có phương pháp, tài nguyên hoặc phân tích hỗ trợ.
- [ ] Công thức, sơ đồ và thuật toán khớp phiên bản được đánh giá.
- [ ] Không lẫn candidate-pool evaluation với full-corpus retrieval.
- [ ] Không dùng điểm metadata để suy ra toàn bộ tính đúng đắn pháp lý.

#### Dữ liệu và thực nghiệm

- [ ] Thống kê đếm từ dữ liệu thực tế và ghi rõ đơn vị.
- [ ] Gold nhất quán với query, phiên bản chunk và thời điểm mục tiêu.
- [ ] Mức độ đầy đủ/thẩm định của relevance judgments được mô tả.
- [ ] Q1–Q2 được kiểm tra bảo toàn tình tiết và quản lý cùng nhóm.
- [ ] Việc chọn tham số được tách khỏi đánh giá test cuối cùng.
- [ ] Baseline, metric, cutoff và điều kiện so sánh được xác định.
- [ ] Mọi con số có thể đối chiếu với artifact đúng lần chạy.
- [ ] Có phân tích những trường hợp suy giảm hoặc thất bại liên quan.

#### Trình bày và ngôn ngữ

- [ ] Abstract có phát hiện chính thay cho kết quả mong đợi.
- [ ] Mỗi đoạn có một nhiệm vụ và không lặp ý thiếu cần thiết.
- [ ] Bảng/hình có caption, đơn vị và được dẫn trong văn bản.
- [ ] Kết luận không vượt phạm vi mà các bảng kết quả hỗ trợ.
- [ ] Bản Việt và Anh khớp số liệu, ký hiệu và mức tuyên bố.
- [ ] Không còn placeholder, comment nội bộ hoặc citation chưa xác minh.
- [ ] Template và yêu cầu hiện hành của nơi nộp đã được kiểm tra.

## 8. Nguồn tham khảo và cách sử dụng

Các nguồn dưới đây được dùng để học cách tổ chức lập luận và trình bày bằng chứng. Tài liệu này không xác nhận rằng mọi lựa chọn thực nghiệm trong từng bài đều nên được áp dụng nguyên vẹn.

1. **Le và cộng sự, 2025 — LegalSLM.** Mẫu cho định nghĩa task, quy trình dữ liệu, định dạng mẫu và evaluation theo nhiệm vụ. [ACL Anthology](https://aclanthology.org/2025.vlsp-1.21/).
2. **Tran và Nguyen, 2025 — A Hybrid Approach to Enhancing Contextual Information for Vietnam Civil Code Question-Answering.** Mẫu cho cách liên kết dữ liệu căn cứ pháp luật với phương pháp. [KSII TIIS, toàn văn](https://itiis.org/digital-library/manuscript/file/101911/TIIS%20Vol%2019%2C%20No%201-5.pdf).
3. **Tran và cộng sự, 2022 — A Method of Chinese-Vietnamese Bilingual Corpus Construction for Machine Translation.** Mẫu cho nguồn, thu thập, hậu xử lý và giá trị sử dụng của corpus. [Bản ghi công bố TDTU](https://science.tdtu.edu.vn/publication/2022/method-chinese-vietnamese-bilingual-corpus-construction-machine-translation).
4. **Ho, Le và Vu, 2023 — Multiview Fusion Using Transformer Model for Recommender Systems: Integrating the Utility Matrix and Textual Sources.** Mẫu cho sơ đồ, thuật toán và phép so sánh nguồn thông tin. [Applied Sciences, toàn văn](https://mdpi-res.com/d_attachment/applsci/applsci-13-06324/article_deploy/applsci-13-06324.pdf?version=1684755237).
5. **Ho, Le và Vu, 2023 — Enhancing Recommender Systems by Fusing Diverse Information Sources through Data Transformation and Feature Selection.** Mẫu cho bảng cấu hình và so sánh tổ hợp thông tin. [KSII TIIS, toàn văn](https://itiis.org/digital-library/manuscript/file/45185/TIIS%20Vol%2017%2C%20No%205-6.pdf).
6. **Huynh và Tran, 2025 — Utilizing Transformer Models To Detect Vietnamese Fake News on Social Media Platforms.** Mẫu cho mô tả dữ liệu tự thu thập và trường hợp dự đoán đúng/sai. [KSII TIIS, toàn văn](https://itiis.org/journals/tiis/digital-library/manuscript/file/102085/TIIS%20Vol%2019%2C%20No%202-6.pdf).
7. **Vu và Le, 2026 — Enhanced framework for detecting Vietnamese hate and offensive spans.** Mẫu cho cách trình bày từng module, đánh giá theo nhóm và phân tích lỗi; đọc cả giới hạn về ablation được tác giả nêu. [IAES IJ-AI](https://ijai.iaescore.com/index.php/IJAI/article/view/29389).
8. **Tran và Tran, 2026 — Using transformer-based models for Vietnamese language detection.** Mẫu cho trình bày schema và nguồn dữ liệu; không mặc định mọi mô tả split trong bài là giao thức nên sao chép. [PLOS One](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0342898).
9. **Voorhees và cộng sự, 2020 — TREC-COVID: Constructing a Pandemic Information Retrieval Test Collection.** Cơ sở tham khảo về documents, topics, relevance judgments, phiên bản và giới hạn của test collection. [PDF người dùng cung cấp](</Users/nhathuy/Desktop/HK1_26-27/DỰ ÁN CNTT/3451964.3451965.pdf>).
10. **MotifE: Object–Relation Motif Evidence for Explainable Scene Classification.** Tham khảo cách phân tích sai→đúng, đúng→sai và case study. Tình trạng xuất bản chưa được xác minh trong quá trình khảo sát. [PDF người dùng cung cấp](</Users/nhathuy/Desktop/HK1_26-27/KLTN/papers/99_Tham_khao_phu/Dzoan_MotifE_Explainable_Scene_Classification.pdf>).
11. **SIGIR — Checklist to Strengthen an IR Paper.** Tham khảo nguyên tắc về đóng góp rõ ràng, tuyên bố có bằng chứng, baseline và tái lập. [Hướng dẫn SIGIR](https://sigir.org/sigir2021/checklist-to-strengthen-an-ir-paper/).
12. **ACL Rolling Review — Author Checklist và Author Guidelines.** Ví dụ về yêu cầu theo nơi nộp, Limitations, reference và thông tin tái lập. Cần kiểm tra phiên bản hiện hành trước khi nộp. [Author Checklist](https://aclrollingreview.org/authorchecklist), [Author Guidelines](https://aclrollingreview.org/authors).
