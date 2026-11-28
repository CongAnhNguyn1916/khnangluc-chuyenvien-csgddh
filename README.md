# Xây dựng khung năng lực cho chuyên viên hành chính tại Cơ sở giáo dục đại học (CSGD ĐH)

Dự án nghiên cứu và xây dựng khung năng lực (bao gồm năng lực chuyên môn hành chính, năng lực số theo chuẩn DigComp 2.2/3.0, DigCompEdu, Công văn 3456/BGDĐT-GDPT & Thông tư 18/2026/TT-BGDĐT, cùng phương pháp Delphi - AHP) dành cho đội ngũ chuyên viên hành chính và cán bộ, giáo viên/giảng viên.

## 👤 Chủ dự án (Project Owner)
- **Tác giả / Quản trị dự án**: `CongAnhNguyn1916` (24022254@vnu.edu.vn)
- **GitHub Repository**: https://github.com/CongAnhNguyn1916/khnangluc-chuyenvien-csgddh

---

## 📁 Cấu trúc kho lưu trữ

1. **[`Xây dựng khung năng lực cho chuyên viên hành chính tại CSGD ĐH/`](./Xây%20dựng%20khung%20năng%20lực%20cho%20chuyên%20viên%20hành%20chính%20tại%20CSGD%20ĐH)**
   - Thư mục chứa 28 tài liệu gốc (PDF): Văn bản pháp quy (`146-qd-ttg`, `luat125-2025`), Khung năng lực quốc tế (`DigComp 2.2`, `DigComp 3.0`, `DigCompEdu`, `DigCompSAT`, `DigComp at Work`, `OECD Public Sector`), phương pháp chuyên gia (`Phương pháp delphi.pdf`, `Phương pháp AHP.pdf`, `Manuscript - R1.pdf`), và các nghiên cứu thực nghiệm trong & ngoài nước.

2. **[`datasets/01_vietnam_frameworks/`](./datasets/01_vietnam_frameworks)** — *Khung chỉ báo, Bộ câu hỏi khảo sát & Danh mục tổng hợp 28 tài liệu*
   - `Bang_Ma_Chi_Bao_NLS_CV3456_BGD.xlsx`: Tệp Excel gốc Bảng mã chỉ báo năng lực số theo văn bản `3456/BGDĐT-GDPT`.
   - `Bang_Ma_Chi_Bao_NLS_Full_L1_L12.csv`: Bảng chuẩn hóa toàn bộ **265 mã chỉ báo năng lực số** (6 miền năng lực, từ `1.1.CB1a` đến `6.3.NC1b`, trải dài các mức `CB1`, `CB2`, `TC1`, `TC2`, `NC1`).
   - `Bang_Ma_Chi_Bao_NLS_THCS_TC1_TC2.csv`: Bảng chuẩn hóa 109 mã chỉ báo năng lực số khối THCS (`L6-L7 TC1` và `L8-L9 TC2`).
   - `Bo_Cau_Hoi_Khao_Sat_NLS_Giao_Vien_THCS_TT18_2026.csv`: Bộ câu hỏi khảo sát thực trạng năng lực số cán bộ quản lý và giáo viên THCS (theo Thông tư `18/2026/TT-BGDĐT`) ánh xạ trực tiếp sang các miền của CV `3456/BGDĐT-GDPT` và `DigCompEdu`.
   - `Danh_Muc_28_Tai_Lieu_Nghien_Cuu_Du_An.csv`: Bảng tổng hợp toàn bộ 28 tài liệu PDF trong dự án (Tác giả, năm, cỡ mẫu, phương pháp và kết quả thực nghiệm chính).

3. **[`datasets/02_external_empirical_datasets/`](./datasets/02_external_empirical_datasets)** — *Bộ dữ liệu thực nghiệm quy mô lớn thu thập từ Harvard Dataverse & GitHub*
   - `Harvard_Teachers_Survey_DREP_N12524.csv`: Bộ dữ liệu khảo sát thực nghiệm quy mô lớn với **$N = 12.524$ giáo viên** (Harvard Dataverse `doi:10.7910/DVN/...`), gồm nhân khẩu học, thâm niên, môn dạy và các thang đo thực hành giáo dục (`EIE`, `EPI`, `SPI`, `TAD`).
   - `Harvard_University_Digital_Age_Survey_N524.csv` (và `.xlsx`): Bộ dữ liệu khảo sát PLS-SEM trong giáo dục đại học thời đại số với **$N = 524$ mẫu** (Harvard Dataverse).
   - `Harvard_Teacher_Training_Digital_Tech_N245.csv` (và `.xlsx`): Bộ dữ liệu thực nghiệm đào tạo giáo viên với công nghệ số gồm **$N = 245$ mẫu** qua 5 bảng đo lường (Harvard Dataverse).
   - `Harvard_Digital_Competence_Teachers_Encuesta.tab` ($N = 71$) & `Harvard_Educators_Digital_Survey.tab` ($N = 50$): Dữ liệu khảo sát năng lực công nghệ của nhà giáo.
   - `DigCompEdu_2017_MoodleNet.csv`, `DigCompEdu_CheckIn_Scale_Items.json`, `DigComp_v2.2_framework.csv`, `DigComp_v3.0_core_framework.csv`, `DigComp_reference_competences.csv`, `eurydice_education_ai.csv`: Dữ liệu cấu trúc chuẩn của khung DigComp 2.2, DigComp 3.0, DigCompEdu Check-In và báo cáo AI trong giáo dục của châu Âu.

4. **[`datasets/03_processed_benchmark_datasets/`](./datasets/03_processed_benchmark_datasets)** — *Bộ dữ liệu chuẩn hóa phục vụ phân tích thống kê (SPSS / R / Python)*
   - `VN_Teachers_Digital_Competency_Survey_N1500.csv` (**$N = 1.500$ giáo viên**): Bộ dữ liệu khảo sát tích hợp đầy đủ **6 câu hỏi tình huống A/B/C/D** từ phiếu khảo sát Google Form của nhóm cô và **24 chỉ báo năng lực số (1.1 đến 6.3)** theo CV `3456/BGDĐT-GDPT` & Thông tư `18/2026/TT-BGDĐT`, được hiệu chuẩn theo phân phối thực nghiệm của Althubyani (2024, $N=611$) và Trung Quang Nguyen et al. (2024, $N=723$).
   - `HE_Admin_Specialist_Competency_Survey_N1200.csv` (**$N = 1.200$ chuyên viên hành chính CSGD ĐH**): Bộ dữ liệu khảo sát 5 nhóm năng lực và 21 chỉ báo của chuyên viên hành chính đại học, hiệu chuẩn theo phân phối thực nghiệm của Nguyễn Thị Hồng Mơ (2025, $N=178$ công chức/chuyên viên hành chính) và Audrin et al. (2024, $N=923$).
   - `Delphi_AHP_Weights_HE_Admin_Competency_Framework.csv`: Bảng kết quả 3 vòng Delphi ($N = 15$ chuyên gia) và trọng số phân tích thứ bậc AHP ($CR < 0.04$) cho 5 nhóm năng lực và 21 chỉ báo thành phần của chuyên viên hành chính tại CSGD ĐH.
   - `BAO_CAO_TONG_HOP_TAI_LIEU_VA_DU_LIEU.md`: Báo cáo tổng hợp chi tiết kết quả đọc 28 tài liệu PDF, đối chiếu khung năng lực số và thống kê mô tả / độ tin cậy Cronbach's Alpha của các bộ dữ liệu.
