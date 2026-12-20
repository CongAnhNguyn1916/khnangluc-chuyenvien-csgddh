# Xây dựng Khung năng lực cho Chuyên viên Hành chính tại Cơ sở Giáo dục Đại học

Hệ thống đánh giá, phân tích và hỗ trợ phát triển năng lực dành cho chuyên viên hành chính tại cơ sở giáo dục đại học (CSGD ĐH), kèm phần mở rộng khung năng lực số cho giáo viên và sinh viên/học sinh theo Công văn 3456/BGDĐT-GDPT và Thông tư 18/2026/TT-BGDĐT.

Nguyên tắc thiết kế cốt lõi của hệ thống là **hỗ trợ tự đánh giá, lập kế hoạch bồi dưỡng cá nhân và tổng hợp nhu cầu đào tạo theo đơn vị** — không sử dụng điểm dự báo hay mô hình AI làm công cụ xếp loại kỷ luật hoặc thay thế quyết định quản trị của con người.

---

## 1. Bài toán và mục tiêu

Trong thực tế quản trị nhân sự hành chính tại các trường đại học, việc đánh giá năng lực thường gặp ba vướng mắc chính:

1. **Chấm cào bằng giữa các phòng ban**: Chuyên viên Phòng Đào tạo, Tổ chức – Cán bộ, Tài chính – Kế toán, Công nghệ thông tin và Hành chính – Tổng hợp có yêu cầu nghiệp vụ khác nhau; dùng chung một bộ trọng số dễ đánh giá sai năng lực thực chất.
2. **Đánh giá rời rạc qua biểu mẫu tĩnh**: Khảo sát bằng Google Forms không liên kết được kết quả giữa các học kỳ hoặc từng tháng, khiến cả chuyên viên lẫn lãnh đạo đơn vị khó nhìn ra xu hướng tiến bộ hay suy giảm.
3. **Thiếu phản hồi hành động và cơ chế bảo vệ người được đánh giá**: Kết quả dừng ở một con số tổng hợp mà không chỉ rõ miền năng lực đang hụt, lộ trình bồi dưỡng tương ứng, quy trình khiếu nại khi có sai lệch, hay bảo vệ quyền riêng tư khi thống kê theo nhóm nhỏ.

Dự án giải quyết bài toán này bằng cách kết hợp **khung năng lực phân tầng theo vị trí việc làm**, **bộ công cụ đo lường tâm trắc học/AHP/IRT**, và **ứng dụng Web/Desktop hai phân hệ tách biệt** có kiểm chứng toàn vẹn dữ liệu.

---

## 2. Khung năng lực và cấu hình theo vị trí việc làm

### Khung năng lực chính (5 nhóm, 21 chỉ báo)

Khung năng lực chuyên viên hành chính CSGD ĐH gồm 5 nhóm cốt lõi:

| Mã nhóm | Nhóm năng lực | Số chỉ báo | Nội dung trọng tâm |
| :--- | :--- | :---: | :--- |
| `GRP1` | Kiến thức & Nghiệp vụ hành chính ĐH | 4 | Pháp luật GDĐH (Luật 125/2025/QH15), quy chế nội bộ, văn thư lưu trữ, tham mưu tổng hợp |
| `GRP2` | Kỹ năng thực thi & Quản trị văn phòng | 4 | Vận hành E-Office, giao tiếp hành chính, phối hợp liên phòng/khoa, quản trị chất lượng ISO |
| `GRP3` | Năng lực số & Ứng dụng AI (DigComp 3.0) | 6 | Khai thác CSDL ĐH, cộng tác số, tạo học liệu/báo cáo, an toàn dữ liệu, xử lý sự cố, ứng dụng AI có trách nhiệm |
| `GRP4` | Năng lực bổ trợ & Hội nhập | 4 | Tư duy phản biện, thích ứng chuyển đổi số, ngoại ngữ/quốc tế hóa, tự học liên tục |
| `GRP5` | Phẩm chất & Đạo đức công vụ | 3 | Liêm chính và bảo mật nội bộ, thái độ phục vụ người học/giảng viên, kỷ luật và trách nhiệm giải trình |

### Trọng số riêng cho 5 nhóm vị trí việc làm (`configs/job_role_profiles.yaml`)

Hệ thống tách bạch **trọng số AHP** (mức độ quan trọng của từng miền đối với vị trí công việc, $\sum w_k = 1$) và **điểm năng lực cá nhân** (ước lượng qua thang đo / IRT kèm sai số chuẩn `SE`):

| Vị trí việc làm | Trọng tâm nghiệp vụ | Điểm nhấn trọng số AHP | Chuẩn mục tiêu cao nhất (thang 5) |
| :--- | :--- | :--- | :--- |
| Phòng Đào tạo | Hồ sơ đào tạo, quy chế học vụ, dữ liệu sinh viên | Nghiệp vụ `0.28`, Thực thi `0.27`, Số & AI `0.23` | `GRP1 = 4.0`, `GRP5 = 4.0` |
| Phòng Tổ chức – Cán bộ | Nhân sự, hồ sơ viên chức, chế độ chính sách | Nghiệp vụ `0.30`, Thực thi `0.25`, Đạo đức `0.15` | `GRP5 = 4.2`, `GRP1 = 4.0` |
| Phòng Tài chính – Kế toán | Tài chính công, dự toán ngân sách, kiểm soát chi | Thực thi `0.29`, Nghiệp vụ `0.27`, Đạo đức `0.15` | `GRP5 = 4.3`, `GRP1/GRP2 = 4.0` |
| Phòng Công nghệ thông tin | Quản trị hệ thống, hạ tầng số, an toàn thông tin | Số & AI `0.38`, Thực thi `0.25` | `GRP3 = 4.3`, `GRP5 = 4.0` |
| Phòng Hành chính – Tổng hợp | Văn thư lưu trữ, điều phối hành chính, tổng hợp | Thực thi `0.30`, Nghiệp vụ `0.24`, Số & AI `0.20` | `GRP2 = 4.0`, `GRP5 = 4.0` |

### Phần mở rộng tham khảo (Cổng Giáo viên & Học sinh/Sinh viên)

Ngoài đối tượng chuyên viên hành chính đại học, cổng tự đánh giá (`/hocvien`) hỗ trợ đối sánh và tự phản ánh theo **6 miền năng lực số** (`265` mã chỉ báo từ `CV 3456/BGDĐT-GDPT` và `6` tình huống hành vi mức A–D của `TT 18/2026/TT-BGDĐT`). Phần này được tách làm phụ lục mở rộng, không trộn số liệu vào khung chuyên viên hành chính.

---

## 3. Đặc tả Tác nhân (Actors) và Ca sử dụng (Use Cases)

Hệ thống tách làm hai cổng đăng nhập độc lập với hai cơ sở dữ liệu riêng biệt:

```mermaid
flowchart LR
    Admin["Cán bộ Quản trị (Phòng Đào tạo / TCCB)"] -->|"/admin (admin_session)"| API["Web Server & REST API (app/server.py)"]
    Learner["Chuyên viên / Giáo viên / Sinh viên"] -->|"/hocvien (learner_session)"| API
    API --> AdminDB[("storage/admin_portal.db")]
    API --> LearnerDB[("storage/learner_portal.db")]
    API --> Engine["Phân tích, Tâm trắc học & AI Cố vấn (src/)"]
```

### Danh mục Ca sử dụng (Use Cases)

#### Cổng Quản trị & Quy hoạch Năng lực (Phòng Đào tạo / Tổ chức – Cán bộ)

| Mã UC | Tên ca sử dụng | Tác nhân | Luồng xử lý chính & Đầu ra |
| :--- | :--- | :--- | :--- |
| `UC-01` | Đăng nhập cổng quản trị | Quản trị viên | Xác thực tài khoản quản trị qua `POST /api/admin/login`, cấp cookie phiên `admin_session` độc lập trên `admin_portal.db`. |
| `UC-02` | Cấp phát và quản lý tài khoản | Quản trị viên | Tạo, xem và quản lý danh sách tài khoản cấp cho chuyên viên/giáo viên/học viên qua `GET/POST /api/admin/accounts`. |
| `UC-03` | Xem thống kê tổng hợp đơn vị | Quản trị viên | Truy vấn `GET /api/admin/analytics` để xem phân bố điểm theo phòng ban và nhóm vị trí; tự động ẩn hoặc gộp nhóm khi cỡ mẫu $n < 5$ để chống suy ngược danh tính cá nhân. |
| `UC-04` | Chẩn đoán hồ sơ & lộ trình 30-60-90 ngày | Quản trị viên | Gửi điểm 5 nhóm năng lực và vị trí việc làm qua `POST /api/predict` để xác định khoảng trống so với chuẩn mục tiêu và nhận kế hoạch bồi dưỡng 30-60-90 ngày. |
| `UC-05` | Xử lý khiếu nại & yêu cầu đánh giá lại | Quản trị viên | Tiếp nhận và cập nhật trạng thái xử lý yêu cầu phúc khảo hoặc minh chứng bổ sung của người dùng qua `POST /api/admin/appeals`. |
| `UC-06` | Sao lưu trực tuyến cơ sở dữ liệu | Quản trị viên | Kích hoạt `POST /api/admin/backup` để tạo bản sao lưu nhất quán qua `sqlite3.Connection.backup()` kèm mã kiểm tra `SHA-256`. |

#### Cổng Đánh giá & Phát triển Năng lực Cá nhân (Chuyên viên, Giáo viên, Học sinh/Sinh viên)

| Mã UC | Tên ca sử dụng | Tác nhân | Luồng xử lý chính & Đầu ra |
| :--- | :--- | :--- | :--- |
| `UC-07` | Đăng ký & đăng nhập cá nhân | Người học / Chuyên viên | Đăng ký hoặc đăng nhập qua `/api/learner/register` và `/api/learner/login`, cấp phiên riêng `learner_session` lưu tại `learner_portal.db`. |
| `UC-08` | Tự đánh giá theo Học kỳ hoặc Tháng | Người học / Chuyên viên | Chọn chu kỳ **Học kỳ** (`semester`) hoặc **Tháng** (`month`), nhập điểm/tình huống và lưu qua `POST /api/learner/assessments`; hệ thống tự ký `HMAC-SHA256` cho bản ghi. |
| `UC-09` | Theo dõi biểu đồ năng lực đa chiều | Người học / Chuyên viên | Xem Biểu đồ Radar tổng quan, Biểu đồ miền 6 nhóm và Biểu đồ đường xu hướng 1 đường; lọc lịch sử theo `Tất cả / Học kỳ / Tháng` qua `GET /api/learner/assessments?period_type=...`. |
| `UC-10` | Nhận cố vấn học tập theo phong cách thầy/cô | Người học / Chuyên viên | Engine `advise_semester_trend()` phân tích độ dốc giữa các kỳ/tháng gần nhất: nếu đi lên thì khích lệ duy trì, nếu đi xuống thì nhắc nhở điểm hụt và đề xuất hành động cụ thể theo vai trò. |
| `UC-11` | Kiểm chứng toàn vẹn dữ liệu cá nhân | Người học / Chuyên viên | Hệ thống kiểm tra chữ ký `HMAC-SHA256` của từng bản ghi lưu trữ và hiển thị trạng thái toàn vẹn (`vault_integrity`) ngay trên bảng lịch sử cá nhân. |
| `UC-12` | Lập kế hoạch học tập cá nhân 30–60–90 ngày (IDP) | Người học / Chuyên viên | Sinh 3–6 nhiệm vụ vi mô theo khoảng trống năng lực và điểm SJT qua `POST /api/learner/learning-plan/generate`, cập nhật tiến độ kèm minh chứng `http(s)` (chặn IDOR/BOLA `403`). |
| `UC-13` | Kiểm tra tình huống thực tế SJT (12 câu) | Người học / Chuyên viên | Làm 12 tình huống `GRP1`–`GRP5` qua `GET /api/learner/sjt` và chấm điểm + giải thích theo nhóm qua `POST /api/learner/sjt/submit`. |
| `UC-14` | Duyệt minh chứng & phản hồi học tập | Quản trị viên | Xem toàn bộ kế hoạch học tập và duyệt (`approved` / `needs_revision`) kèm ghi chú qua `GET /api/admin/learning-plans` và `POST /api/admin/learning-plans/review`. |

---

## 4. Kiến trúc hệ thống và an toàn dữ liệu

```mermaid
flowchart TB
    UI["Tầng Giao diện: Web Portal (portal_home.html, admin.html, learner.html) / PWA / Desktop App"]
    API["Tầng Ứng dụng: HTTP Server & REST API (app/server.py, app/desktop_app.py)"]
    Core["Tầng Phân tích & AI: Psychometrics, Delphi, AHP, IRT/CAT, Criterion, Advisor, RAG Legal (src/)"]
    Vault["Tầng Lưu trữ An toàn: admin_portal.db + learner_portal.db + .vault_key + backups/"]

    UI --> API
    API --> Core
    API --> Vault
```

Các biện pháp an toàn dữ liệu và quản trị AI đã triển khai trong mã nguồn:

- **Tách kho dữ liệu & quyền tệp**: Hai cổng `/admin` và `/hocvien` dùng hai tệp SQLite riêng (`storage/admin_portal.db` và `storage/learner_portal.db`); thư mục `storage/` đặt quyền `0o700`, các tệp `.db` và khóa bí mật `storage/.vault_key` đặt quyền `0o600`.
- **Toàn vẹn bản ghi đánh giá (`HMAC-SHA256`)**: Mỗi bản ghi đánh giá được ký bằng `_sign_assessment()` trong `app/auth_store.py`. Khi đọc lại, `verify_learner_vault_integrity()` đối chiếu chữ ký để phát hiện can thiệp trái phép trực tiếp vào CSDL.
- **Độ bền ghi & sao lưu trực tuyến**: Bật `PRAGMA journal_mode = WAL`, `PRAGMA synchronous = FULL`, `PRAGMA foreign_keys = ON`; hỗ trợ sao lưu nhất quán khi đang vận hành kèm `SHA-256`.
- **Bảo vệ quyền riêng tư nhóm nhỏ ($n \ge 5$)**: Áp dụng suppression cho đơn vị có ít hơn 5 phản hồi trong thống kê tổng hợp (`src/fairness.py`, `/api/admin/analytics`).
- **Quản trị pháp lý & AI**: Tài liệu đối chiếu rủi ro AI và tuân thủ pháp luật hiện hành (Luật 91/2025/QH15, Luật 134/2025/QH15, Nghị định 142/2026/NĐ-CP) đặt tại [`docs/LEGAL_AI_GOVERNANCE.md`](docs/LEGAL_AI_GOVERNANCE.md).

---

## 5. Các mô-đun phân tích và danh sách API chính

### Mô-đun tính toán & AI (`src/`)

| Tệp mã nguồn | Vai trò chính |
| :--- | :--- |
| `src/psychometrics.py` | Tính Cronbach's Alpha, McDonald's Omega ($\omega$), CITC và Alpha-if-deleted |
| `src/delphi.py` | Tổng hợp Delphi nhiều vòng (IQR, % đồng thuận, Kendall's $W$), CVI và Aiken's $V$ |
| `src/ahp.py` | Kiểm định hợp lệ ma trận Saaty 1–9, tính trọng số Eigenvector, chỉ số nhất quán CR và tổng hợp nhóm AIJ kèm bootstrap |
| `src/irt.py` | Mô hình IRT 2PL, ước lượng năng lực EAP kèm `SE` và mô phỏng đánh giá thích ứng CAT (bao gồm phủ đủ 5 miền) |
| `src/criterion.py` | Dự báo tiêu chí bằng Ridge Regression đối chứng với Dummy baseline và kiểm định hoán vị ($p$-value) |
| `src/neural_mlp.py` | Mạng nơ-ron đa tầng (MLP) thuần Python/NumPy đối chứng cross-validation trên dữ liệu tiêu chí |
| `src/clustering.py` | Phân cụm K-Means 4 nhóm trình độ phục vụ chia lớp bồi dưỡng |
| `src/classifier.py` | Bộ phân loại Softmax và hàm `detect_label_leakage()` tự động phát hiện rò rỉ nhãn |
| `src/advisor.py` | Engine AI cố vấn khoảng trống năng lực, lộ trình 30-60-90 ngày và nhận xét xu hướng `advise_semester_trend()` |
| `src/eda_and_power.py` | Thống kê mô tả EDA, kiểm tra khuyết dữ liệu, ước lượng cỡ mẫu bằng mô phỏng Monte Carlo Power Analysis |
| `src/fairness.py` | Kiểm tra thiên lệch câu hỏi theo nhóm (DIF) và ẩn danh/gộp nhóm nhỏ (`suppression`) |
| `src/rag_legal.py` | Cơ sở tri thức văn bản pháp quy có kiểm tra trạng thái hiệu lực và từ chối trả lời khi thiếu căn cứ |
| `src/semantic_crosswalk.py` | Đối chuẩn truy hồi văn bản/chỉ báo giữa BM25 baseline và Char-Ngram TF-IDF Cosine (`MRR@5`, `Recall@5`) |
| `src/sjt.py` | Ngân hàng 12 câu kiểm tra tình huống thực tế (`GRP1`–`GRP5`), chấm điểm độc lập kèm giải thích |
| `src/learning_plan.py` | Bộ sinh lộ trình học tập cá nhân 30–60–90 ngày và tổng hợp `%` tiến độ |
| `src/train_competency_framework.py` | Pipeline chạy tổng hợp kiểm chứng, huấn luyện demo và phát hiện rò rỉ nhãn |

### API chính của máy chủ (`app/server.py`)

| Nhóm endpoint | Phương thức | Mô tả |
| :--- | :--- | :--- |
| `/healthz` | `GET` | Kiểm tra trạng thái máy chủ và các phiên bản migration CSDL |
| `/`, `/admin`, `/hocvien` | `GET` | Phục vụ trang chọn cổng, Cổng Quản trị & Quy hoạch Năng lực và Cổng Đánh giá & Phát triển Năng lực Cá nhân |
| `/api/model`, `/api/roles` | `GET` | Trả về tham số khung mô hình demo và cấu hình 5 nhóm vị trí việc làm |
| `/api/predict` | `POST` | Tính bậc năng lực, khoảng trống theo vị trí và khuyến nghị 30-60-90 ngày |
| `/api/admin/login`, `/api/admin/logout`, `/api/admin/me` | `POST`, `GET` | Xác thực và quản lý phiên riêng của quản trị viên |
| `/api/admin/accounts`, `/api/admin/appeals` | `GET`, `POST` | Quản lý tài khoản cấp phát và xử lý khiếu nại đánh giá |
| `/api/admin/analytics` | `GET` | Số liệu tổng hợp theo đơn vị, thâm niên (`by_tenure`) và cấp bậc (`by_oecd_tier`) áp dụng ngưỡng ẩn danh $n \ge 5$ |
| `/api/admin/learning-plans`, `/api/admin/learning-plans/review` | `GET`, `POST` | Danh sách và duyệt minh chứng lộ trình học tập cá nhân |
| `/api/admin/backup` | `POST` | Tạo bản sao lưu trực tuyến CSDL SQLite kèm `SHA-256` (chỉ Admin) |
| `/api/learner/register`, `/api/learner/login`, `/api/learner/logout`, `/api/learner/me` | `POST`, `GET` | Đăng ký, đăng nhập và quản lý phiên của người học/chuyên viên |
| `/api/learner/assessments` | `GET`, `POST` | Lưu mới hoặc truy vấn lịch sử đánh giá theo `?period_type=semester\|month`, kèm `trend_advice` và `vault_integrity` |
| `/api/learner/learning-plan`, `/api/learner/learning-plan/generate`, `/api/learner/learning-plan/update` | `GET`, `POST` | Quản lý lộ trình học tập cá nhân 30–60–90 ngày có chữ ký `HMAC-SHA256` và chặn sửa chéo tài khoản |
| `/api/learner/sjt`, `/api/learner/sjt/submit` | `GET`, `POST` | Lấy đề và nộp bài kiểm tra tình huống SJT 12 câu |

---

## 6. Phân hạng dữ liệu và minh bạch khoa học

Toàn bộ dữ liệu trong kho lưu trữ được phân tách rõ nguồn gốc theo mô tả tại [`docs/DATA_CARDS/`](docs/DATA_CARDS/):

1. **Dữ liệu mở Việt Nam (`datasets/04_vietnam_reference_datasets/`)**: Các bộ dữ liệu công bố mở trên OSF (như khảo sát chấp nhận AI của sinh viên ĐH Việt Nam $N = 789$, dữ liệu sáng tạo số học sinh $N = 1.061$). Nhóm dữ liệu này dùng để **kiểm chứng các hàm tâm trắc học ($\alpha, \omega$), đối chứng mô hình Ridge/MLP và kiểm tra DIF trên phản hồi người thật** — không dùng làm bằng chứng thực nghiệm trực tiếp cho ngạch chuyên viên hành chính.
2. **Dữ liệu khung chuẩn & tham chiếu (`datasets/01_vietnam_frameworks/`, `02_external_reference_datasets/`)**: Bảng mã chỉ báo CV 3456 (265 chỉ báo), bộ khung DigComp 2.2/3.0, DigCompEdu, biểu mẫu tham khảo và danh mục tài liệu.
3. **Dữ liệu mô phỏng (`datasets/03_synthetic_demo_datasets/`)**: Các tệp gắn tiền tố `SYNTHETIC_DEMO_` (`N = 1.200` và `N = 1.500` cùng bảng mẫu Delphi/AHP) **chỉ dùng để chạy kiểm thử pipeline phần mềm và minh họa giao diện Web**, tuyệt đối không trích dẫn làm kết quả thực nghiệm khoa học. Trên tập demo, `detect_label_leakage()` tự động báo rò rỉ nhãn vì `Competency_Tier` được cắt trực tiếp từ điểm tổng hợp đầu vào.

Danh mục 24 tài liệu tham khảo chính thức (văn bản pháp quy VN, DigComp, DigCompEdu, OECD, ILO, các công trình thực nghiệm trong nước và quốc tế) được tổng hợp tại [`docs/REFERENCES.md`](docs/REFERENCES.md); bản PDF gốc được lưu ngoài kho Git.

---

## 7. Cấu trúc kho lưu trữ và hướng dẫn chạy

```text
├── app/
│   ├── server.py                            # Web Server & REST API (/admin, /hocvien, /healthz, /api/*)
│   ├── fastapi_app.py                       # Adapter FastAPI tùy chọn dùng chung logic app/routes.py
│   ├── routes.py                            # Các hàm xử lý route độc lập framework
│   ├── api_schemas.py                       # Kiểm tra dữ liệu đầu vào bằng Pydantic v2
│   ├── migrations.py                        # Migration SQLite có phiên bản (v1–v4)
│   ├── auth_store.py                        # Kho SQLite tách biệt (0o700/0o600), HMAC-SHA256 & sao lưu
│   └── desktop_app.py                       # Trình khởi chạy ứng dụng Desktop độc lập
├── configs/
│   ├── framework_config.yaml                # Cấu hình khung 5 nhóm, ma trận Saaty 1-9 mẫu & tham số
│   ├── job_role_profiles.yaml               # Trọng số AHP & chuẩn mục tiêu 5 nhóm vị trí việc làm
│   └── quality_gates.yaml                   # Ngưỡng cổng kiểm tra tự động G1-G5
├── datasets/
│   ├── 01_vietnam_frameworks/               # Mã chỉ báo CV 3456, 10 biểu mẫu, danh mục 24 tài liệu
│   ├── 02_external_reference_datasets/      # Dữ liệu tham chiếu quốc tế (DigComp, Harvard/OSF)
│   ├── 03_synthetic_demo_datasets/          # Dữ liệu mô phỏng (Synthetic Demo) phục vụ test & UI
│   ├── 04_vietnam_reference_datasets/       # Dữ liệu mở Việt Nam từ OSF
│   └── 05_real_study_templates/             # 3 mẫu CSV chuẩn để thu thập dữ liệu Delphi, AHP & khảo sát thật
├── docs/
│   ├── REFERENCES.md                        # Danh mục 24 tài liệu tham khảo chính thức
│   ├── LEGAL_AI_GOVERNANCE.md               # Hồ sơ rủi ro AI & đối chiếu Luật 91/2025, 134/2025, NĐ 142/2026
│   └── DATA_CARDS/                          # Data Cards mô tả nguồn gốc dữ liệu
├── models/                                  # Tham số mô hình demo (is_synthetic_demo: true)
├── outputs/                                 # Tóm tắt kết quả kiểm định kỹ thuật (JSON)
├── report/                                  # Báo cáo kiểm thử pipeline (Markdown)
├── scripts/
│   ├── verify_schema.py                     # Kiểm tra Data Contract & Schema (8 bảng cốt lõi)
│   ├── evaluate_all.py                      # Chạy đánh giá toàn pipeline & sinh báo cáo
│   ├── check_quality_gates.py               # Kiểm tra tự động 5 cổng chất lượng G1-G5
│   └── real_study_ingest.py                 # Kiểm tra mẫu CSV & phân tích dữ liệu khảo sát thật
├── src/                                     # 16 mô-đun tâm trắc học, AHP, IRT/CAT, SJT, IDP, ML, AI Cố vấn & RAG
├── tests/                                   # 12 tệp kiểm thử đơn vị (41 test cases)
├── web_prototype/                           # Giao diện 2 cổng (portal_home, admin, learner) & cấu hình PWA
├── Dockerfile, docker-compose.yml & render.yaml # Cấu hình đóng gói & triển khai Web
├── pyproject.toml                           # Đặc tả đóng gói PEP 621
├── run_app.sh & run_app.bat                 # Khởi chạy nhanh chế độ Desktop trên Linux / Windows
├── CITATION.cff & LICENSE                   # Siêu dữ liệu trích dẫn & Giấy phép MIT
└── requirements.txt                         # Thư viện phụ thuộc (PyYAML)
```

### Cài đặt và chạy kiểm thử

```bash
pip install -r requirements.txt

# 1. Kiểm tra Data Contract & Schema
python3 scripts/verify_schema.py

# 2. Chạy pipeline & xuất báo cáo kỹ thuật
python3 src/train_competency_framework.py
python3 scripts/evaluate_all.py

# 3. Kiểm tra Quality Gates (G1-G5) và toàn bộ Unit Tests
python3 scripts/check_quality_gates.py
python3 -m unittest discover -s tests -v
```

### Khởi chạy ứng dụng Web & Desktop

```bash
# Chạy Web Server 2 cổng tại http://localhost:8080 (/admin và /hocvien)
python3 app/server.py

# Hoặc chạy như ứng dụng Desktop độc lập
./run_app.sh        # Linux / macOS
run_app.bat         # Windows
```

Cấu hình triển khai container hóa đặt tại `Dockerfile`, `docker-compose.yml` và `render.yaml` (kèm healthcheck `/healthz`).

---

## 8. Hiện trạng và lộ trình triển khai nghiên cứu thật

Hệ thống phần mềm, API, cơ chế bảo toàn dữ liệu và các mô-đun thuật toán đã hoàn thiện ở mức kỹ thuật và vượt qua các cổng kiểm tra tự động. Để đưa kết quả vào khóa luận hoặc bài báo khoa học chính thức, cần hoàn thành ba bước thu thập dữ liệu thực nghiệm tiếp theo:

1. **Thực hiện Delphi và AHP với hội đồng chuyên gia thật**: Mời 10–15 chuyên gia quản lý giáo dục đại học chấm điểm qua 2–3 vòng Delphi, lưu dữ liệu thô từng người và tổng hợp ma trận so sánh cặp bằng trung bình hình học kèm kiểm định $CR < 0,10$ trên `src/ahp.py`.
2. **Thu thập mẫu khảo sát thật trên chuyên viên hành chính CSGD ĐH**: Thiết kế chọn mẫu có căn cứ (kèm mô phỏng công suất thống kê từ `src/eda_and_power.py`), xin chấp thuận đạo đức nghiên cứu và thay thế hoàn toàn thư mục dữ liệu mô phỏng.
3. **Đánh giá mô hình trên nhãn tiêu chí độc lập**: Chỉ công bố độ chính xác phân loại hoặc $R^2$ dự báo khi biến đầu ra được thu thập độc lập với thang đo đầu vào (ví dụ: kết quả đánh giá công việc hàng năm hoặc điểm bài kiểm tra xử lý tình huống hành chính SJT).

---

- **Tác giả**: `CongAnhNguyn1916` (`24022254@vnu.edu.vn`)
- **Kho lưu trữ**: https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh
- **Giấy phép**: [MIT License](LICENSE)
