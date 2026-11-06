# KỊCH BẢN THUYẾT TRÌNH BÁO CÁO TIẾN ĐỘ ĐỀ TÀI TARViLeg
*(Phiên bản chi tiết chuyên sâu - Đồng bộ 100% với 14 Slide trong file PowerPoint `Baocao.pptx`)*

**Đề tài:** TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents  
*(Hệ Thống Truy Xuất Tài Liệu Pháp Luật Việt Nam Nhận Biết Thời Gian và Hiệu Lực)*  
**Sinh viên thực hiện:** Phan Trí Hiếu – Lê Nhật Huy  
**Giảng viên hướng dẫn:** PGS. TS. Lê Anh Cường  
**Thời lượng chuẩn:** 12 – 15 phút  

---

## MỤC LỤC 14 SLIDE BÁO CÁO
- **Slide 01:** Trang tiêu đề & Giới thiệu đề tài
- **Slide 02:** Mục lục báo cáo (10 phần trọng tâm)
- **Slide 03:** Tổng quan đề tài (4 trụ cột)
- **Slide 04:** Thông điệp cốt lõi ("Đúng từ ngữ chưa đủ, bắt buộc phải đúng thời điểm!")
- **Slide 05:** Đặt vấn đề thực tiễn (Vòng đời văn bản & Tính kế thừa từ vựng)
- **Slide 06:** Điểm mù của Naive RAG & Thách thức dữ liệu thực tế
- **Slide 07:** Bốn mục tiêu nghiên cứu cụ thể
- **Slide 08:** Đóng góp khoa học & Cơ sở đề xuất (Giả thuyết nghiên cứu)
- **Slide 09:** Kiến trúc tổng thể hệ thống TARViLeg (Bản thuyết minh chuyên sâu 10 khối)
- **Slide 10:** Phương pháp truy hồi đề xuất (Mô hình 2 tầng: Coarse + Time Rerank)
- **Slide 11:** Bảng kết quả thực nghiệm đối chứng (Table 2 - 6 phương pháp, 5 chỉ số)
- **Slide 12:** Chi tiết công thức tính điểm Rerank & Quy trình xây dựng bộ test đối kháng
- **Slide 13:** Tổng kết tiến độ hoàn thành & Kế hoạch 4 tuần tới
- **Slide 14:** Lời cảm ơn & Sẵn sàng giải đáp phản biện (Q&A)

---

## SLIDE 01: TRANG TIÊU ĐỀ (TITLE SLIDE)
* **Thời lượng:** ~45 giây  
* **Mục tiêu:** Tạo ấn tượng trang trọng, phong thái tự tin, nêu bật tên đề tài tiếng Anh và tiếng Việt.

> *"Kính thưa Quý Thầy/Cô trong Hội đồng đánh giá và toàn thể các bạn sinh viên,*
>
> *Hôm nay, nhóm chúng em gồm hai thành viên là **Phan Trí Hiếu** và **Lê Nhật Huy**, dưới sự hướng dẫn khoa học của Thầy **PGS. TS. Lê Anh Cường**, xin phép được báo cáo tiến độ nghiên cứu đề tài tốt nghiệp:*
>
> ***'TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents'***  
> *— Tên tiếng Việt là: **Hệ thống truy xuất tài liệu pháp luật Việt Nam nhận biết thời gian và hiệu lực pháp lý**.*
>
> *Sau đây, em xin phép đại diện nhóm đi vào nội dung báo cáo chi tiết."*

---

## SLIDE 02: MỤC LỤC BÁO CÁO (AGENDA)
* **Thời lượng:** ~30 giây  
* **Mục tiêu:** Định hình lộ trình rõ ràng, logic từ bối cảnh đến giải pháp và thực nghiệm.

> *"Thưa Thầy Cô, bài báo cáo hôm nay được cấu trúc mạch lạc thành các phần chính:*
> - *Khởi đầu từ **Bối cảnh thực tiễn** và **Điểm mù thời gian** của các hệ thống tra cứu pháp lý hiện nay.*
> - *Tiếp theo là **Mục tiêu nghiên cứu**, **Kiến trúc hệ thống 10 khối**, và **Phương pháp truy hồi 2 tầng** do nhóm đề xuất.*
> - *Trọng tâm là **Cách tính điểm tái xếp hạng (Rerank)** và **Quy trình xây dựng bộ test đối kháng chuẩn hóa**.*
> - *Và phần then chốt là **Bảng kết quả thực nghiệm đối chứng định lượng** giữa 6 phương pháp, cùng lộ trình hoàn thiện trong 4 tuần tới.*
>
> *Sau đây, em xin đi vào tổng quan đề tài."*

---

## SLIDE 03: TỔNG QUAN ĐỀ TÀI (OVERVIEW)
* **Thời lượng:** ~60 giây  
* **Mục tiêu:** Phác họa 4 trụ cột chính để Hội đồng nắm trọn bức tranh toàn cảnh.

> *"Slide số 3 tóm lược 4 trụ cột nền tảng của đề tài TARViLeg:*
>
> 1. *Thứ nhất là **Bối cảnh pháp lý**:* Văn bản quy phạm pháp luật luôn gắn liền với một vòng đời xác định $[t_{\text{eff}}, t_{\text{exp}})$. Nguyên tắc tư pháp bất di bất dịch là: Hành vi xảy ra tại thời điểm nào trong quá khứ thì bắt buộc phải áp dụng văn bản pháp luật đang có hiệu lực tại thời điểm đó.
> 2. *Thứ hai là **Điểm mù Time-Blind**:* Các mô hình tìm kiếm thông thường như BM25 hay Vector ngữ nghĩa chỉ so khớp câu từ mà hoàn toàn 'mù' về trục thời gian, dẫn đến việc lấy nhầm các điều luật cũ đã hết hiệu lực.
> 3. *Thứ ba là **Phương pháp đề xuất**:* Nhóm xây dựng kiến trúc truy hồi hai tầng: Tầng 1 quét nhanh ứng viên tiềm năng bằng Dense Semantic, Tầng 2 tái xếp hạng thông minh bằng hàm phạt/thưởng hiệu lực thời gian.
> 4. *Thứ tư là **Bộ test đối kháng**:* Nhóm xây dựng pipeline 3 bước tự động hóa để tạo bộ ba dữ liệu chuẩn $T = \{Q_1, Q_2, t_q\}$ và thiết kế Candidate Pool 25 ứng viên đối kháng khắt khe để kiểm nghiệm."*

---

## SLIDE 04: THÔNG ĐIỆP CỐT LÕI (CORE PRINCIPLE)
* **Thời lượng:** ~30 giây  
* **Mục tiêu:** Tạo điểm nhấn mạnh mẽ, ghim sâu thông điệp nghiên cứu vào tâm trí Hội đồng.

> *"Kính thưa Hội đồng, đây chính là triết lý nghiên cứu dẫn đường cho toàn bộ dự án của chúng em:*
>
> ***'ĐÚNG TỪ NGỮ CHƯA ĐỦ, BẮT BUỘC PHẢI ĐÚNG THỜI ĐIỂM!'***
>
> *Trong đời sống thường nhật, tìm kiếm văn bản có nội dung tương đồng là đã tốt. Nhưng trong tư pháp, nếu một hệ thống AI gợi ý một điều luật có câu chữ trùng khớp 100% nhưng điều luật đó **đã bị bãi bỏ hoặc sửa đổi từ 3 năm trước**, thì lời tư vấn đó hoàn toàn vô giá trị, thậm chí đẩy người dân hoặc luật sư vào rủi ro vi phạm pháp luật nghiêm trọng!"*

---

## SLIDE 05: ĐẶT VẤN ĐỀ THỰC TIỄN (PROBLEM STATEMENT)
* **Thời lượng:** ~60 giây  
* **Mục tiêu:** Giải thích nguyên nhân gốc rễ: Tại sao AI lại hay lấy nhầm luật cũ?

> *"Tại sao các hệ thống AI hiện đại lại liên tục rơi vào cái bẫy này? Lý do nằm ở **tính kế thừa câu từ** của văn bản pháp luật:*
>
> - *Khi cơ quan nhà nước ban hành một bộ luật mới để thay thế hoặc sửa đổi luật cũ (chẳng hạn Luật Đất đai 2024 thay thế Luật Đất đai 2013, hay Luật Xây dựng sửa đổi 2020), thì **hơn 80% đến 90% câu chữ, thuật ngữ chuyên ngành và cấu trúc câu vẫn được giữ nguyên**.*
> - *Chính vì từ ngữ giống nhau đến gần như tuyệt đối, các mô hình AI thông thường chỉ nhìn vào bề mặt câu chữ sẽ thấy văn bản cũ và văn bản mới có độ tương đồng ngữ nghĩa (Cosine Similarity) gần như bằng nhau.*
> - *Nếu không có cơ chế nhận thức về ngày hiệu lực, AI sẽ lựa chọn ngẫu nhiên, hoặc thậm chí ưu tiên chọn luật cũ vì văn bản cũ thường dài và chứa nhiều từ khóa lặp lại hơn."*

---

## SLIDE 06: ĐIỂM MÙ CỦA NAIVE RAG & THÁCH THỨC DỮ LIỆU
* **Thời lượng:** ~60 giây  
* **Mục tiêu:** Chỉ rõ hai bài toán kỹ thuật mà nhóm phải đối mặt và giải quyết.

> *"Từ bối cảnh đó, nhóm nhận diện rõ 2 nút thắt công nghệ:*
>
> 1. *Về mặt mô hình — **Bẫy văn bản hết hiệu lực**:* Các mô hình Naive RAG hiện nay chỉ tính toán mức độ khớp từ vựng BM25 hoặc khoảng cách vector trong không gian tiềm ẩn. Khi gặp câu hỏi về một sự việc xảy ra trong quá khứ hoặc hiện tại, mô hình luôn xếp văn bản hết hiệu lực vào vị trí dẫn đầu (Top 1).
> 2. *Về mặt dữ liệu — **Thách thức ngôn ngữ đời thường**:* Khi khảo sát kho dữ liệu hơn 8.100 câu hỏi thực tế từ Cổng Phổ biến giáo dục pháp luật, nhóm phát hiện:
>    - Khoảng 60% câu hỏi người dân hỏi rất chung chung, không ghi rõ năm áp dụng (ví dụ: 'Thủ tục làm sổ đỏ như thế nào?').
>    - Một số câu hỏi lại chứa cùng lúc nhiều mốc thời gian gây nhiễu (ví dụ: 'Năm 2018 tôi mua đất, năm 2021 làm nhà, nay năm 2024 tôi muốn hoàn công thì tính sao?').
>    - Điều này đòi hỏi hệ thống phải có khả năng suy luận logic để bóc tách đúng **mốc sự kiện pháp lý trọng tâm**."*

---

## SLIDE 07: BỐN MỤC TIÊU NGHIÊN CỨU (OBJECTIVES)
* **Thời lượng:** ~45 giây  
* **Mục tiêu:** Khẳng định đề tài có mục tiêu rõ ràng, định lượng và có tính ứng dụng cao.

> *"Để giải quyết trọn vẹn 2 nút thắt trên, nhóm đã xác định 4 mục tiêu nghiên cứu cụ thể:*
>
> - ***Mục tiêu 1:*** Cấu trúc hóa toàn bộ kho ngữ liệu pháp luật lớn gồm **172.400 chunk** từ **2.167 văn bản quy phạm pháp luật** trên Cơ sở dữ liệu quốc gia `vbpl.vn`, bảo toàn cây phân cấp Điều/Khoản và nhãn vòng đời $[t_{\text{eff}}, t_{\text{exp}})$.
> - ***Mục tiêu 2:*** Thiết kế **Pipeline tự động 3 giai đoạn** (Extract Time $\to$ Transform Query $\to$ Review) để chuẩn hóa câu hỏi người dùng và triệt tiêu rò rỉ từ vựng.
> - ***Mục tiêu 3:*** Phát triển thuật toán truy hồi **TARViLeg** tích hợp cơ chế cộng hưởng điểm ngữ nghĩa và hàm suy giảm thời gian liên tục.
> - ***Mục tiêu 4:*** Đánh giá định lượng trên **Candidate Pool đối kháng 25 ứng viên** với 5 chỉ số truy hồi chuẩn quốc tế."*

---

## SLIDE 08: ĐÓNG GÓP KHOA HỌC & CƠ SỞ ĐỀ XUẤT (HYPOTHESIS)
* **Thời lượng:** ~45 giây  
* **Mục tiêu:** Trình bày giả thuyết khoa học: Tại sao dùng Reranking mềm dẻo chứ không dùng lọc cứng?

> *"Một câu hỏi rất tự nhiên đặt ra là: **Tại sao không dùng một bộ lọc cứng (Hard Boolean Filter) cứ thấy luật hết hạn là xóa thẳng tay?**
>
> - *Câu trả lời của nhóm là: Trong thực tế, dữ liệu câu hỏi người dân rất phong phú, mốc thời gian trích xuất đôi khi có độ lệch nhỏ, hoặc có những câu hỏi mang tính so sánh giữa luật cũ và luật mới. Nếu dùng bộ lọc cứng, chỉ cần lệch 1 ngày là hệ thống sẽ xóa sạch kết quả, làm sụt giảm nghiêm trọng độ bao phủ (Recall).*
> - *Do đó, giả thuyết khoa học của nhóm là: **Việc sử dụng cơ chế Tái xếp hạng mềm dẻo (Time-Aware Reranking)** — giữ lại toàn bộ ứng viên liên quan về mặt ngữ nghĩa, nhưng áp dụng hàm phạt liên tục theo thời gian — sẽ đạt được điểm cân bằng tối ưu: vừa bảo vệ được Recall, vừa đưa chính xác văn bản còn hiệu lực lên Top 1."*

---

## SLIDE 09: KIẾN TRÚC TỔNG THỂ HỆ THỐNG TARViLeg (BẢN THUYẾT MINH CHUYÊN SÂU 10 KHỐI)
* **Thời lượng:** ~3.5 – 4 phút *(SLIDE XƯƠNG SỐNG KỸ THUẬT - TRÌNH BÀY ĐẦY ĐỦ VÀ SÂU SẮC)*  
* **Mục tiêu:** Thuyết minh toàn diện kiến trúc 10 khối thành phần, phân tích luồng dữ liệu song song và lý do kỹ thuật đằng sau mỗi thiết kế.

```mermaid
flowchart TD
    User["Người Dùng<br/>Nhập Câu Hỏi"]
    
    %% Phân nhánh song song
    User --> TQP["Temporal Query Parser<br/>(Trích xuất năm, ngày,<br/>ý định tra cứu)"]
    
    User --> VLT["Vietnamese Legal Tokenizer<br/>(Chuẩn hóa NFKC,<br/>mở rộng từ viết tắt)"]
    VLT --> BM25["BM25+ Sparse Search Engine<br/>(Top-K Candidates Pool)"]
    BM25 --> Cands["Danh sách ứng viên<br/>tiềm năng"]
    
    %% Hợp lưu tại bộ kiểm tra hiệu lực thời gian
    TQP --> TSVC["Temporal Scorer & Validity Checker<br/>(Đánh giá hiệu lực tại mốc thời gian T)"]
    Cands --> TSVC
    
    %% Chuỗi xử lý tái xếp hạng và sinh phản hồi
    TSVC --> TRSB["Temporal Re-ranking & Score Blending<br/>Final = α*BM25 + β*TimeScore"]
    TRSB --> LCB["Legal Context Builder<br/>(Giữ nguyên phân cấp Điều/ Khoản & Trích dẫn)"]
    LCB --> Gen["Generator<br/>(Gemma 4 via Google GenAI SDK)<br/>(Lọc suy nghĩ nội bộ, trích dẫn chuẩn)"]
    Gen --> Ans["Câu Trả Lời Pháp Lý<br/>Chính Xác & Có Căn Cứ"]

    classDef default fill:#f5f3ff,stroke:#8b5cf6,stroke-width:1.5px,color:#1e1b4b,rx:8px,ry:8px;
    classDef startend fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#0f172a,rx:10px,ry:10px,font-weight:bold;
    class User,Ans startend;
    class TQP,VLT,BM25,Cands,TSVC,TRSB,LCB,Gen default;
```

> *"Kính thưa Quý Thầy/Cô trong Hội đồng,
>
> Em xin phép được dừng lại sâu hơn tại **Slide số 9 — Kiến trúc tổng thể hệ thống TARViLeg**. Đây chính là trái tim kỹ thuật và là đóng góp công trình cốt lõi mà nhóm chúng em đã dành phần lớn thời gian nghiên cứu và hoàn thiện.
>
> Thay vì tiếp cận theo hướng Naive RAG đơn giản là 'lấy câu hỏi đi tìm kiếm rồi ném thẳng vào LLM', kiến trúc TARViLeg được chúng em thiết kế theo mô hình **Đường ống RAG Pháp Lý Hai Nhánh Song Song (Dual-Track Legal RAG Pipeline)** gồm 10 khối thành phần được tối ưu hóa chuyên biệt cho dữ liệu pháp luật Việt Nam.
>
> Sau đây, em xin đi sâu phân tích cơ chế vận hành của từng khối chức năng:
>
> ---
>
> ### 1. Khối Đầu Vào: Người Dùng Nhập Câu Hỏi (User Query Input)
> Điểm xuất phát là khối Người Dùng Nhập Câu Hỏi. Trong đời sống pháp lý, câu hỏi của người dân là ngôn ngữ tự nhiên đời thường, đầy rẫy từ ngữ xưng hô ('tôi', 'bác tôi', 'nhà hàng xóm'), từ ngữ địa phương và mô tả sự việc lộn xộn. 
> Nếu đưa thẳng câu hỏi thô này vào máy tìm kiếm thì tỷ lệ thất bại rất cao. Do đó, ngay từ điểm đầu vào, kiến trúc của nhóm **lập tức phân luồng câu hỏi thành hai nhánh xử lý song song độc lập**:
> - *Nhánh bên trái* chuyên trách **Trục Thời Gian**.
> - *Nhánh bên phải* chuyên trách **Trục Từ Vựng và Ngữ Nghĩa Pháp Lý**.
>
> ---
>
> ### 2. Khối Nhánh Trái: Temporal Query Parser (Bộ Bóc Tách Thời Gian Trọng Tâm)
> Ở nhánh bên trái là khối Temporal Query Parser. Đây là module có nhiệm vụ giải mã chiều thời gian của câu hỏi, thực hiện 3 tác vụ quan trọng:
> 1. **Bóc tách mốc sự kiện pháp lý trọng tâm ($T$ hoặc $t_q$):** Sử dụng LLM với kỹ thuật Chain-of-Thought định hướng để xác định chính xác thời điểm xảy ra hành vi pháp lý (ngày, tháng, năm cụ thể).
> 2. **Chuẩn hóa các biểu thức thời gian tương đối:** Chuyển đổi các từ ngữ đời thường như 'năm ngoái', 'hồi tháng 3 năm kia', 'trước thời điểm dịch Covid' thành mốc ngày tháng năm chuẩn hóa theo định dạng ISO `YYYY-MM-DD`.
> 3. **Phân loại ý định tra cứu (Intent Classification):** Hệ thống nhận diện xem người dùng đang hỏi về: Áp dụng luật hiện hành, Giải quyết vụ việc trong quá khứ, hay Hỏi chuyển tiếp/so sánh giữa luật cũ và mới.
> Toàn bộ thông tin thời gian bóc tách được đóng gói thành ràng buộc $T$ và chuyển thẳng xuống tầng đánh giá hiệu lực.
>
> ---
>
> ### 3 & 4. Khối Nhánh Phải: Tiền Xử Lý & Động Cơ Tìm Kiếm Từ Vựng Nâng Cao (BM25+)
> Song song với nhánh thời gian, nhánh bên phải đảm nhận nhiệm vụ truy xuất nội dung:
> - **Khối 3 — Vietnamese Legal Tokenizer:** Đây là bộ tiền xử lý từ vựng pháp luật tiếng Việt. Nó không đơn thuần là tách từ, mà thực hiện:
>   - Chuẩn hóa toàn bộ bảng mã Unicode tiếng Việt về chuẩn **NFKC** để tránh lỗi gõ dấu tổ hợp khác nhau giữa các nguồn văn bản.
>   - **Mở rộng từ điển viết tắt pháp lý chuyên biệt:** Tự động giải nghĩa các thuật ngữ viết tắt phổ biến trong hệ thống tư pháp, ví dụ: 'VBQPPL' $\to$ 'Văn bản quy phạm pháp luật', 'GCNQSDĐ' $\to$ 'Giấy chứng nhận quyền sử dụng đất', 'BLHS' $\to$ 'Bộ luật Hình sự', 'UBND' $\to$ 'Ủy ban nhân dân'.
> - **Khối 4 — BM25+ Sparse Search Engine (Tại sao là BM25+ mà không phải BM25 truyền thống?):**
>   - Trong văn bản luật, các điều khoản có độ dài rất chênh lệch: có điều chỉ vài dòng, nhưng có điều lại dài hàng trang với hàng chục khoản nhỏ.
>   - Thuật toán BM25 kinh điển có nhược điểm chí mạng là **phạt quá nặng các tài liệu dài (Document Length Penalty)**, khiến những điều luật quan trọng nhưng dài bị tụt hạng oan uổng.
>   - Nhóm chúng em đã tích hợp biến thể **BM25+** (với tham số chặn dưới $\delta = 1.0$), đảm bảo rằng các điều luật dài chứa đầy đủ từ khóa chuyên ngành vẫn được chấm điểm công bằng.
> - **Khối 5 — Danh Sách Ứng Viên Tiềm Năng (Top-K Candidates Pool):** Kết quả từ BM25+ là một tập gồm 25 hoặc 50 chunk văn bản tiềm năng nhất, mang theo đầy đủ metadata: mã văn bản, tên Điều/Khoản, ngày có hiệu lực và ngày hết hiệu lực.
>
> ---
>
> ### 5. Khối 6: Temporal Scorer & Validity Checker (Bộ Đánh Giá Hiệu Lực Tại Mốc $T$)
> Đến đây, hai nhánh song song chính thức **hội tụ** tại Khối số 6 — Temporal Scorer & Validity Checker.
> Đây chính là 'chốt kiểm soát biên phòng' của hệ thống:
> - Nó lấy mốc thời gian sự kiện $T$ từ nhánh trái và đối chiếu trực tiếp với khoảng thời gian $[t_{\text{eff}}, t_{\text{exp}})$ trong metadata của từng ứng viên từ nhánh phải.
> - Nó phân loại tình trạng pháp lý của từng chunk văn bản thành 4 trạng thái:
>   1. *Đang có hiệu lực tại mốc $T$* (Văn bản chuẩn).
>   2. *Đã hết hiệu lực trước mốc $T$* (Luật cũ đã bị bãi bỏ hoặc sửa đổi).
>   3. *Chưa có hiệu lực tại mốc $T$* (Văn bản tương lai, ban hành sau khi sự việc xảy ra).
>   4. *Văn bản không xác định rõ ngày* (Áp dụng cơ chế trung tính).
>
> ---
>
> ### 6. Khối 7: Temporal Re-ranking & Score Blending (Tái Xếp Hạng & Hòa Trộn Điểm)
> Sau khi phân loại hiệu lực, dữ liệu được chuyển qua Khối số 7 — Temporal Re-ranking & Score Blending.
> Đây là nơi thuật toán quyết định thứ tự xuất hiện của các điều luật bằng công thức cộng hưởng:
> $$\text{Final\_Score} = \alpha \cdot \text{Score}_{\text{BM25/Semantic}} + \beta \cdot \text{TimeScore}$$
> - Những điều luật **đang có hiệu lực** được cộng điểm thưởng tối đa ($\text{TimeScore} = 1.0$), giúp chúng tăng vọt điểm số và vươn lên nhóm dẫn đầu (Top 1, Top 3).
> - Những điều luật **đã hết hiệu lực** sẽ bị nhân với hàm suy giảm hàm mũ $\exp(-\lambda \cdot \Delta t)$. Càng hết hạn từ lâu thì điểm càng tiệm cận về 0, lập tức bị kéo tụt xuống đáy bảng xếp hạng, bất chấp việc câu chữ của nó có trùng lặp với câu hỏi đến mức nào.
> - Kết quả đầu ra là danh sách đã thanh lọc: chỉ những điều luật **vừa đúng chủ đề, vừa đang có hiệu lực** mới được bước tiếp vào tầng sinh câu trả lời.
>
> ---
>
> ### 7. Khối 8: Legal Context Builder (Bộ Tái Tạo Ngữ Cảnh Pháp Lý Có Cấu Trúc)
> Trước khi đưa dữ liệu cho mô hình AI tạo sinh, hệ thống đi qua Khối số 8 — Legal Context Builder.
> Trong các hệ thống RAG thông thường, người ta hay ném các đoạn text rời rạc vào Prompt, khiến AI không hiểu được ngữ cảnh phân cấp. Nhưng trong pháp luật, một Khoản chỉ có ý nghĩa khi nằm trong một Điều, và một Điều chỉ có giá trị khi thuộc về một Bộ luật cụ thể.
> Khối này có nhiệm vụ:
> - **Bảo toàn cây phân cấp pháp lý:** Tái cấu trúc lại đoạn văn bản theo thứ bậc chuẩn: `Tên Luật` $\to$ `Chương` $\to$ `Mục` $\to$ `Điều` $\to$ `Khoản/Điểm`.
> - **Đính kèm trích dẫn nguồn gốc:** Gắn nhãn số hiệu văn bản, ngày ban hành và cơ quan ban hành, giúp câu trả lời của mô hình sinh có cơ sở pháp lý vững chắc.
>
> ---
>
> ### 8. Khối 9 & 10: Tầng Tạo Sinh & Câu Trả Lời Pháp Lý Chuẩn Xác
> Hai khối cuối cùng khép lại toàn bộ kiến trúc:
> - **Khối 9 — Generator (Gemma 4 via Google GenAI SDK):**  
>   Chúng em sử dụng mô hình nền tảng thế hệ mới thông qua Google GenAI SDK, kết hợp với các kỹ thuật Prompt Engineering nâng cao:
>   - **Lọc suy nghĩ nội bộ (Filter Internal Thoughts):** Loại bỏ các bước suy luận trung gian rườm rà, chỉ giữ lại lập luận pháp lý mạch lạc và dễ hiểu cho người dân.
>   - **Ràng buộc trích dẫn chuẩn (Grounded Generation):** Bắt buộc mô hình chỉ được trả lời dựa trên đúng các điều khoản đã được cung cấp ở Khối 8, tuyệt đối không được tự 'bịa' hoặc dùng kiến thức mơ hồ (loại trừ hiện tượng ảo giác Hallucination).
> - **Khối 10 — Câu Trả Lời Pháp Lý Chính Xác & Có Căn Cứ:**  
>   Người dùng nhận được câu trả lời rõ ràng, giải quyết đúng vướng mắc thực tế, viện dẫn đích danh: 'Căn cứ theo Khoản mấy, Điều mấy, của Luật nào, đang có hiệu lực tại thời điểm quý vị thực hiện hành vi'.
>
> ---
>
> *Tóm lại, thưa Quý Thầy/Cô:*  
> *Kiến trúc 10 khối của TARViLeg là một quy trình khép kín, giải quyết đồng thời cả 2 bài toán hóc búa nhất của NLP pháp luật: **Hiểu đúng ngôn ngữ đời thường** và **Bảo đảm chuẩn xác hiệu lực thời gian**. Đó chính là nền tảng giúp hệ thống của chúng em đạt được những con số thực nghiệm vượt trội mà em xin phép được trình bày ngay ở Slide tiếp theo."*

---

## SLIDE 10: PHƯƠNG PHÁP TRUY HỒI ĐỀ XUẤT (METHODOLOGY)
* **Thời lượng:** ~60 giây  
* **Mục tiêu:** Làm rõ bản chất kỹ thuật của hai tầng truy hồi.

> *"Chi tiết về mặt kỹ thuật, phương pháp TARViLeg hoạt động theo cơ chế Hai tầng phân tách:*
>
> - ***Tầng 1 — Coarse Dense Retrieval (Lọc thô theo ngữ nghĩa):***  
>   Chúng em sử dụng mô hình nhúng vector đa ngữ (Multilingual Embedding). Mô hình này mã hóa câu truy vấn của người dùng và các đoạn văn bản luật thành các vector 384 chiều trong không gian ngữ nghĩa. Điểm số $S_{\text{semantic}}(q, c)$ được tính bằng độ đo Cosine Similarity trong khoảng $[0, 1]$. Tầng này có nhiệm vụ đảm bảo **không bỏ sót các điều luật đúng chủ đề**.
> - ***Tầng 2 — Time-Aware Reranking (Tái xếp hạng theo thời gian):***  
>   Các ứng viên sau khi qua tầng 1 sẽ được đưa vào bộ đánh giá thời gian. Bộ đánh giá này tính toán điểm hiệu lực $S_{\text{temporal}}$ dựa trên ngày ban hành và ngày hết hiệu lực của văn bản. Nhờ đó, những văn bản tuy cùng chủ đề nhưng đã hết hiệu lực sẽ bị phạt điểm và đẩy lùi về phía sau."*

---

## SLIDE 11: BẢNG KẾT QUẢ THỰC NGHIỆM ĐỐI CHỨNG (TABLE 2)
* **Thời lượng:** ~2.5 phút *(SLIDE TRỌNG TÂM NHẤT)*  
* **Mục tiêu:** Giải thích cặn kẽ từng mô hình đối chứng, ý nghĩa từng metric và phân tích tại sao TARViLeg dẫn đầu.

| Method | Hit@1 | Hit@3 | Recall@3 | MRR@5 | NDCG@5 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| BM25 Lexical (Time-Blind) | 22.20 | 44.80 | 32.00 | 35.14 | 34.84 |
| Dense Semantic (Time-Blind) | 37.00 | 57.40 | 44.60 | 48.19 | 45.64 |
| RRF Hybrid Search (BM25 + Dense) | 27.00 | 51.20 | 38.70 | 40.71 | 39.91 |
| BM25 + Time Decay Rerank (Li & Croft) | 24.40 | 48.60 | 34.90 | 38.35 | 38.32 |
| TimelyRAG (Hybrid + Temporal Gate - EMNLP) | 28.40 | 54.20 | 41.10 | 43.10 | 42.76 |
| **TARViLeg Proposed (Dense + Time Rerank)** | **39.40** | **60.40** | **47.10** | **51.08** | **48.45** |

> *"Kính thưa Thầy/Cô, đây là **Bảng kết quả thực nghiệm trung tâm** của đề tài, được đo lường đối đầu trực tiếp trên tập Benchmark với Candidate Pool 25 ứng viên cho mỗi câu hỏi.
>
> ### 1. Trước hết, em xin giải thích rõ 5 mô hình đối chứng (Baselines) mà nhóm đã thử nghiệm:
> 1. **BM25 Lexical (Time-Blind):** Đây là thuật toán tìm kiếm truyền thống dựa trên tần suất từ khóa ($TF-IDF$). Mô hình này đếm số lượng từ ngữ trùng khớp giữa câu hỏi và văn bản luật. Điểm yếu là hoàn toàn không hiểu ngữ nghĩa và không biết gì về thời gian, nên chỉ đạt Hit@1 rất thấp là **22.20%**.
> 2. **Dense Semantic (Time-Blind):** Đây là mô hình biểu diễn ngữ nghĩa hiện đại (Vector Semantic). Mô hình nắm bắt ý nghĩa câu hỏi rất tốt, đưa Hit@1 lên **37.00%**. Tuy nhiên, vì nó cũng 'mù thời gian', nên khi luật mới và luật cũ có câu từ giống nhau, nó vẫn chọn nhầm luật cũ ở vị trí số 1.
> 3. **RRF Hybrid Search (BM25 + Dense):** Đây là kỹ thuật Reciprocal Rank Fusion, tức là lấy thứ hạng của BM25 cộng với thứ hạng của Dense Vector. Kỹ thuật này chỉ là phép cộng cơ học giữa từ khóa và ngữ nghĩa, không hề có chiều thời gian, nên hiệu năng chỉ đạt **27.00%** Hit@1.
> 4. **BM25 + Time Decay Rerank (Li & Croft):** Đây là phương pháp kinh điển trong ngành truy hồi thông tin của tác giả Li & Croft, áp dụng hàm suy giảm điểm số theo thời gian cho các văn bản cũ. Tuy nhiên, mô hình này chỉ chạy trên từ khóa BM25 và áp dụng hàm suy giảm đồng loạt, không phân biệt được các trạng thái hiệu lực pháp lý phức tạp, nên Hit@1 chỉ đạt **24.40%**.
> 5. **TimelyRAG (EMNLP):** Đây là kiến trúc RAG nhận biết thời gian tiên tiến vừa được công bố tại hội nghị EMNLP gần đây, kết hợp Hybrid và cổng thời gian. Mặc dù rất tốt trong miền tin tức, nhưng khi áp dụng vào văn bản quy phạm pháp luật Việt Nam với cấu trúc Điều/Khoản nghiêm ngặt, mô hình này chỉ đạt **28.40%** Hit@1.
>
> ---
>
> ### 2. Tiếp theo, em xin giải thích ý nghĩa của 5 chỉ số đánh giá (Evaluation Metrics):
> - **Hit@1 (39.40% - Cao nhất):** Tỷ lệ câu hỏi mà điều luật **vừa đúng nội dung, vừa đang có hiệu lực** được xếp ngay ở vị trí đầu tiên (Rank #1). TARViLeg đạt 39.40%, vượt trội hoàn toàn so với Dense (37.00%) và bỏ xa BM25 (22.20%).
> - **Hit@3 (60.40% - Cao nhất):** Tỷ lệ tìm thấy điều luật đúng hiệu lực trong Top 3 kết quả trả về. Đạt trên 60% chứng tỏ người dùng chỉ cần nhìn vào 3 kết quả đầu tiên là đã tìm thấy căn cứ luật chính xác.
> - **Recall@3 (47.10% - Cao nhất):** Độ bao phủ căn cứ pháp lý trong Top 3. Trong pháp luật, một câu hỏi có thể cần 2 hoặc 3 điều khoản phối hợp, chỉ số này đo lường khả năng lấy đủ các điều khoản đó.
> - **MRR@5 (Mean Reciprocal Rank - 51.08%):** Đánh giá thứ tự xuất hiện của điều luật đúng đầu tiên. Nếu điều đúng nằm ở vị trí số 1 thì được 1 điểm; nếu nằm ở vị trí số 2 chỉ được 1/2 = 0.5 điểm; nếu nằm ở vị trí số 5 chỉ được 1/5 = 0.2 điểm. Điểm MRR@5 của TARViLeg vượt qua mốc 51%, khẳng định các kết quả đúng luôn được đẩy sát lên vị trí đầu bảng.
> - **NDCG@5 (Normalized Discounted Cumulative Gain - 48.45%):** Đây là chỉ số chuẩn mực quốc tế đánh giá chất lượng toàn diện của cả danh sách Top 5, trong đó các điều luật liên quan càng nằm ở vị trí cao thì điểm số càng lớn.
>
> *Tổng kết lại bảng số liệu: **Mô hình TARViLeg đề xuất đã dẫn đầu áp đảo trên toàn bộ cả 5 chỉ số**, chứng minh tính hiệu quả vượt bậc của cơ chế Tái xếp hạng nhận thức thời gian."*

---

## SLIDE 12: CÁCH TÍNH ĐIỂM RERANK & QUY TRÌNH XÂY DỰNG BỘ TEST
* **Thời lượng:** ~2.5 phút *(SLIDE GIẢI THÍCH KỸ THUẬT CỐT LÕI)*  
* **Mục tiêu:** Giải thích công thức toán một cách mộc mạc, trực quan; giải thích quy trình chống rò rỉ dữ liệu.

> *"Kính thưa Thầy/Cô, để đạt được kết quả vượt trội ở Slide 11, bí quyết nằm ở hai đóng góp kỹ thuật tại Slide 12:
>
> ### 1. CÁCH TÍNH ĐIỂM RERANK (Giải thích trực quan, dễ hiểu):
>
> Công thức tổng quát của chúng em như sau:
> $$\text{Final\_Score}(q, c, t_q) = (1 - \alpha) \cdot S_{\text{semantic}}(q, c) + \alpha \cdot S_{\text{temporal}}(t_q, c)$$
> *(với hệ số cân bằng thực nghiệm $\alpha = 0.55$)*
>
> *Để dễ hình dung:* Điểm cuối cùng giống như điểm thi tuyển sinh gồm 2 môn:
> - **Môn 1 là Điểm ngữ nghĩa $S_{\text{semantic}}$:** Đánh giá xem câu chữ của văn bản luật có trả lời đúng câu hỏi của người dùng hay không.
> - **Môn 2 là Điểm thời gian $S_{\text{temporal}}$:** Đóng vai trò như 'tấm thẻ căn cước kiểm tra hạn sử dụng' của điều luật đó tại thời điểm diễn ra vụ việc $t_q$.
>
> Điểm thời gian $S_{\text{temporal}}$ được thuật toán chia thành 4 trường hợp rất rành mạch:
>
> 1. **Trường hợp 1 — Điều luật CÒN HIỆU LỰC tại thời điểm hỏi:**  
>    Nếu mốc $t_q$ nằm trọn trong khoảng $[t_{\text{eff}}, t_{\text{exp}})$, văn bản nhận ngay **Điểm thưởng tuyệt đối bằng 1.0**. Khi nhân với $\alpha = 0.55$, nó tạo ra một lực đẩy cực mạnh, đưa điều luật đang có hiệu lực leo thẳng lên vị trí số 1.
> 2. **Trường hợp 2 — Điều luật ĐÃ HẾT HIỆU LỰC (Luật cũ đã bị bãi bỏ):**  
>    Nếu thời điểm hỏi $t_q \ge t_{\text{exp}}$, hệ thống áp dụng **Hàm phạt suy giảm hàm mũ**:
>    $$S_{\text{temporal}} = \max\left(0.0,\; 0.4 \times e^{-0.2 \cdot \Delta t_{\text{expired}}}\right)$$
>    Điểm trần tối đa chỉ còn 0.4 và giảm dần theo số năm đã hết hạn $\Delta t_{\text{expired}}$. Một điều luật hết hạn càng lâu thì điểm thời gian càng tiệm cận về 0. Do đó, dù câu từ có trùng lặp 100% thì tổng điểm vẫn bị kéo sụt xuống và bị loại khỏi Top 1!
> 3. **Trường hợp 3 — Điều luật CHƯA CÓ HIỆU LỰC (Văn bản vị lai):**  
>    Nếu sự việc xảy ra trong quá khứ mà điều luật chưa tới ngày ban hành ($t_q < t_{\text{eff}}$), hệ thống áp dụng **Hàm phạt nặng**:
>    $$S_{\text{temporal}} = \max\left(0.0,\; 0.2 \times e^{-0.3 \cdot \Delta t_{\text{future}}}\right)$$
>    Mức phạt này đảm bảo nguyên tắc pháp chế: Không thể lấy luật tương lai để áp đặt cho hành vi trong quá khứ.
> 4. **Trường hợp 4 — Câu hỏi TRUNG TÍNH (Không rõ mốc thời gian):**  
>    Gán điểm trung bình $0.5$ để giữ thế cân bằng, không làm thiên lệch kết quả ngữ nghĩa.
>
> ---
>
> ### 2. QUY TRÌNH XÂY DỰNG BỘ TEST ĐỐI KHÁNG (Chống rò rỉ dữ liệu):
>
> Để đánh giá mô hình một cách khách quan, nhóm đã thiết kế quy trình 3 bước chuẩn hóa:
> - **Bước 1 — Extract Time:** Sử dụng LLM bóc tách mốc sự kiện pháp lý trọng tâm $t_q$ và các biểu thức thời gian.
> - **Bước 2 — Transform Query ($Q_1 \to Q_2$):** Viết lại câu hỏi đời thường $Q_1$ sang câu hỏi pháp điển hóa $Q_2$. **Quy tắc bắt buộc: Phải khóa chặt 100% biểu thức thời gian**, đổi nhân vật và cách hành văn để chống hiện tượng 'rò rỉ từ vựng ngẫu nhiên' (anti-data leakage) với tiêu đề văn bản luật.
> - **Bước 3 — Review & Tạo Candidate Pool 25 ứng viên đối kháng:**  
>   Với mỗi câu hỏi, nhóm tạo một bể thử thách 25 ứng viên gồm:
>   - 1 đến 2 chunk **Đáp án đúng** (vừa đúng nội dung, vừa còn hiệu lực tại $t_q$).
>   - **6 chunk Nhiễu thời gian (Temporal Distractors):** Đây là các điều luật cùng chủ đề hoặc cùng tên nhưng thuộc phiên bản đã hết hiệu lực. Đây chính là 'bẫy' để thử thách xem mô hình có thực sự nhận biết được thời gian hay không.
>   - **10 chunk Nhiễu từ vựng (Hard Negatives):** Các điều khoản khác trong cùng văn bản luật (trùng từ khóa bối cảnh nhưng khác nội dung điều chỉnh).
>   - Các chunk ngẫu nhiên từ kho 172.400 chunk để kiểm tra khả năng phân biệt diện rộng."*

---

## SLIDE 13: TỔNG KẾT TIẾN ĐỘ & KẾ HOẠCH TIẾP THEO (ROADMAP)
* **Thời lượng:** ~60 giây  
* **Mục tiêu:** Minh chứng khối lượng công việc đã hoàn thành và kế hoạch bứt phá rõ ràng.

> *"Kính thưa Thầy/Cô, nhìn lại tiến độ thực hiện đề tài cho đến thời điểm hiện tại:
>
> - **Các hạng mục đã hoàn thành 100%:**
>   - Đã thu thập, làm sạch và cấu trúc hóa toàn bộ kho ngữ liệu **172.400 chunk** từ **2.167 văn bản quy phạm pháp luật** trên `vbpl.vn`.
>   - Đã hoàn thiện mã nguồn Pipeline tự động hóa 3 bước có cơ chế Checkpointing và xử lý ngoại lệ đa mô hình.
>   - Đã kiểm nghiệm định lượng thành công giải thuật TARViLeg trên bộ Benchmark đối kháng, chứng minh tính vượt trội khoa học trên cả 5 chỉ số.
> - **Lộ trình triển khai trong 4 tuần tới:**
>   - *Tuần 1 & 2:* Chạy xử lý hàng loạt trên toàn bộ 8.122 câu hỏi pháp lý từ Cổng Phổ biến giáo dục pháp luật.
>   - *Tuần 3:* Tinh chỉnh tham số $\alpha$ tối ưu theo từng nhóm luật chuyên ngành (Hình sự, Dân sự, Đất đai).
>   - *Tuần 4:* Đóng gói sản phẩm, hoàn thiện giao diện ứng dụng Web Demo trực quan hỗ trợ người dân tra cứu pháp luật theo dòng thời gian."*

---

## SLIDE 14: LỜI CẢM ƠN & PHẢN BIỆN (CLOSING & Q&A)
* **Thời lượng:** ~30 giây  
* **Mục tiêu:** Kết thúc lịch thiệp, khiêm tốn, mở đầu phiên hỏi đáp học thuật.

> *"Trên đây là toàn bộ nội dung báo cáo tiến độ đề tài nghiên cứu 'TARViLeg' của nhóm chúng em.
>
> Nhóm xin gửi lời cảm ơn chân thành và sâu sắc nhất tới Thầy **PGS. TS. Lê Anh Cường** đã luôn tận tình định hướng khoa học cho chúng em trong suốt quá trình nghiên cứu.
>
> Nhóm cũng xin chân thành cảm ơn Quý Thầy/Cô trong Hội đồng đánh giá và các bạn đã chú ý lắng nghe. Nhóm chúng em rất mong nhận được những nhận xét, góp ý quý báu từ Quý Thầy/Cô để đề tài được hoàn thiện một cách tốt nhất.
>
> **Nhóm chúng em xin trân trọng cảm ơn và sẵn sàng lắng nghe câu hỏi từ Hội đồng!**"*
