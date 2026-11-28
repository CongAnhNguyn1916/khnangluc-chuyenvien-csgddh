"""Module phân tích thứ bậc AHP (Saaty Eigenvector & Consistency Ratio)."""

from typing import Dict, List

RI_TABLE = {1: 0.00, 2: 0.00, 3: 0.52, 4: 0.89, 5: 1.11, 6: 1.25, 7: 1.35, 8: 1.40, 9: 1.45, 10: 1.49}


def solve_ahp_pairwise_matrix(
    criteria_names: List[str], pairwise_matrix: List[List[float]], cr_threshold: float = 0.10
) -> Dict:
    """Giải vector trọng số AHP và kiểm định tỷ số nhất quán CR."""
    n = len(pairwise_matrix)
    if n == 0 or len(criteria_names) != n:
        raise ValueError("Ma trận so sánh cặp phải vuông và khớp số lượng tiêu chí.")

    weights = [1.0 / n] * n
    for _ in range(50):
        nxt = [sum(pairwise_matrix[i][j] * weights[j] for j in range(n)) for i in range(n)]
        s = sum(nxt)
        weights = [v / s for v in nxt]

    aw = [sum(pairwise_matrix[i][j] * weights[j] for j in range(n)) for i in range(n)]
    lambda_max = sum(aw[i] / weights[i] for i in range(n)) / n
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_TABLE.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0

    return {
        "criteria": criteria_names,
        "weights": {criteria_names[i]: round(weights[i], 4) for i in range(n)},
        "lambda_max": round(lambda_max, 4),
        "consistency_index_CI": round(ci, 4),
        "random_index_RI": ri,
        "consistency_ratio_CR": round(cr, 4),
        "is_consistent": cr < cr_threshold,
    }
