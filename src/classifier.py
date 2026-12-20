"""Module huấn luyện, dự báo bậc năng lực và kiểm tra rò rỉ nhãn (Label Leakage Check)."""

import math
import random
from typing import Dict, List

from src.psychometrics import mean, pearson_corr, std_dev


def softmax(logits: List[float]) -> List[float]:
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]


def detect_label_leakage(
    X: List[List[float]], y_labels: List[str], feature_names: List[str], corr_threshold: float = 0.85
) -> Dict:
    """
    Kiểm tra xem nhãn mục tiêu y_labels có bị rò rỉ trực tiếp từ tổ hợp tuyến tính /
    trung bình của các đặc trưng đầu vào X hay không (tương quan r >= corr_threshold).
    """
    classes = sorted(list(set(y_labels)))
    if len(classes) <= 1 or len(X) == 0:
        return {"leakage_detected": False, "corr_with_row_mean": 0.0, "max_feature_corr": 0.0}

    # Mã hóa nhãn theo thứ tự tăng dần dựa trên điểm trung bình của đặc trưng để đo tương quan đơn điệu
    class_means = {}
    for c in classes:
        rows_c = [mean(X[i]) for i in range(len(X)) if y_labels[i] == c]
        class_means[c] = mean(rows_c)
    ordered = sorted(classes, key=lambda c: class_means[c])
    c_to_ord = {c: float(idx) for idx, c in enumerate(ordered)}
    y_ord = [c_to_ord[lbl] for lbl in y_labels]

    row_means = [mean(row) for row in X]
    corr_mean = abs(pearson_corr(row_means, y_ord))
    feat_corrs = {
        feature_names[d]: round(abs(pearson_corr([row[d] for row in X], y_ord)), 4)
        for d in range(len(feature_names))
    }
    max_feat_corr = max(feat_corrs.values()) if feat_corrs else 0.0
    leakage = corr_mean >= corr_threshold or max_feat_corr >= corr_threshold

    return {
        "leakage_detected": leakage,
        "corr_with_row_mean": round(corr_mean, 4),
        "max_feature_corr": round(max_feat_corr, 4),
        "warning": (
            f"CẢNH BÁO RÒ RỈ NHÃN: Nhãn mục tiêu có tương quan >= {corr_threshold} với đặc trưng đầu vào "
            "(nhãn được suy ra từ điểm tổng hợp của chính các biến đầu vào). "
            "Không sử dụng độ chính xác phân loại này làm kết quả khoa học."
            if leakage
            else "Không phát hiện rò rỉ nhãn tuyến tính trực tiếp."
        ),
    }


def _fit_softmax(
    X_norm: List[List[float]],
    y: List[int],
    indices: List[int],
    n_classes: int,
    dim: int,
    lr: float,
    epochs: int,
    l2_reg: float,
):
    W = [[0.0] * dim for _ in range(n_classes)]
    b = [0.0] * n_classes
    m_tr = len(indices)
    for _ in range(epochs):
        grad_W = [[0.0] * dim for _ in range(n_classes)]
        grad_b = [0.0] * n_classes
        for i in indices:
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
        for c in range(n_classes):
            b[c] -= lr * (grad_b[c] / m_tr)
            for d in range(dim):
                W[c][d] -= lr * (grad_W[c][d] / m_tr + l2_reg * W[c][d])
    return W, b


def train_and_evaluate_classifier(
    X: List[List[float]],
    y_labels: List[str],
    feature_names: List[str],
    folds: int = 5,
    lr: float = 0.25,
    cv_epochs: int = 120,
    final_epochs: int = 150,
    l2_reg: float = 0.001,
    seed: int = 2026,
) -> Dict:
    """Huấn luyện và đánh giá chéo K-Fold Cross-Validation kèm kiểm tra rò rỉ nhãn."""
    leakage_audit = detect_label_leakage(X, y_labels, feature_names)

    classes = sorted(list(set(y_labels)))
    c_to_idx = {c: i for i, c in enumerate(classes)}
    y = [c_to_idx[lbl] for lbl in y_labels]
    n = len(X)
    dim = len(X[0])
    n_classes = len(classes)

    indices = list(range(n))
    random.Random(seed).shuffle(indices)
    fold_accs = []

    for f in range(folds):
        val_set = set(indices[f::folds])
        train_idx = [i for i in indices if i not in val_set]
        val_idx = [i for i in indices if i in val_set]
        tr_means = [mean([X[i][d] for i in train_idx]) for d in range(dim)]
        tr_stds = [std_dev([X[i][d] for i in train_idx], tr_means[d]) or 1.0 for d in range(dim)]
        X_fold_norm = [[(row[d] - tr_means[d]) / tr_stds[d] for d in range(dim)] for row in X]
        W, b = _fit_softmax(X_fold_norm, y, train_idx, n_classes, dim, lr, cv_epochs, l2_reg)

        correct = 0
        for i in val_idx:
            logits = [
                sum(W[c][d] * X_fold_norm[i][d] for d in range(dim)) + b[c]
                for c in range(n_classes)
            ]
            pred = max(range(n_classes), key=lambda c: logits[c])
            if pred == y[i]:
                correct += 1
        fold_accs.append(correct / len(val_idx))

    f_means = [mean([row[d] for row in X]) for d in range(dim)]
    f_stds = [std_dev([row[d] for row in X], f_means[d]) or 1.0 for d in range(dim)]
    X_norm = [[(row[d] - f_means[d]) / f_stds[d] for d in range(dim)] for row in X]
    W_final, b_final = _fit_softmax(X_norm, y, list(range(n)), n_classes, dim, lr, final_epochs, l2_reg)

    return {
        "model_type": "Multi-Class Softmax Logistic Regression (Pipeline Demo)",
        "classes": classes,
        "feature_names": feature_names,
        "scaler_mean": [round(x, 4) for x in f_means],
        "scaler_std": [round(x, 4) for x in f_stds],
        "cv_5fold_accuracies": [round(a * 100, 2) for a in fold_accs],
        "cv_mean_accuracy_pct": round(mean(fold_accs) * 100, 2),
        "leakage_audit": leakage_audit,
        "weights": [[round(v, 4) for v in row] for row in W_final],
        "biases": [round(v, 4) for v in b_final],
    }


def predict_competency_class(model_dict: Dict, features: List[float]) -> Dict:
    """Dự báo bậc năng lực và xác suất cho một hồ sơ mới."""
    means = model_dict["scaler_mean"]
    stds = model_dict["scaler_std"]
    W = model_dict["weights"]
    b = model_dict["biases"]
    classes = model_dict["classes"]

    x_norm = [(features[d] - means[d]) / (stds[d] or 1.0) for d in range(len(features))]
    logits = [sum(W[c][d] * x_norm[d] for d in range(len(features))) + b[c] for c in range(len(classes))]
    probs = softmax(logits)
    best_idx = max(range(len(classes)), key=lambda i: probs[i])
    return {
        "predicted_class": classes[best_idx],
        "confidence_pct": round(probs[best_idx] * 100, 2),
        "probabilities": {classes[i]: round(probs[i] * 100, 2) for i in range(len(classes))},
    }
