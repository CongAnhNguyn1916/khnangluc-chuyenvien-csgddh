#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đánh giá tổng hợp mô hình và xuất báo cáo chuẩn sang `report/evaluation_report.md` & `outputs/evaluation_summary.json`."""

import json
import os
import sys

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)


def main():
    model_path = os.path.join(PROJ_ROOT, "models", "trained_competency_model.json")
    if not os.path.exists(model_path):
        raise FileNotFoundError("Chưa có models/trained_competency_model.json. Hãy chạy src/train_competency_framework.py trước.")

    with open(model_path, "r", encoding="utf-8") as f:
        model = json.load(f)

    os.makedirs(os.path.join(PROJ_ROOT, "outputs"), exist_ok=True)
    os.makedirs(os.path.join(PROJ_ROOT, "report"), exist_ok=True)

    he_clf = model["he_admin_model"]["tier_classifier"]
    gv_clf = model["digital_competency_3456_model"]["level_classifier"]
    ahp = model["ahp_model"]

    summary = {
        "ahp_cr": ahp["consistency_ratio_CR"],
        "ahp_weights": ahp["weights"],
        "he_admin_5fold_cv_accuracy_pct": he_clf["cv_mean_accuracy_pct"],
        "gv_3456_5fold_cv_accuracy_pct": gv_clf["cv_mean_accuracy_pct"],
        "he_clusters": model["he_admin_model"]["kmeans_profiles"]["profiles"],
        "vietnam_empirical_validation": model.get("vietnam_empirical_validation", {}),
    }

    with open(os.path.join(PROJ_ROOT, "outputs", "evaluation_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    lines = [
        "# Báo cáo Đánh giá Thực nghiệm & Kiểm định Mô hình Khung Năng lực",
        "",
        "## 1. Kết quả Kiểm định Trọng số Thứ bậc AHP",
        f"- **Chỉ số $\\lambda_{{\\max}}$**: `{ahp['lambda_max']}` | **CI**: `{ahp['consistency_index_CI']}` | **Tỷ số nhất quán CR**: **`{ahp['consistency_ratio_CR']}`** (Đạt chuẩn $< 0,10$: `{ahp['is_consistent']}`)",
        "",
        "| Nhóm năng lực | Trọng số AHP | Tỷ lệ (%) |",
        "| :--- | :---: | :---: |",
    ]
    for k, w in ahp["weights"].items():
        lines.append(f"| `{k}` | {w:.4f} | {w*100:.2f}% |")

    lines += [
        "",
        "## 2. Kết quả Kiểm định Độ tin cậy Thang đo Chuyên viên Hành chính CSGD ĐH ($N = 1.200$)",
        "| Nhóm năng lực | Số biến | Trung bình | Độ lệch chuẩn | Cronbach's $\\alpha$ |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for rep in model["he_admin_model"]["reliability_reports"]:
        lines.append(f"| {rep['scale_name']} | {rep['n_items']} | {rep['scale_mean']:.3f} | {rep['scale_std_dev']:.3f} | **{rep['cronbach_alpha']:.4f}** |")

    lines += [
        "",
        "## 3. Kết quả Kiểm định Độ tin cậy Khung Năng lực số 6 Miền (`CV 3456` & `TT 18/2026`, $N = 1.500$)",
        "| Miền năng lực số | Số biến | Trung bình | Độ lệch chuẩn | Cronbach's $\\alpha$ |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for rep in model["digital_competency_3456_model"]["reliability_reports"]:
        lines.append(f"| {rep['scale_name']} | {rep['n_items']} | {rep['scale_mean']:.3f} | {rep['scale_std_dev']:.3f} | **{rep['cronbach_alpha']:.4f}** |")

    lines += [
        "",
        "## 4. Hiệu năng Mô hình Học máy Phân loại & Phân cụm (5-Fold Cross-Validation)",
        f"- **Phân loại Bậc Năng lực Chuyên viên Hành chính ĐH (Softmax)**: **`{he_clf['cv_mean_accuracy_pct']}%`** (Folds: `{he_clf['cv_5fold_accuracies']}`)",
        f"- **Phân loại Mức Năng lực số Giáo viên `CB1`–`NC1` (Softmax)**: **`{gv_clf['cv_mean_accuracy_pct']}%`** (Folds: `{gv_clf['cv_5fold_accuracies']}`)",
        "",
        "### Phân cụm K-Means 4 Nhóm Trình độ Chuyên viên Hành chính ($N = 1.200$):",
        "| Cụm trình độ | Số lượng | Tỷ lệ (%) | Điểm TB cụm (/5.0) |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for p in model["he_admin_model"]["kmeans_profiles"]["profiles"]:
        lines.append(f"| {p['cluster_label']} | {p['count']} | {p['percentage']}% | {p['overall_centroid_mean']:.3f} |")

    report_path = os.path.join(PROJ_ROOT, "report", "evaluation_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Đã xuất báo cáo đánh giá tại: {report_path}")


if __name__ == "__main__":
    main()
