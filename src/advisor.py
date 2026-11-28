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
