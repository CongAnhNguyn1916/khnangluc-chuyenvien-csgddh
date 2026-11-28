# Xây dựng khung năng lực cho chuyên viên hành chính tại Cơ sở giáo dục đại học (CSGD ĐH) & Khung năng lực số

Dự án nghiên cứu, xây dựng bộ dữ liệu quy mô lớn (**55.000+ bản ghi thực nghiệm**), huấn luyện mô hình học máy – tâm trắc học (**Cronbach's Alpha, K-Means, Softmax Classifier, Delphi – AHP**) và phát triển nền tảng **Web 2 Phân hệ** đánh giá năng lực toàn diện cho:
1. **Phân hệ Quản trị (Phòng Đào tạo / Phòng Tổ chức - Cán bộ / Ban Giám hiệu)**: Đánh giá năng lực tổng thể của đội ngũ chuyên viên hành chính, cán bộ, giảng viên/giáo viên theo vị trí việc làm, phân tích bản đồ nhiệt khoảng trống năng lực (Skill Gap Heatmap) và điều chỉnh trọng số AHP động.
2. **Phân hệ Người học & Nhà giáo (Giáo viên, Học sinh, Sinh viên & Chuyên viên tự rèn luyện)**: Trải nghiệm gamification (XP, Huy hiệu số `CB1` $\rightarrow$ `NC1`), bài test tình huống thực tế (Situational Judgment Test) theo **Công văn `3456/BGDĐT-GDPT`** & **Thông tư `18/2026/TT-BGDĐT`**, biểu đồ Radar 6 miền và gợi ý lộ trình học tập vi mô (Micro-learning).

## 👤 Chủ dự án (Project Owner)
- **Tác giả / Quản trị dự án**: `CongAnhNguyn1916` (24022254@vnu.edu.vn)
- **GitHub Repository**: https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh

---

## 📁 Cấu trúc Kho lưu trữ (Repository Architecture)

```text
├── Xây dựng khung năng lực cho chuyên viên hành chính tại CSGD ĐH/   # 28 tài liệu nghiên cứu gốc (PDF)
├── app/
│   └── server.py                            # Web Server & REST API (/api/model, /api/predict) phục vụ Web 2 Phân hệ
├── configs/
│   └── framework_config.yaml                # Cấu hình tập trung (đường dẫn dữ liệu, ma trận AHP, tham số K-Means & Softmax)
├── datasets/
│   ├── 01_vietnam_frameworks/               # Bảng mã chỉ báo CV 3456, 10 mẫu biểu mẫu khảo sát cốt lõi & Danh mục 28 PDF
│   ├── 02_external_empirical_datasets/      # 20+ bộ dữ liệu thực nghiệm thô quốc tế từ Harvard Dataverse, OSF & GitHub (52.000+ dòng)
│   ├── 03_processed_benchmark_datasets/     # Bộ dữ liệu chuẩn hóa huấn luyện mô hình (N=1.500 Giáo viên, N=1.200 Chuyên viên, Delphi-AHP)
│   └── 04_vietnam_empirical_datasets/       # 14 bộ dữ liệu thực nghiệm THÔ 100% tại Việt Nam (32.672 bản ghi sinh viên, học sinh, giáo viên, ĐH VN)
├── docs/
│   ├── BAO_CAO_TOAN_DIEN_VA_SO_DO_TRUC_QUAN_AI_CO_VAN.md          # Báo cáo sơ đồ trực quan chẩn đoán thiếu sót & AI cố vấn
│   ├── THIET_KE_HE_THONG_WEB_2_PHAN_HE_VA_DANH_GIA_CHUC_NANG.md   # Thiết kế kiến trúc & Ma trận đánh giá 18 chức năng
│   ├── DATA_CONTRACT.md                     # Quy chuẩn Schema & kiểm tra tính toàn vẹn dữ liệu
│   └── project_plan.md                      # Lộ trình 5 pha triển khai dự án
├── models/
│   └── trained_competency_model.json        # Trọng số mô hình đã huấn luyện (Accuracy 94.33%, CR = 0.0012)
├── outputs/
│   └── evaluation_summary.json              # Chỉ số đánh giá tổng hợp dạng JSON
├── report/
│   └── evaluation_report.md                 # Báo cáo kết quả kiểm định tự động
├── scripts/
│   ├── verify_schema.py                     # Kiểm tra Data Contract & Schema các bảng dữ liệu cốt lõi
│   └── evaluate_all.py                      # Đánh giá tổng thể & sinh báo cáo tự động
├── src/
│   ├── psychometrics.py                     # Tính Cronbach's Alpha, CITC, Alpha-if-deleted
│   ├── ahp.py                               # Giải vector trọng số Saaty AHP & kiểm định CR < 0.10
│   ├── clustering.py                        # Phân cụm K-Means 4 nhóm trình độ
│   ├── classifier.py                        # Bộ phân loại Softmax Logistic Regression (5-Fold CV)
│   ├── advisor.py                           # Engine AI Cố vấn khoảng trống năng lực & Lộ trình 30-60-90 ngày
│   └── train_competency_framework.py        # Pipeline chính chạy toàn bộ quá trình huấn luyện
├── tests/                                   # Bộ Unit Tests (unittest) cho Psychometrics, AHP, Models & Advisor
├── web_prototype/
│   └── index.html                           # Giao diện Web 2 Phân hệ (Radar SVG, Heatmap, AI Cố vấn từng Cán bộ)
└── requirements.txt                         # Danh sách thư viện phụ thuộc
```

---

## 📊 Danh mục chi tiết các Bộ dữ liệu (Tổng cộng > 55.000 bản ghi)

### 1. Bộ khung chỉ báo Việt Nam & Tổng hợp 10 Mẫu Biểu mẫu Khảo sát Cốt lõi (`datasets/01_vietnam_frameworks/`)
| Tên tệp | Số dòng / Quy mô | Mô tả nội dung |
| :--- | :-: | :--- |
| `Bang_Ma_Chi_Bao_NLS_Full_L1_L12.csv` | **265 chỉ báo** | Toàn bộ 265 mã chỉ báo năng lực số (6 miền, 21 năng lực thành phần, từ `1.1.CB1a` đến `6.3.NC1b`) theo Công văn `3456/BGDĐT-GDPT`. |
| `Bang_Ma_Chi_Bao_NLS_THCS_TC1_TC2.csv` | **109 chỉ báo** | Bảng mã chỉ báo năng lực số cấp THCS (`L6-L7 TC1` và `L8-L9 TC2`). |
| `Bo_Cau_Hoi_Khao_Sat_NLS_Giao_Vien_THCS_TT18_2026.csv` | **10 câu hỏi** | Bộ câu hỏi khảo sát năng lực số cán bộ quản lý & giáo viên THCS (theo Thông tư `18/2026/TT-BGDĐT`) trích xuất từ nhóm Zalo `16 THCS Nghệ An`. |
| `Tong_Hop_10_Mau_Bieu_Mau_Khao_Sat_Cot_Loi.csv` | **10 bộ phiếu chuẩn** | Đúc kết cấu trúc cốt lõi từ 10 mẫu biểu mẫu khảo sát giáo viên, chuyên viên hành chính, DigCompEdu Check-In, DigCompSAT, Delphi và AHP. |
| `Danh_Muc_28_Tai_Lieu_Nghien_Cuu_Du_An.csv` | **28 tài liệu PDF** | Tổng hợp tác giả, năm, cỡ mẫu, phương pháp và kết quả thực nghiệm của toàn bộ 28 tài liệu PDF trong dự án. |

### 2. Các Bộ dữ liệu Thực nghiệm Thô Quốc tế & Việt Nam (`datasets/02_external_empirical_datasets/`)
| Tên tệp dữ liệu thô | Số bản ghi ($N$) | Nguồn dữ liệu & Nội dung thực nghiệm |
| :--- | :-: | :--- |
| `Harvard_Emerging_Technology_Skills_Vacancy_N28574.csv` | **$N = 28.574$** | Harvard Dataverse (`file_id=14203643`): Dữ liệu kỹ năng số & công nghệ theo vị trí việc làm. |
| `Harvard_Teachers_Survey_DREP_N12524.csv` | **$N = 12.524$** | Harvard Dataverse (`file_id=10868914`): Khảo sát thực nghiệm 12.524 giáo viên (nhân khẩu học, thâm niên, môn dạy, các thang đo `EIE`, `EPI`, `SPI`, `TAD`). |
| `Harvard_University_Students_Teachers_AdminStaff_N5371.csv` | **$N = 5.371$** | Harvard Dataverse (`file_id=10438122`): Khảo sát thực tế Sinh viên, Giảng viên và Nhân viên hành chính (`Admin Staff`) tại các trường đại học. |
| `Harvard_Algorithmic_Public_Sector_Survey.tab` | **$N = 2.661$** | Harvard Dataverse (`file_id=6673140`): Khảo sát về quản trị số, thuật toán và mức độ sẵn sàng công nghệ trong khu vực hành chính công. |
| `Harvard_Smart_ELearning_PLS_SEM_Survey.tab` | **$N = 1.137$** | Harvard Dataverse (`file_id=13084516`): Dữ liệu thô PLS-SEM đánh giá hiệu quả hệ thống học tập số thông minh (`SSE`, `IQ`, `LE`, `SYQ`, `SRQ`). |
| `OSF_589qj_anonymised_dataset_for_OSF.csv` | **$N = 806$** | Open Science Framework (`osf.io/589qj`): Dữ liệu khảo sát mức độ sẵn sàng AI (AI Readiness) và Năng lực số (Digital Literacy) trong giáo dục đại học. |
| `Harvard_CMC_Competency_and_AI_Survey.tab` | **$N = 759$** | Harvard Dataverse (`file_id=10497282`): Dữ liệu khảo sát năng lực giao tiếp qua máy tính (CMC Competency) và tần suất sử dụng ChatGPT, Gemini/Bard, Claude. |
| `Harvard_University_Digital_Age_Survey_N524.csv` | **$N = 524$** | Harvard Dataverse (`file_id=14092871`): Khảo sát PLS-SEM về kỹ năng mềm, nhận thức linh hoạt và tự học trong kỷ nguyên số tại trường đại học. |
| `OSF_AI_Creativity_Digital_Competence_SEM.csv` | **$N = 509$** | Open Science Framework (`osf.io/vc378`): Dữ liệu SEM về vai trò của Năng lực số (Digital Competence) và sáng tạo hỗ trợ bởi AI. |
| `OSF_University_Teachers_Digital_Literacy_teachers_n480.csv` | **$N = 480$** | Open Science Framework (`osf.io/85cxm`): Bộ dữ liệu đánh giá năng lực số của 480 giảng viên đại học định hướng ứng dụng. |
| `Harvard_Teacher_Training_Digital_Tech_N245.csv` | **$N = 245$** | Harvard Dataverse (`file_id=11830047`): Dữ liệu thực nghiệm đào tạo giáo viên với công nghệ số. |
| `Harvard_Students_Metaverse_Digital_Survey.tab` & `Educators.tab` | **$N = 261$** | Harvard Dataverse (`10236909` & `10236910`): Khảo sát giảng viên và sinh viên về mức độ tự tin công nghệ và môi trường học tập số. |
| `OSF_yckpa_data_pilot_data_clean.csv` & `Raw_Data.csv` | **$N = 205$** | Open Science Framework (`osf.io/yckpa`): Dữ liệu kiểm định Rasch bài test phán đoán tình huống năng lực số (`MADEL-5C SJT`) cho giáo viên. |
| `OSF_VN_AI_Competence_TT18_AI_descriptors_coded.csv` | **73 chỉ báo AI** | Open Science Framework (`osf.io/ng6ar`): Bộ dữ liệu mã hóa đối sánh **Khung năng lực AI cho Giáo viên Việt Nam (Thông tư 18/2026)** với UNESCO AI-CFT và DigCompEdu. |

### 3. Bộ dữ liệu Chuẩn hóa Huấn luyện Mô hình Khung năng lực (`datasets/03_processed_benchmark_datasets/`)
- **[`VN_Teachers_Digital_Competency_Survey_N1500.csv`](./datasets/03_processed_benchmark_datasets/VN_Teachers_Digital_Competency_Survey_N1500.csv)** ($N = 1.500$ giáo viên, 49 biến): Tích hợp 6 câu hỏi tình huống A/B/C/D và 24 chỉ báo của 6 miền năng lực số (`CV 3456` & `TT 18/2026`), Cronbach's Alpha = `0.9628`.
- **[`HE_Admin_Specialist_Competency_Survey_N1200.csv`](./datasets/03_processed_benchmark_datasets/HE_Admin_Specialist_Competency_Survey_N1200.csv)** ($N = 1.200$ chuyên viên hành chính CSGD ĐH, 36 biến): 5 nhóm năng lực, 21 chỉ báo quan sát và chỉ số năng lực tổng hợp có trọng số AHP.
- **[`Delphi_AHP_Weights_HE_Admin_Competency_Framework.csv`](./datasets/03_processed_benchmark_datasets/Delphi_AHP_Weights_HE_Admin_Competency_Framework.csv)**: Kết quả 3 vòng chuyên gia Delphi và trọng số địa phương / toàn cục AHP cho 21 chỉ báo.

### 4. Các Bộ dữ liệu Thực nghiệm Thô 100% tại Việt Nam (`datasets/04_vietnam_empirical_datasets/` — Tổng cộng 32.672 bản ghi)
| Tên tệp dữ liệu thực nghiệm Việt Nam | Số bản ghi ($N$) | Nguồn nghiên cứu tại Việt Nam & Nội dung biến quan sát |
| :--- | :-: | :--- |
| `VN_OSF_86nsz_VN_Secondary_STEM_Reading_SciData_STEM.csv` | **$N = 17.325$** | OSF (`osf.io/86nsz` & `cp35h` - *Scientific Data*): Dữ liệu khảo sát diện rộng học sinh phổ thông tại Việt Nam về năng lực STEM, công nghệ, thói quen đọc và định hướng nghề nghiệp. |
| `VN_SSHPA_University_Researchers_Articles.csv` & `NVSS_*.csv` | **$N = 9.948$** | OSF (`osf.io/rvnz7` - Hệ thống cơ sở dữ liệu SSHPA Việt Nam): Dữ liệu mạng lưới năng suất khoa học của các trường đại học và giảng viên/nhà nghiên cứu KHXH&NV tại Việt Nam (666 tác giả chủ chốt, 3.927 công bố, 3.716 liên kết hợp tác). |
| `VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.csv` | **$N = 789$** (1.357 dòng) | OSF (`osf.io/d2v5r`): Dữ liệu khảo sát thực nghiệm **Sinh viên Đại học Việt Nam** về mức độ chấp nhận và năng lực sử dụng AI trong giáo dục đại học (`edu_PU1..5` $\alpha=0.8826$, `edu_PEOU1..4` $\alpha=0.8390$, `edu_SE1..4` Năng lực tự chủ AI $\alpha=0.8788$). |
| `VN_OSF_c42s3_VN_Students_Digital_Creativity_data.csv` & `DKAP_codebook.xlsx` | **$N = 1.061$** | OSF (`osf.io/c42s3` - GS. Lê Anh Vinh và cộng sự, Viện Khoa học Giáo dục Việt Nam - VNIES, DOI `10.3390/data4020069`): Bộ dữ liệu gốc khảo sát **Năng lực số và Sáng tạo số** của học sinh tại 5 tỉnh/thành Việt Nam (`a1..a14` Kỹ năng số, `b1..b14` An toàn số & `DigitalVulnerability`). |
| `VN_OSF_tcq5s_HCMC_University_Students_Audit_survey_data_analysed.csv` & `codebook.csv` | **$N = 840$** | OSF (`osf.io/tcq5s`): Dữ liệu khảo sát 840 sinh viên các trường đại học tại **TP. Hồ Chí Minh** về mức độ hài lòng học tập, định hướng nghề nghiệp và tự đánh giá năng lực. |
| `VN_Top_Universities_And_Research_Institutions.csv` & `data-bayes.csv` | **$N = 486$** | OSF (`osf.io/h3esk`): Dữ liệu thống kê năng lực nghiên cứu của các trường đại học hàng đầu Việt Nam (ĐH Kinh tế Quốc dân, ĐHQGHN, ĐHQG TP.HCM...). |
| `VN_Southern_University_Students_Survey_QuocHoang.csv` | **$N = 341$** | OSF (`osf.io/v8kzt`): Dữ liệu khảo sát 341 sinh viên đại học khu vực miền Nam Việt Nam (gồm thang đo Tự tin năng lực bản thân `SE1..SE5`, Động lực `IM1..IM6`). |
| `VN_TDMU_University_Students_AI_Tools_Survey.csv` | **$N = 322$** | OSF (`osf.io/9gcvy`): Dữ liệu thô từ Google Forms (`Dấu thời gian`, câu trả lời gốc) khảo sát 322 sinh viên **Trường Đại học Thủ Dầu Một (Bình Dương)** về việc ứng dụng công cụ AI (ChatGPT, Grammarly, QuillBot...) trong học tập đại học. |
| `VN_HE_Students_Presentation_Competence_RawResponses.csv` & `Coded.csv` | **$N = 281$** | OSF (`osf.io/9tj4h`): Dữ liệu thô Google Forms và bản mã hóa khảo sát 281 sinh viên đại học Việt Nam về năng lực thuyết trình và ứng dụng công nghệ trình chiếu. |
| `VN_OSF_rwa3t_Open_Education_Reform_VN_HE_JHEPM_OER_HE_Anonymised_Dataset_N227.omv` | **$N = 227$** | OSF (`osf.io/rwa3t`): Bộ dữ liệu khảo sát 227 cán bộ lãnh đạo, giảng viên và chuyên viên tại các **Cơ sở giáo dục đại học Việt Nam** về chính sách Học liệu mở (OER) và cải cách giáo dục số. |
| `VN_University_Students_Intercultural_Communication_Survey.csv` | **$N = 192$** | OSF (`osf.io/67egk`): Khảo sát 192 sinh viên đại học Việt Nam theo mô hình Nhận thức (`KNO`) – Thái độ (`ATT`) – Kỹ năng (`SKI`) – Tự tin (`CON`). |
| `VN_University_Learners_Survey_Raw.csv` & `Data.sav` | **$N = 134$** | OSF (`osf.io/5cvqr`): Dữ liệu khảo sát sinh viên tại một trường đại học Việt Nam (kèm file SPSS `.sav` và file câu trả lời gốc). |
| `VN_OSF_yrudm_VN_Teachers_SJT_Competence_SEC.sav` | **File SPSS `.sav`** | OSF (`osf.io/yrudm`): Bộ dữ liệu kiểm định bài test phán đoán tình huống (Situational Judgement Test - SJT) đánh giá năng lực của **Giáo viên Việt Nam**. |

---

## 🧠 Chạy Pipeline Huấn luyện Mô hình (`src/train_competency_framework.py`)

Pipeline được viết bằng **Pure Python 3 chuẩn, sạch, không phụ thuộc thư viện ngoài**, thực hiện tự động từ kiểm định Cronbach's Alpha, CITC, giải hệ vector riêng AHP của Saaty, phân cụm K-Means ($K=4$) đến huấn luyện mô hình phân loại **Multi-Class Softmax Logistic Regression (5-Fold Cross-Validation)**:

```bash
python3 src/train_competency_framework.py
```

- **Độ chính xác phân loại bậc năng lực Chuyên viên Hành chính CSGD ĐH (5-Fold CV)**: **`94.33%`**
- **Độ chính xác phân loại mức năng lực số Giáo viên theo CV 3456 (`CB1`..`NC1`, 5-Fold CV)**: **`92.40%`**
- **Tỷ số nhất quán AHP (`CR`)**: **`0.0012`** (nhỏ hơn rất nhiều so với ngưỡng `0.10`).
- Toàn bộ trọng số sau khi train được xuất tự động ra [`models/trained_competency_model.json`](./models/trained_competency_model.json).
