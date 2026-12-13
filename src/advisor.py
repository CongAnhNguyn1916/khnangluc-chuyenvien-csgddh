"""Module AI Cố vấn Chẩn đoán Thiếu sót & Đề xuất Lộ trình Bồi dưỡng Cá nhân."""

from typing import Dict, List


HE_DOMAIN_RECOMMENDATIONS = {
    "GRP1": {
        "label": "Kiến thức Pháp luật & Nghiệp vụ Hành chính ĐH",
        "course": "Hệ thống văn bản pháp quy GDĐH (Luật 125/2025), Quy chế đào tạo & Kỹ năng soạn thảo tờ trình tham mưu",
        "action": "Tham gia tập huấn chuyên đề quy chế nội bộ và ghép cặp với Chuyên viên chính rà soát thể thức văn bản.",
    },
    "GRP2": {
        "label": "Kỹ năng Thực thi & Quản trị Văn phòng",
        "course": "Vận hành Văn phòng số (E-Office), Quy trình ISO 9001 trong ĐH và Giao tiếp hành chính chuẩn mực",
        "action": "Chuẩn hóa quy trình tiếp nhận/xử lý hồ sơ một cửa và sử dụng bảng theo dõi tiến độ liên phòng.",
    },
    "GRP3": {
        "label": "Năng lực Số & Ứng dụng AI Hành chính ĐH",
        "course": "Khai thác CSDL người học, Bảo mật dữ liệu cá nhân & Ứng dụng Gemini/ChatGPT tự động hóa báo cáo",
        "action": "Thực hành viết Prompt có cấu trúc tóm tắt công văn, làm sạch bảng tính và bảo đảm không rò rỉ dữ liệu mật.",
    },
    "GRP4": {
        "label": "Kỹ năng Bổ trợ, Giải quyết vấn đề & Ngoại ngữ",
        "course": "Tư duy phản biện xử lý tình huống hành chính & Tiếng Anh giao tiếp học vụ quốc tế",
        "action": "Sử dụng công cụ hỗ trợ dịch thuật học vụ và rèn luyện phương pháp phân tích nguyên nhân gốc rễ.",
    },
    "GRP5": {
        "label": "Phẩm chất, Đạo đức công vụ & Thái độ",
        "course": "Văn hóa công sở đại học, Đạo đức công vụ và Trách nhiệm giải trình",
        "action": "Duy trì chuẩn mực ứng xử, tính liêm chính và kỷ luật bảo mật hồ sơ nội bộ.",
    },
}

GV_DOMAIN_RECOMMENDATIONS = {
    "D1": {
        "label": "Miền 1: Khai thác dữ liệu & thông tin số (1.1–1.3)",
        "fix": "Thực hành tìm kiếm nâng cao (toán tử site:edu.vn, filetype:pdf), kiểm chứng độ tin cậy nguồn tin theo chuẩn CRAAP và sắp xếp kho tài liệu đám mây.",
    },
    "D2": {
        "label": "Miền 2: Giao tiếp & Hợp tác trên môi trường số (2.1–2.6)",
        "fix": "Thiết lập kho học liệu dùng chung của tổ chuyên môn trên Google Drive/OneDrive và thực hành đồng biên soạn giáo án trực tuyến.",
    },
    "D3": {
        "label": "Miền 3: Sáng tạo học liệu & Tổ chức dạy học số (3.1–3.4)",
        "fix": "Chuyển đổi bài giảng tĩnh sang bài giảng tương tác bằng Canva, Padlet, Quizizz hoặc thí nghiệm mô phỏng PhET kèm ghi nguồn bản quyền.",
    },
    "D4": {
        "label": "Miền 4: An toàn thông tin & Bảo vệ dữ liệu cá nhân (4.1–4.4)",
        "fix": "Bật xác thực 2 lớp (2FA), ẩn danh dữ liệu nhạy cảm của học sinh trước khi chia sẻ và thiết lập quyền truy cập hạn chế.",
    },
    "D5": {
        "label": "Miền 5: Giải quyết vấn đề & Cá nhân hóa người học (5.1–5.4)",
        "fix": "Dùng thống kê câu hỏi sai nhiều nhất trên Google Forms/Quizizz để phân 3 nhóm trình độ và giao bài tập bổ trợ phù hợp.",
    },
    "D6": {
        "label": "Miền 6: Ứng dụng Trí tuệ nhân tạo AI có trách nhiệm (6.1–6.3)",
        "fix": "Áp dụng công thức Prompt 4 thành phần (Vai trò + Bối cảnh + Nhiệm vụ + Ràng buộc bảo mật) và luôn kiểm chứng kết quả AI tạo ra.",
    },
}


def advise_he_staff(
    scores: List[float],
    ahp_weights: List[float],
    target: float = 4.0,
    gap_threshold: float = 3.5,
) -> Dict:
    """Chẩn đoán khoảng trống năng lực có trọng số AHP và sinh lộ trình 30-60-90 ngày cho Chuyên viên ĐH."""
    keys = ["GRP1", "GRP2", "GRP3", "GRP4", "GRP5"]
    weighted_index = round(sum(scores[i] * ahp_weights[i] for i in range(5)), 3)

    gaps = []
    strengths = []
    for i, k in enumerate(keys):
        sc = scores[i]
        gap = max(0.0, round(target - sc, 2))
        priority_score = round(ahp_weights[i] * gap, 4)
        info = HE_DOMAIN_RECOMMENDATIONS[k]
        if sc < gap_threshold:
            gaps.append({
                "code": k,
                "name": info["label"],
                "score": sc,
                "gap_to_target": gap,
                "ahp_priority": priority_score,
                "recommended_course": info["course"],
                "action_plan": info["action"],
            })
        else:
            strengths.append({"code": k, "name": info["label"], "score": sc})

    gaps.sort(key=lambda x: x["ahp_priority"], reverse=True)
    return {
        "ahp_weighted_index": weighted_index,
        "strengths": strengths,
        "priority_gaps": gaps,
        "mentor_role_eligible": len(gaps) == 0 and weighted_index >= 4.1,
    }


def advise_teacher_or_student(scores: List[float], target: float = 4.0, gap_threshold: float = 3.5) -> Dict:
    """Chẩn đoán thiếu sót 6 miền năng lực số (CV 3456) cho Giáo viên / Học sinh."""
    keys = ["D1", "D2", "D3", "D4", "D5", "D6"]
    avg = round(sum(scores) / len(scores), 3)
    gaps = []
    strengths = []
    for i, k in enumerate(keys):
        info = GV_DOMAIN_RECOMMENDATIONS[k]
        if scores[i] < gap_threshold:
            gaps.append({
                "code": k,
                "name": info["label"],
                "score": scores[i],
                "gap_to_target": round(max(0.0, target - scores[i]), 2),
                "improvement_guide": info["fix"],
            })
        else:
            strengths.append({"code": k, "name": info["label"], "score": scores[i]})
    gaps.sort(key=lambda x: x["score"])
    return {"overall_mean": avg, "strengths": strengths, "priority_gaps": gaps}


def advise_semester_trend(history_items: List[Dict], role_type: str = "Học sinh / Sinh viên") -> Dict:
    keys = ["D1", "D2", "D3", "D4", "D5", "D6"]
    role_lower = (role_type or "").lower()
    is_student = ("sinh viên" in role_lower) or ("học sinh" in role_lower)
    salutation = "em" if is_student else "Thầy/Cô"
    mentor_title = "Thầy/Cô hướng dẫn" if is_student else "Cố vấn chuyên môn"

    if not history_items:
        return {
            "trend": "initial",
            "delta": 0.0,
            "mentor_title": mentor_title,
            "headline": f"Chào {salutation}, hãy hoàn thành bài đánh giá kỳ đầu tiên để thầy/cô vẽ biểu đồ theo dõi tiến bộ nhé!",
            "mentor_message": (
                f"Chỉ cần lưu một bài đánh giá ở dưới, {mentor_title} sẽ nhìn ra ngay điểm mạnh và điểm cần bù đắp của {salutation} qua từng học kỳ."
            ),
            "action_tips": [
                "Trả lời trung thực 6 tình huống theo thói quen thực tế.",
                "Bấm 'Lưu kết quả Kỳ này' để tạo mốc điểm đầu tiên trên biểu đồ.",
                "Ưu tiên rèn 1 miền thấp nhất 15 phút mỗi ngày trong 2 tuần tới.",
            ],
        }

    latest = history_items[-1]
    latest_scores = latest.get("scores") or [latest.get("avg_score", 0.0)] * 6
    weak_idx = min(range(len(latest_scores)), key=lambda i: latest_scores[i])
    weak_info = GV_DOMAIN_RECOMMENDATIONS[keys[weak_idx]]

    if len(history_items) == 1:
        return {
            "trend": "initial",
            "delta": 0.0,
            "mentor_title": mentor_title,
            "headline": f"Đã có mốc khởi đầu kỳ {latest.get('term_label', 'hiện tại')} ({latest['avg_score']:.2f}/5.00)",
            "mentor_message": (
                f"Chào {salutation}, điểm nền của {salutation} ở kỳ {latest.get('term_label', 'đầu tiên')} là {latest['avg_score']:.2f}/5.00. "
                f"Ở kỳ tới, {salutation} chỉ cần tập trung bồi đắp {weak_info['label']} (hiện {latest_scores[weak_idx]:.1f}/5.0) là đường biểu đồ sẽ đi lên rất rõ."
            ),
            "action_tips": [
                weak_info["fix"],
                f"Đặt mục tiêu tăng thêm +0.30 điểm trung bình ở kỳ tiếp theo.",
                "Lưu kết quả cuối mỗi học kỳ để AI theo dõi đúng nhịp tiến bộ.",
            ],
        }

    prev = history_items[-2]
    prev_scores = prev.get("scores") or [prev.get("avg_score", 0.0)] * 6
    delta = round(float(latest["avg_score"]) - float(prev["avg_score"]), 2)

    diffs = [round(float(latest_scores[i]) - float(prev_scores[i]), 2) for i in range(min(len(latest_scores), len(prev_scores)))]
    best_gain_idx = max(range(len(diffs)), key=lambda i: diffs[i])
    worst_drop_idx = min(range(len(diffs)), key=lambda i: diffs[i])
    gain_info = GV_DOMAIN_RECOMMENDATIONS[keys[best_gain_idx]]
    drop_info = GV_DOMAIN_RECOMMENDATIONS[keys[worst_drop_idx]]

    if delta > 0.05:
        return {
            "trend": "up",
            "delta": delta,
            "mentor_title": mentor_title,
            "headline": f"Khuyến khích tích cực: {salutation.capitalize()} đã tăng +{delta:.2f} điểm so với {prev.get('term_label', 'kỳ trước')}!",
            "mentor_message": (
                f"{mentor_title} rất vui khi thấy đường năng lực của {salutation} đi lên từ {prev['avg_score']:.2f} lên {latest['avg_score']:.2f}/5.00 ở kỳ {latest.get('term_label', '')}. "
                f"Tiến bộ rõ nét nhất là {gain_info['label']} ({diffs[best_gain_idx]:+.1f} điểm). "
                + (
                    f"Em hãy giữ vững nhịp học đều đặn này, đồng thời chú ý nâng thêm {weak_info['label']} ({latest_scores[weak_idx]:.1f}/5.0) để sớm chạm chuẩn NC1 nhé!"
                    if is_student
                    else f"Thầy/Cô hãy phát huy cách làm hiệu quả vừa qua và chia sẻ kinh nghiệm cho tổ chuyên môn, đồng thời gia cố nhẹ {weak_info['label']} ({latest_scores[weak_idx]:.1f}/5.0)."
                )
            ),
            "action_tips": [
                f"Giữ thói quen tốt đã giúp {gain_info['label']} bứt phá.",
                f"Mục tiêu kế tiếp cho {weak_info['label']}: {weak_info['fix']}",
                "Thử sức làm bài tình huống ở mức TC2/NC1 để khóa vững phong độ.",
            ],
        }

    if delta < -0.05:
        return {
            "trend": "down",
            "delta": delta,
            "mentor_title": mentor_title,
            "headline": f"Nhắc nhở ân cần: Phong độ kỳ {latest.get('term_label', '')} giảm {abs(delta):.2f} điểm — mình cùng chỉnh lại nhịp nhé",
            "mentor_message": (
                f"Chào {salutation}, nhìn trên biểu đồ từ {prev.get('term_label', 'kỳ trước')} ({prev['avg_score']:.2f}) sang kỳ {latest.get('term_label', '')} ({latest['avg_score']:.2f}), "
                f"điểm chung có chùng xuống nhẹ, tập trung ở {drop_info['label']} ({diffs[worst_drop_idx]:+.1f} điểm). "
                + (
                    "Đừng nản lòng nhé em — ai cũng có giai đoạn bận thi cử hoặc ít thực hành nên tụt nhịp một chút. Chỉ cần ôn lại đúng phần đang hổng 15 phút mỗi ngày là em kéo đường điểm lên lại ngay."
                    if is_student
                    else "Điều này thường xảy ra khi khối lượng giảng dạy/hành chính tăng cao làm ít thời gian thực hành công cụ mới. Thầy/Cô chỉ cần dành 15 phút mỗi ngày làm quen lại đúng phần hụt dưới đây."
                )
            ),
            "action_tips": [
                f"Ưu tiên số 1 cho {drop_info['label']}: {drop_info['fix']}",
                f"Ôn lại kiến thức nền ở {weak_info['label']} (hiện {latest_scores[weak_idx]:.1f}/5.0).",
                "Thực hành lại sau 2 tuần và lưu mốc đánh giá mới để kiểm tra đường xu hướng bật tăng trở lại.",
            ],
        }

    return {
        "trend": "stable",
        "delta": delta,
        "mentor_title": mentor_title,
        "headline": f"Phong độ ổn định ở mức {latest['avg_score']:.2f}/5.00 ({delta:+.2f} so với kỳ trước)",
        "mentor_message": (
            f"Chào {salutation}, biểu đồ qua hai kỳ gần nhất giữ mức ổn định ({prev['avg_score']:.2f} → {latest['avg_score']:.2f}/5.00). "
            f"Để tạo bước nhảy vọt ở kỳ tới, {salutation} nên tập trung vào {weak_info['label']} (đang ở {latest_scores[weak_idx]:.1f}/5.0)."
        ),
        "action_tips": [
            weak_info["fix"],
            "Chuyển từ mức quen tay (CB2/TC1) sang thử thách tình huống nâng cao hơn.",
            "Đặt mục tiêu rõ ràng +0.25 điểm trung bình cho học kỳ tiếp theo.",
        ],
    }
