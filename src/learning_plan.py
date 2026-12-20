import time
from typing import Dict, List, Optional


LEARNER_DOMAIN_CATALOG = {
    "D1": {
        "title": "Khai thác dữ liệu và thông tin số",
        "micro_task": "Lập bộ lọc tìm kiếm học thuật (site:edu.vn, filetype:pdf) và chấm độ tin cậy 3 nguồn theo tiêu chí CRAAP.",
        "evidence": "Ảnh chụp hoặc liên kết Google Docs/Sheets tổng hợp 3 nguồn học liệu đã kiểm chứng.",
    },
    "D2": {
        "title": "Giao tiếp và hợp tác trên môi trường số",
        "micro_task": "Tạo thư mục học liệu dùng chung có phân quyền rõ ràng và đồng biên soạn một tài liệu nhóm trực tuyến.",
        "evidence": "Liên kết thư mục Drive/OneDrive ở chế độ xem kèm mô tả quy tắc phân quyền.",
    },
    "D3": {
        "title": "Sáng tạo nội dung và học liệu số",
        "micro_task": "Chuyển một bài giảng hoặc tài liệu tĩnh sang slide tương tác/quiz ngắn có ghi nguồn bản quyền rõ ràng.",
        "evidence": "Liên kết bài trình chiếu Canva/Quizizz hoặc file PDF kèm trích dẫn nguồn.",
    },
    "D4": {
        "title": "An toàn thông tin và bảo vệ dữ liệu",
        "micro_task": "Bật 2FA cho tài khoản học tập/công vụ và ẩn danh hóa một bảng mẫu dữ liệu trước khi chia sẻ.",
        "evidence": "Ghi chú quy trình kiểm tra 2FA và bảng dữ liệu mẫu đã che thông tin nhạy cảm.",
    },
    "D5": {
        "title": "Giải quyết vấn đề bằng công cụ số",
        "micro_task": "Dùng thống kê từ Google Forms/Excel xác định 2 nội dung yếu nhất và thiết kế bài luyện tập bù đắp.",
        "evidence": "Liên kết biểu đồ thống kê lỗi phổ biến và kế hoạch cải thiện ngắn.",
    },
    "D6": {
        "title": "Ứng dụng AI có trách nhiệm",
        "micro_task": "Viết 3 prompt có cấu trúc (Vai trò - Bối cảnh - Nhiệm vụ - Ràng buộc) và lập bảng kiểm chứng kết quả AI.",
        "evidence": "Liên kết tài liệu ghi lại prompt, phản hồi AI và phần hiệu đính của bản thân.",
    },
}

HE_DOMAIN_CATALOG = {
    "GRP1": {
        "title": "Pháp luật và nghiệp vụ hành chính ĐH",
        "micro_task": "Rà soát 1 tờ trình mẫu theo Luật Giáo dục ĐH 125/2025/QH15 và lập checklist hiệu lực văn bản trích dẫn.",
        "evidence": "Liên kết checklist đối chiếu điều khoản văn bản còn hiệu lực.",
    },
    "GRP2": {
        "title": "Quản trị văn phòng và quy trình ISO/E-Office",
        "micro_task": "Thiết kế bảng Kanban theo dõi tiến độ xử lý hồ sơ liên phòng và mẫu phản hồi chuẩn trên E-Office.",
        "evidence": "Liên kết bảng theo dõi tiến độ hoặc sơ đồ luồng xử lý hồ sơ.",
    },
    "GRP3": {
        "title": "Năng lực số, dữ liệu và AI hành chính",
        "micro_task": "Thực hành ẩn danh hóa dữ liệu cá nhân (CCCD, SĐT) trước khi dùng AI tóm tắt báo cáo và kiểm tra phòng chống phishing.",
        "evidence": "Liên kết nhật ký kiểm chứng kết quả AI kèm mẫu dữ liệu đã ẩn danh.",
    },
    "GRP4": {
        "title": "Kỹ năng bổ trợ, ngoại ngữ và giải quyết vấn đề",
        "micro_task": "Soạn 1 email học vụ song ngữ Việt - Anh chuẩn mực và phân tích nguyên nhân gốc rễ cho 1 sự cố quy trình.",
        "evidence": "Liên kết mẫu email song ngữ hoặc sơ đồ xương cá phân tích vấn đề.",
    },
    "GRP5": {
        "title": "Đạo đức công vụ, bảo mật và cân bằng số",
        "micro_task": "Hoàn thiện cam kết không dùng chung tài khoản nội bộ và quy tắc làm việc tôn trọng giờ nghỉ (well-being).",
        "evidence": "Ghi chú cam kết và minh chứng hoàn thành tình huống SJT nhóm GRP5.",
    },
}

MILESTONE_SLOTS = [30, 30, 60, 60, 90, 90]


def _format_due_date(base_ts: int, offset_days: int) -> str:
    target_ts = int(base_ts) + int(offset_days) * 86400
    return time.strftime("%Y-%m-%d", time.localtime(target_ts))


def build_learning_plan_items(
    scores_by_domain: Dict[str, float],
    role_type: str = "Học sinh / Sinh viên",
    target_score: float = 3.8,
    sjt_group_scores: Optional[Dict[str, float]] = None,
    base_ts: Optional[int] = None,
) -> List[Dict]:
    now = int(base_ts if base_ts is not None else time.time())
    is_he_admin = any(k.startswith("GRP") for k in scores_by_domain.keys()) or (
        "chuyên viên" in (role_type or "").lower()
    )
    catalog = HE_DOMAIN_CATALOG if is_he_admin else LEARNER_DOMAIN_CATALOG

    ranked: List[tuple] = []
    for code, meta in catalog.items():
        if code in scores_by_domain:
            sc = float(scores_by_domain[code])
        elif sjt_group_scores and code in sjt_group_scores:
            sc = float(sjt_group_scores[code])
        else:
            continue
        gap = max(0.0, round(float(target_score) - sc, 2))
        sjt_val = float(sjt_group_scores[code]) if sjt_group_scores and code in sjt_group_scores else None
        if sjt_val is not None and not is_he_admin:
            priority = gap + max(0.0, 4.0 - sjt_val) * 0.25
        elif sjt_val is not None and is_he_admin:
            priority = gap * 0.7 + max(0.0, float(target_score) - sjt_val) * 0.3
        else:
            priority = gap
        ranked.append((code, sc, gap, priority, meta))

    ranked.sort(key=lambda x: (-x[3], x[1], x[0]))
    selected = [r for r in ranked if r[2] > 0][:6]
    if len(selected) < 3:
        existing = {r[0] for r in selected}
        for r in ranked:
            if r[0] not in existing:
                selected.append(r)
                existing.add(r[0])
            if len(selected) >= 3:
                break
    if not selected:
        for code in list(catalog.keys())[:3]:
            meta = catalog[code]
            selected.append((code, 3.0, round(float(target_score) - 3.0, 2), 0.8, meta))

    items = []
    for idx, (code, sc, gap, _, meta) in enumerate(selected[:6]):
        milestone_days = MILESTONE_SLOTS[idx % len(MILESTONE_SLOTS)]
        items.append({
            "domain_code": code,
            "title": meta["title"],
            "current_score": round(sc, 2),
            "gap_to_target": gap,
            "micro_task": meta["micro_task"],
            "target_evidence": meta["evidence"],
            "milestone_days": milestone_days,
            "due_date": _format_due_date(now, milestone_days),
        })
    return items


def summarize_learning_plan(items: List[Dict]) -> Dict:
    total = len(items)
    completed = sum(1 for it in items if it.get("status") == "completed")
    in_progress = sum(1 for it in items if it.get("status") == "in_progress")
    pending = sum(1 for it in items if it.get("status") == "pending")
    approved = sum(1 for it in items if it.get("review_status") == "approved")
    pct = round((completed / total) * 100.0, 1) if total > 0 else 0.0
    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "pending": pending,
        "approved": approved,
        "completion_pct": pct,
    }
