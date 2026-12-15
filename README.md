# Smart Edu LMS — Hệ Thống Tạo Bài Giảng & Đề Cương Tự Động Bằng LLM

Hệ thống trợ lý AI hỗ trợ giảng viên tự động hóa quy trình biên soạn đề cương chi tiết học phần theo chuẩn đầu ra **OBE (Outcome-Based Education)**, lập kế hoạch giảng dạy 15 tuần, thẩm định chất lượng tự động, xuất học liệu `.DOCX` / **Moodle XML** và cung cấp **Trợ giảng ảo (Intelligent Tutoring)** trả lời kèm trích dẫn chương/trang từ giáo trình nguồn.

---

## Kiến trúc & Tính năng chính (5 trụ cột AIED)

1. **Syllabus & Lesson Generation**: Tự động phân tích giáo trình gốc để sinh chuẩn đầu ra học phần (**CLO**) gắn thang nhận thức **Bloom**, kế hoạch giảng dạy 15 tuần, dàn ý slide bài giảng và xuất tệp Word (`.docx`) chuẩn bảng biểu.
2. **Recommendation**: Gợi ý học liệu đọc thêm và tài liệu tham khảo tương ứng từng chương/tuần.
3. **Assessment**: Biên soạn câu hỏi trắc nghiệm 4 lựa chọn gắn mã CLO & thang nhận thức Bloom, có giải thích đáp án và xuất chuẩn **Moodle XML** (`.xml`) để nhập trực tiếp vào Moodle.
4. **Feedback (LLM-as-a-Judge)**: Tự động kiểm tra chéo tổng trọng số đánh giá (= 100%), độ phủ 100% CLO và sự tăng tiến bậc nhận thức Bloom theo nguyên lý *Constructive Alignment*.
5. **Intelligent Tutoring**: Chatbot trợ giảng truy xuất lai (**ChromaDB + BM25Okapi RRF**) trả lời câu hỏi chuyên môn kèm trích dẫn chính xác tên chương và số trang giáo trình.

---

## Cấu trúc thư mục

```text
smart-edu-lms/
├── app/
│   ├── core/
│   │   ├── config.py          # Cấu hình biến môi trường & thông số model Gemini
│   │   └── schemas.py         # Định nghĩa lược đồ Pydantic (CLO, Syllabus, Quiz, Feedback)
│   ├── modules/
│   │   ├── rag_engine.py      # Ingestion ETL & lõi Hybrid RAG (ChromaDB + BM25 + RRF)
│   │   ├── llm_agents.py      # Multi-Agent LLM & cơ chế chịu lỗi Auto-Fallback 3 lớp
│   │   └── docx_exporter.py   # Kết xuất đề cương chuẩn bảng biểu ra tệp Word (.docx)
│   ├── integrations/
│   │   └── moodle_client.py   # Moodle Web Services REST API & Moodle XML Exporter
│   └── main.py                # FastAPI Application & REST Endpoints
├── static/
│   └── index.html             # Giao diện Web Studio (HTML5 + Tailwind CSS)
├── demo_e2e.py                # Script kiểm thử nhanh luồng Ingestion -> Hybrid RAG
├── requirements.txt           # Danh sách thư viện Python phụ thuộc
├── .env.example               # Mẫu cấu hình biến môi trường
└── README.md                  # Tài liệu hướng dẫn cài đặt và triển khai hệ thống
```

---

## Yêu cầu hệ thống

- **Python**: Phiên bản `3.10` trở lên.
- **API Key**: Google Gemini API Key (tạo tại [Google AI Studio](https://aistudio.google.com/)).
- **Trình duyệt Web**: Chrome, Edge hoặc Firefox để chạy giao diện Web Demo trên `localhost`.

---

## Hướng dẫn cài đặt và cấu hình môi trường

### Bước 1: Tải mã nguồn về máy

```bash
git clone [https://github.com/Cngphmm268/smart-edu-lms.git](https://github.com/Cngphmm268/smart-edu-lms.git)
cd smart-edu-lms
```git push origin main

### Bước 2: Tạo và kích hoạt môi trường ảo (Virtual Environment)

**Trên Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Trên macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Bước 3: Cài đặt các thư viện phụ thuộc

```bash
pip install -r requirements.txt
```

### Bước 4: Cấu hình biến môi trường (`.env`)

Sao chép tệp mẫu `.env.example` thành tệp `.env`:

**Trên Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**Trên macOS / Linux:**

```bash
cp .env.example .env
```

Mở tệp `.env` và điền thông tin khóa API của bạn:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-3.8-flash
EMBEDDING_MODEL=models/text-embedding-004

# Tùy chọn: Thông số kết nối máy chủ Moodle cục bộ (nếu triển khai đồng bộ API)
MOODLE_URL=http://localhost:8080
MOODLE_TOKEN=your_moodle_wstoken_here
MOODLE_CATEGORY_ID=1
```

---

## Hướng dẫn chạy chương trình

### Cách 1: Chạy Web Demo trên Localhost (Khuyên dùng)

1. **Khởi động máy chủ FastAPI bằng Uvicorn:**

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

2. **Truy cập giao diện Web Studio trên trình duyệt:**

```text
[http://127.0.0.1:8000](http://127.0.0.1:8000)
```

3. **Quy trình thao tác mẫu trên giao diện (Case Study: Học phần IT4611 - Hệ phân tán):**
   - **Nạp giáo trình (RAG Ingestion)**: Chọn tệp giáo trình định dạng `.pdf` hoặc `.docx` và bấm **Tải Lên & Lập Chỉ Mục Vector** để hệ thống phân tách đoạn văn bản và lưu vào ChromaDB + BM25.
   - **Sinh & Thẩm định đề cương OBE**: Nhập Mã học phần (`IT4611`), Tên học phần (`Hệ phân tán`), Số tín chỉ (`3`), Số tuần (`15`) và bấm **Sinh Đề Cương & Thẩm Định OBE**.
   - **Xuất học liệu**:
     - Bấm **Tải File Word (.DOCX)** để tải đề cương chi tiết chuẩn bảng biểu.
     - Bấm **Sinh Câu Hỏi Trắc Nghiệm (Moodle XML)** để tải tệp `.xml` và nhập vào ngân hàng câu hỏi Moodle (*Question bank -> Import -> Moodle XML format*).
   - **Hỏi đáp Trợ giảng ảo**: Nhập câu hỏi chuyên môn vào khung **Trợ Giảng Ảo** để nhận câu trả lời kèm trích dẫn chương và số trang từ giáo trình.

### Cách 2: Chạy kiểm thử nhanh luồng Ingestion & Hybrid RAG qua Terminal

```bash
python demo_e2e.py
```