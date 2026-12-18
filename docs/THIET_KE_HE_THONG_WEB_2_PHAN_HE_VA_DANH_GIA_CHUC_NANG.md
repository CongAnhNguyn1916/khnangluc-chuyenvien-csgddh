# Thiết kế Kiến trúc Web 2 Phân hệ & Đánh giá Chức năng Hệ thống Khung Năng lực Số / Chuyên viên Hành chính CSGD ĐH

Tài liệu này tổng hợp các ý tưởng thực tế từ các nền tảng đánh giá năng lực số hàng đầu thế giới (**EU DigCompSAT**, **SELFIE for Teachers**, **JRC DigCompEdu Check-In**, **PIX.fr của Pháp**, **LinkedIn Skill Graph**) và bản địa hóa theo **Công văn `3456/BGDĐT-GDPT`**, **Thông tư `02/2025/TT-BGDĐT`**, **Thông tư `18/2026/TT-BGDĐT`** và **Khung năng lực chuyên viên hành chính tại CSGD ĐH**.

---

## 1. Kiến trúc Nền tảng Web 2 Phân hệ (Dual-Portal Architecture)

Hệ thống được thiết kế với **1 lõi mô hình AI & AHP/IRT duy nhất (`models/trained_competency_model.json`)** nhưng phục vụ **2 giao diện (UI/UX) hoàn toàn khác biệt** tùy theo vai trò người đăng nhập:

```mermaid
flowchart TD
    subgraph CORE["LÕI MÔ HÌNH ĐÁNH GIÁ & DỮ LIỆU (AI + AHP + IRT + K-MEANS)"]
        DB[("Dữ liệu Synthetic Demo (N=1.200)\n& 265 Chỉ báo CV 3456 (Phụ lục)")]
        ML["Engine Phân loại Softmax (Demo)\n& Phân cụm K-Means 4 Bậc"]
        AHP["Bộ tính Trọng số AHP (Saaty 1-9, CR=0.0125)\n& Khuyến nghị Lộ trình Cá nhân"]
        DB --> ML --> AHP
    end

    subgraph PORTAL_A["PHÂN HỆ A: EXECUTIVE PORTAL (Dành cho các Cô Phòng Đào tạo / Tổ chức - Cán bộ)"]
        A1["Dashboard Tổng quan Toàn trường & KPI Đạt chuẩn"]
        A2["Bản đồ Nhiệt (Heatmap) Khoảng trống Năng lực theo Phòng/Khoa"]
        A3["Bộ Điều chỉnh Trọng số AHP theo Vị trí Việc làm"]
        A4["Xếp hạng Bậc 1-4 & Xuất Báo cáo Kiểm định / Quy hoạch"]
    end

    subgraph PORTAL_B["PHÂN HỆ B: GAMIFIED STUDIO (Dành cho Giáo viên, Học sinh & Chuyên viên tự học)"]
        B1["Bài Test Tình huống Thích ứng (SJT) & Chấm điểm Prompt AI"]
        B2["Biểu đồ Radar 6 Miền Năng lực & Huy hiệu Số (CB1 -> NC1)"]
        B3["Lộ trình Micro-learning 15 phút/ngày bù đắp kỹ năng yếu"]
        B4["Phòng Lab Thử thách Số & Hồ sơ Năng lực (Digital Passport)"]
    end

    AHP --> PORTAL_A
    AHP --> PORTAL_B
```

### 🏛️ Phân hệ A: Giao diện Phòng Đào tạo / Phòng Tổ chức - Cán bộ / Ban Giám hiệu (*Executive Analytics Style*)
- **Phong cách thiết kế**: Trang trọng, chuẩn mực hành chính đại học, trực quan hóa dữ liệu đa chiều (tông màu Navy / Slate / Emerald), tập trung vào **ra quyết định quản trị, kiểm định chất lượng và quy hoạch đào tạo**.
- **Điểm nhấn trải nghiệm**:
  1. **Thẻ KPI toàn trường theo thời gian thực (Minh họa trên dữ liệu Synthetic Demo)**: Tỷ lệ % chuyên viên đạt chuẩn vị trí việc làm (Bậc 2 trở lên), điểm chỉ số năng lực có trọng số AHP trung bình trên tập demo (`3.68/5.00`), miền năng lực yếu nhất cần ưu tiên ngân sách bồi dưỡng (*Ứng dụng AI & Tự động hóa hành chính*: `3.05/5.00` trong kịch bản minh họa). Khi thu thập dữ liệu khảo sát thật, các chỉ số này sẽ tự động cập nhật theo thực tế đơn vị.
  2. **Ma trận Heatmap Phòng ban $\times$ 5 Nhóm năng lực**: Các cô trên Phòng Đào tạo / Tổ chức nhìn vào biết ngay phòng nào mạnh về nghiệp vụ văn bản nhưng yếu về khai thác dữ liệu số hoặc ngoại ngữ để cử đi tập huấn đúng người, đúng việc.
  3. **Thanh trượt mô phỏng trọng số AHP động (Dynamic AHP Weight Simulator)**: Mỗi vị trí việc làm có đặc thù riêng (ví dụ: *Chuyên viên Phòng Đào tạo* cần trọng số Dữ liệu & Quản trị quy trình cao hơn; *Chuyên viên Hợp tác quốc tế* cần Ngoại ngữ & Giao tiếp số cao hơn). Các cô có thể kéo thanh trượt điều chỉnh trọng số AHP và bảng xếp hạng nhân sự tự động tính toán lại tức thì.

### 🎮 Phân hệ B: Giao diện Giáo viên, Học sinh & Chuyên viên tự rèn luyện (*Gamified Learning Studio Style*)
- **Phong cách thiết kế**: Hiện đại, trẻ trung, truyền cảm hứng như **Duolingo + Coursera + PIX.fr** (tông màu Indigo / Violetgradient, thẻ nhiệm vụ tương tác, thanh kinh nghiệm XP, huy hiệu số), giúp người học **không có cảm giác bị "kiểm tra hành chính" nặng nề**.
- **Điểm nhấn trải nghiệm**:
  1. **Đánh giá qua Tình huống Thực tế (Situational Judgment Test - SJT) & Sandbox thực hành**: Thay vì hỏi lý thuyết khô khan, đưa ra tình huống tương tác (như 6 câu tình huống A/B/C/D trong phiếu khảo sát của cô nhưng có hình ảnh/mô phỏng trực tiếp: xử lý email lừa đảo, viết câu lệnh Prompt cho Gemini/ChatGPT, thiết lập quyền riêng tư Google Drive).
  2. **Biểu đồ Radar Cá nhân 6 Miền (`CV 3456` & `TT 18/2026`)**: So sánh trực quan năng lực của bản thân với mức chuẩn của khối/ngành.
  3. **Gợi ý Lộ trình Học tập Cá nhân hóa (AI Micro-learning Path)**: Ngay sau khi làm bài test 5 phút, mô hình chỉ ra 2 kỹ năng đang thiếu hụt nhất và gợi ý các học phần ngắn 10–15 phút để nâng bậc từ `CB2` lên `TC1`, `TC2`, `NC1`.

---

## 2. Đánh giá 18 Chức năng Thực tế (Từ Mức 1: Bắt buộc/Cốt lõi đến Mức 3: Nâng cao/Đột phá)

Bảng dưới đây phân loại và đánh giá 18 chức năng thực tế để bạn đưa vào báo cáo đề tài và lộ trình phát triển sản phẩm:

| Mã CN | Tên chức năng | Phân hệ | Mức độ ưu tiên | Độ khó kỹ thuật | Giá trị thực tiễn đối với Nhà trường & Người học |
| :-: | :--- | :-: | :-: | :-: | :--- |
| **F01** | **Bộ khảo sát đa chuẩn (`CV 3456`, `TT 18/2026`, `Khung Chuyên viên CSGD ĐH`)** | Cả hai | **Mức 1: Rất cần thiết (Must-have)** | Thấp | Chuẩn hóa 100% theo văn bản Bộ GD&ĐT và chuẩn DigComp 2.2/3.0, thay thế hoàn toàn Google Forms rời rạc. |
| **F02** | **Engine chấm điểm có trọng số AHP (`AHP Weighted Scoring`)** | Phân hệ A & B | **Mức 1: Rất cần thiết (Must-have)** | Trung bình | Phản ánh đúng tầm quan trọng khác nhau của từng nhóm năng lực theo vị trí việc làm (kiểm định nhất quán $CR < 0,10$ theo thang Saaty 1–9; cấu trúc minh họa $CR = 0,0125$). |
| **F03** | **Dashboard Tổng hợp Năng lực Toàn trường & Theo Đơn vị** | Phân hệ A (Phòng ĐT/TCCB) | **Mức 1: Rất cần thiết (Must-have)** | Trung bình | Giúp lãnh đạo Phòng Đào tạo / TCCB nắm bắt bức tranh tổng thể chỉ trong 1 màn hình, phục vụ báo cáo tự đánh giá CSGD. |
| **F04** | **Bản đồ nhiệt (Heatmap) phát hiện khoảng trống năng lực (Skill Gap)** | Phân hệ A (Phòng ĐT/TCCB) | **Mức 1: Rất cần thiết (Must-have)** | Trung bình | Xác định chính xác đơn vị nào, nhóm thâm niên nào đang yếu ở miền năng lực nào để lập kế hoạch bồi dưỡng trúng đích. |
| **F05** | **Hồ sơ Năng lực Cá nhân & Biểu đồ Radar 6 Miền (`Digital Profile`)** | Phân hệ B (GV / HS / CV) | **Mức 1: Rất cần thiết (Must-have)** | Thấp | Giúp mỗi giáo viên, học sinh, chuyên viên tự nhìn thấy điểm mạnh/yếu của mình qua biểu đồ mạng nhện trực quan. |
| **F06** | **Phân loại tự động 4 Bậc năng lực bằng Học máy (`Softmax Classifier`)** | Cả hai | **Mức 1: Rất cần thiết (Must-have)** | Trung bình | Tự động xếp bậc (`Bậc 1..4` hoặc `CB1..NC1`), tích hợp kiểm toán rò rỉ nhãn (`detect_label_leakage`); hiệu năng chỉ được công bố trên nhãn tiêu chí độc lập khi có dữ liệu khảo sát thật. |
| **F07** | **Xuất báo cáo PDF / Excel chuẩn Kiểm định Chất lượng & Quy hoạch** | Phân hệ A (Phòng ĐT/TCCB) | **Mức 1: Rất cần thiết (Must-have)** | Thấp | Tiết kiệm 90% thời gian tổng hợp số liệu thủ công cho các cô ở Phòng Đào tạo / Khảo thí / TCCB. |
| **F08** | **Khuyến nghị lộ trình học tập cá nhân hóa (`AI Course Recommender`)** | Phân hệ B (GV / HS / CV) | **Mức 2: Cần thiết (Should-have)** | Trung bình | Kết nối kết quả đánh giá với hành động cải thiện: yếu chỉ báo nào thì hệ thống giao ngay học liệu vi mô (Micro-learning) của chỉ báo đó. |
| **F09** | **Phân cụm K-Means tự động gom nhóm lớp bồi dưỡng (`Cohort Clustering`)** | Phân hệ A (Phòng ĐT/TCCB) | **Mức 2: Cần thiết (Should-have)** | Trung bình | Tự động chia 1.200 cán bộ/giáo viên thành 4 lớp bồi dưỡng có trình độ đồng đều nhau (Cụm 1 $\rightarrow$ Cụm 4). |
| **F10** | **Bài test Tình huống Thực tế Tương tác (`Situational Judgment Test`)** | Phân hệ B (GV / HS / CV) | **Mức 2: Cần thiết (Should-have)** | Trung bình | Khắc phục nhược điểm "tự đánh giá chủ quan" của khảo sát truyền thống bằng các tình huống xử lý công việc thực tế. |
| **F11** | **Công cụ cấu hình Trọng số AHP Động theo từng Vị trí Việc làm** | Phân hệ A (Phòng ĐT/TCCB) | **Mức 2: Cần thiết (Should-have)** | Trung bình | Cho phép Hội đồng chuyên gia của trường nhập ma trận so sánh cặp Saaty 1–9 ngay trên web và kiểm tra tức thì chỉ số $CR < 0,10$. |
| **F12** | **Hệ thống Huy hiệu Số & Gamification (`XP, Streak, Digital Badges`)** | Phân hệ B (GV / HS / CV) | **Mức 2: Cần thiết (Should-have)** | Thấp | Tạo động lực hào hứng cho học sinh, sinh viên và giáo viên khi chinh phục từng chỉ báo từ `1.1.CB1a` đến `6.3.NC1b`. |
| **F13** | **Kho Học liệu Số & Prompt AI Mẫu dùng chung của Nhà trường** | Phân hệ B (GV / HS / CV) | **Mức 2: Cần thiết (Should-have)** | Thấp | Nơi giáo viên và chuyên viên chia sẻ các mẫu Prompt ChatGPT/Gemini, mẫu văn bản hành chính, bài giảng Canva/Quizizz hiệu quả. |
| **F14** | **Kiểm tra Thích ứng Thông minh trên ngân hàng câu hỏi (`Adaptive CAT/IRT`)** | Phân hệ B (GV / HS / CV) | **Mức 3: Vừa phải / Nâng cao (Nice-to-have)** | Cao | Giống nền tảng **PIX.fr**: Nếu trả lời đúng câu mức `TC1`, hệ thống tự động nâng lên câu mức `TC2`/`NC1`, rút ngắn 50% thời gian làm bài. |
| **F15** | **Chấm điểm Thực hành Prompt AI tự động (`AI Prompt Sandbox Grader`)** | Phân hệ B (GV / HS / CV) | **Mức 3: Vừa phải / Nâng cao (Nice-to-have)** | Cao | Đánh giá trực tiếp **Miền 6 (Ứng dụng AI)**: Người học gõ câu lệnh prompt để giải quyết 1 bài toán hành chính/dạy học, hệ thống chấm điểm độ rõ ràng, kiểm chứng và bảo mật dữ liệu. |
| **F16** | **Nộp Minh chứng Số & Xác thực Đánh giá 360 độ (`E-Portfolio Evidence`)** | Cả hai | **Mức 3: Vừa phải / Nâng cao (Nice-to-have)** | Trung bình | Chuyên viên/Giáo viên đính kèm link sản phẩm thực tế (bảng tổng hợp dữ liệu, bài giảng số) để Trưởng đơn vị xác nhận đạt bậc `NC1`. |
| **F17** | **Phân tích Xu hướng Tiến bộ Dọc theo Học kỳ/Năm học (`Longitudinal Tracking`)** | Phân hệ A (Phòng ĐT/TCCB) | **Mức 3: Vừa phải / Nâng cao (Nice-to-have)** | Trung bình | Theo dõi mức tăng trưởng năng lực số của từng khoa/phòng trước và sau khi tổ chức tập huấn chuyển đổi số. |
| **F18** | **Cấp Chứng chỉ / Hộ chiếu Năng lực số nội bộ có mã QR xác thực** | Cả hai | **Mức 3: Vừa phải / Nâng cao (Nice-to-have)** | Thấp | Xuất chứng nhận điện tử kèm mã QR tra cứu hồ sơ năng lực số đạt chuẩn Thông tư `02/2025` & `18/2026`. |
