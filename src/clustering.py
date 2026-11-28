"""Module phân cụm hồ sơ năng lực K-Means (Unsupervised Competency Profiling)."""

import math
from typing import Dict, List

from src.psychometrics import mean


def euclidean_dist(a: List[float], b: List[float]) -> float:
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(len(a))))


def train_kmeans_profiles(
    features: List[List[float]], feature_names: List[str], k: int = 4, max_iter: int = 40
) -> Dict:
    """Phân cụm hồ sơ năng lực thành K nhóm trình độ từ thấp đến cao."""
    n = len(features)
    if n == 0:
        raise ValueError("Dữ liệu đầu vào rỗng.")
    dim = len(features[0])

    sorted_by_mean = sorted(features, key=lambda r: sum(r))
    centroids = [
        list(sorted_by_mean[min(n - 1, int((c + 0.5) * n / k))]) for c in range(k)
    ]

    assignments = [0] * n
    for _ in range(max_iter):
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
