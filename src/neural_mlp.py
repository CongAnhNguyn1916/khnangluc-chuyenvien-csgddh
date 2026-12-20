import math
import random
from typing import Dict, List, Tuple

from src.criterion import r2_score
from src.psychometrics import mean, std_dev


def _clip(val: float, limit: float = 5.0) -> float:
    if val > limit:
        return limit
    if val < -limit:
        return -limit
    return val


class MLPRegressor:
    def __init__(
        self,
        hidden_sizes: Tuple[int, int] = (16, 8),
        lr: float = 0.01,
        epochs: int = 50,
        l2: float = 1e-3,
        dropout_rate: float = 0.0,
        seed: int = 42,
    ):
        if dropout_rate < 0.0 or dropout_rate >= 1.0:
            raise ValueError("dropout_rate must be in [0.0, 1.0)")
        self.hidden_sizes = hidden_sizes
        self.lr = lr
        self.epochs = epochs
        self.l2 = l2
        self.dropout_rate = dropout_rate
        self.seed = seed
        self.means: List[float] = []
        self.stds: List[float] = []
        self.y_mean: float = 0.0
        self.y_std: float = 1.0
        self.weights: List[List[List[float]]] = []
        self.biases: List[List[float]] = []

    def _init_weights(self, in_dim: int):
        rng = random.Random(self.seed)
        dims = [in_dim, self.hidden_sizes[0], self.hidden_sizes[1], 1]
        self.weights = []
        self.biases = []
        for l_idx in range(len(dims) - 1):
            fan_in, fan_out = dims[l_idx], dims[l_idx + 1]
            scale = math.sqrt(2.0 / max(1, fan_in))
            w_mat = [[rng.gauss(0.0, scale) for _ in range(fan_in)] for _ in range(fan_out)]
            b_vec = [0.0 for _ in range(fan_out)]
            self.weights.append(w_mat)
            self.biases.append(b_vec)

    def _forward(self, x: List[float], training: bool = False, rng: random.Random = None):
        acts = [x]
        pre_acts = []
        masks: List[List[float]] = []
        cur = x
        n_layers = len(self.weights)
        for l_idx in range(n_layers):
            w_mat = self.weights[l_idx]
            b_vec = self.biases[l_idx]
            z = [
                sum(w_mat[j][k] * cur[k] for k in range(len(cur))) + b_vec[j]
                for j in range(len(w_mat))
            ]
            pre_acts.append(z)
            if l_idx < n_layers - 1:
                cur = [v if v > 0.0 else 0.0 for v in z]
                if training and self.dropout_rate > 0.0 and rng is not None:
                    keep_prob = 1.0 - self.dropout_rate
                    scale = 1.0 / keep_prob
                    mask = [scale if rng.random() < keep_prob else 0.0 for _ in cur]
                    cur = [cur[j] * mask[j] for j in range(len(cur))]
                else:
                    mask = [1.0 for _ in cur]
                masks.append(mask)
            else:
                cur = z
            acts.append(cur)
        return acts, pre_acts, masks

    def fit(self, X: List[List[float]], y: List[float]):
        n = len(X)
        d = len(X[0])
        self.means = [mean([X[i][j] for i in range(n)]) for j in range(d)]
        self.stds = [std_dev([X[i][j] for i in range(n)]) or 1.0 for j in range(d)]
        self.y_mean = mean(y)
        self.y_std = std_dev(y) or 1.0

        Xn = [[(X[i][j] - self.means[j]) / self.stds[j] for j in range(d)] for i in range(n)]
        yn = [(y[i] - self.y_mean) / self.y_std for i in range(n)]

        self._init_weights(d)
        rng = random.Random(self.seed)
        indices = list(range(n))
        n_layers = len(self.weights)

        for _ in range(self.epochs):
            rng.shuffle(indices)
            for idx in indices:
                acts, pre_acts, masks = self._forward(Xn[idx], training=True, rng=rng)
                err_out = acts[-1][0] - yn[idx]
                deltas: List[List[float]] = [[] for _ in range(n_layers)]
                deltas[-1] = [_clip(2.0 * err_out)]

                for l_idx in range(n_layers - 2, -1, -1):
                    nxt_w = self.weights[l_idx + 1]
                    nxt_d = deltas[l_idx + 1]
                    z = pre_acts[l_idx]
                    d_cur = []
                    for j in range(len(z)):
                        if z[j] <= 0.0 or masks[l_idx][j] == 0.0:
                            d_cur.append(0.0)
                        else:
                            g = sum(nxt_w[m][j] * nxt_d[m] for m in range(len(nxt_d))) * masks[l_idx][j]
                            d_cur.append(_clip(g))
                    deltas[l_idx] = d_cur

                for l_idx in range(n_layers):
                    a_prev = acts[l_idx]
                    d_vec = deltas[l_idx]
                    for j in range(len(self.weights[l_idx])):
                        self.biases[l_idx][j] -= self.lr * d_vec[j]
                        for k in range(len(a_prev)):
                            grad = d_vec[j] * a_prev[k] + self.l2 * self.weights[l_idx][j][k]
                            self.weights[l_idx][j][k] -= self.lr * _clip(grad)
        return self

    def predict(self, X: List[List[float]]) -> List[float]:
        preds = []
        for row in X:
            xn = [(row[j] - self.means[j]) / self.stds[j] for j in range(len(row))]
            acts, _, _ = self._forward(xn, training=False)
            preds.append(acts[-1][0] * self.y_std + self.y_mean)
        return preds


def evaluate_mlp_cv(
    X: List[List[float]],
    y: List[float],
    n_splits: int = 5,
    hidden_sizes: Tuple[int, int] = (16, 8),
    lr: float = 0.01,
    epochs: int = 45,
    l2: float = 1e-3,
    dropout_rate: float = 0.0,
    seed: int = 42,
) -> Dict:
    n = len(X)
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    fold_size = max(1, n // n_splits)
    r2s = []
    rmses = []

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
        model = MLPRegressor(
            hidden_sizes=hidden_sizes,
            lr=lr,
            epochs=epochs,
            l2=l2,
            dropout_rate=dropout_rate,
            seed=seed + f,
        )
        model.fit(X_tr, y_tr)
        y_hat = model.predict(X_te)
        r2s.append(r2_score(y_te, y_hat))
        mse = sum((yt - yp) ** 2 for yt, yp in zip(y_te, y_hat)) / len(y_te)
        rmses.append(math.sqrt(mse))

    return {
        "mlp_r2": round(mean(r2s), 4),
        "mlp_rmse": round(mean(rmses), 4),
        "hidden_sizes": list(hidden_sizes),
        "epochs": epochs,
        "dropout_rate": dropout_rate,
    }
