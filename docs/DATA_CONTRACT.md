# DATA CONTRACT & SCHEMA SPECIFICATION

> **Dự án:** Xây dựng Khung năng lực cho Chuyên viên Hành chính tại CSGD ĐH  
> **Chủ dự án:** `CongAnhNguyn1916` (`24022254@vnu.edu.vn`)  
> **Mục đích:** Quy chuẩn hóa cấu trúc thư mục dữ liệu, tên cột, kiểu dữ liệu và tách bạch rõ **Dữ liệu mô phỏng (Synthetic Demo)** với **Dữ liệu tham khảo từ các nghiên cứu ngoài**.

---

## 1. Kiến trúc Thư mục Dữ liệu

```text
datasets/
├── 01_vietnam_frameworks/            # Bảng mã chỉ báo CV 3456 (265 chỉ báo), 10 mẫu biểu mẫu tham khảo, Danh mục tài liệu PDF
├── 02_external_reference_datasets/   # Dữ liệu tham khảo quốc tế (O*NET Hot Tech, DigCompEdu Check-In, Harvard/OSF)
├── 03_synthetic_demo_datasets/       # DỮ LIỆU MÔ PHỎNG (SYNTHETIC DEMO) — Chỉ dùng kiểm thử code & giao diện Web
└── 04_vietnam_reference_datasets/    # Dữ liệu mở Việt Nam từ OSF (sinh viên AI, học sinh STEM, nhà nghiên cứu SSHPA...)
```

> [!WARNING]
> **Lưu ý quan trọng về nguồn gốc dữ liệu:**  
> Các tệp trong `datasets/03_synthetic_demo_datasets/` (`SYNTHETIC_DEMO_HE_Admin_N1200.csv`, `SYNTHETIC_DEMO_VN_Teachers_N1500.csv`, `SYNTHETIC_DEMO_Delphi_AHP_Template.csv`) là **dữ liệu mô phỏng được sinh ra để chạy thử nghiệm pipeline phần mềm và giao diện Web**. Đây **không phải** là dữ liệu khảo sát thực tế từ chuyên viên hành chính hay hội đồng chuyên gia thật.

---

## 2. Đặc tả Schema các Bảng Cốt lõi

### 2.1. `SYNTHETIC_DEMO_HE_Admin_N1200.csv` (1.200 dòng mô phỏng, 36 cột)
- **Định danh & Nhân khẩu học**: `Staff_ID`, `University_Type`, `Department`, `Position_Rank`, `Gender`, `Age_Group`, `Education_Level`, `Tenure_Group`.
- **21 Biến quan sát Likert (1–5)**: `GRP1_*` (4), `GRP2_*` (4), `GRP3_*` (6), `GRP4_*` (4), `GRP5_*` (3).
- **Biến tổng hợp (Demo)**: `Mean_GRP1_Admin_Expertise`, `Mean_GRP2_Professional_Skills`, `Mean_GRP3_Digital_Competence`, `Mean_GRP4_Core_Soft_Skills`, `Mean_GRP5_Ethics_Attitude`, `AHP_Weighted_Competency_Index`, `Competency_Tier`.

### 2.2. `SYNTHETIC_DEMO_VN_Teachers_N1500.csv` (Phụ lục mở rộng — 1.500 dòng mô phỏng, 49 cột)
- **6 Câu hỏi tình huống tham khảo TT 18/2026**: `Form_Q1_*` .. `Form_Q6_*`.
- **24 Chỉ báo thành phần CV 3456/BGDĐT-GDPT**: `NLS_1_1_*` .. `NLS_6_3_*`, trung bình 6 miền `Domain1_*` .. `Domain6_*`, `Overall_NLS_Score_5pt`, `Overall_3456_Level`.

---

## 3. Lệnh Kiểm tra Hợp đồng Dữ liệu (Schema Check)

```bash
python3 scripts/verify_schema.py
```
