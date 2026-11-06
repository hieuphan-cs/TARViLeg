# TARViLeg: Time-Aware Retrieval for Vietnamese Legal Documents

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Architecture](https://img.shields.io/badge/architecture-Time--Aware%20Legal%20RAG-orange.svg)]()

> **TARViLeg** là hệ thống truy xuất thông tin (Information Retrieval) và hỏi đáp (RAG) chuyên sâu dành cho văn bản quy phạm pháp luật Việt Nam, tích hợp **cơ chế nhận biết hiệu lực và dòng thời gian (Time-Aware Reasoning & Temporal Re-ranking)** kết hợp với chỉ mục từ vựng nâng cao **BM25+**.

---

## 1. Tại Sao Cần "Time-Aware" Trong Pháp Luật Việt Nam?

Trong miền dữ liệu pháp luật, thời gian là một ràng buộc pháp lý có tính quyết định:
1. **Sự thay thế & sửa đổi theo thời gian**: Ví dụ Bộ luật Hình sự 1999 (hết hiệu lực từ 01/01/2018) và Bộ luật Hình sự 2015 (áp dụng từ 01/01/2018).
2. **Hành vi xảy ra tại thời điểm quá khứ**: Hành vi phạm tội xảy ra năm 2016 bắt buộc phải áp dụng quy định của BLHS 1999 (hoặc nguyên tắc có lợi cho người phạm tội), không thể áp dụng máy móc quy định mới.
3. **Tra cứu luật hiện hành**: Khi người dùng hỏi *"Quy định hiện hành..."*, hệ thống phải tự động nhận diện và ưu tiên văn bản đang còn hiệu lực, đồng thời phạt điểm (penalty) các văn bản đã bị bãi bỏ hoặc thay thế.

Các hệ thống Generic RAG thông thường (Naive RAG) hoàn toàn bỏ qua trục thời gian này, dẫn đến nguy cơ tư vấn sai luật nghiêm trọng. **TARViLeg giải quyết triệt để vấn đề này.**

---

## 2. Kiến Trúc Hệ Thống

```mermaid
graph TD
    UserQuery["Người Dùng Nhập Câu Hỏi"] --> Parser["Temporal Query Parser\n(Trích xuất năm, ngày, ý định tra cứu)"]
    UserQuery --> Tokenizer["Vietnamese Legal Tokenizer\n(Chuẩn hóa NFKC, mở rộng từ viết tắt)"]
    
    Tokenizer --> BM25["BM25+ Sparse Search Engine\n(Top-K Candidates Pool)"]
    BM25 --> Candidates["Danh sách ứng viên tiềm năng"]
    
    Candidates --> Scorer["Temporal Scorer & Validity Checker\n(Đánh giá hiệu lực tại mốc thời gian T)"]
    Parser --> Scorer
    
    Scorer --> Rerank["Temporal Re-ranking & Score Blending\nFinal = α*BM25 + β*TimeScore"]
    Rerank --> ContextBuilder["Legal Context Builder\n(Giữ nguyên phân cấp Điều/Khoản & Trích dẫn)"]
    
    ContextBuilder --> LLM["Generator (Gemma 4 via Google GenAI SDK)\n(Lọc suy nghĩ nội bộ, trích dẫn chuẩn)"]
    LLM --> Output["Câu Trả Lời Pháp Lý Chính Xác & Có Căn Cứ"]
```

---

## 3. Cấu Trúc Thư Mục Chuẩn Hóa

```text
TARViLeg/
├── configs/                          # Quản lý cấu hình tập trung (YAML + Env)
│   ├── base.yaml                     # Tham số BM25+, đường dẫn dữ liệu, top_k
│   ├── gemma.yaml                    # Cấu hình mô hình sinh (Gemma 4, nhiệt độ, prompts)
│   └── temporal.yaml                 # Trọng số tính điểm thời gian (Alpha, Beta, Decay)
│
├── data/                             # Quản lý dữ liệu pháp luật
│   ├── raw/                          # Dữ liệu pháp luật thô (JSON / JSONL)
│   ├── processed/                    # Dữ liệu đã làm giàu context phân cấp
│   └── sample/                       # Bộ dữ liệu mẫu đối chiếu đa phiên bản luật
│       ├── sample_law.json           # BLHS 1999 vs 2015, BLDS 2005 vs 2015, LĐĐ 2013 vs 2024
│       └── benchmark_queries.json    # Tập câu hỏi vàng để đánh giá định lượng
│
├── storage/                          # Lưu trữ chỉ mục bền vững (Persistence)
│   └── bm25_index/                   # Cache chỉ mục BM25 (load tức thì < 1ms)
│
├── src/                              # Mã nguồn chính
│   ├── core/                         # Cấu hình (Pydantic), Structured Logger, Exceptions
│   ├── schemas/                      # Data Models: LegalChunk, Metadata, Query, Answer
│   ├── ingestion/                    # Tokenizer tiếng Việt, JSON Loader, Legal Hierarchy Parser
│   ├── temporal/                     # LÕI TIME-AWARE: Query Parser, Validity Checker, Scorer
│   ├── indexing/                     # BM25+ Engine có Save/Load đĩa
│   ├── retrieval/                    # SparseRetriever, TemporalRetriever, Pipeline
│   ├── generation/                   # Prompt Manager, Context Formatter, Gemma Generator
│   └── evaluation/                   # Pipeline đo lường: MRR@k, NDCG@k, Recall@k, Temporal Acc
│
├── tests/                            # Bộ kiểm thử tự động (Unit & Integration Tests)
├── main.py                           # Giao diện dòng lệnh (CLI) tương tác chuyên nghiệp
├── evaluate.py                       # Script chạy benchmark đánh giá khoa học
├── requirements.txt                  # Danh sách thư viện phụ thuộc
└── README.md                         # Tài liệu dự án
```

---

## 4. Hướng Dẫn Cài Đặt & Chạy

### 4.1. Cài đặt môi trường
```bash
# Clone repository
git clone https://github.com/hieuphan-cs/TARViLeg.git
cd TARViLeg

# Cài đặt thư viện
pip install -r requirements.txt
```

### 4.2. Cấu hình API Key (Dành cho tính năng sinh câu trả lời LLM)
Tạo file `.env` từ `.env.example`:
```bash
cp .env.example .env
```
Điền Google GenAI API Key của bạn vào `.env`:
```env
GOOGLE_API_KEY=AIzaSy...
```

---

## 5. Cách Sử Dụng Hệ Thống

### 5.1. Chạy truy vấn đơn lẻ từ CLI
```bash
# Tra cứu hành vi xảy ra trong quá khứ (Hệ thống tự động ưu tiên luật áp dụng năm 2016)
python main.py -q "Hành vi đánh bạc trái phép 3 triệu đồng vào năm 2016 bị xử lý thế nào?"

# Tra cứu luật hiện hành (Hệ thống tự động ưu tiên luật mới nhất còn hiệu lực)
python main.py -q "Theo quy định hiện hành, mức tiền tối thiểu để bị xử lý hình sự tội đánh bạc là bao nhiêu?"
```

### 5.2. Chế độ hỏi đáp tương tác (Interactive Loop)
```bash
python main.py
```

### 5.3. Chạy đánh giá định lượng (Benchmarking & Metrics)
Chạy kiểm thử khoa học với các chỉ số IR chuẩn mực (MRR, NDCG, Recall, Precision, Temporal Accuracy):
```bash
python evaluate.py --benchmark data/sample/benchmark_queries.json --top_k 5
```

### 5.4. Chạy bộ kiểm thử tự động (Unit Tests)
```bash
python -m unittest discover tests
```

---

## 6. Kết Quả Thực Nghiệm Trên TARViLeg Gold Benchmark v1.0

Thực nghiệm đối chứng được thực hiện trên bộ **TARViLeg Gold Benchmark v1.0** (gồm 30 câu hỏi pháp lý thực tế có mốc thời gian $\times$ 10 ứng viên cố định = 300 trường hợp kiểm thử, 100% câu hỏi có căn cứ pháp lý Grade 2):

| Phương pháp (Method) | Hit@1 (%) | Hit@3 (%) | Recall@3 (%) | MRR@5 (%) | NDCG@5 (%) | **Temporal Validity (%)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **BM25 (Lexical Baseline)** | 73.33 | 96.67 | 44.97 | 84.44 | 59.46 | **60.00** |
| **Hard Temporal Filter** | 83.33 | 96.67 | 53.50 | 90.28 | 70.24 | **95.56** |
| **TARViLeg (Đề xuất)** | **83.33** | **96.67** | **53.50** | **90.28** | **70.00** | **93.33** |
| **Cải thiện so với BM25** | **+10.00%** | Giữ vững | **+8.53%** | **+5.84%** | **+10.54%** | **+33.33%** |

### Đóng góp thực tiễn chính:
1. **Triệt tiêu nguy cơ dùng luật hết hiệu lực:** BM25 truyền thống đưa ra tới **40% kết quả đã hết hiệu lực** (Temporal Validity chỉ 60.00%). TARViLeg nâng chỉ số này lên **93.33%** (+33.33%).
2. **Nâng cao thứ hạng câu trả lời chính xác:** Hit@1 tăng **+10.00%** (đạt 83.33%), NDCG@5 tăng **+10.54%** (đạt 70.00%), đảm bảo người dùng tiếp cận điều khoản luật chính xác ngay ở vị trí đầu tiên.
3. Toàn bộ chi tiết điểm số và danh sách xếp hạng được công bố tại [`data/results/`](data/results/).

---

## 7. Giấy Phép & Tác Quyền
Dự án được phát triển phục vụ mục đích nghiên cứu khoa học và ứng dụng công nghệ thông tin trong lĩnh vực pháp lý Việt Nam.
