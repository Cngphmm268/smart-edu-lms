import os
import re
from typing import List, Dict, Any
import fitz  # PyMuPDF
from docx import Document as DocxDocument

class DocumentIngestor:
    """
    Pipeline ETL bóc tách học liệu (PDF, DOCX, TXT) theo cấu trúc chương mục (Hierarchical Chunking)
    và gắn siêu dữ liệu (Metadata Tagging) phục vụ truy xuất nguồn trích dẫn chính xác.
    """

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def ingest_file(self, file_path: str) -> List[Dict[str, Any]]:
        ext = os.path.splitext(file_path)[1].lower()
        base_name = os.path.basename(file_path)
        if ext == ".pdf":
            return self._extract_pdf(file_path, base_name)
        elif ext == ".docx":
            return self._extract_docx(file_path, base_name)
        elif ext in (".txt", ".md"):
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return self.extract_from_text(f.read(), source_name=base_name)
        else:
            raise ValueError(f"Định dạng tệp chưa hỗ trợ: {ext}. Vui lòng dùng PDF, DOCX hoặc TXT.")

    def _extract_pdf(self, pdf_path: str, source_name: str) -> List[Dict[str, Any]]:
        doc = fitz.open(pdf_path)
        chunks = []
        current_chapter = "Phần mở đầu"

        for page_idx in range(len(doc)):
            raw_text = doc[page_idx].get_text("text")
            chapter_match = re.search(
                r"(CHƯƠNG\s+\d+[:\.\s][^\n]*|Chương\s+\d+[:\.\s][^\n]*|CHAPTER\s+\d+[:\.\s][^\n]*)",
                raw_text
            )
            if chapter_match:
                current_chapter = chapter_match.group(1).strip()

            sub_chunks = self._split_text(raw_text)
            for c_idx, c_text in enumerate(sub_chunks):
                chunks.append({
                    "id": f"{source_name}_p{page_idx + 1}_c{c_idx}",
                    "text": c_text,
                    "metadata": {
                        "source_file": source_name,
                        "chapter": current_chapter,
                        "page_number": page_idx + 1
                    }
                })
        return chunks

    def _extract_docx(self, docx_path: str, source_name: str) -> List[Dict[str, Any]]:
        doc = DocxDocument(docx_path)
        full_lines = []
        for p in doc.paragraphs:
            if p.text.strip():
                full_lines.append(p.text.strip())
        for tbl in doc.tables:
            for row in tbl.rows:
                row_txt = " | ".join([c.text.strip().replace("\n", " ") for c in row.cells])
                if row_txt.strip():
                    full_lines.append(row_txt)
        return self.extract_from_text("\n".join(full_lines), source_name=source_name)

    def extract_from_text(self, raw_text: str, source_name: str = "giao_trinh.txt") -> List[Dict[str, Any]]:
        sections = re.split(r"(?=\n?CHƯƠNG\s+\d+|\n?Chương\s+\d+|\n?CHAPTER\s+\d+)", raw_text)
        chunks = []
        for sec_idx, sec in enumerate(sections):
            sec = sec.strip()
            if not sec:
                continue
            first_line = sec.splitlines()[0].strip()[:120]
            chapter_title = first_line if first_line else f"Phần {sec_idx + 1}"
            sub_chunks = self._split_text(sec)
            for c_idx, c_text in enumerate(sub_chunks):
                chunks.append({
                    "id": f"{source_name}_sec{sec_idx}_c{c_idx}",
                    "text": c_text,
                    "metadata": {
                        "source_file": source_name,
                        "chapter": chapter_title,
                        "page_number": sec_idx + 1
                    }
                })
        return chunks

    def _split_text(self, text: str) -> List[str]:
        cleaned = re.sub(r"\s+", " ", text).strip()
        if not cleaned:
            return []
        if len(cleaned) <= self.chunk_size:
            return [cleaned]
        chunks = []
        start = 0
        while start < len(cleaned):
            end = start + self.chunk_size
            chunks.append(cleaned[start:end])
            start += self.chunk_size - self.chunk_overlap
        return chunks
