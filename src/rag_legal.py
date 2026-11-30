"""Module Quản lý Vòng đời Tri thức Pháp quy & Truy hồi có Trích dẫn (Legal RAG v3)."""

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Dict, List, Optional


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[0-9a-zA-ZÀ-ỹ_]+", text.lower())


@dataclass
class LegalDocument:
    doc_id: str
    title: str
    issuer: str
    issue_date: str
    effective_date: str
    status: str  # "active", "amended", "repealed"
    clause_id: str
    content: str
    expiry_date: Optional[str] = None
    source_url: str = ""

    @property
    def sha256(self) -> str:
        return hashlib.sha256(f"{self.doc_id}:{self.clause_id}:{self.content}".encode("utf-8")).hexdigest()


class LegalKnowledgeBase:
    """Kho tri thức pháp quy: lọc văn bản hết hiệu lực, truy hồi BM25 nhẹ và từ chối khi thiếu căn cứ."""

    def __init__(self, docs: Optional[List[LegalDocument]] = None):
        self.docs: List[LegalDocument] = docs[:] if docs else []

    def add_document(self, doc: LegalDocument) -> None:
        self.docs.append(doc)

    def active_documents(self, as_of_date: Optional[str] = None) -> List[LegalDocument]:
        out = []
        for d in self.docs:
            if d.status != "active":
                continue
            if as_of_date:
                if d.effective_date > as_of_date:
                    continue
                if d.expiry_date and d.expiry_date <= as_of_date:
                    continue
            out.append(d)
        return out

    def query(
        self,
        question: str,
        as_of_date: Optional[str] = None,
        top_k: int = 3,
        min_score: float = 0.20,
    ) -> Dict:
        pool = self.active_documents(as_of_date=as_of_date)
        q_tokens = _tokenize(question)
        if not pool or not q_tokens:
            return {
                "answered": False,
                "reason": "Không tìm thấy văn bản còn hiệu lực hoặc câu hỏi trống. Hệ thống từ chối suy đoán.",
                "citations": [],
            }

        # Tính IDF đơn giản trên tập văn bản còn hiệu lực
        n_docs = len(pool)
        doc_tokens = [set(_tokenize(f"{d.title} {d.clause_id} {d.content}")) for d in pool]
        scored = []
        for d, d_toks in zip(pool, doc_tokens):
            overlap = 0.0
            for qt in set(q_tokens):
                if qt in d_toks:
                    df = sum(1 for dt in doc_tokens if qt in dt)
                    idf = math.log((n_docs + 1.0) / (df + 0.5)) + 1.0
                    overlap += idf
            norm_score = overlap / max(1.0, len(set(q_tokens)))
            if norm_score >= min_score:
                scored.append((norm_score, d))

        scored.sort(key=lambda x: x[0], reverse=True)
        hits = scored[:top_k]
        if not hits:
            return {
                "answered": False,
                "reason": "Thiếu căn cứ pháp quy còn hiệu lực đủ độ tin cậy. Từ chối trả lời để tránh bịa đặt.",
                "citations": [],
            }

        return {
            "answered": True,
            "disclaimer": "Thông tin trích xuất từ văn bản quy phạm còn hiệu lực; không thay thế tư vấn pháp lý chính thức.",
            "citations": [
                {
                    "doc_id": d.doc_id,
                    "title": d.title,
                    "clause_id": d.clause_id,
                    "effective_date": d.effective_date,
                    "score": round(sc, 4),
                    "sha256": d.sha256[:12],
                    "excerpt": d.content,
                }
                for sc, d in hits
            ],
        }
