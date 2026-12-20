from typing import Dict, List


SJT_BANK: List[Dict] = [
    {
        "id": "SJT01",
        "group": "GRP1",
        "ai_tag": "CORE",
        "scenario": "Khi soạn thảo tờ trình ban hành quy chế đào tạo theo Luật Giáo dục đại học 125/2025/QH15, bạn phát hiện một điều khoản dự thảo trích dẫn thông tư cũ đã hết hiệu lực.",
        "options": {
            "A": "Giữ nguyên dự thảo để kịp hạn trình ký chiều nay rồi sửa sau.",
            "B": "Tạm dừng trình ký, đối chiếu văn bản gốc còn hiệu lực trên cổng VBPL, cập nhật điều khoản và ghi chú rõ nguồn thay thế gửi lãnh đạo phòng.",
            "C": "Xóa hẳn điều khoản đó mà không báo cho bộ phận biên soạn.",
            "D": "Nhờ chatbot AI viết lại điều khoản thay thế rồi nộp thẳng không kiểm tra.",
        },
        "best_option": "B",
        "option_scores": {"A": 1.0, "B": 5.0, "C": 2.0, "D": 1.5},
        "explanation": "Đảm bảo tính hợp pháp, hiệu lực văn bản và trách nhiệm giải trình trước khi tham mưu lãnh đạo.",
    },
    {
        "id": "SJT02",
        "group": "GRP1",
        "ai_tag": "CORE",
        "scenario": "Một sinh viên phản ánh quyết định cảnh báo học vụ chưa đúng với số tín chỉ thực tế tích lũy trong kỳ.",
        "options": {
            "A": "Khẳng định hệ thống không thể sai và từ chối kiểm tra.",
            "B": "Chuyển tiếp khiếu nại sang khoa khác mà không theo dõi.",
            "C": "Lập phiếu tiếp nhận, rà soát bảng điểm gốc đối chiếu quy chế đào tạo, phản hồi sinh viên đúng thời hạn và trình điều chỉnh nếu có sai sót.",
            "D": "Tự ý sửa điểm trên file Excel lưu cục bộ để sinh viên khỏi thắc mắc.",
        },
        "best_option": "C",
        "option_scores": {"A": 1.0, "B": 2.0, "C": 5.0, "D": 1.0},
        "explanation": "Tuân thủ quy trình khiếu nại, bảo đảm minh bạch và truy vết dữ liệu gốc theo quy chế.",
    },
    {
        "id": "SJT03",
        "group": "GRP2",
        "ai_tag": "CORE",
        "scenario": "Vào tuần cao điểm đăng ký học phần, phòng ban nhận hơn 200 hồ sơ điện tử trên E-Office cùng lúc nhưng chỉ có 3 chuyên viên xử lý.",
        "options": {
            "A": "Phân loại hồ sơ theo mức độ khẩn và hạn ISO, thiết lập bảng theo dõi trạng thái dùng chung và phân công luân phiên kèm mẫu phản hồi chuẩn.",
            "B": "Mỗi người mở từng email ngẫu nhiên để trả lời cho nhanh.",
            "C": "Tắt hệ thống tiếp nhận trực tuyến và yêu cầu sinh viên nộp giấy.",
            "D": "Để dồn lại cuối tuần rồi xử lý một thể.",
        },
        "best_option": "A",
        "option_scores": {"A": 5.0, "B": 2.0, "C": 1.5, "D": 1.0},
        "explanation": "Chuẩn hóa điều phối trên E-Office theo quy trình ISO giúp giảm tồn đọng và tránh sót hồ sơ.",
    },
    {
        "id": "SJT04",
        "group": "GRP2",
        "ai_tag": "CORE",
        "scenario": "Một công văn liên phòng cần lấy ý kiến của 4 đơn vị khác nhau nhưng đã quá hạn phản hồi 2 ngày.",
        "options": {
            "A": "Tự điền ý kiến thay các đơn vị chưa gửi để kịp đóng hồ sơ.",
            "B": "Ngừng theo dõi vì trách nhiệm thuộc về các phòng chưa trả lời.",
            "C": "Gửi nhắc lịch kèm đường dẫn văn bản trên hệ thống, tóm tắt điểm còn vướng, ghi log tiến độ và báo cáo trưởng phòng phương án xử lý nếu tiếp tục chậm.",
            "D": "Gửi tin nhắn cá nhân thúc giục gay gắt trên nhóm chat chung.",
        },
        "best_option": "C",
        "option_scores": {"A": 1.0, "B": 1.5, "C": 5.0, "D": 2.0},
        "explanation": "Giao tiếp hành chính chuyên nghiệp, giữ vết phối hợp rõ ràng và kích hoạt leo thang đúng quy trình.",
    },
    {
        "id": "SJT05",
        "group": "GRP3",
        "ai_tag": "AI-E",
        "scenario": "Bạn cần tổng hợp nhanh 30 báo cáo thực tập (dạng PDF) thành bảng theo dõi. Bạn dự định dùng công cụ AI bên ngoài để rút gọn thời gian.",
        "options": {
            "A": "Tải toàn bộ file PDF chứa họ tên, số CCCD, số điện thoại sinh viên lên chatbot công cộng.",
            "B": "Ẩn danh hóa toàn bộ dữ liệu định danh (CCCD, SĐT, MSSV), chỉ giữ phần nội dung cần tổng hợp hoặc dùng công cụ nội bộ được phê duyệt, sau đó kiểm chứng lại kết quả.",
            "C": "Không bao giờ dùng công cụ số, gõ lại thủ công dù rất trễ hạn.",
            "D": "Chụp ảnh từng trang báo cáo gửi vào nhóm chat ngoài trường nhờ người khác tổng hợp.",
        },
        "best_option": "B",
        "option_scores": {"A": 1.0, "B": 5.0, "C": 2.5, "D": 1.0},
        "explanation": "Tuân thủ Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 và khai thác AI có kiểm soát (DigComp 3.0 [AI-E]).",
    },
    {
        "id": "SJT06",
        "group": "GRP3",
        "ai_tag": "AI-I",
        "scenario": "Sau khi nhờ AI tạo dự thảo thông báo lịch thi, bạn phát hiện một số mốc ngày và phòng thi AI sinh ra nhìn rất hợp lý nhưng không khớp bảng Excel gốc.",
        "options": {
            "A": "Gửi luôn vì văn phong AI viết rất mượt mà, chuyên nghiệp.",
            "B": "Chỉ sửa tên người ký rồi phát hành.",
            "C": "Đối chiếu toàn bộ ngày, giờ, phòng thi với dữ liệu nguồn chính thức, hiệu đính mọi sai lệch (hallucination) và gắn trách nhiệm kiểm duyệt của con người trước khi ban hành.",
            "D": "Hỏi lại AI xem nó có chắc chắn đúng không rồi tin theo câu trả lời thứ hai.",
        },
        "best_option": "C",
        "option_scores": {"A": 1.0, "B": 1.5, "C": 5.0, "D": 2.0},
        "explanation": "AI chỉ hỗ trợ soạn thảo; kiểm chứng nguồn gốc và chịu trách nhiệm cuối cùng luôn thuộc về con người ([AI-I]).",
    },
    {
        "id": "SJT07",
        "group": "GRP3",
        "ai_tag": "CORE",
        "scenario": "Bạn nhận được email giả danh 'Bộ phận CNTT nhà trường' yêu cầu nhấp vào đường dẫn lạ và nhập lại mật khẩu cổng quản lý đào tạo trong 1 giờ.",
        "options": {
            "A": "Đăng nhập ngay để tránh bị khóa tài khoản.",
            "B": "Chuyển tiếp email cho đồng nghiệp hỏi xem họ đã nhập chưa.",
            "C": "Không nhấp đường dẫn, kiểm tra tên miền người gửi, xác minh trực tiếp qua kênh chính thức với phòng CNTT và báo cáo email lừa đảo.",
            "D": "Trả lời email kèm ảnh chụp màn hình lỗi đăng nhập.",
        },
        "best_option": "C",
        "option_scores": {"A": 1.0, "B": 2.0, "C": 5.0, "D": 1.5},
        "explanation": "Nhận diện tấn công Social Engineering/Phishing và kích hoạt quy trình an toàn thông tin ngay.",
    },
    {
        "id": "SJT08",
        "group": "GRP3",
        "ai_tag": "AI-E",
        "scenario": "Nhà trường chuẩn bị triển khai mô hình AI gợi ý phân loại hồ sơ học vụ tự động để giảm tải cho chuyên viên.",
        "options": {
            "A": "Giao toàn quyền cho AI duyệt hoặc bác bỏ hồ sơ mà không ai kiểm tra lại.",
            "B": "Xây dựng cơ chế con người giám sát (human-in-the-loop), thử nghiệm song song để đo sai lệch theo nhóm đối tượng và thiết lập nút dừng tạm thời khi có lỗi.",
            "C": "Bỏ qua giai đoạn thử nghiệm và áp dụng ngay cho toàn trường.",
            "D": "Giấu sinh viên và giảng viên việc có AI tham gia quy trình.",
        },
        "best_option": "B",
        "option_scores": {"A": 1.0, "B": 5.0, "C": 1.5, "D": 1.0},
        "explanation": "Phù hợp Luật Trí tuệ nhân tạo 134/2025/QH15: minh bạch, giám sát của con người và cơ chế can thiệp sự cố.",
    },
    {
        "id": "SJT09",
        "group": "GRP4",
        "ai_tag": "CORE",
        "scenario": "Một giảng viên nước ngoài gửi email bằng tiếng Anh đề nghị xác nhận tiến độ cấp bảng điểm chuyển đổi tín chỉ cho đoàn sinh viên trao đổi.",
        "options": {
            "A": "Bỏ qua email vì không quen viết tiếng Anh học vụ.",
            "B": "Dùng dịch máy nguyên văn rồi gửi ngay không rà soát thuật ngữ.",
            "C": "Sử dụng công cụ hỗ trợ dịch có kiểm duyệt thuật ngữ học vụ, xác nhận mốc xử lý chính xác từ bộ phận liên quan và phản hồi lịch sự, rõ ràng.",
            "D": "Chuyển tiếp nội bộ mà không gửi email xác nhận đã tiếp nhận.",
        },
        "best_option": "C",
        "option_scores": {"A": 1.0, "B": 2.5, "C": 5.0, "D": 2.0},
        "explanation": "Phối hợp hiệu quả năng lực ngoại ngữ học vụ, công cụ số và chuẩn giao tiếp quốc tế.",
    },
    {
        "id": "SJT10",
        "group": "GRP4",
        "ai_tag": "CORE",
        "scenario": "Biểu mẫu khảo sát trực tuyến của phòng có tỷ lệ bỏ dở cao (45%) và nhiều câu bị bỏ trống.",
        "options": {
            "A": "Đổ lỗi cho người trả lời thiếu hợp tác và giữ nguyên biểu mẫu.",
            "B": "Tự điền giá trị trung bình vào các ô trống rồi báo cáo là khảo sát đạt chuẩn.",
            "C": "Phân tích điểm dừng rơi rụng, rút gọn câu hỏi trùng lặp, kiểm thử lại trên nhóm nhỏ và tách rõ báo cáo dữ liệu thiếu trước khi phát hành lại.",
            "D": "Chỉ giữ lại những phiếu khen để đưa vào báo cáo tổng kết.",
        },
        "best_option": "C",
        "option_scores": {"A": 1.5, "B": 1.0, "C": 5.0, "D": 1.0},
        "explanation": "Tư duy giải quyết vấn đề dựa trên nguyên nhân gốc rễ và bảo đảm trung thực khoa học của dữ liệu.",
    },
    {
        "id": "SJT11",
        "group": "GRP5",
        "ai_tag": "CORE",
        "scenario": "Sau 21h tối, nhóm chat công việc liên tục nhận tin nhắn không khẩn cấp yêu cầu chỉnh sửa slide báo cáo cho cuối tuần sau.",
        "options": {
            "A": "Thức khuya làm ngay và yêu cầu mọi thành viên khác phải trực điện thoại đến nửa đêm.",
            "B": "Rời khỏi nhóm chat và không trả lời dù sang sáng hôm sau.",
            "C": "Đánh giá đúng mức độ khẩn, phản hồi ngắn gọn rằng sẽ xử lý trong giờ hành chính sáng mai và đề xuất nhóm thống nhất quy tắc tôn trọng quyền ngắt kết nối (well-being).",
            "D": "Đăng bài than phiền công khai trên mạng xã hội cá nhân.",
        },
        "best_option": "C",
        "option_scores": {"A": 2.0, "B": 1.5, "C": 5.0, "D": 1.0},
        "explanation": "Bảo vệ sức khỏe tinh thần số (digital well-being) và văn hóa làm việc bền vững trong tổ chức.",
    },
    {
        "id": "SJT12",
        "group": "GRP5",
        "ai_tag": "CORE",
        "scenario": "Đồng nghiệp nhờ bạn chia sẻ tài khoản đăng nhập hệ thống quản lý điểm nội bộ để họ 'làm hộ cho kịp'.",
        "options": {
            "A": "Đưa ngay mật khẩu vì hai người làm cùng phòng.",
            "B": "Từ chối lịch sự, giải thích nguyên tắc truy vết tài khoản cá nhân và đề nghị lãnh đạo phân quyền tạm thời đúng quy định nếu cần hỗ trợ.",
            "C": "Ghi mật khẩu ra giấy dán lên màn hình để cả phòng dùng chung.",
            "D": "Đăng nhập sẵn rồi rời khỏi máy tính không khóa màn hình.",
        },
        "best_option": "B",
        "option_scores": {"A": 1.0, "B": 5.0, "C": 1.0, "D": 1.0},
        "explanation": "Giữ vững đạo đức công vụ, liêm chính truy vết và nguyên tắc kiểm soát truy cập theo tài khoản định danh.",
    },
]


def get_sjt_bank(include_answers: bool = False) -> List[Dict]:
    items = []
    for item in SJT_BANK:
        row = {
            "id": item["id"],
            "group": item["group"],
            "ai_tag": item["ai_tag"],
            "scenario": item["scenario"],
            "options": dict(item["options"]),
        }
        if include_answers:
            row["best_option"] = item["best_option"]
            row["option_scores"] = dict(item["option_scores"])
            row["explanation"] = item["explanation"]
        items.append(row)
    return items


def grade_sjt_submission(answers: Dict[str, str]) -> Dict:
    details = []
    group_buckets: Dict[str, List[float]] = {}
    total_score = 0.0
    best_count = 0
    for item in SJT_BANK:
        qid = item["id"]
        chosen = str(answers.get(qid, "")).strip().upper()
        if chosen not in item["option_scores"]:
            raise ValueError(f"Missing or invalid answer for {qid}")
        score = float(item["option_scores"][chosen])
        is_best = chosen == item["best_option"]
        total_score += score
        if is_best:
            best_count += 1
        group_buckets.setdefault(item["group"], []).append(score)
        details.append({
            "id": qid,
            "group": item["group"],
            "ai_tag": item["ai_tag"],
            "selected": chosen,
            "best_option": item["best_option"],
            "score": score,
            "is_best": is_best,
            "explanation": item["explanation"],
        })
    n_items = len(SJT_BANK)
    group_scores = {g: round(sum(vals) / len(vals), 2) for g, vals in sorted(group_buckets.items())}
    return {
        "total_items": n_items,
        "best_matches": best_count,
        "accuracy_pct": round((best_count / n_items) * 100.0, 2),
        "overall_score": round(total_score / n_items, 2),
        "group_scores": group_scores,
        "details": details,
    }
