"""
Script chạy kiểm thử nhanh luồng Ingestion -> Hybrid RAG (không cần gọi API ngoài)
để kiểm tra cấu trúc dữ liệu trước khi khởi chạy Web Server.
"""
from app.modules.ingestion import DocumentIngestor
from app.modules.rag_engine import HybridRAGEngine

sample_doc = """
CHƯƠNG 1: TỔNG QUAN VỀ HỆ PHÂN TÁN
Hệ phân tán là một tập hợp các máy tính độc lập hiển thị trước người dùng như một hệ thống duy nhất nhất quán.
Các đặc trưng cốt lõi bao gồm: chia sẻ tài nguyên, tính mở, tính đồng thời, khả năng mở rộng và chịu lỗi.

CHƯƠNG 2: GIAO TIẾP TRONG HỆ PHÂN TÁN
Giao tiếp giữa các tiến trình dựa trên mô hình phân tầng OSI, lời gọi thủ tục từ xa (RPC),
giao tiếp hướng thông điệp (Message-Oriented Middleware) và truyền thông đa hướng (Multicast).

CHƯƠNG 3: ĐỒNG BỘ HÓA VÀ BẦU CHỌN
Đồng hồ vật lý (thuật toán Cristian, Berkeley), đồng hồ logic Lamport, đồng hồ vector
và các giải thuật bầu chọn điều phối viên (Bully, Ring).
"""

if __name__ == "__main__":
    ingestor = DocumentIngestor(chunk_size=350, chunk_overlap=50)
    chunks = ingestor.extract_from_text(sample_doc, source_name="He_Phan_Tan_HUST.txt")
    print(f"[1] Đã bóc tách thành công {len(chunks)} chunks kèm Metadata.")

    rag = HybridRAGEngine(collection_name="test_distributed_systems")
    rag.index_chunks(chunks)
    results = rag.retrieve("Đồng hồ logic Lamport và thuật toán bầu chọn Bully", top_k=2)
    print("[2] Kết quả truy xuất Hybrid RAG (Dense + BM25):")
    for idx, r in enumerate(results, 1):
        print(f"    Top {idx} [{r['metadata']['chapter']}]: {r['text'][:110]}...")
