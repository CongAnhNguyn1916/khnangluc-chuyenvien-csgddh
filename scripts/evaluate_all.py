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
from src.irt import simulate_cat_session
from src.psychometrics import mean


def _run_vn_student_criterion_demo():
    csv_path = os.path.join(
        PROJ_ROOT,
        "datasets",
        "04_vietnam_reference_datasets",
        "VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv",
    )
    if not os.path.exists(csv_path):
        return None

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
        return None
    return k_fold_r2_and_permutation_test(X, y, n_splits=5, n_perm=50, l2=1.0, seed=42)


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
    criterion_demo = _run_vn_student_criterion_demo()
    cat_demo = _run_irt_cat_demo()

    summary = {
        "is_synthetic_demo": True,
        "ahp_demo_cr": ahp["consistency_ratio_CR"],
        "ahp_demo_weights": ahp["weights"],
        "leakage_audit_he_admin_demo": he_clf["leakage_audit"],
        "he_clusters_demo": model["he_admin_model"]["kmeans_profiles"]["profiles"],
        "vietnam_student_ai_reference": model.get("vietnam_student_ai_reference", {}),
        "vn_student_criterion_demo": criterion_demo,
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

    if criterion_demo:
        lines += [
            "",
            f"- **Demo Dự báo Tiêu chí (`BI` từ `PU, PEOU, SE, ATT, FC`, 5-Fold CV)**: Ridge $R^2 = `{criterion_demo['ridge_r2']}`$ vs. Dummy $R^2 = `{criterion_demo['dummy_r2']}`$ | Kiểm định hoán vị ($N={criterion_demo['n_permutations']}$): $p = `{criterion_demo['perm_p_value']}`$.",
        ]

    lines += [
        "",
        "## 4. Kiểm thử Thuật toán Đánh giá Thích ứng IRT 2PL & CAT (`src/irt.py`)",
        f"- **Mô phỏng kiểm thử thuật toán (30 câu, $\\theta_{{\\text{{thực}}}} = {cat_demo['true_theta']}$)**: Dùng **{cat_demo['n_items_used']}/{cat_demo['item_bank_size']}** câu hỏi, ước lượng $\\hat{{\\theta}} = `{cat_demo['theta_hat']}`$ ($SE = `{cat_demo['se']}`$).",
    ]

    report_path = os.path.join(PROJ_ROOT, "report", "evaluation_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Đã xuất báo cáo kiểm thử pipeline tại: {report_path}")


if __name__ == "__main__":
    main()
