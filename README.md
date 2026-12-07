# Smart Edu LMS — Hệ Thống Tạo Bài Giảng & Đề Cương Tự Động Bằng LLM

Hệ thống tự động hóa thiết kế đề cương chi tiết môn học, dàn ý bài giảng, ngân hàng câu hỏi đánh giá và trợ giảng ảo dựa trên **LLM**, **Hybrid RAG** và **Moodle REST API**.

## Kiến trúc & Tính năng chính (5 trụ cột AIED)
1. **Content Generation**: Sinh đề cương chi tiết 15 tuần & dàn ý slide bài giảng chuẩn OBE bằng Pydantic Structured Outputs.
2. **Recommendation**: Gợi ý học liệu đọc thêm và tài liệu tham khảo tương ứng từng chương/tuần.
3. **Assessment**: Biên soạn câu hỏi trắc nghiệm gắn mã CLO & thang nhận thức Bloom, xuất chuẩn **Moodle XML**.
4. **Feedback (LLM-as-a-Judge)**: Tự động kiểm tra chéo tổng trọng số đánh giá (100%), độ phủ CLO và sự tăng tiến bậc nhận thức Bloom.
5. **Intelligent Tutoring**: Chatbot trợ giảng truy xuất lai (**ChromaDB + BM25 RRF**) trả lời có trích dẫn chương/trang giáo trình.

## Cấu trúc thư mục
```text
├── app/
│   ├── core/            # Cấu hình biến môi trường & Pydantic Schemas
│   ├── modules/         # Ingestion ETL, Hybrid RAG, Multi-Agent LLM, DOCX Exporter
│   ├── integrations/    # Moodle Web Services REST API & Moodle XML Exporter
│   └── main.py          # FastAPI Application & REST Endpoints
├── static/              # Giao diện Web Studio (HTML5 + Tailwind CSS)
├── demo_e2e.py          # Script kiểm thử nhanh luồng Ingestion -> Hybrid RAG
├── requirements.txt     # Danh sách thư viện Python
└── .env.example         # Mẫu cấu hình biến môi trường