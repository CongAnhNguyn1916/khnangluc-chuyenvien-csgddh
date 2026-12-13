import csv
import math
import random
from typing import Dict, List, Optional, Tuple

from src.fairness import check_group_dif_mean_diff
from src.psychometrics import compute_cronbach_alpha, mean, pearson_corr, std_dev, variance


def compute_mcdonalds_omega(item_cols: List[List[float]]) -> float:
    k = len(item_cols)
    if k < 2 or not item_cols[0]:
        return 0.0
    n = len(item_cols[0])
    if n < 2:
        return 0.0

    means = [mean(col) for col in item_cols]
    cov = [[0.0] * k for _ in range(k)]
    for j in range(k):
        for m in range(j, k):
            c = sum((item_cols[j][i] - means[j]) * (item_cols[m][i] - means[m]) for i in range(n)) / (n - 1)
            cov[j][m] = c
            cov[m][j] = c

    item_vars = [max(1e-9, cov[j][j]) for j in range(k)]
    if sum(item_vars) <= 1e-12:
        return 0.0

    communalities = [
        min(0.95 * item_vars[j], max(0.05 * item_vars[j], max(abs(cov[j][m]) for m in range(k) if m != j)))
        for j in range(k)
    ]
    loadings = [0.0] * k

    for _ in range(15):
        red = [[cov[j][m] if j != m else communalities[j] for m in range(k)] for j in range(k)]
        vec = [1.0 / math.sqrt(k)] * k
        eigval = 0.0
        for _ in range(25):
            nxt = [sum(red[j][m] * vec[m] for m in range(k)) for j in range(k)]
            norm = math.sqrt(sum(x * x for x in nxt))
            if norm <= 1e-12:
                break
            vec = [x / norm for x in nxt]
            eigval = norm
        if sum(vec) < 0.0:
            vec = [-x for x in vec]
        scale = math.sqrt(max(0.0, eigval))
        for j in range(k):
            lam = scale * vec[j]
            max_lam = math.sqrt(0.99 * item_vars[j])
            if lam > max_lam:
                lam = max_lam
            elif lam < -max_lam:
                lam = -max_lam
            loadings[j] = lam
            communalities[j] = lam * lam

    sum_lam_sq = sum(loadings) ** 2
    sum_err = sum(max(1e-6, item_vars[j] - (loadings[j] ** 2)) for j in range(k))
    omega = min(1.0, max(0.0, sum_lam_sq / (sum_lam_sq + sum_err + 1e-12)))
    return round(omega, 4)


def compute_angoff_cut_scores(expert_item_probs: Dict[str, List[float]]) -> Dict:
    results = {}
    for tier, probs in expert_item_probs.items():
        if not probs:
            results[tier] = {"cut_proportion": 0.0, "cut_scale_5": 1.0, "sd": 0.0, "n_judges": 0}
            continue
        p_mean = mean(probs)
        p_sd = std_dev(probs)
        scale_5 = 1.0 + 4.0 * p_mean
        results[tier] = {
            "cut_proportion": round(p_mean, 4),
            "cut_scale_5": round(scale_5, 3),
            "sd": round(p_sd, 4),
            "n_judges": len(probs),
        }
    return results


def _box_muller_pair(rng: random.Random) -> Tuple[float, float]:
    u1 = max(1e-12, rng.random())
    u2 = rng.random()
    r = math.sqrt(-2.0 * math.log(u1))
    theta = 2.0 * math.pi * u2
    return r * math.cos(theta), r * math.sin(theta)


def simulate_power_analysis(
    effect_r: float = 0.20,
    alpha: float = 0.05,
    target_power: float = 0.80,
    candidate_ns: Tuple[int, ...] = (100, 200, 300, 400, 500, 600),
    n_sim: int = 120,
    seed: int = 42,
) -> Dict:
    rng = random.Random(seed)
    t_crit = 1.965 if alpha <= 0.05 else 1.645
    sqrt_1_r2 = math.sqrt(max(1e-9, 1.0 - effect_r ** 2))
    power_by_n = {}
    rec_n: Optional[int] = None

    for n in candidate_ns:
        hits = 0
        for _ in range(n_sim):
            xs, ys = [], []
            for _ in range(n):
                z1, z2 = _box_muller_pair(rng)
                xs.append(z1)
                ys.append(effect_r * z1 + sqrt_1_r2 * z2)
            r = pearson_corr(xs, ys)
            t_stat = abs(r) * math.sqrt(max(1, n - 2) / max(1e-9, 1.0 - r * r))
            if t_stat >= t_crit:
                hits += 1
        pwr = round(hits / n_sim, 4)
        power_by_n[str(n)] = pwr
        if rec_n is None and pwr >= target_power:
            rec_n = n

    return {
        "effect_r": effect_r,
        "alpha": alpha,
        "target_power": target_power,
        "n_simulations_per_n": n_sim,
        "power_by_n": power_by_n,
        "recommended_min_n": rec_n,
    }


def run_real_vn_eda_and_dif(csv_path: str) -> Dict:
    constructs = {
        "PU": [f"edu_PU{i}" for i in range(1, 6)],
        "PEOU": [f"edu_PEOU{i}" for i in range(1, 5)],
        "SE": [f"edu_SE{i}" for i in range(1, 5)],
        "ATT": [f"edu_ATT{i}" for i in range(1, 4)],
        "FC": [f"edu_FC{i}" for i in range(1, 5)],
        "BI": [f"edu_BI{i}" for i in range(1, 6)],
    }
    all_items = [c for cols in constructs.values() for c in cols]

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    n_rows = len(rows)
    total_cells = n_rows * len(all_items)
    missing_cells = 0
    valid_rows = []

    for r in rows:
        parsed = {}
        ok = True
        for col in all_items:
            raw = (r.get(col) or "").strip()
            if raw == "":
                missing_cells += 1
                ok = False
            else:
                try:
                    parsed[col] = float(raw)
                except ValueError:
                    missing_cells += 1
                    ok = False
        if ok:
            parsed["edu_gender"] = (r.get("edu_gender") or "").strip()
            parsed["__total__"] = mean([parsed[col] for col in all_items])
            valid_rows.append(parsed)

    scale_stats = {}
    for name, cols in constructs.items():
        item_matrix = [[vr[c] for c in cols] for vr in valid_rows]
        item_cols = [[vr[c] for vr in valid_rows] for c in cols]
        row_means = [mean([vr[c] for c in cols]) for vr in valid_rows]
        scale_stats[name] = {
            "n": len(valid_rows),
            "mean": round(mean(row_means), 4),
            "std": round(std_dev(row_means), 4),
            "cronbach_alpha": round(compute_cronbach_alpha(item_matrix), 4),
            "mcdonalds_omega": compute_mcdonalds_omega(item_cols),
        }

    dif_results = []
    for item_col in ["edu_PU1", "edu_SE1", "edu_BI1"]:
        dif_results.append(
            check_group_dif_mean_diff(
                valid_rows,
                item_key=item_col,
                group_key="edu_gender",
                total_key="__total__",
                ref_group="Nữ",
                focal_group="Nam",
                dif_threshold=0.50,
            )
        )

    return {
        "n_rows": n_rows,
        "n_complete_rows": len(valid_rows),
        "missing_rate_pct": round((missing_cells / max(1, total_cells)) * 100.0, 4),
        "scale_stats": scale_stats,
        "gender_dif_checks": dif_results,
    }
