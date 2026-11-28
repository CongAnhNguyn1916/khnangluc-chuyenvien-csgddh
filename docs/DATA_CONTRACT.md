# DATA CONTRACT & SCHEMA SPECIFICATION

> **Dự án:** Xây dựng Khung năng lực cho Chuyên viên Hành chính tại CSGD ĐH & Khung năng lực số  
> **Chủ dự án:** `CongAnhNguyn1916` (24022254@vnu.edu.vn)  
> **Mục đích:** Quy chuẩn hóa 100% cấu trúc thư mục dữ liệu, tên cột, kiểu dữ liệu và quy tắc kiểm tra tính toàn vẹn (`scripts/verify_schema.py`) giữa các phân hệ dữ liệu, mô hình và ứng dụng Web.

---

## 1. Kiến trúc Luồng Dữ liệu (Data Pipeline)

```text
datasets/
├── 01_vietnam_frameworks/            # Bảng mã 3456 (265 chỉ báo), 10 mẫu biểu mẫu cốt lõi, Danh mục 28 PDF
├── 02_external_empirical_datasets/   # 20+ bộ dữ liệu thực nghiệm thô quốc tế (Harvard Dataverse, OSF, GitHub)
├── 03_processed_benchmark_datasets/  # Dữ liệu chuẩn hóa huấn luyện mô hình (N=1.200 Chuyên viên, N=1.500 Giáo viên)
└── 04_vietnam_empirical_datasets/    # 14 bộ dữ liệu thực nghiệm THÔ 100% tại Việt Nam (32.672 bản ghi)
```

---

## 2. Đặc tả Schema các Bảng Cốt lõi

### 2.1. `HE_Admin_Specialist_Competency_Survey_N1200.csv` ($N = 1.200$ mẫu, 36 cột)
- **Định danh & Nhân khẩu học**: `Staff_ID` (`string`), `University_Type`, `Department`, `Position_Rank`, `Gender`, `Age_Group`, `Education_Level`, `Tenure_Group` (`string`).
- **21 Biến quan sát Likert (1–5)**:
  - `GRP1_*` (4 biến): Kiến thức & Nghiệp vụ Hành chính ĐH.
  - `GRP2_*` (4 biến): Kỹ năng Thực thi & Quản trị Văn phòng.
  - `GRP3_*` (6 biến): Năng lực số & Ứng dụng AI Hành chính ĐH.
  - `GRP4_*` (4 biến): Kỹ năng Bổ trợ & Hội nhập Quốc tế.
  - `GRP5_*` (3 biến): Phẩm chất, Đạo đức công vụ & Thái độ.
- **Biến tổng hợp & Nhãn mục tiêu**:
  - `Mean_GRP1_*` .. `Mean_GRP5_*` (`float` $\in [1.0, 5.0]$).
  - `AHP_Weighted_Competency_Index` (`float` $\in [1.0, 5.0]$).
  - `Competency_Tier` (`string`: Bậc 1..4).

### 2.2. `VN_Teachers_Digital_Competency_Survey_N1500.csv` ($N = 1.500$ mẫu, 49 cột)
- **Định danh & Nhân khẩu học**: `Teacher_ID`, `Province_Group`, `School_Level`, `Age_Group`, `Role_Subject`, `Experience_Years`, `Degree`, `Tech_Usage_Freq`.
- **6 Câu hỏi tình huống Zalo Form (Thông tư 18/2026)**: `Form_Q1_*` .. `Form_Q6_*` (`A/B/C/D`), `Form_Mean_Score_4pt` (`float`), `Form_Competency_Rank` (`string`).
- **24 Chỉ báo thành phần CV 3456/BGDĐT-GDPT (Likert 1–5)**: `NLS_1_1_*` .. `NLS_6_3_*`, trung bình 6 miền `Domain1_*` .. `Domain6_*`, `Overall_NLS_Score_5pt`, `Overall_3456_Level` (`CB1`, `CB2`, `TC1`, `TC2`, `NC1`).

---

## 3. Lệnh Kiểm tra Hợp đồng Dữ liệu (Schema Check)

```bash
python3 scripts/verify_schema.py
```
Mọi cập nhật dữ liệu mới đều phải vượt qua kiểm tra `verify_schema.py` với kết quả `[PASS]` 100% trước khi huấn luyện lại mô hình.
