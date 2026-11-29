"""Module phân tích thứ bậc AHP (Saaty 1-9, Eigenvector, CR, và tổng hợp đa chuyên gia AIJ)."""

import math
import random
from typing import Dict, List

RI_TABLE = {1: 0.00, 2: 0.00, 3: 0.52, 4: 0.89, 5: 1.11, 6: 1.25, 7: 1.35, 8: 1.40, 9: 1.45, 10: 1.49}
VALID_SAATY_VALUES = sorted(list(range(1, 10)) + [1.0 / k for k in range(2, 10)])


def validate_saaty_matrix(matrix: List[List[float]], tol: float = 0.02) -> Dict:
    """Kiểm tra ma trận so sánh cặp có tuân thủ thang Saaty 1-9 và tính nghịch đảo hay không."""
    n = len(matrix)
    if n == 0 or any(len(row) != n for row in matrix):
        return {"valid": False, "reason": "Ma trận không vuông hoặc rỗng."}

    for i in range(n):
        if abs(matrix[i][i] - 1.0) > tol:
            return {"valid": False, "reason": f"Phần tử đường chéo [{i},{i}] phải bằng 1."}
        for j in range(n):
            val = matrix[i][j]
            if val <= 0 or not any(abs(val - s) <= tol for s in VALID_SAATY_VALUES):
                return {"valid": False, "reason": f"Giá trị {val} tại [{i},{j}] nằm ngoài thang Saaty 1-9."}
            if abs(matrix[i][j] * matrix[j][i] - 1.0) > tol:
                return {"valid": False, "reason": f"Vi phạm tính nghịch đảo tại [{i},{j}] và [{j},{i}]."}

    return {"valid": True, "reason": "OK"}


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


def _geometric_mean_matrix(matrices: List[List[List[float]]]) -> List[List[float]]:
    n = len(matrices[0])
    k = len(matrices)
    agg = [[1.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            log_sum = sum(math.log(m[i][j]) for m in matrices)
            agg[i][j] = math.exp(log_sum / k)
    return agg


def aggregate_ahp_experts(
    criteria_names: List[str],
    expert_matrices: List[List[List[float]]],
    cr_threshold: float = 0.10,
    n_bootstrap: int = 200,
    seed: int = 42,
) -> Dict:
    """
    Tổng hợp ma trận AHP của nhiều chuyên gia bằng trung bình hình học (AIJ),
    lọc chuyên gia không nhất quán (CR >= cr_threshold) và tính khoảng tin cậy bootstrap 95%.
    """
    valid_matrices = []
    expert_crs = []
    for mat in expert_matrices:
        chk = validate_saaty_matrix(mat)
        res = solve_ahp_pairwise_matrix(criteria_names, mat, cr_threshold=cr_threshold)
        expert_crs.append(res["consistency_ratio_CR"])
        if chk["valid"] and res["is_consistent"]:
            valid_matrices.append(mat)

    if not valid_matrices:
        raise ValueError("Không có ma trận chuyên gia nào đạt chuẩn Saaty và CR < ngưỡng.")

    agg_mat = _geometric_mean_matrix(valid_matrices)
    agg_res = solve_ahp_pairwise_matrix(criteria_names, agg_mat, cr_threshold=cr_threshold)

    rng = random.Random(seed)
    boot_weights = {c: [] for c in criteria_names}
    k = len(valid_matrices)
    for _ in range(n_bootstrap):
        sample = [valid_matrices[rng.randrange(k)] for _ in range(k)]
        s_mat = _geometric_mean_matrix(sample)
        s_res = solve_ahp_pairwise_matrix(criteria_names, s_mat, cr_threshold=cr_threshold)
        for c in criteria_names:
            boot_weights[c].append(s_res["weights"][c])

    ci_95 = {}
    for c in criteria_names:
        vals = sorted(boot_weights[c])
        lo = vals[int(0.025 * len(vals))]
        hi = vals[min(len(vals) - 1, int(0.975 * len(vals)))]
        ci_95[c] = [round(lo, 4), round(hi, 4)]

    agg_res["n_total_experts"] = len(expert_matrices)
    agg_res["n_consistent_experts"] = len(valid_matrices)
    agg_res["expert_crs"] = expert_crs
    agg_res["weights_ci_95"] = ci_95
    return agg_res
