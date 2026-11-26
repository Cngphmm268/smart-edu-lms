# Hệ Thống Tạo Bài Giảng & Đề Cương Môn Học Tự Động Bằng LLM

Hệ thống Full-stack (Python FastAPI + Web UI + ChromaDB + Gemini API + Moodle REST API) tích hợp đầy đủ 5 trụ cột nghiên cứu AI in Education (AIED):
1. **Content Generation**: Sinh đề cương chi tiết 15 tuần & dàn ý slide bài giảng chuẩn OBE.
2. **Recommendation**: Gợi ý học liệu đọc thêm và tài liệu tham khảo theo từng chương.
3. **Assessment**: Sinh ngân hàng câu hỏi trắc nghiệm gắn mã CLO & thang nhận thức Bloom, xuất chuẩn Moodle XML.
4. **Feedback**: Agent phản biện độc lập (LLM-as-a-Judge) kiểm tra độ phủ CLO và trọng số đánh giá.
5. **Intelligent Tutoring**: Chatbot trợ giảng hỏi-đáp có trích dẫn chính xác chương/trang giáo trình.

## Hướng dẫn cài đặt & khởi chạy
```bash
pip install -r requirements.txt
cp .env.example .env
# Mở tệp .env và điền GEMINI_API_KEY (lấy tại Google AI Studio) + MOODLE_TOKEN
uvicorn app.main:app --reload
```
Sau khi khởi chạy, mở trình duyệt tại `http://127.0.0.1:8000` để sử dụng giao diện Web hoặc `http://127.0.0.1:8000/docs` để xem tài liệu Swagger API.
