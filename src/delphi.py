from typing import Dict, List


def _quantile(sorted_vals: List[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = (len(sorted_vals) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def compute_iqr(scores: List[float]) -> float:
    if not scores:
        return 0.0
    s = sorted(scores)
    return round(_quantile(s, 0.75) - _quantile(s, 0.25), 4)


def compute_aikens_v(scores: List[float], min_scale: float = 1.0, max_scale: float = 5.0) -> float:
    if not scores or max_scale <= min_scale:
        return 0.0
    n = len(scores)
    total = sum(s - min_scale for s in scores)
    return round(total / (n * (max_scale - min_scale)), 4)


def compute_cvi(relevance_matrix: List[List[float]], relevant_threshold: float = 3.0) -> Dict:
    if not relevance_matrix or not relevance_matrix[0]:
        return {"i_cvi": [], "s_cvi_ave": 0.0}
    n_experts = len(relevance_matrix)
    n_items = len(relevance_matrix[0])
    i_cvi = []
    for j in range(n_items):
        agree = sum(1 for i in range(n_experts) if relevance_matrix[i][j] >= relevant_threshold)
        i_cvi.append(round(agree / n_experts, 4))
    s_cvi_ave = round(sum(i_cvi) / n_items, 4)
    return {"i_cvi": i_cvi, "s_cvi_ave": s_cvi_ave}


def _average_ranks_with_ties(row: List[float]) -> tuple:
    n = len(row)
    indexed = sorted(enumerate(row), key=lambda x: x[1])
    ranks = [0.0] * n
    tie_correction = 0.0
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        t = j - i + 1
        if t > 1:
            tie_correction += t ** 3 - t
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks, tie_correction


def compute_kendalls_w(ratings_matrix: List[List[float]]) -> float:
    m = len(ratings_matrix)
    if m < 2 or not ratings_matrix[0]:
        return 0.0
    n = len(ratings_matrix[0])
    if n < 2:
        return 1.0

    rank_sums = [0.0] * n
    total_tie_corr = 0.0
    for row in ratings_matrix:
        ranks, t_corr = _average_ranks_with_ties(row)
        total_tie_corr += t_corr
        for j in range(n):
            rank_sums[j] += ranks[j]

    mean_r = m * (n + 1) / 2.0
    s_stat = sum((r - mean_r) ** 2 for r in rank_sums)
    denom = (m ** 2) * (n ** 3 - n) - m * total_tie_corr
    if denom <= 0:
        return 0.0
    w = (12.0 * s_stat) / denom
    return round(max(0.0, min(1.0, w)), 4)


def evaluate_delphi_round(
    items_ratings: Dict[str, List[float]],
    iqr_max: float = 1.0,
    pct_agree_min: float = 75.0,
    agree_threshold: float = 4.0,
) -> Dict:
    item_results = {}
    consensus_count = 0
    item_keys = list(items_ratings.keys())

    for code in item_keys:
        scores = items_ratings[code]
        s = sorted(scores)
        med = _quantile(s, 0.5)
        iqr = compute_iqr(scores)
        pct_agree = (sum(1 for v in scores if v >= agree_threshold) / len(scores) * 100.0) if scores else 0.0
        aiken = compute_aikens_v(scores, min_scale=1.0, max_scale=5.0)
        ok = (iqr <= iqr_max) and (pct_agree >= pct_agree_min)
        if ok:
            consensus_count += 1
        item_results[code] = {
            "median": round(med, 4),
            "iqr": iqr,
            "pct_agree": round(pct_agree, 2),
            "aikens_v": aiken,
            "consensus_reached": ok,
        }

    n_experts = len(items_ratings[item_keys[0]]) if item_keys else 0
    kendalls_w = 0.0
    if item_keys and all(len(items_ratings[k]) == n_experts for k in item_keys) and n_experts >= 2:
        matrix = [[items_ratings[k][e] for k in item_keys] for e in range(n_experts)]
        kendalls_w = compute_kendalls_w(matrix)

    return {
        "n_items": len(item_keys),
        "n_experts": n_experts,
        "consensus_items": consensus_count,
        "kendalls_w": kendalls_w,
        "items": item_results,
    }
