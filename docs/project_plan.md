# KẾ HOẠCH DỰ ÁN & LỘ TRÌNH TRIỂN KHAI (PROJECT PLAN)

> **Dự án:** Xây dựng Khung năng lực cho Chuyên viên Hành chính tại CSGD ĐH & Khung năng lực số  
> **Repository:** https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh

| Giai đoạn | Hạng mục công việc | Đầu ra bàn giao (Deliverables) | Trạng thái |
| :-: | :--- | :--- | :-: |
| **Pha 1** | **Tổng quan tài liệu & Thu thập Dữ liệu** | 28 tài liệu PDF chuẩn; 265 mã chỉ báo CV 3456; 10 mẫu phiếu khảo sát cốt lõi; 88.000+ mẫu dữ liệu (gồm 32.672 mẫu Việt Nam). | ✅ Hoàn thành |
| **Pha 2** | **Kiểm định Tâm trắc học & Trọng số AHP** | `src/psychometrics.py`, `src/ahp.py`; kiểm định Cronbach's $\alpha \ge 0,83$, CITC $> 0,67$ và tỷ số nhất quán AHP $CR = 0,0012 < 0,10$. | ✅ Hoàn thành |
| **Pha 3** | **Huấn luyện Mô hình Học máy & AI Cố vấn** | `src/clustering.py` (K-Means $K=4$), `src/classifier.py` (Softmax 5-Fold CV đạt `94,33%`), `src/advisor.py`, `models/trained_competency_model.json`. | ✅ Hoàn thành |
| **Pha 4** | **Kiểm thử & Đánh giá Tự động** | `scripts/verify_schema.py`, `scripts/evaluate_all.py`, `tests/` (Unit tests), `report/evaluation_report.md`. | ✅ Hoàn thành |
| **Pha 5** | **Ứng dụng Web 2 Phân hệ & Báo cáo Trực quan** | `app/server.py` (API + Web), `web_prototype/index.html` (Radar SVG, Heatmap, AI Cố vấn từng Cán bộ & Tự học GV/HS), `docs/BAO_CAO_TOAN_DIEN_VA_SO_DO_TRUC_QUAN_AI_CO_VAN.md`. | ✅ Hoàn thành |
