# Báo cáo Đánh giá Thực nghiệm & Kiểm định Mô hình Khung Năng lực

## 1. Kết quả Kiểm định Trọng số Thứ bậc AHP
- **Chỉ số $\lambda_{\max}$**: `5.0052` | **CI**: `0.0013` | **Tỷ số nhất quán CR**: **`0.0012`** (Đạt chuẩn $< 0,10$: `True`)

| Nhóm năng lực | Trọng số AHP | Tỷ lệ (%) |
| :--- | :---: | :---: |
| `GRP1_Admin_Expertise` | 0.2160 | 21.60% |
| `GRP2_Office_Management` | 0.2464 | 24.64% |
| `GRP3_Digital_And_AI` | 0.2290 | 22.90% |
| `GRP4_Core_Soft_Skills` | 0.1634 | 16.34% |
| `GRP5_Public_Ethics` | 0.1452 | 14.52% |

## 2. Kết quả Kiểm định Độ tin cậy Thang đo Chuyên viên Hành chính CSGD ĐH ($N = 1.200$)
| Nhóm năng lực | Số biến | Trung bình | Độ lệch chuẩn | Cronbach's $\alpha$ |
| :--- | :---: | :---: | :---: | :---: |
| GRP1: Kiến thức & Nghiệp vụ Hành chính ĐH | 4 | 3.777 | 0.612 | **0.8966** |
| GRP2: Kỹ năng Thực thi & Quản trị Văn phòng | 4 | 3.757 | 0.528 | **0.8530** |
| GRP3: Năng lực số & Ứng dụng AI Hành chính ĐH | 6 | 3.426 | 0.640 | **0.9305** |
| GRP4: Kỹ năng Bổ trợ & Hội nhập Quốc tế | 4 | 3.592 | 0.542 | **0.8585** |
| GRP5: Phẩm chất, Đạo đức công vụ & Thái độ | 3 | 4.080 | 0.587 | **0.8672** |

## 3. Kết quả Kiểm định Độ tin cậy Khung Năng lực số 6 Miền (`CV 3456` & `TT 18/2026`, $N = 1.500$)
| Miền năng lực số | Số biến | Trung bình | Độ lệch chuẩn | Cronbach's $\alpha$ |
| :--- | :---: | :---: | :---: | :---: |
| Miền 1: Khai thác dữ liệu và thông tin (1.1-1.3) | 3 | 3.549 | 0.619 | **0.8386** |
| Miền 2: Giao tiếp và Hợp tác số (2.1-2.6) | 6 | 3.486 | 0.568 | **0.9012** |
| Miền 3: Sáng tạo nội dung số (3.1-3.4) | 4 | 3.098 | 0.641 | **0.8728** |
| Miền 4: An toàn số (4.1-4.4) | 4 | 3.301 | 0.596 | **0.8709** |
| Miền 5: Giải quyết vấn đề (5.1-5.4) | 4 | 3.236 | 0.619 | **0.8747** |
| Miền 6: Ứng dụng Trí tuệ nhân tạo AI (6.1-6.3) | 3 | 3.119 | 0.686 | **0.8569** |

## 4. Hiệu năng Mô hình Học máy Phân loại & Phân cụm (5-Fold Cross-Validation)
- **Phân loại Bậc Năng lực Chuyên viên Hành chính ĐH (Softmax)**: **`94.33%`** (Folds: `[93.75, 95.42, 92.92, 96.25, 93.33]`)
- **Phân loại Mức Năng lực số Giáo viên `CB1`–`NC1` (Softmax)**: **`92.4%`** (Folds: `[94.0, 89.67, 91.67, 92.67, 94.0]`)

### Phân cụm K-Means 4 Nhóm Trình độ Chuyên viên Hành chính ($N = 1.200$):
| Cụm trình độ | Số lượng | Tỷ lệ (%) | Điểm TB cụm (/5.0) |
| :--- | :---: | :---: | :---: |
| Cụm 1: Nhóm Khởi đầu / Cần bồi dưỡng nền tảng | 238 | 19.83% | 3.227 |
| Cụm 2: Nhóm Đạt chuẩn cơ bản / Đang phát triển | 344 | 28.67% | 3.543 |
| Cụm 3: Nhóm Vận dụng thành thạo chuyên môn & số | 319 | 26.58% | 3.871 |
| Cụm 4: Nhóm Tiên phong / Chuyên gia nòng cốt chuyển đổi số | 299 | 24.92% | 4.182 |
