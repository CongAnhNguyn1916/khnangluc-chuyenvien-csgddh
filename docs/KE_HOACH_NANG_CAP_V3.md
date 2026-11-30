# Kế hoạch nâng cấp toàn diện (v3)
## Hệ thống Đo lường, Cố vấn & Phát triển Năng lực Chuyên viên Hành chính tại CSGD ĐH

> **Phiên bản tài liệu:** 3.0 · **Ngày lập:** 30/11/2026  
> **Kế thừa:** Toàn bộ nền tảng khoa học đã kiểm chứng của `docs/KE_HOACH_NANG_CAP_V2.md` (chống rò rỉ nhãn, phân tách dữ liệu thật/tham chiếu/mô phỏng, Delphi 3 vòng, AHP Saaty 1–9 tổng hợp AIJ, IRT/CAT, dự báo tiêu chí độc lập có baseline & kiểm định hoán vị).  
> **Nguyên tắc số 1 (đã hiệu chỉnh từ v2):** *Mọi kết quả thực nghiệm và chỉ số báo cáo phải được sinh tự động từ pipeline.* Các ngưỡng, tham số và giả định nghiên cứu phải được khai báo tập trung tại `configs/quality_gates.yaml`, có nguồn hoặc lý do khoa học, được quản lý phiên bản và **không được thay đổi tùy tiện sau khi xem kết quả**.

---

## 1. Kiến trúc mục tiêu v3 (4 Tầng + Lớp Xuyên suốt)

```text
TẦNG 1 — NGƯỜI DÙNG
  Chuyên viên · Trưởng phòng · Tổ chức – Cán bộ · Chuyên gia · Quản trị

TẦNG 2 — SẢN PHẨM
  Đánh giá năng lực (CAT) · Lộ trình học tập 30-60-90 · AI Cố vấn pháp quy · Phân tích tổ chức

TẦNG 3 — KHOA HỌC & AI
  Job Task Analysis · Psychometrics (α/ω/EFA/CFA/DIF) · Delphi/AHP · IRT/MIRT/CAT · Criterion ML · RAG/Legal AI · Fairness/SHAP

TẦNG 4 — DỮ LIỆU
  PostgreSQL (+ pgvector) · Object Storage · Model Registry · Data Warehouse (3 hạng: real / reference / synthetic)

LỚP XUYÊN SUỐT
  Security · Privacy (n≥5 + suppression) · Legal Compliance (91/2025/QH15, 134/2025/QH15, 142/2026/NĐ-CP) · AI Governance · Audit · Monitoring · Human Oversight & Appeal
```

> **Nguyên tắc đạo đức cốt lõi:** Không biến hệ thống thành công cụ dự báo để xếp hạng hay kỷ luật con người. Hệ thống phục vụ **phát triển năng lực**, có căn cứ khoa học, có quyền phản hồi/khiếu nại và có con người chịu trách nhiệm cuối cùng.

---

## 2. Tám nhóm bổ sung trọng tâm từ đánh giá v2 → v3

### Nhóm 1 — Mô hình năng lực theo từng Vị trí Việc làm *(Ưu tiên rất cao)*
- **Vấn đề:** Một bộ trọng số AHP duy nhất đánh giá bất công với chuyên viên các phòng ban khác nhau.
- **Giải pháp v3 (`feat/job-analysis`, `configs/job_role_profiles.yaml`):**
  - Thực hiện *Job Task Analysis* cho 5 nhóm vị trí: **Phòng Đào tạo**, **Phòng Tổ chức – Cán bộ**, **Phòng Tài chính**, **Phòng Công nghệ thông tin**, **Phòng Hành chính tổng hợp**.
  - Tách **năng lực cốt lõi chung** và **năng lực chuyên biệt theo vị trí**; cấu hình bộ trọng số AHP riêng và chuẩn tối thiểu riêng cho từng chức danh.
  - **Quy định tách bạch khái niệm:** **AHP** xác định *mức độ quan trọng* của nhóm năng lực đối với vị trí việc làm ($w_k$, $\sum w_k = 1$); **IRT** xác định *mức năng lực ước lượng* ($\hat{\theta}_k \pm SE_k$) từ phản hồi bài đánh giá. Hai đại lượng này chỉ được kết hợp theo công thức tường minh sau khi chuẩn hóa thang đo để tránh tính trùng hoặc bóp méo kết quả.

### Nhóm 2 — Kiểm định Tâm trắc học chuyên sâu *(Ưu tiên rất cao)*
- **Bổ sung vào `feat/measurement-design` & `feat/psychometrics-v2`:**
  1. **Kiểm tra DIF (Differential Item Functioning):** Kiểm tra thiên lệch câu hỏi theo *nhóm vị trí việc làm*, *loại trường*, *kinh nghiệm công tác*, và *giới tính* (khi có cơ sở khoa học).
  2. **Chuẩn hóa phương pháp đặt ngưỡng (Standard Setting):** Áp dụng **Angoff Method** hoặc **Bookmark Method** (*criterion-referenced*) để xác định ranh giới các bậc năng lực; cấm đặt ngưỡng cảm tính (60/70/80).
  3. **Kiểm định ngoài mẫu (Out-of-sample / External Validation):** Dùng tập kiểm định độc lập từ các trường không tham gia huấn luyện hoặc dữ liệu thu ở đợt sau.
  4. **Power Analysis:** Trước khi chốt $N=400\text{–}600$, chạy mô phỏng công suất thống kê dựa trên số câu hỏi, số nhân tố, hệ số tải kỳ vọng, tỷ lệ thiếu và số nhóm so sánh.

### Nhóm 3 — CAT cho bài toán 5 nhóm năng lực *(Ưu tiên rất cao)*
- **Vấn đề:** CAT 1 chiều (2PL) mới thử nghiệm rút ngắn 30 câu đơn lẻ, chưa chứng minh đảm bảo cân bằng 5 nhóm năng lực trong giới hạn 15 phút.
- **Giải pháp v3 (`feat/mirt-cat`, `src/irt.py`):**
  - Thiết kế **CAT phân tầng theo 5 miền năng lực** (`MultiDomainCATSession`): ngân hàng câu hỏi gắn nhãn miền, quy định **số câu tối thiểu cho từng miền**, kiểm soát tần suất xuất hiện câu hỏi (*exposure control*) và tổng thời lượng $\le 15$ phút.
  - Triển khai song song phương án **Multidimensional IRT (MIRT)** và **CAT phân tầng 5 miền**, so sánh thực nghiệm trên dữ liệu pilot trước khi chọn kiến trúc chính thức.

### Nhóm 4 — Quản trị Pháp lý và Rủi ro AI *(Ưu tiên đặc biệt cao)*
- **Cơ sở pháp luật Việt Nam có hiệu lực năm 2026 (`feat/legal-ai-governance`, `docs/LEGAL_AI_GOVERNANCE.md`):**
  - **Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15** (hiệu lực từ `01/01/2026`).
  - **Luật Trí tuệ nhân tạo số 134/2025/QH15** (hiệu lực từ `01/03/2026`) và **Nghị định 142/2026/NĐ-CP** hướng dẫn thi hành.
- **Sản phẩm bắt buộc:** Ma trận đối chiếu pháp luật; Hồ sơ đánh giá mức độ rủi ro AI theo từng chức năng (đánh giá năng lực, gợi ý khóa học, dự báo tiêu chí, AI tư vấn quy định, dashboard); Quy trình giám sát con người (*human-in-the-loop*); Quy trình Đánh giá tác động xử lý dữ liệu cá nhân (DPIA) & kiểm tra chuyển dữ liệu xuyên biên giới (nếu dùng LLM API ngoài nước).

### Nhóm 5 — Bảo mật & Quyền riêng tư chuyên sâu *(Ưu tiên rất cao)*
- **Bổ sung vào `feat/privacy-engineering`:**
  - MFA cho quản trị và chuyên gia; phân quyền theo trường/đơn vị/vai trò; kiểm thử chống **IDOR/BOLA** trên mọi endpoint.
  - Mã hóa in-transit & at-rest; quản lý khóa/bí mật; quét mã độc tệp minh chứng tải lên; giới hạn tần suất truy vấn dashboard; sao lưu & kiểm thử khôi phục định kỳ; chính sách lưu trữ & tự động xóa khi hết hạn.
  - **Chống suy ngược danh tính nâng cao:** Ngoài ngưỡng $n \ge 5$, áp dụng **cell suppression**, **complementary suppression**, giới hạn truy vấn lọc chéo nhiều chiều (phòng ban $\times$ giới $\times$ chức danh $\times$ thời gian), và cân nhắc *differential privacy* khi công bố thống kê.

### Nhóm 6 — Quản lý Vòng đời Tri thức Pháp quy cho RAG *(Ưu tiên cao)*
- **Bổ sung vào `feat/rag-security` (Legal Knowledge Management System):**
  - Mỗi văn bản lưu đủ siêu dữ liệu: `doc_id`, cơ quan ban hành, ngày ban hành, ngày có hiệu lực, ngày hết hiệu lực, văn bản sửa đổi/bổ sung, trạng thái hiệu lực (`active` / `amended` / `repealed`), nguồn chính thức, phiên bản và SHA-256 checksum.
  - Bộ kiểm thử bảo mật RAG: chống *prompt injection*, chống trích dẫn văn bản hết hiệu lực, chống bịa đặt văn bản, chống rò rỉ ngữ cảnh chéo giữa các phiên và **bắt buộc từ chối trả lời** khi thiếu nguồn căn cứ.

### Nhóm 7 — Vận hành Hệ thống & Quản trị sau Triển khai *(Ưu tiên cao)*
- **Bổ sung vào `feat/production-ops`:**
  - Monitoring & Observability (log, metrics, tracing), CI/CD đa môi trường (test / staging / production), Load Testing đa trường, Disaster Recovery (RPO/RTO), Model Registry + Rollback, Cost Monitoring (LLM/compute/storage).
  - **Cơ chế ngắt khẩn cấp (AI Kill-Switch):** Cho phép vô hiệu hóa tức thời chatbot RAG hoặc mô-đun dự báo ML khi phát hiện lỗi nghiêm trọng hoặc sai lệch hệ thống.

### Nhóm 8 — Cơ chế Khiếu nại & Đánh giá Hiệu quả Thực tế *(Ưu tiên cao)*
- **Bổ sung vào `feat/human-review` & `feat/impact-evaluation`:**
  - **Quy trình khiếu nại:** Người dùng được xem giải thích lý do hình thành điểm, yêu cầu đính chính dữ liệu, gửi khiếu nại + minh chứng mới; hội đồng/người có chuyên môn rà soát, chấm lại và lưu vết lịch sử điều chỉnh.
  - **Đo lường tác động thực tế:** Thiết kế đánh giá *trước bồi dưỡng → ngay sau bồi dưỡng → sau 3–6 tháng vận dụng* và đối chiếu với đánh giá công việc độc lập (không chỉ dựa vào điểm hài lòng).

---

## 3. Hiệu chỉnh đặc tả Cổng Chất lượng CI (v2 → v3)

1. **Sửa nguyên tắc số liệu:** Thay *"không con số nào được gõ tay"* bằng quy tắc: kết quả thực nghiệm sinh tự động 100% từ pipeline; mọi ngưỡng thiết kế phải khai báo có nguồn/lý do khoa học trong `configs/quality_gates.yaml`.
2. **Siết chặt Cổng G1 (Leakage Audit):** Yêu cầu **`PASS`** (hoặc `EXCEPTION_APPROVED` có phê duyệt và lý do ghi nhận), không chấp nhận `verdict != FAIL` vì có thể để lọt trạng thái `INCONCLUSIVE`.
3. **Chỉnh Cổng G5 (Model & Permutation Test):** Không ép mọi mô hình phải đạt $p < 0,05$; bắt buộc báo cáo đầy đủ $p$-value thực, cỡ ảnh hưởng (*effect size*), khoảng tin cậy và **báo cáo trung thực cả kết quả âm/không vượt baseline**.

---

## 4. Lộ trình 5 Giai đoạn & Nhánh Triển khai v3

| Giai đoạn | Trọng tâm | Nhánh liên quan | Tiêu chí nghiệm thu chính |
|---|---|---|---|
| **Giai đoạn 1 — Nền tảng khoa học & pháp lý** | Đối tượng, vị trí việc làm, khung chuẩn, chính sách dữ liệu, hồ sơ pháp lý AI | `feat/job-analysis`, `feat/data-governance`, `feat/legal-ai-governance`, `feat/leakage-guard` | 100% Data Card hợp lệ; ma trận pháp luật 91/2025 & 134/2025; từ điển 5 vị trí việc làm |
| **Giai đoạn 2 — Xây dựng công cụ đo** | Delphi 3 vòng, AHP theo vị trí, Angoff/Bookmark, pilot, EFA/CFA, DIF, power analysis | `feat/delphi-ahp-v2`, `feat/measurement-design`, `feat/psychometrics-v2` | CVI/IQR đạt; CR từng chuyên gia $<0,10$; DIF & invariance đạt ngưỡng |
| **Giai đoạn 3 — MVP phần mềm** | Backend API, UI 2 phân hệ, đánh giá, kết quả, lộ trình học, khiếu nại & bảo mật | `feat/web-api`, `feat/web-ui`, `feat/privacy-engineering`, `feat/human-review` | Chống IDOR, $n\ge 5$ + suppression, luồng khiếu nại hoạt động |
| **Giai đoạn 4 — AI & phân tích nâng cao** | MIRT/CAT 5 miền, RAG pháp quy có quản lý hiệu lực, Criterion ML, Dashboard | `feat/mirt-cat`, `feat/rag-security`, `feat/criterion-ml`, `feat/analytics-dashboard` | CAT cân bằng 5 miền $\le 15$ phút; RAG từ chối đúng khi thiếu nguồn |
| **Giai đoạn 5 — Đánh giá & triển khai** | Kiểm định ngoài mẫu, load test, pentest, đo tác động bồi dưỡng, vận hành | `feat/production-ops`, `feat/impact-evaluation`, `docs/paper-repro` | Có AI kill-switch, DR/RPO/RTO, tái lập toàn bộ bằng 1 lệnh |

---

## 5. Tham chiếu Mã nguồn mở & Chính sách Giấy phép (Open-Source References)

| Dự án tham chiếu | Phần học hỏi / tích hợp | Giấy phép | Nguyên tắc áp dụng |
|---|---|---|---|
| **HRPulsar** (`github.com/HRPulsar/hrpulsar`) | Kiến trúc SaaS quản lý năng lực phân cấp, Sidebar 4 phân hệ, IDP | `AGPL-3.0` | **Chỉ học bố cục UI/UX & luồng nghiệp vụ**, tự viết mã nguồn sạch (không copy code AGPL) |
| **Skima** (`github.com/henfrydls/Skima`) | Skills Matrix, Heatmap, biểu đồ khoảng cách năng lực | `MIT` | Học thiết kế bảng khoảng cách & tiến bộ theo thời gian |
| **CaSS** (`github.com/cassproject/CASS`) | Mô hình dữ liệu khung năng lực, chỉ báo, minh chứng | `Apache-2.0` | Tham khảo cấu trúc cây khung năng lực 5 nhóm – 21 chỉ báo |
| **catsim** (`github.com/douglasrizzo/catsim`) | Thuật toán CAT chọn câu hỏi & điều kiện dừng | `BSD-3-Clause` | Đối chiếu chuẩn hóa mô-đun `src/irt.py` |
| **ViLeXa** (`github.com/trtkiet/ViLeXa`) | Hybrid RAG pháp quy tiếng Việt, trích dẫn điều khoản | `MIT` | Tham khảo kiến trúc cho nhánh `feat/ai-advisor-rag` |
| **AHPy** (`github.com/PhilipGriffith/AHPy`) | Thuật toán AHP chuẩn Python | `MIT` | Tham khảo kiểm thử đối chiếu với `src/ahp.py` |
