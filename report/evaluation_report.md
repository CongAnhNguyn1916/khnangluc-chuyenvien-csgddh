# Báo cáo Kiểm thử Kỹ thuật Pipeline (Phân biệt rõ Dữ liệu Mô phỏng & Thực nghiệm)

> [!CAUTION]
> **CẢNH BÁO TÍNH TRUNG THỰC KHOA HỌC:**
> 1. Hai bộ dữ liệu `SYNTHETIC_DEMO_HE_Admin_N1200.csv` và `SYNTHETIC_DEMO_VN_Teachers_N1500.csv` là **dữ liệu mô phỏng (synthetic demo)**, KHÔNG phải dữ liệu khảo sát thực tế.
> 2. Trong dữ liệu mô phỏng, nhãn `Competency_Tier` được cắt ngưỡng từ tổng có trọng số của các biến đầu vào nên bị **rò rỉ nhãn (Label Leakage)** (`corr = 0.8886`). Do đó, **tuyệt đối không dùng độ chính xác phân loại của bộ demo để báo cáo kết quả khoa học**.
> 3. Ma trận AHP hiện tại sử dụng thang Saaty 1–9 minh họa cấu trúc; khi triển khai nghiên cứu thật phải thay bằng dữ liệu chấm điểm độc lập của 10–15 chuyên gia.

## 1. Kiểm tra Toán học AHP trên Thang Saaty 1–9 (Cấu trúc Minh họa)
- **Chỉ số $\lambda_{\max}$**: `5.0554` | **CI**: `0.0139` | **CR**: **`0.0125`** (Đạt chuẩn $< 0,10$: `True`)

| Nhóm năng lực | Trọng số AHP (Demo) | Tỷ lệ (%) |
| :--- | :---: | :---: |
| `Mean_GRP1_Admin_Expertise` | 0.2136 | 21.36% |
| `Mean_GRP2_Professional_Skills` | 0.3084 | 30.84% |
| `Mean_GRP3_Digital_Competence` | 0.2441 | 24.41% |
| `Mean_GRP4_Core_Soft_Skills` | 0.1220 | 12.20% |
| `Mean_GRP5_Ethics_Attitude` | 0.1119 | 11.19% |

## 2. Kết quả Kiểm tra Rò rỉ Nhãn (Label Leakage Audit)
- **Phát hiện rò rỉ nhãn (`HE_Admin_Demo`)**: `False` (Tương quan đặc trưng – nhãn = `0.8886`)
- **Kết luận**: Không phát hiện rò rỉ nhãn tuyến tính trực tiếp.

## 3. Tham khảo Tính Cronbach's Alpha trên Dữ liệu Sinh viên Việt Nam thật ($N = 789$, OSF `d2v5r`)
> Lưu ý: Đây là dữ liệu **sinh viên đại học Việt Nam** về chấp nhận AI, dùng để kiểm chứng hàm tính Cronbach's Alpha trên dữ liệu thật (KHÔNG dùng để kiểm định khung chuyên viên hành chính).

| Thang đo (Sinh viên ĐH Việt Nam) | Cỡ mẫu ($N$) | Điểm TB | Cronbach's $\alpha$ |
| :--- | :---: | :---: | :---: |
| `VN_HE_Students_AI_Perceived_Usefulness` | 789 | 3.668 | **0.8826** |
| `VN_HE_Students_AI_Perceived_Ease_Of_Use` | 789 | 3.629 | **0.8390** |
| `VN_HE_Students_AI_Self_Efficacy` | 789 | 3.565 | **0.8788** |
