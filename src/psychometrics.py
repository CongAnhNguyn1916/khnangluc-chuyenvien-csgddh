"""Module thống kê tâm trắc học: Cronbach's Alpha, CITC và Alpha-if-deleted."""

import math
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ItemReliabilityStat:
    """Chỉ số độ tin cậy của từng biến quan sát."""

    item_name: str
    mean: float
    std_dev: float
    corrected_item_total_corr: float
    alpha_if_deleted: float


@dataclass
class ScaleReliabilityReport:
    """Báo cáo độ tin cậy tổng hợp của một thang đo."""

    scale_name: str
    n_samples: int
    n_items: int
    scale_mean: float
    scale_std_dev: float
    cronbach_alpha: float
    items: List[ItemReliabilityStat]


def mean(vals: List[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def variance(vals: List[float], m: Optional[float] = None) -> float:
    if len(vals) <= 1:
        return 0.0
    if m is None:
        m = mean(vals)
    return sum((x - m) ** 2 for x in vals) / (len(vals) - 1)


def std_dev(vals: List[float], m: Optional[float] = None) -> float:
    return math.sqrt(variance(vals, m))


def pearson_corr(x: List[float], y: List[float]) -> float:
    n = len(x)
    if n <= 1:
        return 0.0
    mx, my = mean(x), mean(y)
    num = sum((x[i] - mx) * (y[i] - my) for i in range(n))
    den_x = math.sqrt(sum((x[i] - mx) ** 2 for i in range(n)))
    den_y = math.sqrt(sum((y[i] - my) ** 2 for i in range(n)))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num / (den_x * den_y)


def compute_cronbach_alpha(matrix: List[List[float]]) -> float:
    """Tính hệ số Cronbach's Alpha cho ma trận (N mẫu x K biến)."""
    n = len(matrix)
    k = len(matrix[0]) if n > 0 else 0
    if n <= 1 or k <= 1:
        return 0.0
    item_vars = [variance([row[j] for row in matrix]) for j in range(k)]
    total_scores = [sum(row) for row in matrix]
    total_var = variance(total_scores)
    if total_var == 0:
        return 0.0
    return (k / (k - 1.0)) * (1.0 - sum(item_vars) / total_var)


def evaluate_scale_reliability(
    scale_name: str, item_names: List[str], matrix: List[List[float]]
) -> ScaleReliabilityReport:
    """Đánh giá đầy đủ độ tin cậy của thang đo gồm Cronbach's Alpha và CITC."""
    n = len(matrix)
    k = len(item_names)
    alpha = compute_cronbach_alpha(matrix)
    row_means = [mean(row) for row in matrix]
    s_mean = round(mean(row_means), 4)
    s_std = round(std_dev(row_means, s_mean), 4)
    row_totals = [sum(row) for row in matrix]

    item_stats: List[ItemReliabilityStat] = []
    for j in range(k):
        col = [row[j] for row in matrix]
        im = mean(col)
        isd = std_dev(col, im)
        rest_totals = [row_totals[i] - col[i] for i in range(n)]
        citc = pearson_corr(col, rest_totals)
        reduced_matrix = [[row[c] for c in range(k) if c != j] for row in matrix]
        alpha_del = compute_cronbach_alpha(reduced_matrix) if k > 2 else alpha
        item_stats.append(
            ItemReliabilityStat(
                item_name=item_names[j],
                mean=round(im, 4),
                std_dev=round(isd, 4),
                corrected_item_total_corr=round(citc, 4),
                alpha_if_deleted=round(alpha_del, 4),
            )
        )

    return ScaleReliabilityReport(
        scale_name=scale_name,
        n_samples=n,
        n_items=k,
        scale_mean=s_mean,
        scale_std_dev=s_std,
        cronbach_alpha=round(alpha, 4),
        items=item_stats,
    )
