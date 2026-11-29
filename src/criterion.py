"""Module kiểm định giá trị tiêu chí ngoài (Criterion Validity) bằng hồi quy Ridge, baseline và hoán vị."""

import random
from typing import Dict, List, Tuple

from src.psychometrics import mean, std_dev


def _solve_linear_system(A: List[List[float]], b: List[float]) -> List[float]:
    """Giải hệ phương trình tuyến tính Ax = b bằng khử Gauss có chọn trụ."""
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[pivot] = M[pivot], M[col]
        denom = M[col][col]
        if abs(denom) < 1e-12:
            denom = 1e-12
        for j in range(col, n + 1):
            M[col][j] /= denom
        for r in range(n):
            if r != col:
                factor = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= factor * M[col][j]
    return [M[i][n] for i in range(n)]


def fit_ridge_regression(X: List[List[float]], y: List[float], l2: float = 1.0) -> Dict:
    """Huấn luyện hồi quy Ridge chuẩn hóa trên tập X, y."""
    n = len(X)
    d = len(X[0])
    means = [mean([X[i][j] for i in range(n)]) for j in range(d)]
    stds = [std_dev([X[i][j] for i in range(n)]) or 1.0 for j in range(d)]
    y_mean = mean(y)

    Xn = [[(X[i][j] - means[j]) / stds[j] for j in range(d)] for i in range(n)]
    yc = [y[i] - y_mean for i in range(n)]

    XtX = [[0.0] * d for _ in range(d)]
    Xty = [0.0] * d
    for i in range(n):
        for j in range(d):
            Xty[j] += Xn[i][j] * yc[i]
            for k in range(d):
                XtX[j][k] += Xn[i][j] * Xn[i][k]
    for j in range(d):
        XtX[j][j] += l2

    w = _solve_linear_system(XtX, Xty)
    return {"weights": w, "means": means, "stds": stds, "intercept": y_mean}


def predict_ridge(model: Dict, X: List[List[float]]) -> List[float]:
    preds = []
    w = model["weights"]
    means = model["means"]
    stds = model["stds"]
    b = model["intercept"]
    for row in X:
        val = b + sum(w[j] * ((row[j] - means[j]) / stds[j]) for j in range(len(w)))
        preds.append(val)
    return preds


def r2_score(y_true: List[float], y_pred: List[float]) -> float:
    ym = mean(y_true)
    ss_tot = sum((yt - ym) ** 2 for yt in y_true)
    if ss_tot <= 1e-12:
        return 0.0
    ss_res = sum((yt - yp) ** 2 for yt, yp in zip(y_true, y_pred))
    return 1.0 - (ss_res / ss_tot)


def _cv_r2(X: List[List[float]], y: List[float], n_splits: int = 5, l2: float = 1.0, seed: int = 42) -> Tuple[float, float]:
    n = len(X)
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    fold_size = max(1, n // n_splits)
    ridge_r2s = []
    dummy_r2s = []

    for f in range(n_splits):
        start = f * fold_size
        end = n if f == n_splits - 1 else (f + 1) * fold_size
        test_idx = set(idx[start:end])
        X_tr = [X[i] for i in range(n) if i not in test_idx]
        y_tr = [y[i] for i in range(n) if i not in test_idx]
        X_te = [X[i] for i in range(n) if i in test_idx]
        y_te = [y[i] for i in range(n) if i in test_idx]
        if not X_tr or not X_te:
            continue

        model = fit_ridge_regression(X_tr, y_tr, l2=l2)
        y_hat = predict_ridge(model, X_te)
        y_dum = [mean(y_tr)] * len(y_te)
        ridge_r2s.append(r2_score(y_te, y_hat))
        dummy_r2s.append(r2_score(y_te, y_dum))

    return mean(ridge_r2s), mean(dummy_r2s)


def k_fold_r2_and_permutation_test(
    X: List[List[float]],
    y: List[float],
    n_splits: int = 5,
    n_perm: int = 50,
    l2: float = 1.0,
    seed: int = 42,
) -> Dict:
    """
    So sánh mô hình Ridge với Dummy baseline qua K-Fold CV và kiểm định hoán vị (Permutation Test).
    """
    obs_r2, dummy_r2 = _cv_r2(X, y, n_splits=n_splits, l2=l2, seed=seed)
    rng = random.Random(seed)
    exceed = 0
    for p in range(n_perm):
        y_perm = y[:]
        rng.shuffle(y_perm)
        perm_r2, _ = _cv_r2(X, y_perm, n_splits=n_splits, l2=l2, seed=seed + p + 1)
        if perm_r2 >= obs_r2:
            exceed += 1

    p_val = (exceed + 1) / (n_perm + 1)
    return {
        "n_samples": len(X),
        "n_features": len(X[0]) if X else 0,
        "dummy_r2": round(dummy_r2, 4),
        "ridge_r2": round(obs_r2, 4),
        "beats_baseline": obs_r2 > dummy_r2,
        "perm_p_value": round(p_val, 4),
        "n_permutations": n_perm,
    }
