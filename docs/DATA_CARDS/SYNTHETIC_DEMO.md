# Data Card: SYNTHETIC_DEMO Datasets (N=1,200 & N=1,500)

- **Mã nội bộ**: `SYNTHETIC_DEMO_01` · **Hạng**: `synthetic`
- **Các tệp**:
  - `datasets/03_synthetic_demo_datasets/SYNTHETIC_DEMO_HE_Admin_N1200.csv` (1,200 hàng, 36 cột)
  - `datasets/03_synthetic_demo_datasets/SYNTHETIC_DEMO_VN_Teachers_N1500.csv` (1,500 hàng, 49 cột)
  - `datasets/03_synthetic_demo_datasets/SYNTHETIC_DEMO_Delphi_AHP_Template.csv` (21 hàng, 13 cột)
- **Nguồn gốc**: Dữ liệu tổng hợp mô phỏng (synthetic), KHÔNG phải khảo sát thực tế.
- **Mục đích sử dụng**: Kiểm thử tích hợp pipeline, kiểm tra schema, kiểm toán rò rỉ nhãn (`detect_label_leakage`), và minh họa giao diện `web_prototype/portal_home.html`, `web_prototype/admin.html`, `web_prototype/learner.html`.
- **Cảnh báo**: Nhãn `Competency_Tier` được cắt ngưỡng từ `AHP_Weighted_Competency_Index` (rò rỉ nhãn). Tuyệt đối không trích dẫn làm bằng chứng khoa học.
