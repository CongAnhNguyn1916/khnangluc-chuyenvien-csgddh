# Chính sách Quản trị Dữ liệu (Data Policy - v2)

## 1. Phân loại 3 hạng dữ liệu bắt buộc
Mọi tập dữ liệu trong kho lưu trữ được phân tách rạch ròi thành 3 nhóm, tuyệt đối không trộn số lượng bản ghi giữa các nhóm:
1. **Dữ liệu thật có nguồn (`datasets/04_vietnam_reference_datasets/` & `datasets/real/`)**: Phản hồi khảo sát của người thật có nguồn gốc rõ ràng, giấy phép hợp lệ và có **Data Card** tương ứng tại `docs/DATA_CARDS/`.
2. **Dữ liệu tham chiếu / khung chuẩn (`datasets/01_vietnam_frameworks/`, `datasets/02_external_reference_datasets/`)**: Các khung năng lực (DigComp, ESCO, O*NET, Công văn 3456/BGDĐT-GDPT), từ điển chỉ báo hoặc bản xuất biểu mẫu tham khảo. Không tính là mẫu khảo sát thực nghiệm chuyên viên hành chính.
3. **Dữ liệu mô phỏng (`datasets/03_synthetic_demo_datasets/`)**: Dữ liệu tổng hợp có tiền tố `SYNTHETIC_DEMO_`, **chỉ dùng cho kiểm thử kỹ thuật pipeline, kiểm toán rò rỉ nhãn và demo giao diện**. Nghiêm cấm trích dẫn làm kết quả thực nghiệm khoa học.

## 2. Nguyên tắc đạo đức & bảo mật
- Kết quả đánh giá phục vụ **phát triển năng lực và bồi dưỡng cá nhân**, không dùng cho mục đích kỷ luật hoặc xếp loại thi đua.
- Các báo cáo tổng hợp theo đơn vị chỉ hiển thị khi quy mô nhóm đạt tối thiểu **$n \ge 5$** để chống suy ngược cá nhân.
- Mọi bộ dữ liệu thật đưa vào pipeline phải trải qua kiểm toán rò rỉ nhãn (`detect_label_leakage`) và có Data Card hợp lệ.
