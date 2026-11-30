"""Module Kiểm tra Thiên lệch Câu hỏi (DIF) & Ẩn danh Chống suy ngược (Privacy Suppression v3)."""

from typing import Dict, List

from src.psychometrics import mean


def apply_privacy_suppression(unit_counts: Dict[str, int], min_group_size: int = 5) -> Dict:
    """
    Áp dụng ẩn danh nhóm nhỏ (Primary Suppression) và ẩn danh bổ sung (Complementary Suppression)
    để ngăn suy ngược cá nhân từ tổng toàn trường.
    """
    suppressed = {}
    primary_hidden = []
    safe_units = []

    for unit, cnt in unit_counts.items():
        if cnt < min_group_size:
            suppressed[unit] = None
            primary_hidden.append(unit)
        else:
            suppressed[unit] = cnt
            safe_units.append((unit, cnt))

    # Nếu chỉ có đúng 1 đơn vị bị ẩn, tổng trừ đi các đơn vị còn lại sẽ lộ giá trị đơn vị đó -> phải ẩn thêm 1 đơn vị nhỏ nhất
    complementary_hidden = []
    if len(primary_hidden) == 1 and safe_units:
        smallest_safe = min(safe_units, key=lambda x: x[1])[0]
        suppressed[smallest_safe] = None
        complementary_hidden.append(smallest_safe)

    return {
        "min_group_size": min_group_size,
        "display_counts": suppressed,
        "primary_suppressed": primary_hidden,
        "complementary_suppressed": complementary_hidden,
    }


def check_group_dif_mean_diff(
    records: List[Dict],
    item_key: str,
    group_key: str,
    total_key: str,
    ref_group: str,
    focal_group: str,
    dif_threshold: float = 0.50,
) -> Dict:
    """
    Sàng lọc DIF sơ bộ theo tầng tổng điểm (thấp/trung bình/cao):
    So sánh hiệu điểm trung bình câu hỏi giữa nhóm tham chiếu và nhóm đối chiếu trong cùng tầng năng lực.
    """
    if not records:
        return {"dif_flagged": False, "mean_abs_diff": 0.0, "strata_checked": 0}

    totals = sorted(float(r[total_key]) for r in records)
    q1 = totals[len(totals) // 3]
    q2 = totals[(2 * len(totals)) // 3]

    strata_diffs = []
    for lo, hi in [(-1e9, q1), (q1, q2), (q2, 1e9)]:
        ref_vals = [
            float(r[item_key])
            for r in records
            if r[group_key] == ref_group and lo <= float(r[total_key]) <= hi
        ]
        foc_vals = [
            float(r[item_key])
            for r in records
            if r[group_key] == focal_group and lo <= float(r[total_key]) <= hi
        ]
        if len(ref_vals) >= 3 and len(foc_vals) >= 3:
            strata_diffs.append(abs(mean(ref_vals) - mean(foc_vals)))

    avg_diff = round(mean(strata_diffs), 4) if strata_diffs else 0.0
    return {
        "item_key": item_key,
        "ref_group": ref_group,
        "focal_group": focal_group,
        "strata_checked": len(strata_diffs),
        "mean_abs_diff": avg_diff,
        "dif_flagged": avg_diff >= dif_threshold,
    }
