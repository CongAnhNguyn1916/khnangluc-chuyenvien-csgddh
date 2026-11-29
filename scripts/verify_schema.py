#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm tra Data Contract & Schema cho các bảng dữ liệu cốt lõi và dữ liệu mô phỏng."""

import csv
import os
import sys

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_SCHEMAS = [
    (
        "datasets/01_vietnam_frameworks/Bang_Ma_Chi_Bao_NLS_Full_L1_L12.csv",
        ["Mã", "Miền NL", "NL thành phần", "Nội dung", "Mức độ", "Nhiệm vụ DH", "YCCD"],
        260,
    ),
    (
        "datasets/01_vietnam_frameworks/Bo_Cau_Hoi_Khao_Sat_NLS_Giao_Vien_THCS_TT18_2026.csv",
        ["Question_Code", "Page", "Domain_3456", "DigCompEdu_Area", "Question_Text"],
        10,
    ),
    (
        "datasets/01_vietnam_frameworks/Tong_Hop_10_Mau_Bieu_Mau_Khao_Sat_Cot_Loi.csv",
        ["Form_ID", "Form_Title", "Target_Group", "Reference_Standard"],
        10,
    ),
    (
        "datasets/03_synthetic_demo_datasets/SYNTHETIC_DEMO_HE_Admin_N1200.csv",
        [
            "Staff_ID", "University_Type", "Department", "Position_Rank",
            "Mean_GRP1_Admin_Expertise", "Mean_GRP2_Professional_Skills",
            "Mean_GRP3_Digital_Competence", "Mean_GRP4_Core_Soft_Skills",
            "Mean_GRP5_Ethics_Attitude", "AHP_Weighted_Competency_Index", "Competency_Tier",
        ],
        1200,
    ),
    (
        "datasets/03_synthetic_demo_datasets/SYNTHETIC_DEMO_VN_Teachers_N1500.csv",
        [
            "Teacher_ID", "Province_Group", "School_Level",
            "Domain1_Info_Data_Mean", "Domain2_Comm_Collab_Mean",
            "Domain3_Content_Creation_Mean", "Domain4_Safety_Mean",
            "Domain5_Problem_Solving_Mean", "Domain6_AI_Mean",
            "Overall_NLS_Score_5pt", "Overall_3456_Level",
        ],
        1500,
    ),
    (
        "datasets/03_synthetic_demo_datasets/SYNTHETIC_DEMO_Delphi_AHP_Template.csv",
        ["Group_Code", "Group_AHP_Weight", "Indicator_Code", "Local_AHP_Weight", "Global_AHP_Weight"],
        21,
    ),
    (
        "datasets/04_vietnam_reference_datasets/VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv",
        ["edu_PU1", "edu_PEOU1", "edu_SE1"],
        780,
    ),
    (
        "datasets/04_vietnam_reference_datasets/VN_OSF_c42s3_VN_Students_Digital_Creativity_data.csv",
        ["stuid", "schid", "a1", "b1"],
        1000,
    ),
]


def verify_all() -> bool:
    all_ok = True
    print("=" * 78)
    print("KIỂM TRA SCHEMA & DATA CONTRACT TOÀN BỘ DỰ ÁN")
    print("=" * 78)
    for rel_path, req_cols, min_rows in REQUIRED_SCHEMAS:
        full_path = os.path.join(PROJ_ROOT, rel_path)
        if not os.path.exists(full_path):
            print(f"[FAIL] Thiếu file: {rel_path}")
            all_ok = False
            continue
        with open(full_path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        header = rows[0] if rows else []
        if rows and len(rows) > 1 and any(c not in header for c in req_cols) and all(c in rows[1] for c in req_cols):
            header = rows[1]
            n_rows = max(0, len(rows) - 2)
        else:
            n_rows = max(0, len(rows) - 1)
        missing_cols = [c for c in req_cols if c not in header]
        if missing_cols or n_rows < min_rows:
            print(f"[FAIL] {rel_path}: rows={n_rows} (min={min_rows}), missing_cols={missing_cols}")
            all_ok = False
        else:
            print(f"[PASS] {rel_path} ({n_rows:,} rows, {len(header)} cols)")
    return all_ok


if __name__ == "__main__":
    ok = verify_all()
    sys.exit(0 if ok else 1)
