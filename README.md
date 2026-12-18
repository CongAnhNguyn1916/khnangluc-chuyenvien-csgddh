# Xây dựng khung năng lực cho chuyên viên hành chính tại Cơ sở giáo dục đại học (CSGD ĐH)

Dự án xây dựng khung mã nguồn, cấu trúc dữ liệu, bộ công cụ tính toán tâm trắc học (**Cronbach's Alpha, CITC**), phân tích thứ bậc (**AHP - thang Saaty 1–9**), phân cụm (**K-Means**), mô-đun **AI Cố vấn lộ trình học tập 30-60-90 ngày** và ứng dụng **Web 2 Phân hệ** phục vụ đề tài **Xây dựng khung năng lực cho chuyên viên hành chính tại CSGD ĐH**.

> [!IMPORTANT]
> **Tuyên bố Trung thực Khoa học & Phạm vi Dự án:**
> 1. **Phạm vi chính**: Xây dựng khung năng lực (5 nhóm, 21 chỉ báo) cho **Chuyên viên Hành chính tại Cơ sở giáo dục đại học**. Phần **Khung năng lực số Giáo viên THCS (`CV 3456/BGDĐT-GDPT`, `TT 18/2026`)** được tách rõ thành **Phụ lục mở rộng tham khảo**.
> 2. **Dữ liệu Mô phỏng (`datasets/03_synthetic_demo_datasets/`)**: Hai bộ dữ liệu `SYNTHETIC_DEMO_HE_Admin_N1200.csv` ($N=1.200$) và `SYNTHETIC_DEMO_VN_Teachers_N1500.csv` ($N=1.500$), cùng bảng `SYNTHETIC_DEMO_Delphi_AHP_Template.csv`, là **dữ liệu mô phỏng (synthetic demo)** dùng để kiểm thử pipeline phần mềm và minh họa giao diện Web. Chúng **không phải** dữ liệu khảo sát thật và **không được dùng** để báo cáo kết quả thực nghiệm trong bài báo/luận văn.
> 3. **Dữ liệu Ngoài (`02_external_reference_datasets/` & `04_vietnam_reference_datasets/`)**: Là các bộ dữ liệu mở từ Harvard Dataverse & OSF thuộc các lĩnh vực liên quan (ví dụ: sinh viên ĐH Việt Nam chấp nhận AI $N=789$, học sinh Việt Nam, O*NET Hot Tech, khảo sát khu vực công) dùng để tham khảo cấu trúc biến và kiểm chứng hàm tính toán — **không phải** khảo sát trực tiếp trên chuyên viên hành chính đại học Việt Nam.
> 4. **Kiểm tra Rò rỉ Nhãn (Label Leakage)**: Bộ phân loại trong `src/classifier.py` có tích hợp hàm `detect_label_leakage()` tự động cảnh báo nếu nhãn mục tiêu bị suy ra từ chính đặc trưng đầu vào. Khi thu thập dữ liệu thật, nhãn phân loại phải lấy từ nguồn độc lập (ví dụ: kết quả đánh giá viên chức hàng năm hoặc điểm bài thi thực hành tình huống SJT).

## 👤 Chủ dự án
- **Tác giả / Tài khoản GitHub**: `CongAnhNguyn1916` (Git author: `CongAnhNguyen1916`, `24022254@vnu.edu.vn`)
- **GitHub Repository**: https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh

---

## 📁 Cấu trúc Kho lưu trữ

```text
├── app/
│   ├── server.py                            # Web Server & REST API (/admin, /hocvien, /api/*)
│   ├── auth_store.py                        # Kho SQLite an toàn (0o700/0o600), HMAC-SHA256 & backup
│   └── desktop_app.py                       # Khởi chạy ứng dụng Desktop độc lập
├── configs/
│   ├── framework_config.yaml                # Cấu hình tập trung (đường dẫn, ma trận Saaty 1-9, tham số mô hình)
│   ├── job_role_profiles.yaml               # Trọng số AHP & chuẩn mục tiêu riêng cho 5 nhóm vị trí việc làm (v3)
│   └── quality_gates.yaml                   # Ngưỡng cổng chất lượng CI (rò rỉ nhãn, Delphi, AHP, IRT/CAT, bảo mật)
├── datasets/
│   ├── 01_vietnam_frameworks/               # Bảng mã chỉ báo CV 3456 (265 chỉ báo), 10 mẫu biểu mẫu tham khảo, Danh mục 24 tài liệu chính thức
│   ├── 02_external_reference_datasets/      # Dữ liệu tham khảo quốc tế (DigComp, DigCompEdu, Harvard/OSF)
│   ├── 03_synthetic_demo_datasets/          # DỮ LIỆU MÔ PHỎNG (Synthetic Demo) để chạy thử pipeline & Web
│   └── 04_vietnam_reference_datasets/       # Dữ liệu mở Việt Nam từ OSF (sinh viên AI N=789, học sinh VNIES N=1.061...)
├── docs/
│   ├── REFERENCES.md                        # Danh mục 24 tài liệu tham khảo chính thức (PDF gốc lưu ngoài repo)
│   ├── KE_HOACH_NANG_CAP_V3.md              # Kế hoạch nâng cấp toàn diện v3 (4 tầng, 8 nhóm bổ sung, pháp lý AI)
│   ├── KE_HOACH_NANG_CAP_V2.md              # Kế hoạch nâng cấp v2 (nền tảng khoa học)
│   ├── LEGAL_AI_GOVERNANCE.md               # Quản trị pháp lý (Luật 91/2025, Luật 134/2025, NĐ 142/2026) & Hồ sơ rủi ro AI
│   ├── DATA_POLICY.md                       # Chính sách phân hạng dữ liệu & đạo đức nghiên cứu
│   ├── DATA_CARDS/                          # Thẻ mô tả nguồn gốc dữ liệu (Data Cards)
│   ├── DATA_CONTRACT.md                     # Quy chuẩn Schema & cảnh báo nguồn gốc dữ liệu
│   ├── project_plan.md                      # Lộ trình triển khai dự án
│   ├── BAO_CAO_TOAN_DIEN_VA_SO_DO_TRUC_QUAN_AI_CO_VAN.md          # Tài liệu minh họa giao diện & sơ đồ luồng
│   └── THIET_KE_HE_THONG_WEB_2_PHAN_HE_VA_DANH_GIA_CHUC_NANG.md   # Thiết kế kiến trúc Web 2 phân hệ
├── models/
│   └── trained_competency_model.json        # Tham số mô hình demo (có gắn cờ is_synthetic_demo: true)
├── outputs/
│   └── evaluation_summary.json              # Kết quả kiểm thử kỹ thuật & cảnh báo rò rỉ nhãn
├── report/
│   └── evaluation_report.md                 # Báo cáo kiểm thử pipeline
├── scripts/
│   ├── verify_schema.py                     # Kiểm tra Data Contract & Schema
│   ├── evaluate_all.py                      # Xuất báo cáo kiểm thử pipeline (kèm demo Criterion & CAT)
│   └── check_quality_gates.py               # Cổng kiểm tra tự động G1-G5 (CI Quality Gates)
├── src/
│   ├── psychometrics.py                     # Cronbach's Alpha, CITC, Alpha-if-deleted
│   ├── delphi.py                            # Delphi (IQR, % đồng ý, Kendall's W) & CVI / Aiken's V
│   ├── ahp.py                               # Kiểm tra Saaty 1-9, Eigenvector CR & tổng hợp đa chuyên gia AIJ
│   ├── irt.py                               # Mô hình IRT 2PL, ước lượng EAP & đánh giá thích ứng CAT
│   ├── criterion.py                         # Kiểm định giá trị tiêu chí (Ridge, baseline, kiểm định hoán vị)
│   ├── clustering.py                        # Phân cụm K-Means 4 nhóm
│   ├── classifier.py                        # Bộ phân loại Softmax + hàm detect_label_leakage()
│   ├── advisor.py                           # Engine AI Cố vấn khoảng trống năng lực & lộ trình 30-60-90 ngày
│   └── train_competency_framework.py        # Pipeline chính chạy kiểm thử & huấn luyện demo
├── tests/                                   # Bộ Unit Tests (unittest) cho toàn bộ mô-đun v1 & v2
├── .github/workflows/ci.yml                 # GitHub Actions CI chạy tự động các cổng kiểm tra
├── CITATION.cff & LICENSE                   # Siêu dữ liệu trích dẫn khoa học & Giấy phép MIT
├── web_prototype/
│   ├── portal_home.html                     # Trang chọn cổng (/admin và /hocvien)
│   ├── admin.html                           # Cổng Quản trị Phòng Đào tạo / TCCB (Sidebar 4 mục)
│   ├── learner.html                         # Cổng Tự đánh giá Sinh viên / Giáo viên + Biểu đồ xu hướng & AI Thầy/Cô
│   └── manifest.webmanifest & sw.js         # Cấu hình PWA cài đặt dạng ứng dụng
└── requirements.txt                         # Danh sách thư viện phụ thuộc (PyYAML)
```

---

## 🚀 Hướng dẫn Chạy Kiểm thử & Khởi chạy Web Demo

```bash
# 1. Kiểm tra Data Contract & Schema
python3 scripts/verify_schema.py

# 2. Chạy pipeline kiểm thử & xuất mô hình demo
python3 src/train_competency_framework.py

# 3. Xuất báo cáo kiểm thử kỹ thuật (có cảnh báo rò rỉ nhãn)
python3 scripts/evaluate_all.py

# 4. Kiểm tra các cổng chất lượng CI (G1-G4)
python3 scripts/check_quality_gates.py

# 5. Chạy bộ Unit Tests
python3 -m unittest discover -s tests -v

# 6. Khởi chạy Web App 2 Cổng tách biệt (/admin và /hocvien)
python3 app/server.py

# 7. Khởi chạy như Ứng dụng Desktop độc lập (Offline + SQLite)
./run_app.sh        # Hoặc run_app.bat trên Windows
```

> 📖 Xem hướng dẫn đưa Web lên mạng & gắn tên miền riêng tại [docs/DEPLOY_VA_TEN_MIEN.md](docs/DEPLOY_VA_TEN_MIEN.md) (`Dockerfile` & `render.yaml` đã tích hợp sẵn).

---

## 📋 Các bước Cần làm Tiếp theo để Đạt chuẩn Công bố Khoa học
1. **Triển khai Delphi & AHP thật**: Mời 10–15 chuyên gia quản lý giáo dục đại học chấm điểm qua 2–3 vòng Delphi, lưu dữ liệu thô từng chuyên gia và tính tỷ số nhất quán $CR$ riêng cho từng người bằng `src/ahp.py` (tổng hợp bằng trung bình hình học).
2. **Thu thập dữ liệu khảo sát thật từ Chuyên viên Hành chính CSGD ĐH**: Thiết kế phương pháp chọn mẫu, xin chấp thuận đạo đức nghiên cứu, thu dữ liệu thật để thay thế hoàn toàn thư mục `03_synthetic_demo_datasets/`.
3. **Đánh giá mô hình phân loại bằng nhãn độc lập**: Chỉ báo cáo độ chính xác dự báo khi nhãn đầu ra (ví dụ: xếp loại thi đua cuối năm hoặc điểm bài thi thực hành SJT) được thu thập độc lập với bộ biến đầu vào.
