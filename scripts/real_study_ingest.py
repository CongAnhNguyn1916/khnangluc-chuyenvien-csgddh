import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

PROJ_ROOT = Path(__file__).resolve().parents[1]
if str(PROJ_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJ_ROOT))

from src.ahp import aggregate_ahp_experts, solve_ahp_pairwise_matrix, validate_saaty_matrix
from src.classifier import detect_label_leakage
from src.criterion import k_fold_r2_and_permutation_test
from src.delphi import compute_cvi, compute_kendalls_w, evaluate_delphi_round
from src.eda_and_power import compute_mcdonalds_omega
from src.fairness import check_group_dif_mean_diff
from src.neural_mlp import evaluate_mlp_cv
from src.psychometrics import compute_cronbach_alpha, mean

TEMPLATE_DIR = PROJ_ROOT / "datasets" / "05_real_study_templates"
DELPHI_REQUIRED = {"expert_id", "round_no", "indicator_code", "relevance_score", "clarity_score", "comment"}
AHP_REQUIRED = {"expert_id", "row_criterion", "GRP1", "GRP2", "GRP3", "GRP4", "GRP5"}
SURVEY_REQUIRED = {
    "respondent_id",
    "university_code",
    "unit",
    "tenure_group",
    "oecd_tier",
    "gender",
    "SJT_Score_Independent",
    "Annual_Perf_Rating",
}
CRITERIA = ["GRP1", "GRP2", "GRP3", "GRP4", "GRP5"]


def _read_csv(path: Path) -> tuple:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    return fieldnames, rows


def check_templates(template_dir: Path = TEMPLATE_DIR) -> Dict:
    checks = {
        "TEMPLATE_Delphi_Expert_Panel.csv": DELPHI_REQUIRED,
        "TEMPLATE_AHP_Expert_Pairwise.csv": AHP_REQUIRED,
        "TEMPLATE_Real_HE_Admin_Survey_With_SJT.csv": SURVEY_REQUIRED,
    }
    report = {}
    all_ok = True
    for fname, req_cols in checks.items():
        path = template_dir / fname
        if not path.exists():
            report[fname] = {"ok": False, "reason": "missing_file"}
            all_ok = False
            continue
        cols, rows = _read_csv(path)
        missing = sorted(req_cols - set(cols))
        ok = len(missing) == 0 and len(rows) > 0
        report[fname] = {"ok": ok, "rows": len(rows), "missing_columns": missing}
        if not ok:
            all_ok = False
    return {"all_ok": all_ok, "templates": report}


def analyze_delphi_csv(path: Path) -> Dict:
    cols, rows = _read_csv(path)
    missing = sorted(DELPHI_REQUIRED - set(cols))
    if missing:
        raise ValueError(f"Delphi CSV missing columns: {missing}")
    by_item: Dict[str, List[float]] = defaultdict(list)
    by_expert: Dict[str, Dict[str, float]] = defaultdict(dict)
    for r in rows:
        item = r["indicator_code"].strip()
        exp = r["expert_id"].strip()
        score = float(r["relevance_score"])
        by_item[item].append(score)
        by_expert[exp][item] = score
    items_sorted = sorted(by_item.keys())
    consensus = evaluate_delphi_round(by_item, agree_threshold=3.0)
    relevance_matrix = [[by_item[it][i] for i in range(len(by_item[it]))] for it in items_sorted]
    cvi = compute_cvi(relevance_matrix, relevant_threshold=3.0)
    ratings_matrix = [
        [by_expert[exp].get(it, mean(by_item[it])) for it in items_sorted]
        for exp in sorted(by_expert.keys())
    ]
    w_val = compute_kendalls_w(ratings_matrix) if len(ratings_matrix) >= 2 and len(items_sorted) >= 2 else 0.0
    return {
        "n_experts": len(by_expert),
        "n_indicators": len(items_sorted),
        "consensus": consensus,
        "cvi": cvi,
        "kendalls_w": round(float(w_val), 4),
    }


def analyze_ahp_csv(path: Path) -> Dict:
    cols, rows = _read_csv(path)
    missing = sorted(AHP_REQUIRED - set(cols))
    if missing:
        raise ValueError(f"AHP CSV missing columns: {missing}")
    by_expert: Dict[str, Dict[str, List[float]]] = defaultdict(dict)
    for r in rows:
        exp = r["expert_id"].strip()
        rc = r["row_criterion"].strip()
        by_expert[exp][rc] = [float(r[c]) for c in CRITERIA]
    expert_matrices = []
    per_expert = {}
    for exp in sorted(by_expert.keys()):
        mat = [by_expert[exp][c] for c in CRITERIA]
        valid = validate_saaty_matrix(mat)
        solved = solve_ahp_pairwise_matrix(CRITERIA, mat)
        per_expert[exp] = {"saaty_valid": valid["valid"], "cr": solved["consistency_ratio_CR"], "is_consistent": solved["is_consistent"]}
        expert_matrices.append(mat)
    aggregated = aggregate_ahp_experts(CRITERIA, expert_matrices, n_bootstrap=200, seed=42)
    return {"n_experts": len(expert_matrices), "per_expert": per_expert, "aggregated": aggregated}


def analyze_survey_csv(path: Path) -> Dict:
    cols, rows = _read_csv(path)
    missing = sorted(SURVEY_REQUIRED - set(cols))
    if missing:
        raise ValueError(f"Survey CSV missing columns: {missing}")
    item_cols = [c for c in cols if c.startswith("GRP")]
    if len(item_cols) < 5:
        raise ValueError("Survey CSV must contain at least 5 GRP* item columns")
    X = []
    y = []
    records = []
    col_values: Dict[str, List[float]] = {c: [] for c in item_cols}

    for r in rows:
        vals = [float(r[c]) for c in item_cols]
        target = float(r["SJT_Score_Independent"])
        X.append(vals)
        y.append(target)
        rec = {
            "gender": r["gender"].strip(),
            "tenure_group": r["tenure_group"].strip(),
            "oecd_tier": r["oecd_tier"].strip(),
            "total": mean(vals),
        }
        for c, v in zip(item_cols, vals):
            col_values[c].append(v)
            rec[c] = v
        records.append(rec)

    row_matrix = X
    item_matrix = [col_values[c] for c in item_cols]
    alpha = round(compute_cronbach_alpha(row_matrix), 4)
    omega = round(compute_mcdonalds_omega(item_matrix), 4)

    y_classes = ["HIGH" if val >= 4.0 else "LOW" for val in y]
    leakage = detect_label_leakage(X, y_classes, item_cols, corr_threshold=0.80)

    dif_results = []
    if len({r["gender"] for r in records}) >= 2:
        for c in item_cols[:3]:
            dif_results.append(
                check_group_dif_mean_diff(
                    records,
                    item_key=c,
                    group_key="gender",
                    total_key="total",
                    ref_group="Nam",
                    focal_group="Nữ",
                )
            )

    n_splits = 5 if len(X) >= 25 else max(2, min(3, len(X) // 4))
    ridge_res = k_fold_r2_and_permutation_test(X, y, n_splits=n_splits, n_perm=19, seed=42)
    mlp_base = evaluate_mlp_cv(
        X, y, n_splits=n_splits, hidden_sizes=(8, 4), lr=0.02, epochs=80, l2=0.01, dropout_rate=0.0, seed=42
    )
    mlp_drop = evaluate_mlp_cv(
        X, y, n_splits=n_splits, hidden_sizes=(8, 4), lr=0.02, epochs=80, l2=0.01, dropout_rate=0.15, seed=42
    )

    return {
        "n_rows": len(rows),
        "n_items": len(item_cols),
        "reliability": {"cronbach_alpha": alpha, "mcdonalds_omega": omega},
        "leakage_audit_sjt_independent": leakage,
        "gender_dif_checks": dif_results,
        "models": {
            "ridge": ridge_res,
            "mlp_dropout_0": mlp_base,
            "mlp_dropout_015": mlp_drop,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-templates", action="store_true")
    parser.add_argument("--delphi", type=str, default=None)
    parser.add_argument("--ahp", type=str, default=None)
    parser.add_argument("--survey", type=str, default=None)
    parser.add_argument("--output", type=str, default=None)
    args = parser.parse_args()

    out: Dict = {}
    if args.check_templates:
        res = check_templates()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        if not res["all_ok"]:
            sys.exit(1)
        return

    if args.delphi:
        out["delphi"] = analyze_delphi_csv(Path(args.delphi))
    if args.ahp:
        out["ahp"] = analyze_ahp_csv(Path(args.ahp))
    if args.survey:
        out["survey"] = analyze_survey_csv(Path(args.survey))

    if not out:
        parser.error("Provide --check-templates or at least one of --delphi/--ahp/--survey")

    text = json.dumps(out, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
