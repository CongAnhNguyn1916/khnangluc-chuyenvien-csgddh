import math
import re
from collections import Counter
from typing import Dict, List, Optional, Tuple


DEFAULT_CORPUS = [
    {
        "id": "91/2025/QH15",
        "title": "Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15",
        "text": "Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 hiệu lực 01/01/2026 quy định sự đồng ý của chủ thể dữ liệu, lập hồ sơ đánh giá tác động xử lý dữ liệu cá nhân DPIA và kiểm soát chuyển dữ liệu cá nhân xuyên biên giới.",
    },
    {
        "id": "134/2025/QH15",
        "title": "Luật Trí tuệ nhân tạo số 134/2025/QH15",
        "text": "Luật Trí tuệ nhân tạo 134/2025/QH15 hiệu lực 01/03/2026 quy định phân loại mức độ rủi ro AI, nghĩa vụ minh bạch thông báo tương tác với hệ thống AI, giám sát của con người và trách nhiệm xử lý sự cố.",
    },
    {
        "id": "142/2026/ND-CP",
        "title": "Nghị định 142/2026/NĐ-CP hướng dẫn Luật Trí tuệ nhân tạo",
        "text": "Nghị định 142/2026/NĐ-CP quy định chi tiết đánh giá rủi ro AI theo chức năng, cơ chế ngắt khẩn cấp kill switch và lưu nhật ký truy vết mô hình trí tuệ nhân tạo.",
    },
    {
        "id": "3456/BGDDT-GDPT",
        "title": "Công văn 3456/BGDĐT-GDPT hướng dẫn khung năng lực số",
        "text": "Công văn 3456/BGDĐT-GDPT quy định 6 miền năng lực số gồm khai thác thông tin dữ liệu, giao tiếp hợp tác, sáng tạo nội dung số, an toàn số, giải quyết vấn đề và ứng dụng trí tuệ nhân tạo cho giáo viên học sinh.",
    },
    {
        "id": "18/2026/TT-BGDDT",
        "title": "Thông tư 18/2026/TT-BGDĐT chuẩn năng lực số giáo dục phổ thông",
        "text": "Thông tư 18/2026/TT-BGDĐT quy định chuẩn đánh giá năng lực số bậc CB1 CB2 TC1 TC2 NC1 và tích hợp đánh giá tình huống thực tế trên môi trường học tập số.",
    },
    {
        "id": "DIGCOMP-3.0",
        "title": "Khung năng lực số châu Âu DigComp 2.2 / 3.0 & ESCO",
        "text": "European Digital Competence Framework DigComp 2.2 và DigComp 3.0 ánh xạ kỹ năng công dân số sang danh mục nghề nghiệp ESCO gồm Information Literacy, Communication, Content Creation, Safety, Problem Solving.",
    },
    {
        "id": "LUAT-GDDH",
        "title": "Luật Giáo dục Đại học và Quy chế đào tạo tín chỉ",
        "text": "Nghiệp vụ chuyên viên Phòng Đào tạo đại học quản lý hồ sơ người học, chuẩn đầu ra, chương trình đào tạo tín chỉ, công nhận văn bằng và đảm bảo chất lượng giáo dục đại học.",
    },
    {
        "id": "ISO-9001-HE",
        "title": "Quy trình quản trị chất lượng hành chính ISO 9001 tại CSGD ĐH",
        "text": "Chuẩn hóa quy trình xử lý văn bản đi đến, soạn thảo tờ trình tham mưu, lưu trữ hồ sơ viên chức và kiểm soát chất lượng dịch vụ hành chính công trong cơ sở giáo dục đại học.",
    },
]

DEFAULT_GOLD_QUERIES = [
    {"query": "quy định chuyển dữ liệu cá nhân xuyên biên giới DPIA", "expected_id": "91/2025/QH15"},
    {"query": "phân loại mức độ rủi ro AI và giám sát của con người", "expected_id": "134/2025/QH15"},
    {"query": "cơ chế ngắt khẩn cấp kill switch và nhật ký mô hình", "expected_id": "142/2026/ND-CP"},
    {"query": "6 miền năng lực số và ứng dụng AI của giáo viên học sinh", "expected_id": "3456/BGDDT-GDPT"},
    {"query": "thang bậc CB1 CB2 TC1 TC2 NC1 trong trường phổ thông", "expected_id": "18/2026/TT-BGDDT"},
    {"query": "ánh xạ DigComp sang kỹ năng nghề nghiệp ESCO", "expected_id": "DIGCOMP-3.0"},
    {"query": "quản lý hồ sơ sinh viên và quy chế đào tạo tín chỉ", "expected_id": "LUAT-GDDH"},
    {"query": "chuẩn hóa soạn thảo tờ trình và lưu trữ văn bản ISO", "expected_id": "ISO-9001-HE"},
    {"query": "làm sao để xin phép trước khi gửi thông tin học viên ra máy chủ nước ngoài", "expected_id": "91/2025/QH15"},
    {"query": "tắt ngay chatbot khi phát hiện trả lời sai nghiêm trọng", "expected_id": "142/2026/ND-CP"},
    {"query": "soạn bài giảng điện tử và bảo vệ tài khoản học sinh", "expected_id": "3456/BGDDT-GDPT"},
    {"query": "công nhận tín chỉ và chuẩn đầu ra của sinh viên đại học", "expected_id": "LUAT-GDDH"},
]


def _word_tokens(text: str) -> List[str]:
    return re.findall(r"[0-9a-zA-ZÀ-ỹ_]+", text.lower())


def _char_ngrams(text: str, ngram_range: Tuple[int, int] = (3, 4)) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text.lower().strip())
    grams: List[str] = []
    for n in range(ngram_range[0], ngram_range[1] + 1):
        if len(cleaned) >= n:
            for i in range(len(cleaned) - n + 1):
                grams.append(cleaned[i : i + n])
    return grams


def bm25_rank(query: str, corpus: List[Dict], k1: float = 1.5, b: float = 0.75) -> List[Tuple[str, float]]:
    q_toks = _word_tokens(query)
    docs_toks = [_word_tokens(f"{d['title']} {d['text']}") for d in corpus]
    avgdl = sum(len(dt) for dt in docs_toks) / max(1, len(docs_toks))
    n_docs = len(corpus)
    scores: List[Tuple[str, float]] = []

    for doc, d_toks in zip(corpus, docs_toks):
        dl = len(d_toks)
        tf_map = Counter(d_toks)
        score = 0.0
        for qt in set(q_toks):
            tf = tf_map.get(qt, 0)
            if tf == 0:
                continue
            df = sum(1 for dt in docs_toks if qt in dt)
            idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
            denom = tf + k1 * (1.0 - b + b * (dl / max(1.0, avgdl)))
            score += idf * (tf * (k1 + 1.0)) / denom
        scores.append((doc["id"], score))

    scores.sort(key=lambda x: x[1], reverse=True)
    return scores


def char_tfidf_cosine_rank(
    query: str, corpus: List[Dict], ngram_range: Tuple[int, int] = (3, 4)
) -> List[Tuple[str, float]]:
    docs_grams = [Counter(_char_ngrams(f"{d['title']} {d['text']}", ngram_range)) for d in corpus]
    q_grams = Counter(_char_ngrams(query, ngram_range))
    n_docs = len(corpus)

    vocab = set(q_grams.keys())
    for dg in docs_grams:
        vocab.update(dg.keys())

    idf_map = {}
    for g in vocab:
        df = sum(1 for dg in docs_grams if g in dg)
        idf_map[g] = math.log((n_docs + 1.0) / (df + 1.0)) + 1.0

    q_vec = {g: cnt * idf_map[g] for g, cnt in q_grams.items()}
    q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

    scores: List[Tuple[str, float]] = []
    for doc, dg in zip(corpus, docs_grams):
        d_vec = {g: cnt * idf_map[g] for g, cnt in dg.items()}
        d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
        dot = sum(q_vec[g] * d_vec[g] for g in q_vec if g in d_vec)
        scores.append((doc["id"], dot / (q_norm * d_norm)))

    scores.sort(key=lambda x: x[1], reverse=True)
    return scores


def _eval_ranker(queries: List[Dict], rank_fn, k: int = 5) -> Dict:
    rr_sum = 0.0
    hits_at_k = 0
    for q in queries:
        ranked = rank_fn(q["query"])
        expected = q["expected_id"]
        rank_pos = None
        for idx, (doc_id, _) in enumerate(ranked[:k], start=1):
            if doc_id == expected:
                rank_pos = idx
                break
        if rank_pos is not None:
            rr_sum += 1.0 / rank_pos
            hits_at_k += 1
    n_q = max(1, len(queries))
    return {
        "mrr_at_k": round(rr_sum / n_q, 4),
        "recall_at_k": round(hits_at_k / n_q, 4),
    }


def run_retrieval_benchmark(
    corpus: Optional[List[Dict]] = None, queries: Optional[List[Dict]] = None, k: int = 5
) -> Dict:
    c = corpus if corpus is not None else DEFAULT_CORPUS
    qs = queries if queries is not None else DEFAULT_GOLD_QUERIES
    bm25_res = _eval_ranker(qs, lambda q: bm25_rank(q, c), k=k)
    tfidf_res = _eval_ranker(qs, lambda q: char_tfidf_cosine_rank(q, c), k=k)
    return {
        "k": k,
        "n_corpus": len(c),
        "n_queries": len(qs),
        "bm25": bm25_res,
        "char_tfidf_semantic": tfidf_res,
    }
