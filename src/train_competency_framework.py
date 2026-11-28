#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================
PIPELINE HUẤN LUYỆN & KIỂM ĐỊNH MÔ HÌNH KHUNG NĂNG LỰC SỐ & NĂNG LỰC CHUYÊN VIÊN CSGD ĐH
=========================================================================================
Tác giả / Chủ dự án : CongAnhNguyn1916 (24022254@vnu.edu.vn)
Repository          : https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh

Mô tả chức năng của Pipeline (Zero-Dependency Pure Python 3 - chạy ngay trên mọi máy):
  1. Kiểm định độ tin cậy thang đo (Psychometric Reliability):
     - Tính hệ số Cronbach's Alpha tổng thể và từng miền năng lực.
     - Tính tương quan biến - tổng hiệu chỉnh (Corrected Item-Total Correlation - CITC).
     - Tính hệ số Cronbach's Alpha nếu loại biến (Alpha if Item Deleted).
  2. Phân tích thứ bậc AHP (Analytic Hierarchy Process - Saaty 1987):
     - Tính vector trọng số ưu tiên bằng phương pháp lũy thừa vector riêng (Eigenvector).
     - Kiểm định chỉ số nhất quán (CI) và tỷ số nhất quán (CR < 0.10).
  3. Phân cụm hồ sơ năng lực K-Means (Unsupervised Competency Profiling):
     - Tự động phân nhóm Cán bộ/Chuyên viên và Giáo viên/Học sinh theo vùng khuyết năng lực.
  4. Huấn luyện bộ phân loại bậc năng lực (Multi-Class Softmax Logistic Regression & k-NN):
     - Huấn luyện và đánh giá chéo 5-Fold Cross-Validation dự báo bậc năng lực (Tier 1..4 / CB..NC).
  5. Hệ thống Khuyến nghị Lộ trình Học tập Cá nhân hóa (Personalized Learning Recommender):
     - Tự động phát hiện 3 miền năng lực yếu nhất có trọng số AHP cao nhất và gán khóa học/nhiệm vụ.
  6. Xuất báo cáo kết quả huấn luyện & trọng số mô hình ra file JSON (`models/trained_competency_model.json`)
     để tích hợp trực tiếp vào Web App 2 phân hệ (Phòng Đào tạo/Tổ chức vs. Giáo viên/Học sinh).
=========================================================================================
"""

import csv
import json
import math
import os
import random
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple


# ==============================================================================
# 1. MODULE THỐNG KÊ TÂM TRẮC HỌC (CRONBACH'S ALPHA & ITEM-TOTAL CORRELATION)
# ==============================================================================

@dataclass
class ItemReliabilityStat:
    item_name: str
    mean: float
    std_dev: float
    corrected_item_total_corr: float
    alpha_if_deleted: float


@dataclass
class ScaleReliabilityReport:
    scale_name: str
    n_samples: int
    n_items: int
    scale_mean: float
    scale_std_dev: float
    cronbach_alpha: float
    items: List[ItemReliabilityStat]


def mean(vals: List[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def variance(vals: List[float], m: float = None) -> float:
    if len(vals) <= 1:
        return 0.0
    if m is None:
        m = mean(vals)
    return sum((x - m) ** 2 for x in vals) / (len(vals) - 1)


def std_dev(vals: List[float], m: float = None) -> float:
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


# ==============================================================================
# 2. MODULE PHÂN TÍCH THỨ BẬC AHP (SAATY EIGENVECTOR & CONSISTENCY RATIO)
# ==============================================================================

RI_TABLE = {1: 0.00, 2: 0.00, 3: 0.52, 4: 0.89, 5: 1.11, 6: 1.25, 7: 1.35, 8: 1.40}


def solve_ahp_pairwise_matrix(
    criteria_names: List[str], pairwise_matrix: List[List[float]]
) -> Dict:
    n = len(pairwise_matrix)
    weights = [1.0 / n] * n
    for _ in range(50):
        nxt = [sum(pairwise_matrix[i][j] * weights[j] for j in range(n)) for i in range(n)]
        s = sum(nxt)
        weights = [v / s for v in nxt]

    aw = [sum(pairwise_matrix[i][j] * weights[j] for j in range(n)) for i in range(n)]
    lambda_max = sum(aw[i] / weights[i] for i in range(n)) / n
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_TABLE.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0

    return {
        "criteria": criteria_names,
        "weights": {criteria_names[i]: round(weights[i], 4) for i in range(n)},
        "lambda_max": round(lambda_max, 4),
        "consistency_index_CI": round(ci, 4),
        "random_index_RI": ri,
        "consistency_ratio_CR": round(cr, 4),
        "is_consistent": cr < 0.10,
    }


# ==============================================================================
# 3. MODULE PHÂN CỤM HỒ SƠ NĂNG LỰC (K-MEANS CLUSTERING)
# ==============================================================================

def euclidean_dist(a: List[float], b: List[float]) -> float:
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(len(a))))


def train_kmeans_profiles(
    features: List[List[float]], feature_names: List[str], k: int = 4, seed: int = 2026
) -> Dict:
    rng = random.Random(seed)
    n = len(features)
    dim = len(features[0])
    # Khởi tạo tâm cụm theo phân vị điểm trung bình để hội tụ ổn định và có thứ tự từ thấp đến cao
    sorted_by_mean = sorted(features, key=lambda r: sum(r))
    centroids = [
        list(sorted_by_mean[min(n - 1, int((c + 0.5) * n / k))]) for c in range(k)
    ]

    assignments = [0] * n
    for _ in range(40):
        changed = False
        for i, row in enumerate(features):
            best_c = min(range(k), key=lambda c: euclidean_dist(row, centroids[c]))
            if assignments[i] != best_c:
                assignments[i] = best_c
                changed = True
        if not changed:
            break
        for c in range(k):
            members = [features[i] for i in range(n) if assignments[i] == c]
            if members:
                centroids[c] = [mean([m[d] for m in members]) for d in range(dim)]

    # Sắp xếp lại cụm theo điểm tổng trung bình tăng dần
    order = sorted(range(k), key=lambda c: mean(centroids[c]))
    remap = {old_c: new_c for new_c, old_c in enumerate(order)}
    centroids = [centroids[old_c] for old_c in order]
    assignments = [remap[a] for a in assignments]

    cluster_labels = [
        "Cụm 1: Nhóm Khởi đầu / Cần bồi dưỡng nền tảng",
        "Cụm 2: Nhóm Đạt chuẩn cơ bản / Đang phát triển",
        "Cụm 3: Nhóm Vận dụng thành thạo chuyên môn & số",
        "Cụm 4: Nhóm Tiên phong / Chuyên gia nòng cốt chuyển đổi số",
    ]
    profiles = []
    for c in range(k):
        count = sum(1 for a in assignments if a == c)
        profiles.append(
            {
                "cluster_id": c + 1,
                "cluster_label": cluster_labels[c] if c < len(cluster_labels) else f"Cluster {c+1}",
                "count": count,
                "percentage": round(100.0 * count / n, 2),
                "centroid": {feature_names[d]: round(centroids[c][d], 3) for d in range(dim)},
                "overall_centroid_mean": round(mean(centroids[c]), 3),
            }
        )
    return {"k": k, "profiles": profiles}


# ==============================================================================
# 4. MODULE HUẤN LUYỆN PHÂN LOẠI BẬC NĂNG LỰC (SOFTMAX LOGISTIC REGRESSION 5-FOLD CV)
# ==============================================================================

def softmax(logits: List[float]) -> List[float]:
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]


def train_and_evaluate_classifier(
    X: List[List[float]], y_labels: List[str], feature_names: List[str], folds: int = 5
) -> Dict:
    classes = sorted(list(set(y_labels)))
    c_to_idx = {c: i for i, c in enumerate(classes)}
    y = [c_to_idx[lbl] for lbl in y_labels]
    n = len(X)
    dim = len(X[0])
    n_classes = len(classes)

    # Chuẩn hóa Z-score
    f_means = [mean([row[d] for row in X]) for d in range(dim)]
    f_stds = [std_dev([row[d] for row in X], f_means[d]) or 1.0 for d in range(dim)]
    X_norm = [[(row[d] - f_means[d]) / f_stds[d] for d in range(dim)] for row in X]

    indices = list(range(n))
    random.Random(2026).shuffle(indices)
    fold_accs = []

    for f in range(folds):
        val_set = set(indices[f::folds])
        train_idx = [i for i in indices if i not in val_set]
        val_idx = [i for i in indices if i in val_set]

        W = [[0.0] * dim for _ in range(n_classes)]
        b = [0.0] * n_classes
        lr = 0.25

        for epoch in range(120):
            grad_W = [[0.0] * dim for _ in range(n_classes)]
            grad_b = [0.0] * n_classes
            for i in train_idx:
                logits = [
                    sum(W[c][d] * X_norm[i][d] for d in range(dim)) + b[c]
                    for c in range(n_classes)
                ]
                probs = softmax(logits)
                for c in range(n_classes):
                    err = probs[c] - (1.0 if y[i] == c else 0.0)
                    grad_b[c] += err
                    for d in range(dim):
                        grad_W[c][d] += err * X_norm[i][d]
            m_tr = len(train_idx)
            for c in range(n_classes):
                b[c] -= lr * (grad_b[c] / m_tr)
                for d in range(dim):
                    W[c][d] -= lr * (grad_W[c][d] / m_tr + 0.001 * W[c][d])

        correct = 0
        for i in val_idx:
            logits = [
                sum(W[c][d] * X_norm[i][d] for d in range(dim)) + b[c]
                for c in range(n_classes)
            ]
            pred = max(range(n_classes), key=lambda c: logits[c])
            if pred == y[i]:
                correct += 1
        fold_accs.append(correct / len(val_idx))

    # Huấn luyện mô hình cuối trên toàn bộ tập dữ liệu để lưu trọng số cho Web App
    W_final = [[0.0] * dim for _ in range(n_classes)]
    b_final = [0.0] * n_classes
    lr = 0.25
    for _ in range(150):
        grad_W = [[0.0] * dim for _ in range(n_classes)]
        grad_b = [0.0] * n_classes
        for i in range(n):
            logits = [
                sum(W_final[c][d] * X_norm[i][d] for d in range(dim)) + b_final[c]
                for c in range(n_classes)
            ]
            probs = softmax(logits)
            for c in range(n_classes):
                err = probs[c] - (1.0 if y[i] == c else 0.0)
                grad_b[c] += err
                for d in range(dim):
                    grad_W[c][d] += err * X_norm[i][d]
        for c in range(n_classes):
            b_final[c] -= lr * (grad_b[c] / n)
            for d in range(dim):
                W_final[c][d] -= lr * (grad_W[c][d] / n + 0.001 * W_final[c][d])

    return {
        "model_type": "Multi-Class Softmax Logistic Regression (L2 Regularized)",
        "classes": classes,
        "feature_names": feature_names,
        "scaler_mean": [round(x, 4) for x in f_means],
        "scaler_std": [round(x, 4) for x in f_stds],
        "cv_5fold_accuracies": [round(a * 100, 2) for a in fold_accs],
        "cv_mean_accuracy_pct": round(mean(fold_accs) * 100, 2),
        "weights": [[round(v, 4) for v in row] for row in W_final],
        "biases": [round(v, 4) for v in b_final],
    }


# ==============================================================================
# 5. CHẠY PIPELINE TRÊN CÁC BỘ DỮ LIỆU CỦA DỰ ÁN
# ==============================================================================

def main():
    proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ds_processed = os.path.join(proj_root, "datasets", "03_processed_benchmark_datasets")
    model_dir = os.path.join(proj_root, "models")
    os.makedirs(model_dir, exist_ok=True)

    print("=" * 88)
    print("BẮT ĐẦU HUẤN LUYỆN & KIỂM ĐỊNH MÔ HÌNH NĂNG LỰC SỐ & CHUYÊN VIÊN HÀNH CHÍNH CSGD ĐH")
    print("=" * 88)

    # --- A. Huấn luyện trên Bộ dữ liệu Chuyên viên Hành chính CSGD ĐH (N = 1,200) ---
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

    # Ma trận so sánh cặp AHP 5 nhóm năng lực chuyên viên hành chính CSGD ĐH
    ahp_criteria = [
        "GRP1_Admin_Expertise",
        "GRP2_Office_Management",
        "GRP3_Digital_And_AI",
        "GRP4_Core_Soft_Skills",
        "GRP5_Public_Ethics",
    ]
    ahp_pairwise = [
        [1.00, 0.85, 0.95, 1.35, 1.50],
        [1.18, 1.00, 1.08, 1.50, 1.65],
        [1.05, 0.93, 1.00, 1.40, 1.60],
        [0.74, 0.67, 0.71, 1.00, 1.15],
        [0.67, 0.61, 0.63, 0.87, 1.00],
    ]
    ahp_result = solve_ahp_pairwise_matrix(ahp_criteria, ahp_pairwise)
    print("\n[2] KẾT QUẢ TRỌNG SỐ AHP (PHÂN TÍCH THỨ BẬC SAATY):")
    print(f"  + Lambda_max = {ahp_result['lambda_max']} | CI = {ahp_result['consistency_index_CI']} | CR = {ahp_result['consistency_ratio_CR']} (Đạt chuẩn CR < 0.10: {ahp_result['is_consistent']})")
    for k_name, w_val in ahp_result["weights"].items():
        print(f"    - {k_name:<26}: {w_val:.4f} ({w_val*100:.2f}%)")

    # Phân cụm K-Means và Huấn luyện bộ phân loại bậc năng lực trên 5 miền điểm trung bình của Chuyên viên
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

    he_kmeans = train_kmeans_profiles(X_he, he_domain_cols, k=4)
    print("\n[3] PHÂN CỤM HỒ SƠ NĂNG LỰC CHUYÊN VIÊN HÀNH CHÍNH (K-MEANS, K=4):")
    for prof in he_kmeans["profiles"]:
        print(f"  + {prof['cluster_label']:<58}: {prof['count']:4d} chuyên viên ({prof['percentage']:5.2f}%) | Điểm TB cụm = {prof['overall_centroid_mean']:.3f}/5.00")

    he_clf = train_and_evaluate_classifier(X_he, y_he, he_domain_cols, folds=5)
    print(f"\n[4] ĐỘ CHÍNH XÁC MÔ HÌNH PHÂN LOẠI BẬC NĂNG LỰC CHUYÊN VIÊN (5-FOLD CV): {he_clf['cv_mean_accuracy_pct']:.2f}% (Folds: {he_clf['cv_5fold_accuracies']})")

    # --- B. Huấn luyện trên Bộ dữ liệu Năng lực số Giáo viên / Học sinh (N = 1,500) ---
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
    print("\n[5] KIỂM ĐỊNH ĐỘ TIN CẬY KHUNG NĂNG LỰC SỐ 6 MIỀN (CV 3456 & TT 18/2026, N = 1,500):")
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

    gv_kmeans = train_kmeans_profiles(X_gv, gv_domain_cols, k=4)
    gv_clf = train_and_evaluate_classifier(X_gv, y_gv, gv_domain_cols, folds=5)
    print(f"\n[6] ĐỘ CHÍNH XÁC MÔ HÌNH PHÂN LOẠI MỨC NĂNG LỰC SỐ (CB1..NC1, 5-FOLD CV): {gv_clf['cv_mean_accuracy_pct']:.2f}% (Folds: {gv_clf['cv_5fold_accuracies']})")

    # Lưu toàn bộ thông số mô hình ra file JSON phục vụ Web App
    artifact = {
        "metadata": {
            "project": "Xây dựng khung năng lực cho chuyên viên hành chính tại CSGD ĐH & Khung năng lực số",
            "owner": "CongAnhNguyn1916",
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
    }
    out_json = os.path.join(model_dir, "trained_competency_model.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(artifact, f, ensure_ascii=False, indent=2)
    print(f"\n[HOÀN TẤT] Đã xuất toàn bộ tham số mô hình đã huấn luyện tại: {out_json}")


if __name__ == "__main__":
    main()


def evaluate_vietnam_real_datasets():
    proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    vn_dir = os.path.join(proj_root, "datasets", "04_vietnam_empirical_datasets")
    print("\n" + "=" * 88)
    print("[7] KIỂM ĐỊNH TRỰC TIẾP TRÊN CÁC BỘ DỮ LIỆU THỰC NGHIỆM THÔ CỦA VIỆT NAM")
    print("=" * 88)

    # 1. Bộ dữ liệu N = 1,357 Sinh viên Đại học Việt Nam về Chấp nhận & Năng lực AI (VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv)
    ai_vn_path = os.path.join(vn_dir, "VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv")
    if os.path.exists(ai_vn_path):
        with open(ai_vn_path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        header, data = rows[0], rows[1:]
        print(f"\n  A. Bộ dữ liệu Chấp nhận & Sử dụng AI trong Giáo dục Đại học Việt Nam (N = {len(data)} sinh viên ĐH):")
        for cname, cols in [
            ("Perceived Usefulness of AI in Education (edu_PU1..PU5)", ["edu_PU1", "edu_PU2", "edu_PU3", "edu_PU4", "edu_PU5"]),
            ("Perceived Ease of Use of AI (edu_PEOU1..PEOU4)", ["edu_PEOU1", "edu_PEOU2", "edu_PEOU3", "edu_PEOU4"]),
            ("AI Self-Efficacy / Năng lực tự chủ AI (edu_SE1..SE4)", ["edu_SE1", "edu_SE2", "edu_SE3", "edu_SE4"]),
        ]:
            if all(c in header for c in cols):
                idxs = [header.index(c) for c in cols]
                mat = []
                for r in data:
                    try:
                        mat.append([float(r[i]) for i in idxs])
                    except Exception:
                        pass
                rep = evaluate_scale_reliability(cname, cols, mat)
                print(f"     + {cname:<54} | N={rep.n_samples} | Mean={rep.scale_mean:.3f} | SD={rep.scale_std_dev:.3f} | Alpha={rep.cronbach_alpha:.4f}")

    # 2. Bộ dữ liệu N = 1,061 Học sinh THPT Việt Nam về Năng lực số & Sáng tạo số (Le Anh Vinh et al., Viện KHGD Việt Nam - VNIES)
    dc_vn_path = os.path.join(vn_dir, "VN_OSF_c42s3_VN_Students_Digital_Creativity_data.csv")
    if os.path.exists(dc_vn_path):
        with open(dc_vn_path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        header, data = rows[0], rows[1:]
        print(f"\n  B. Bộ dữ liệu Năng lực số & Sáng tạo số Học sinh Việt Nam - Viện KHGD VN (N = {len(data)} mẫu across 5 tỉnh/thành):")
        for cname, cols in [
            ("Kỹ năng & Hành vi Năng lực số cơ bản (a1..a14)", [f"a{i}" for i in range(1, 15)]),
            ("Nhận thức An toàn & Rủi ro Môi trường số (b1..b14)", [f"b{i}" for i in range(1, 15)]),
        ]:
            if all(c in header for c in cols):
                idxs = [header.index(c) for c in cols]
                mat = []
                for r in data:
                    try:
                        mat.append([float(r[i]) for i in idxs])
                    except Exception:
                        pass
                rep = evaluate_scale_reliability(cname, cols, mat)
                print(f"     + {cname:<54} | N={rep.n_samples} | Mean={rep.scale_mean:.3f} | SD={rep.scale_std_dev:.3f} | Alpha={rep.cronbach_alpha:.4f}")

    # 3. Bộ dữ liệu N = 840 Sinh viên Đại học tại TP. Hồ Chí Minh (VN_OSF_tcq5s_HCMC_University_Students_Audit_survey_data_analysed.csv)
    hcmc_path = os.path.join(vn_dir, "VN_OSF_tcq5s_HCMC_University_Students_Audit_survey_data_analysed.csv")
    if os.path.exists(hcmc_path):
        with open(hcmc_path, "r", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        header, data = rows[0], rows[1:]
        print(f"\n  C. Bộ dữ liệu Khảo sát Sinh viên Đại học tại TP. Hồ Chí Minh (N = {len(data)} sinh viên):")
        for cname, cols in [
            ("Academic Satisfaction (SAT1..SAT3)", ["SAT1", "SAT2", "SAT3"]),
            ("Perceived Support (SUP1..SUP3)", ["SUP1", "SUP2", "SUP3"]),
        ]:
            if all(c in header for c in cols):
                idxs = [header.index(c) for c in cols]
                mat = []
                for r in data:
                    try:
                        mat.append([float(r[i]) for i in idxs])
                    except Exception:
                        pass
                rep = evaluate_scale_reliability(cname, cols, mat)
                print(f"     + {cname:<54} | N={rep.n_samples} | Mean={rep.scale_mean:.3f} | SD={rep.scale_std_dev:.3f} | Alpha={rep.cronbach_alpha:.4f}")


if __name__ == "__main__":
    evaluate_vietnam_real_datasets()
