#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Xuất báo cáo kiểm thử pipeline trung thực (phân biệt rõ Synthetic Demo và Khảo sát thật)."""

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
    ahp = model["ahp_model"]

    summary = {
        "is_synthetic_demo": True,
        "ahp_demo_cr": ahp["consistency_ratio_CR"],
        "ahp_demo_weights": ahp["weights"],
        "he_admin_leakage_audit": he_clf["leakage_audit"],
        "he_clusters_demo": model["he_admin_model"]["kmeans_profiles"]["profiles"],
        "vietnam_student_ai_reference": model.get("vietnam_student_ai_reference", {}),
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
        "## 3. Tham khảo Tính Cronbach's Alpha trên Dữ liệu Sinh viên Việt Nam thật ($N = 789$, OSF `d2v5r`)",
        "> Lưu ý: Đây là dữ liệu **sinh viên đại học Việt Nam** về chấp nhận AI, dùng để kiểm chứng hàm tính Cronbach's Alpha trên dữ liệu thật (KHÔNG dùng để kiểm định khung chuyên viên hành chính).",
        "",
        "| Thang đo (Sinh viên ĐH Việt Nam) | Cỡ mẫu ($N$) | Điểm TB | Cronbach's $\\alpha$ |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for sc in model.get("vietnam_student_ai_reference", {}).get("AI_Acceptance_HE_Vietnam_Students_Reference", []):
        lines.append(f"| `{sc['scale']}` | {sc['n']} | {sc['mean']:.3f} | **{sc['alpha']:.4f}** |")

    report_path = os.path.join(PROJ_ROOT, "report", "evaluation_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Đã xuất báo cáo kiểm thử pipeline tại: {report_path}")


if __name__ == "__main__":
    main()
