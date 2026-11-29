"""Module Lý thuyết Đáp ứng Câu hỏi (IRT 2PL) & Đánh giá Thích ứng Trên Máy tính (CAT)."""

import math
import random
from typing import Dict, List, Optional, Tuple


def prob_2pl(theta: float, a: float, b: float) -> float:
    """Xác suất trả lời đúng mô hình 2 tham số (2PL): P(X=1|theta)."""
    z = max(-30.0, min(30.0, a * (theta - b)))
    return 1.0 / (1.0 + math.exp(-z))


def fisher_info_2pl(theta: float, a: float, b: float) -> float:
    """Thông tin Fisher tại mức năng lực theta cho câu hỏi (a, b)."""
    p = prob_2pl(theta, a, b)
    return (a ** 2) * p * (1.0 - p)


def _normal_pdf(x: float) -> float:
    return math.exp(-0.5 * (x ** 2)) / math.sqrt(2.0 * math.pi)


def estimate_theta_eap(
    responses: List[Tuple[float, float, int]],
    grid_min: float = -4.0,
    grid_max: float = 4.0,
    n_quad: int = 41,
) -> Tuple[float, float]:
    """
    Ước lượng năng lực theta bằng phương pháp EAP (Expected A Posteriori) với tiên nghiệm N(0,1).
    responses: danh sách các bộ (a, b, resp in {0, 1}).
    Trả về (theta_hat, standard_error).
    """
    if not responses:
        return 0.0, 1.0

    step = (grid_max - grid_min) / (n_quad - 1)
    grid = [grid_min + k * step for k in range(n_quad)]
    log_post = []

    for th in grid:
        lp = math.log(max(1e-300, _normal_pdf(th)))
        for a, b, r in responses:
            p = max(1e-12, min(1.0 - 1e-12, prob_2pl(th, a, b)))
            lp += math.log(p) if r == 1 else math.log(1.0 - p)
        log_post.append(lp)

    max_lp = max(log_post)
    weights = [math.exp(lp - max_lp) for lp in log_post]
    z_sum = sum(weights)
    probs = [w / z_sum for w in weights]

    theta_hat = sum(grid[k] * probs[k] for k in range(n_quad))
    var_hat = sum(((grid[k] - theta_hat) ** 2) * probs[k] for k in range(n_quad))
    return round(theta_hat, 4), round(math.sqrt(max(1e-9, var_hat)), 4)


class AdaptiveCATSession:
    """Phiên đánh giá thích ứng (Computerized Adaptive Testing) chọn câu hỏi theo thông tin Fisher tối đa."""

    def __init__(
        self,
        item_bank: List[Dict],
        se_stop: float = 0.35,
        min_items: int = 5,
        max_items: int = 30,
    ):
        self.item_bank = {item["id"]: item for item in item_bank}
        self.se_stop = se_stop
        self.min_items = min_items
        self.max_items = min(max_items, len(item_bank))
        self.administered: List[str] = []
        self.responses: List[Tuple[float, float, int]] = []
        self.theta_hat: float = 0.0
        self.se: float = 1.0

    def is_finished(self) -> bool:
        n = len(self.administered)
        if n >= self.max_items or n >= len(self.item_bank):
            return True
        if n >= self.min_items and self.se <= self.se_stop:
            return True
        return False

    def select_next_item(self) -> Optional[Dict]:
        if self.is_finished():
            return None
        candidates = [item for item_id, item in self.item_bank.items() if item_id not in self.administered]
        if not candidates:
            return None
        return max(candidates, key=lambda it: fisher_info_2pl(self.theta_hat, it["a"], it["b"]))

    def record_response(self, item_id: str, resp: int) -> Tuple[float, float]:
        item = self.item_bank[item_id]
        self.administered.append(item_id)
        self.responses.append((item["a"], item["b"], int(resp)))
        self.theta_hat, self.se = estimate_theta_eap(self.responses)
        return self.theta_hat, self.se


def simulate_cat_session(
    true_theta: float,
    item_bank: List[Dict],
    se_stop: float = 0.35,
    min_items: int = 5,
    max_items: int = 30,
    seed: int = 42,
) -> Dict:
    """Mô phỏng một phiên CAT cho người làm có năng lực thực true_theta."""
    rng = random.Random(seed)
    session = AdaptiveCATSession(item_bank, se_stop=se_stop, min_items=min_items, max_items=max_items)
    while not session.is_finished():
        nxt = session.select_next_item()
        if nxt is None:
            break
        p = prob_2pl(true_theta, nxt["a"], nxt["b"])
        resp = 1 if rng.random() < p else 0
        session.record_response(nxt["id"], resp)

    return {
        "true_theta": round(true_theta, 4),
        "theta_hat": session.theta_hat,
        "se": session.se,
        "n_items_used": len(session.administered),
        "item_bank_size": len(item_bank),
    }


class MultiDomainCATSession:
    """
    CAT phân tầng cho 5 nhóm năng lực (v3): đảm bảo mỗi nhóm có số câu tối thiểu,
    kiểm soát tần suất phơi bày câu hỏi (exposure_counts) và giới hạn tổng số câu (<= 15 phút).
    """

    def __init__(
        self,
        item_bank: List[Dict],
        domains: List[str],
        min_items_per_domain: int = 3,
        max_total_items: int = 25,
        se_stop: float = 0.45,
        max_exposure_count: Optional[int] = None,
        exposure_counts: Optional[Dict[str, int]] = None,
    ):
        self.domains = domains
        self.item_bank = {item["id"]: item for item in item_bank}
        self.min_items_per_domain = min_items_per_domain
        self.max_total_items = min(max_total_items, len(item_bank))
        self.se_stop = se_stop
        self.max_exposure_count = max_exposure_count
        self.exposure_counts = exposure_counts if exposure_counts is not None else {}

        self.administered: List[str] = []
        self.domain_responses: Dict[str, List[Tuple[float, float, int]]] = {d: [] for d in domains}
        self.domain_theta: Dict[str, float] = {d: 0.0 for d in domains}
        self.domain_se: Dict[str, float] = {d: 1.0 for d in domains}

    def is_finished(self) -> bool:
        if len(self.administered) >= self.max_total_items:
            return True
        all_min_met = all(len(self.domain_responses[d]) >= self.min_items_per_domain for d in self.domains)
        all_se_met = all(self.domain_se[d] <= self.se_stop for d in self.domains)
        return all_min_met and all_se_met

    def _target_domain(self) -> str:
        # Ưu tiên miền chưa đủ số câu tối thiểu; nếu đã đủ hết thì chọn miền có SE lớn nhất
        under_min = [d for d in self.domains if len(self.domain_responses[d]) < self.min_items_per_domain]
        if under_min:
            return min(under_min, key=lambda d: len(self.domain_responses[d]))
        return max(self.domains, key=lambda d: self.domain_se[d])

    def select_next_item(self) -> Optional[Dict]:
        if self.is_finished():
            return None
        target_d = self._target_domain()
        candidates = [
            it
            for iid, it in self.item_bank.items()
            if iid not in self.administered
            and it.get("domain") == target_d
            and (self.max_exposure_count is None or self.exposure_counts.get(iid, 0) < self.max_exposure_count)
        ]
        if not candidates:
            candidates = [
                it for iid, it in self.item_bank.items() if iid not in self.administered
            ]
        if not candidates:
            return None
        th = self.domain_theta.get(target_d, 0.0)
        return max(candidates, key=lambda it: fisher_info_2pl(th, it["a"], it["b"]))

    def record_response(self, item_id: str, resp: int) -> None:
        item = self.item_bank[item_id]
        dom = item["domain"]
        self.administered.append(item_id)
        self.exposure_counts[item_id] = self.exposure_counts.get(item_id, 0) + 1
        self.domain_responses[dom].append((item["a"], item["b"], int(resp)))
        self.domain_theta[dom], self.domain_se[dom] = estimate_theta_eap(self.domain_responses[dom])


def simulate_multidomain_cat(
    true_thetas: Dict[str, float],
    item_bank: List[Dict],
    min_items_per_domain: int = 3,
    max_total_items: int = 25,
    se_stop: float = 0.45,
    seed: int = 42,
) -> Dict:
    rng = random.Random(seed)
    domains = list(true_thetas.keys())
    session = MultiDomainCATSession(
        item_bank,
        domains=domains,
        min_items_per_domain=min_items_per_domain,
        max_total_items=max_total_items,
        se_stop=se_stop,
    )
    while not session.is_finished():
        nxt = session.select_next_item()
        if nxt is None:
            break
        th = true_thetas[nxt["domain"]]
        p = prob_2pl(th, nxt["a"], nxt["b"])
        session.record_response(nxt["id"], 1 if rng.random() < p else 0)

    return {
        "n_items_used": len(session.administered),
        "items_per_domain": {d: len(session.domain_responses[d]) for d in domains},
        "domain_theta_hat": session.domain_theta,
        "domain_se": session.domain_se,
    }
