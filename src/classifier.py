"""Module huấn luyện và dự báo bậc năng lực (Multi-Class Softmax Logistic Regression)."""

import math
import random
from typing import Dict, List

from src.psychometrics import mean, std_dev


def softmax(logits: List[float]) -> List[float]:
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]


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
    """Huấn luyện và đánh giá chéo K-Fold Cross-Validation cho bộ phân loại Softmax."""
    classes = sorted(list(set(y_labels)))
    c_to_idx = {c: i for i, c in enumerate(classes)}
    y = [c_to_idx[lbl] for lbl in y_labels]
    n = len(X)
    dim = len(X[0])
    n_classes = len(classes)

    f_means = [mean([row[d] for row in X]) for d in range(dim)]
    f_stds = [std_dev([row[d] for row in X], f_means[d]) or 1.0 for d in range(dim)]
    X_norm = [[(row[d] - f_means[d]) / f_stds[d] for d in range(dim)] for row in X]

    indices = list(range(n))
    random.Random(seed).shuffle(indices)
    fold_accs = []

    for f in range(folds):
        val_set = set(indices[f::folds])
        train_idx = [i for i in indices if i not in val_set]
        val_idx = [i for i in indices if i in val_set]
        W, b = _fit_softmax(X_norm, y, train_idx, n_classes, dim, lr, cv_epochs, l2_reg)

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

    W_final, b_final = _fit_softmax(X_norm, y, list(range(n)), n_classes, dim, lr, final_epochs, l2_reg)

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
