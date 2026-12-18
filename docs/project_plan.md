# KẾ HOẠCH DỰ ÁN & LỘ TRÌNH TRIỂN KHAI (PROJECT PLAN)

> **Dự án:** Xây dựng Khung năng lực cho Chuyên viên Hành chính tại CSGD ĐH & Khung năng lực số  
> **Repository:** https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh

| Giai đoạn | Hạng mục công việc | Đầu ra bàn giao (Deliverables) | Trạng thái |
| :-: | :--- | :--- | :-: |
| **Pha 1** | **Tổng quan tài liệu & Thu thập Dữ liệu Tham chiếu** | 24 tài liệu tham khảo chính thức (đã loại bản trùng và tài liệu ngoài đề tài, lưu PDF ngoài repo; xem `docs/REFERENCES.md`); 21 chỉ báo Chuyên viên ĐH (+ Phụ lục 265 mã CV 3456); 10 mẫu phiếu khảo sát cốt lõi; các bộ dữ liệu tham chiếu & tập Synthetic Demo (`N=1.200`, `N=1.500`). | ✅ Hoàn thành |
| **Pha 2** | **Kiểm định Tâm trắc học & Trọng số AHP** | `src/psychometrics.py`, `src/ahp.py`; kiểm định Cronbach's $\alpha$, CITC (đối chứng trên tập chấp nhận AI sinh viên ĐH VN `N=789`) và ma trận AHP thang Saaty 1–9 ($CR = 0,0125 < 0,10$, bản mẫu chờ chuyên gia Delphi thật). | ✅ Hoàn thành |
| **Pha 3** | **Huấn luyện Mô hình Học máy & AI Cố vấn (Demo)** | `src/clustering.py` (K-Means $K=4$), `src/classifier.py` (Softmax kèm `detect_label_leakage()` để cảnh báo rò rỉ nhãn trên tập demo), `src/advisor.py`, `models/trained_competency_model.json`. | ✅ Hoàn thành |
| **Pha 4** | **Kiểm thử & Đánh giá Tự động** | `scripts/verify_schema.py`, `scripts/evaluate_all.py`, `tests/` (Unit tests), `report/evaluation_report.md`. | ✅ Hoàn thành |
| **Pha 5** | **Ứng dụng Web 2 Phân hệ & Báo cáo Trực quan** | `app/server.py` (API + Web), `web_prototype/portal_home.html`, `web_prototype/admin.html`, `web_prototype/learner.html` (Radar SVG, Heatmap, AI Cố vấn từng Cán bộ & Tự học GV/HS), `docs/BAO_CAO_TOAN_DIEN_VA_SO_DO_TRUC_QUAN_AI_CO_VAN.md`. | ✅ Hoàn thành |
