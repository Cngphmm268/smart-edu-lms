import hashlib
from typing import List, Dict, Any
import chromadb
from rank_bm25 import BM25Okapi
from google import genai
from app.core.config import settings

class HybridRAGEngine:
    """
    Hệ thống truy xuất tri thức lai (Hybrid Search):
    - Dense Semantic Search: ChromaDB + Gemini Embedding (text-embedding-004)
    - Sparse Lexical Search: BM25Okapi (khớp chính xác thuật ngữ chuyên ngành, ký hiệu, mã CLO)
    - Hợp nhất kết quả bằng Reciprocal Rank Fusion (RRF)
    """

    def __init__(self, collection_name: str = "aied_syllabus_kb"):
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.collection = self.chroma_client.get_or_create_collection(name=collection_name)
        self.genai_client = genai.Client(api_key=settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else None
        self.corpus_docs: List[Dict[str, Any]] = []
        self.bm25 = None
        self._sync_bm25_from_chroma()

    def _sync_bm25_from_chroma(self):
        existing = self.collection.get()
        if existing and existing.get("ids"):
            self.corpus_docs = [
                {
                    "id": existing["ids"][i],
                    "text": existing["documents"][i],
                    "metadata": existing["metadatas"][i] or {}
                }
                for i in range(len(existing["ids"]))
            ]
            tokenized = [d["text"].lower().split() for d in self.corpus_docs]
            if tokenized:
                self.bm25 = BM25Okapi(tokenized)

    def _fallback_embedding(self, text: str, dim: int = 128) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return [((digest[i % len(digest)] / 255.0) * 2 - 1) for i in range(dim)]

    def _embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not self.genai_client:
            return [self._fallback_embedding(t) for t in texts]
        try:
            response = self.genai_client.models.embed_content(
                model=settings.EMBEDDING_MODEL,
                contents=texts
            )
            return [e.values for e in response.embeddings]
        except Exception:
            return [self._fallback_embedding(t) for t in texts]

    def index_chunks(self, chunks: List[Dict[str, Any]]):
        if not chunks:
            return
        ids = [c["id"] for c in chunks]
        texts = [c["text"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        embeddings = self._embed_texts(texts)

        self.collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings
        )
        self._sync_bm25_from_chroma()

    def retrieve(self, query: str, top_k: int = 6) -> List[Dict[str, Any]]:
        total_docs = self.collection.count()
        if total_docs == 0:
            return []

        rrf_scores: Dict[str, float] = {}
        doc_map: Dict[str, Dict[str, Any]] = {}
        fetch_k = min(top_k * 2, total_docs)

        # 1. Dense Vector Search
        q_emb = self._embed_texts([query])[0]
        dense_res = self.collection.query(query_embeddings=[q_emb], n_results=fetch_k)
        if dense_res and dense_res.get("ids") and dense_res["ids"][0]:
            for rank, doc_id in enumerate(dense_res["ids"][0]):
                rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (60 + rank + 1)
                doc_map[doc_id] = {
                    "id": doc_id,
                    "text": dense_res["documents"][0][rank],
                    "metadata": dense_res["metadatas"][0][rank] or {}
                }

        # 2. Sparse Keyword Search (BM25)
        if self.bm25 and self.corpus_docs:
            tokenized_q = query.lower().split()
            scores = self.bm25.get_scores(tokenized_q)
            top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:fetch_k]
            for rank, idx in enumerate(top_indices):
                doc = self.corpus_docs[idx]
                doc_id = doc["id"]
                rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (60 + rank + 1)
                doc_map[doc_id] = doc

        sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)[:top_k]
        return [doc_map[i] for i in sorted_ids]

    def get_stats(self) -> Dict[str, Any]:
        sources = list({d["metadata"].get("source_file", "unknown") for d in self.corpus_docs})
        return {
            "total_chunks": self.collection.count(),
            "indexed_files": sources
        }
