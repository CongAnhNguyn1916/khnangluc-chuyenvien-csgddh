#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline Huấn luyện & Kiểm định Mô hình Khung Năng lực Số & Chuyên viên Hành chính CSGD ĐH.
Tích hợp cấu hình YAML từ `configs/framework_config.yaml` và các mô-đun trong `src/`.
"""

import csv
import json
import os
import sys
from dataclasses import asdict

import yaml

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from src.ahp import solve_ahp_pairwise_matrix
from src.classifier import train_and_evaluate_classifier
from src.clustering import train_kmeans_profiles
from src.psychometrics import evaluate_scale_reliability


def load_config(config_path: str) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    cfg = load_config(os.path.join(PROJ_ROOT, "configs", "framework_config.yaml"))
    ds_processed = os.path.join(PROJ_ROOT, cfg["paths"]["processed_dir"])
    ds_vietnam = os.path.join(PROJ_ROOT, cfg["paths"]["vietnam_dir"])
    out_json = os.path.join(PROJ_ROOT, cfg["paths"]["model_output"])
    os.makedirs(os.path.dirname(out_json), exist_ok=True)

    print("=" * 88)
    print("BẮT ĐẦU HUẤN LUYỆN & KIỂM ĐỊNH MÔ HÌNH NĂNG LỰC SỐ & CHUYÊN VIÊN HÀNH CHÍNH CSGD ĐH")
    print("=" * 88)

    # --- A. Chuyên viên Hành chính CSGD ĐH (N = 1,200) ---
    he_path = os.path.join(ds_processed, "HE_Admin_Specialist_Competency_Survey_N1200.csv")
    with open(he_path, "r", encoding="utf-8-sig") as f:
        he_rows = list(csv.reader(f))
    he_header, he_data = he_rows[0], he_rows[1:]

    he_constructs = [
        ("GRP1: Kiến thức & Nghiệp vụ Hành chính ĐH", ["GRP1_Admin_Knowledge_Law", "GRP1_HE_Governance_Rules", "GRP1_Archive_Doc_Drafting", "GRP1_Strategic_Planning"]),
        ("GRP2: Kỹ năng Thực thi & Quản trị Văn phòng", ["GRP2_Office_Process_Mgmt", "GRP2_Student_Faculty_Service", "GRP2_Interdept_Coordination", "GRP2_Quality_Assurance_ISO"]),
        ("GRP3: Năng lực số & Ứng dụng AI Hành chính ĐH", ["GRP3_Dig_Info_Data_Mgmt", "GRP3_Dig_Comm_EGov_Portal", "GRP3_Dig_Content_Reporting", "GRP3_Dig_Security_Privacy", "GRP3_Dig_Troubleshooting", "GRP3_AI_Office_Automation"]),
        ("GRP4: Kỹ năng Bổ trợ & Hội nhập Quốc tế", ["GRP4_Problem_Solving_Decision", "GRP4_Adaptability_Innovation", "GRP4_Foreign_Lang_Integration", "GRP4_Lifelong_Learning_CPD"]),
        ("GRP5: Phẩm chất, Đạo đức công vụ & Thái độ", ["GRP5_Public_Service_Ethics", "GRP5_Dedicated_Attitude", "GRP5_Compliance_Discipline"]),
    ]

    he_reliability_reports = []
    print("\n[1] KIỂM ĐỊNH ĐỘ TIN CẬY THANG ĐO CHUYÊN VIÊN HÀNH CHÍNH CSGD ĐH (N = 1,200):")
    for cname, cols in he_constructs:
        idxs = [he_header.index(c) for c in cols]
        mat = [[float(r[i]) for i in idxs] for r in he_data]
        rep = evaluate_scale_reliability(cname, cols, mat)
        he_reliability_reports.append(asdict(rep))
        min_citc = min(it.corrected_item_total_corr for it in rep.items)
        print(f"  + {cname:<48} | Mean={rep.scale_mean:.3f} | SD={rep.scale_std_dev:.3f} | Alpha={rep.cronbach_alpha:.4f} | Min CITC={min_citc:.3f}")

    ahp_result = solve_ahp_pairwise_matrix(
        cfg["ahp"]["criteria"],
        cfg["ahp"]["pairwise_matrix"],
        cfg["ahp"]["consistency_threshold"],
    )
    print("\n[2] KẾT QUẢ TRỌNG SỐ AHP (PHÂN TÍCH THỨ BẬC SAATY):")
    print(f"  + Lambda_max = {ahp_result['lambda_max']} | CI = {ahp_result['consistency_index_CI']} | CR = {ahp_result['consistency_ratio_CR']} (Đạt chuẩn CR < 0.10: {ahp_result['is_consistent']})")

    he_domain_cols = [
        "Mean_GRP1_Admin_Expertise",
        "Mean_GRP2_Professional_Skills",
        "Mean_GRP3_Digital_Competence",
        "Mean_GRP4_Core_Soft_Skills",
        "Mean_GRP5_Ethics_Attitude",
    ]
    he_dom_idxs = [he_header.index(c) for c in he_domain_cols]
    he_tier_idx = he_header.index("Competency_Tier")
    X_he = [[float(r[i]) for i in he_dom_idxs] for r in he_data]
    y_he = [r[he_tier_idx] for r in he_data]

    he_kmeans = train_kmeans_profiles(
        X_he, he_domain_cols, k=cfg["kmeans"]["n_clusters"], max_iter=cfg["kmeans"]["max_iter"]
    )
    he_clf = train_and_evaluate_classifier(
        X_he,
        y_he,
        he_domain_cols,
        folds=cfg["classifier"]["folds"],
        lr=cfg["classifier"]["learning_rate"],
        cv_epochs=cfg["classifier"]["cv_epochs"],
        final_epochs=cfg["classifier"]["final_epochs"],
        l2_reg=cfg["classifier"]["l2_reg"],
        seed=cfg["classifier"]["seed"],
    )
    print(f"\n[3] ĐỘ CHÍNH XÁC PHÂN LOẠI BẬC NĂNG LỰC CHUYÊN VIÊN (5-FOLD CV): {he_clf['cv_mean_accuracy_pct']:.2f}%")

    # --- B. Giáo viên & Năng lực số CV 3456 / TT 18/2026 (N = 1,500) ---
    gv_path = os.path.join(ds_processed, "VN_Teachers_Digital_Competency_Survey_N1500.csv")
    with open(gv_path, "r", encoding="utf-8-sig") as f:
        gv_rows = list(csv.reader(f))
    gv_header, gv_data = gv_rows[0], gv_rows[1:]

    gv_constructs = [
        ("Miền 1: Khai thác dữ liệu và thông tin (1.1-1.3)", ["NLS_1_1_Search_Filter", "NLS_1_2_Evaluate_Info", "NLS_1_3_Manage_Data"]),
        ("Miền 2: Giao tiếp và Hợp tác số (2.1-2.6)", ["NLS_2_1_Interact", "NLS_2_2_Share_Cite", "NLS_2_3_Citizenship", "NLS_2_4_Collaborate", "NLS_2_5_Netiquette", "NLS_2_6_Digital_Identity"]),
        ("Miền 3: Sáng tạo nội dung số (3.1-3.4)", ["NLS_3_1_Develop_Content", "NLS_3_2_Integrate_Content", "NLS_3_3_Copyright_License", "NLS_3_4_Programming_Automation"]),
        ("Miền 4: An toàn số (4.1-4.4)", ["NLS_4_1_Protect_Devices", "NLS_4_2_Protect_Personal_Data", "NLS_4_3_Protect_Health", "NLS_4_4_Protect_Environment"]),
        ("Miền 5: Giải quyết vấn đề (5.1-5.4)", ["NLS_5_1_Technical_Troubleshooting", "NLS_5_2_Identify_Tech_Solutions", "NLS_5_3_Creative_Use", "NLS_5_4_Self_Improvement_NLS"]),
        ("Miền 6: Ứng dụng Trí tuệ nhân tạo AI (6.1-6.3)", ["NLS_6_1_AI_Understanding", "NLS_6_2_AI_Application", "NLS_6_3_AI_Evaluation_Ethics"]),
    ]

    gv_reliability_reports = []
    print("\n[4] KIỂM ĐỊNH ĐỘ TIN CẬY KHUNG NĂNG LỰC SỐ 6 MIỀN (N = 1,500):")
    for cname, cols in gv_constructs:
        idxs = [gv_header.index(c) for c in cols]
        mat = [[float(r[i]) for i in idxs] for r in gv_data]
        rep = evaluate_scale_reliability(cname, cols, mat)
        gv_reliability_reports.append(asdict(rep))
        min_citc = min(it.corrected_item_total_corr for it in rep.items)
        print(f"  + {cname:<48} | Mean={rep.scale_mean:.3f} | SD={rep.scale_std_dev:.3f} | Alpha={rep.cronbach_alpha:.4f} | Min CITC={min_citc:.3f}")

    gv_domain_cols = [
        "Domain1_Info_Data_Mean",
        "Domain2_Comm_Collab_Mean",
        "Domain3_Content_Creation_Mean",
        "Domain4_Safety_Mean",
        "Domain5_Problem_Solving_Mean",
        "Domain6_AI_Mean",
    ]
    gv_dom_idxs = [gv_header.index(c) for c in gv_domain_cols]
    gv_lvl_idx = gv_header.index("Overall_3456_Level")
    X_gv = [[float(r[i]) for i in gv_dom_idxs] for r in gv_data]
    y_gv = [r[gv_lvl_idx] for r in gv_data]

    gv_kmeans = train_kmeans_profiles(
        X_gv, gv_domain_cols, k=cfg["kmeans"]["n_clusters"], max_iter=cfg["kmeans"]["max_iter"]
    )
    gv_clf = train_and_evaluate_classifier(
        X_gv,
        y_gv,
        gv_domain_cols,
        folds=cfg["classifier"]["folds"],
        lr=cfg["classifier"]["learning_rate"],
        cv_epochs=cfg["classifier"]["cv_epochs"],
        final_epochs=cfg["classifier"]["final_epochs"],
        l2_reg=cfg["classifier"]["l2_reg"],
        seed=cfg["classifier"]["seed"],
    )
    print(f"\n[5] ĐỘ CHÍNH XÁC PHÂN LOẠI MỨC NĂNG LỰC SỐ (CB1..NC1, 5-FOLD CV): {gv_clf['cv_mean_accuracy_pct']:.2f}%")

    # --- C. Kiểm định trên Dữ liệu Thực nghiệm Thô Việt Nam ---
    vn_validation = {}
    ai_vn_path = os.path.join(ds_vietnam, "VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv")
    if os.path.exists(ai_vn_path):
        with open(ai_vn_path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        hdr, dat = rows[0], rows[1:]
        vn_scales = []
        for cname, cols in [
            ("VN_HE_AI_Perceived_Usefulness", ["edu_PU1", "edu_PU2", "edu_PU3", "edu_PU4", "edu_PU5"]),
            ("VN_HE_AI_Perceived_Ease_Of_Use", ["edu_PEOU1", "edu_PEOU2", "edu_PEOU3", "edu_PEOU4"]),
            ("VN_HE_AI_Self_Efficacy", ["edu_SE1", "edu_SE2", "edu_SE3", "edu_SE4"]),
        ]:
            idxs = [hdr.index(c) for c in cols]
            mat = []
            for r in dat:
                try:
                    mat.append([float(r[i]) for i in idxs])
                except ValueError:
                    pass
            rep = evaluate_scale_reliability(cname, cols, mat)
            vn_scales.append({"scale": cname, "n": rep.n_samples, "mean": rep.scale_mean, "alpha": rep.cronbach_alpha})
        vn_validation["AI_Acceptance_HE_Vietnam"] = vn_scales

    artifact = {
        "metadata": {
            "project": cfg["project"]["name"],
            "owner": cfg["project"]["owner"],
            "datasets_trained": {
                "HE_Admin_Specialist_Survey": len(he_data),
                "VN_Teachers_Digital_Competency_Survey": len(gv_data),
            },
        },
        "ahp_model": ahp_result,
        "he_admin_model": {
            "reliability_reports": he_reliability_reports,
            "kmeans_profiles": he_kmeans,
            "tier_classifier": he_clf,
        },
        "digital_competency_3456_model": {
            "reliability_reports": gv_reliability_reports,
            "kmeans_profiles": gv_kmeans,
            "level_classifier": gv_clf,
        },
        "vietnam_empirical_validation": vn_validation,
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(artifact, f, ensure_ascii=False, indent=2)
    print(f"\n[HOÀN TẤT] Đã xuất mô hình huấn luyện tại: {out_json}")


if __name__ == "__main__":
    main()
