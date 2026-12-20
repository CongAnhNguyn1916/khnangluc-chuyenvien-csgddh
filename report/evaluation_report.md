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
- **Phát hiện rò rỉ nhãn (`HE_Admin_Demo`)**: `True` (Tương quan đặc trưng – nhãn = `0.8886`)
- **Kết luận**: CẢNH BÁO RÒ RỈ NHÃN: Nhãn mục tiêu có tương quan >= 0.85 với đặc trưng đầu vào (nhãn được suy ra từ điểm tổng hợp của chính các biến đầu vào). Không sử dụng độ chính xác phân loại này làm kết quả khoa học.

## 3. Kiểm chứng trên Dữ liệu Sinh viên Việt Nam thật ($N = 789$, OSF `d2v5r`)
> Lưu ý: Đây là dữ liệu **sinh viên đại học Việt Nam** về chấp nhận AI, dùng để kiểm chứng hàm tính Cronbach's Alpha và quy trình dự báo tiêu chí `src/criterion.py` trên dữ liệu thật (KHÔNG phải bằng chứng về chuyên viên hành chính).

| Thang đo (Sinh viên ĐH Việt Nam) | Cỡ mẫu ($N$) | Điểm TB | Cronbach's $\alpha$ |
| :--- | :---: | :---: | :---: |
| `VN_HE_Students_AI_Perceived_Usefulness` | 789 | 3.668 | **0.8826** |
| `VN_HE_Students_AI_Perceived_Ease_Of_Use` | 789 | 3.629 | **0.8390** |
| `VN_HE_Students_AI_Self_Efficacy` | 789 | 3.565 | **0.8788** |

- **So sánh Dự báo Tiêu chí (`BI` từ `PU, PEOU, SE, ATT, FC`, 5-Fold CV)**: Dummy $R^2 = `-0.0051`$ | Ridge $R^2 = `0.6702`$ (Permutation $p = `0.0196`$) | Neural MLP (`[16, 8]`) $R^2 = `0.6274`$ ($RMSE = `0.4782`$) | Neural MLP + Dropout(0.15) $R^2 = `0.5762`$ ($RMSE = `0.5108`$).
- **EDA & Độ tin cậy ($\alpha$ vs. $\omega$)**: `n = 789`, missing = `0.0%`.

| Cấu trúc (OSF `d2v5r`) | Mean | SD | Cronbach's $\alpha$ | McDonald's $\omega$ |
| :--- | :---: | :---: | :---: | :---: |
| `PU` | 3.668 | 0.804 | 0.8826 | **0.8828** |
| `PEOU` | 3.629 | 0.800 | 0.8390 | **0.8405** |
| `SE` | 3.565 | 0.822 | 0.8788 | **0.8796** |
| `ATT` | 3.649 | 0.831 | 0.8446 | **0.8471** |
| `FC` | 3.421 | 0.861 | 0.8377 | **0.8395** |
| `BI` | 3.557 | 0.790 | 0.8880 | **0.8888** |
- **Kiểm tra DIF theo giới tính (`Nam` vs. `Nữ`)**: `edu_PU1` ($\Delta=0.1974$, flagged=`False`), `edu_SE1` ($\Delta=0.037$, flagged=`False`), `edu_BI1` ($\Delta=0.2135$, flagged=`False`).

## 4. Benchmark Truy hồi Pháp quy & Ánh xạ Ngữ nghĩa (`src/semantic_crosswalk.py`)
- **Tập đối chuẩn (12 truy vấn / 8 văn bản-khung)**:
  - BM25 Baseline: `MRR@5 = 0.8194`, `Recall@5 = 1.0`
  - Char-Ngram TF-IDF Cosine: `MRR@5 = 0.9167`, `Recall@5 = 0.9167`

## 5. IRT/CAT, Power Analysis & Angoff Template
- **Mô phỏng CAT 1PL/2PL (30 câu, $\theta_{\text{thực}} = 0.8$)**: Dùng **20/30** câu hỏi, ước lượng $\hat{\theta} = `0.7559`$ ($SE = `0.3484`$).
- **Monte Carlo Power Analysis ($r=0.2$, $\alpha=0.05$, target=0.8)**: `recommended_min_n = 300` (`power_by_n`: `{'100': 0.56, '200': 0.79, '300': 0.96, '400': 0.98, '500': 0.99, '600': 1.0}`).
- **Mẫu quy đổi Angoff (minh họa phương pháp, chờ chấm chuyên gia thật)**: Bậc 2 = `3.24/5.0`, Bậc 3 = `4.0/5.0`, Bậc 4 = `4.488/5.0`.
