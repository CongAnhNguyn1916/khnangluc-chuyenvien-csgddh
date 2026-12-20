#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Xuất báo cáo kiểm thử pipeline trung thực (phân biệt rõ Synthetic Demo và Khảo sát thật)."""

import csv
import json
import os
import sys

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from src.criterion import k_fold_r2_and_permutation_test
from src.eda_and_power import (
    compute_angoff_cut_scores,
    run_real_vn_eda_and_dif,
    simulate_power_analysis,
)
from src.irt import simulate_cat_session
from src.neural_mlp import evaluate_mlp_cv
from src.psychometrics import mean
from src.semantic_crosswalk import run_retrieval_benchmark


def _run_vn_student_criterion_and_mlp_demo():
    csv_path = os.path.join(
        PROJ_ROOT,
        "datasets",
        "04_vietnam_reference_datasets",
        "VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv",
    )
    if not os.path.exists(csv_path):
        return None, None, None

    groups = {
        "PU": [f"edu_PU{i}" for i in range(1, 6)],
        "PEOU": [f"edu_PEOU{i}" for i in range(1, 5)],
        "SE": [f"edu_SE{i}" for i in range(1, 5)],
        "ATT": [f"edu_ATT{i}" for i in range(1, 4)],
        "FC": [f"edu_FC{i}" for i in range(1, 5)],
    }
    bi_cols = [f"edu_BI{i}" for i in range(1, 6)]

    X, y = [], []
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                feats = [mean([float(row[c]) for c in cols]) for cols in groups.values()]
                target = mean([float(row[c]) for c in bi_cols])
                X.append(feats)
                y.append(target)
            except (KeyError, ValueError, TypeError):
                continue

    if len(X) < 30:
        return None, None, None
    crit = k_fold_r2_and_permutation_test(X, y, n_splits=5, n_perm=50, l2=1.0, seed=42)
    mlp = evaluate_mlp_cv(X, y, n_splits=5, hidden_sizes=(16, 8), lr=0.01, epochs=45, l2=1e-3, dropout_rate=0.0, seed=42)
    mlp_drop = evaluate_mlp_cv(X, y, n_splits=5, hidden_sizes=(16, 8), lr=0.01, epochs=45, l2=1e-3, dropout_rate=0.15, seed=42)
    mlp["with_dropout_015"] = {
        "mlp_r2": mlp_drop["mlp_r2"],
        "mlp_rmse": mlp_drop["mlp_rmse"],
        "dropout_rate": mlp_drop["dropout_rate"],
    }
    eda_dif = run_real_vn_eda_and_dif(csv_path)
    return crit, mlp, eda_dif


def _run_irt_cat_demo():
    item_bank = [
        {"id": f"Q{i+1:02d}", "a": round(0.9 + (i % 5) * 0.25, 2), "b": round(-2.2 + i * 0.15, 2)}
        for i in range(30)
    ]
    return simulate_cat_session(true_theta=0.8, item_bank=item_bank, se_stop=0.35, min_items=5, max_items=30, seed=42)


def main():
    model_path = os.path.join(PROJ_ROOT, "models", "trained_competency_model.json")
    if not os.path.exists(model_path):
        raise FileNotFoundError("Chưa có models/trained_competency_model.json. Hãy chạy src/train_competency_framework.py trước.")

    with open(model_path, "r", encoding="utf-8") as f:
        model = json.load(f)

    os.makedirs(os.path.join(PROJ_ROOT, "outputs"), exist_ok=True)
    os.makedirs(os.path.join(PROJ_ROOT, "report"), exist_ok=True)

    he_clf = model["he_admin_model"]["tier_classifier"]
    ahp = model["ahp_model"]
    criterion_demo, mlp_demo, eda_dif_demo = _run_vn_student_criterion_and_mlp_demo()
    cat_demo = _run_irt_cat_demo()
    retrieval_bench = run_retrieval_benchmark(k=5)
    power_demo = simulate_power_analysis(effect_r=0.20, alpha=0.05, target_power=0.80, n_sim=100, seed=42)
    angoff_template = compute_angoff_cut_scores(
        {
            "Bac_2_Co_ban": [0.55, 0.58, 0.52, 0.60, 0.55],
            "Bac_3_Thanh_thao": [0.74, 0.72, 0.75, 0.78, 0.76],
            "Bac_4_Chuyen_gia": [0.88, 0.85, 0.90, 0.86, 0.87],
        }
    )

    summary = {
        "is_synthetic_demo": True,
        "ahp_demo_cr": ahp["consistency_ratio_CR"],
        "ahp_demo_weights": ahp["weights"],
        "leakage_audit_he_admin_demo": he_clf["leakage_audit"],
        "he_clusters_demo": model["he_admin_model"]["kmeans_profiles"]["profiles"],
        "vietnam_student_ai_reference": model.get("vietnam_student_ai_reference", {}),
        "vn_student_criterion_demo": criterion_demo,
        "vn_student_mlp_demo": mlp_demo,
        "vn_student_eda_and_dif": eda_dif_demo,
        "retrieval_benchmark_legal_crosswalk": retrieval_bench,
        "power_analysis_simulation": power_demo,
        "angoff_standard_setting_template": angoff_template,
        "irt_cat_simulation_demo": cat_demo,
    }

    with open(os.path.join(PROJ_ROOT, "outputs", "evaluation_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    lines = [
        "# Báo cáo Kiểm thử Kỹ thuật Pipeline (Phân biệt rõ Dữ liệu Mô phỏng & Thực nghiệm)",
        "",
        "> [!CAUTION]",
        "> **CẢNH BÁO TÍNH TRUNG THỰC KHOA HỌC:**",
        "> 1. Hai bộ dữ liệu `SYNTHETIC_DEMO_HE_Admin_N1200.csv` và `SYNTHETIC_DEMO_VN_Teachers_N1500.csv` là **dữ liệu mô phỏng (synthetic demo)**, KHÔNG phải dữ liệu khảo sát thực tế.",
        "> 2. Trong dữ liệu mô phỏng, nhãn `Competency_Tier` được cắt ngưỡng từ tổng có trọng số của các biến đầu vào nên bị **rò rỉ nhãn (Label Leakage)** (`corr = " + str(he_clf["leakage_audit"]["corr_with_row_mean"]) + "`). Do đó, **tuyệt đối không dùng độ chính xác phân loại của bộ demo để báo cáo kết quả khoa học**.",
        "> 3. Ma trận AHP hiện tại sử dụng thang Saaty 1–9 minh họa cấu trúc; khi triển khai nghiên cứu thật phải thay bằng dữ liệu chấm điểm độc lập của 10–15 chuyên gia.",
        "",
        "## 1. Kiểm tra Toán học AHP trên Thang Saaty 1–9 (Cấu trúc Minh họa)",
        f"- **Chỉ số $\\lambda_{{\\max}}$**: `{ahp['lambda_max']}` | **CI**: `{ahp['consistency_index_CI']}` | **CR**: **`{ahp['consistency_ratio_CR']}`** (Đạt chuẩn $< 0,10$: `{ahp['is_consistent']}`)",
        "",
        "| Nhóm năng lực | Trọng số AHP (Demo) | Tỷ lệ (%) |",
        "| :--- | :---: | :---: |",
    ]
    for k, w in ahp["weights"].items():
        lines.append(f"| `{k}` | {w:.4f} | {w*100:.2f}% |")

    lines += [
        "",
        "## 2. Kết quả Kiểm tra Rò rỉ Nhãn (Label Leakage Audit)",
        f"- **Phát hiện rò rỉ nhãn (`HE_Admin_Demo`)**: `{he_clf['leakage_audit']['leakage_detected']}` (Tương quan đặc trưng – nhãn = `{he_clf['leakage_audit']['corr_with_row_mean']}`)",
        f"- **Kết luận**: {he_clf['leakage_audit']['warning']}",
        "",
        "## 3. Kiểm chứng trên Dữ liệu Sinh viên Việt Nam thật ($N = 789$, OSF `d2v5r`)",
        "> Lưu ý: Đây là dữ liệu **sinh viên đại học Việt Nam** về chấp nhận AI, dùng để kiểm chứng hàm tính Cronbach's Alpha và quy trình dự báo tiêu chí `src/criterion.py` trên dữ liệu thật (KHÔNG phải bằng chứng về chuyên viên hành chính).",
        "",
        "| Thang đo (Sinh viên ĐH Việt Nam) | Cỡ mẫu ($N$) | Điểm TB | Cronbach's $\\alpha$ |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for sc in model.get("vietnam_student_ai_reference", {}).get("AI_Acceptance_HE_Vietnam_Students_Reference", []):
        lines.append(f"| `{sc['scale']}` | {sc['n']} | {sc['mean']:.3f} | **{sc['alpha']:.4f}** |")

    if criterion_demo and mlp_demo:
        drop_info = mlp_demo.get("with_dropout_015")
        drop_text = (
            f" | Neural MLP + Dropout({drop_info['dropout_rate']}) $R^2 = `{drop_info['mlp_r2']}`$ ($RMSE = `{drop_info['mlp_rmse']}`$)"
            if drop_info
            else ""
        )
        lines += [
            "",
            f"- **So sánh Dự báo Tiêu chí (`BI` từ `PU, PEOU, SE, ATT, FC`, 5-Fold CV)**: Dummy $R^2 = `{criterion_demo['dummy_r2']}`$ | Ridge $R^2 = `{criterion_demo['ridge_r2']}`$ (Permutation $p = `{criterion_demo['perm_p_value']}`$) | Neural MLP (`{mlp_demo['hidden_sizes']}`) $R^2 = `{mlp_demo['mlp_r2']}`$ ($RMSE = `{mlp_demo['mlp_rmse']}`$){drop_text}.",
        ]

    if eda_dif_demo:
        lines += [
            f"- **EDA & Độ tin cậy ($\\alpha$ vs. $\\omega$)**: `n = {eda_dif_demo['n_rows']}`, missing = `{eda_dif_demo['missing_rate_pct']}%`.",
            "",
            "| Cấu trúc (OSF `d2v5r`) | Mean | SD | Cronbach's $\\alpha$ | McDonald's $\\omega$ |",
            "| :--- | :---: | :---: | :---: | :---: |",
        ]
        for sname, svals in eda_dif_demo["scale_stats"].items():
            lines.append(
                f"| `{sname}` | {svals['mean']:.3f} | {svals['std']:.3f} | {svals['cronbach_alpha']:.4f} | **{svals['mcdonalds_omega']:.4f}** |"
            )
        dif_summary = ", ".join(
            f"`{d['item_key']}` ($\\Delta={d['mean_abs_diff']}$, flagged=`{d['dif_flagged']}`)"
            for d in eda_dif_demo["gender_dif_checks"]
        )
        lines.append(f"- **Kiểm tra DIF theo giới tính (`Nam` vs. `Nữ`)**: {dif_summary}.")

    lines += [
        "",
        "## 4. Benchmark Truy hồi Pháp quy & Ánh xạ Ngữ nghĩa (`src/semantic_crosswalk.py`)",
        f"- **Tập đối chuẩn ({retrieval_bench['n_queries']} truy vấn / {retrieval_bench['n_corpus']} văn bản-khung)**:",
        f"  - BM25 Baseline: `MRR@{retrieval_bench['k']} = {retrieval_bench['bm25']['mrr_at_k']}`, `Recall@{retrieval_bench['k']} = {retrieval_bench['bm25']['recall_at_k']}`",
        f"  - Char-Ngram TF-IDF Cosine: `MRR@{retrieval_bench['k']} = {retrieval_bench['char_tfidf_semantic']['mrr_at_k']}`, `Recall@{retrieval_bench['k']} = {retrieval_bench['char_tfidf_semantic']['recall_at_k']}`",
        "",
        "## 5. IRT/CAT, Power Analysis & Angoff Template",
        f"- **Mô phỏng CAT 1PL/2PL (30 câu, $\\theta_{{\\text{{thực}}}} = {cat_demo['true_theta']}$)**: Dùng **{cat_demo['n_items_used']}/{cat_demo['item_bank_size']}** câu hỏi, ước lượng $\\hat{{\\theta}} = `{cat_demo['theta_hat']}`$ ($SE = `{cat_demo['se']}`$).",
        f"- **Monte Carlo Power Analysis ($r={power_demo['effect_r']}$, $\\alpha={power_demo['alpha']}$, target={power_demo['target_power']})**: `recommended_min_n = {power_demo['recommended_min_n']}` (`power_by_n`: `{power_demo['power_by_n']}`).",
        f"- **Mẫu quy đổi Angoff (minh họa phương pháp, chờ chấm chuyên gia thật)**: Bậc 2 = `{angoff_template['Bac_2_Co_ban']['cut_scale_5']}/5.0`, Bậc 3 = `{angoff_template['Bac_3_Thanh_thao']['cut_scale_5']}/5.0`, Bậc 4 = `{angoff_template['Bac_4_Chuyen_gia']['cut_scale_5']}/5.0`.",
    ]

    report_path = os.path.join(PROJ_ROOT, "report", "evaluation_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Đã xuất báo cáo kiểm thử pipeline tại: {report_path}")


if __name__ == "__main__":
    main()
