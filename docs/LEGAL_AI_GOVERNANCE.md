# Quản trị Pháp lý & Hồ sơ Rủi ro AI (Legal & AI Governance)

> **Cơ sở pháp luật áp dụng tại Việt Nam:**
> 1. **Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15** (hiệu lực từ `01/01/2026`).
> 2. **Luật Trí tuệ nhân tạo số 134/2025/QH15** (hiệu lực từ `01/03/2026`).
> 3. **Nghị định 142/2026/NĐ-CP** quy định chi tiết thi hành Luật Trí tuệ nhân tạo.

---

## 1. Xác định Vai trò Chủ thể & Phạm vi Áp dụng
- **Đơn vị phát triển / nghiên cứu:** Chủ thể thiết kế thuật toán đo lường, pipeline dữ liệu và hệ thống cố vấn.
- **Cơ sở giáo dục đại học triển khai (Bên triển khai):** Đơn vị tổ chức khảo sát nội bộ, quản trị tài khoản và ra quyết định bồi dưỡng nhân sự.
- **Nguyên tắc sử dụng:** Kết quả từ hệ thống chỉ phục vụ **tự đánh giá, lập kế hoạch bồi dưỡng và phát triển nghề nghiệp**; nghiêm cấm sử dụng làm căn cứ tự động để kỷ luật, hạ bậc thi đua hoặc chấm dứt hợp đồng.

---

## 2. Hồ sơ Đánh giá Mức độ Rủi ro AI theo Chức năng

| Chức năng hệ thống | Mức rủi ro dự kiến | Rủi ro cần kiểm soát | Biện pháp giảm thiểu & Giám sát con người |
|---|---|---|---|
| **Đánh giá năng lực (IRT / CAT)** | Trung bình | Sai số đo lường cao ở vùng biên; thiên lệch câu hỏi (DIF) theo phòng ban/giới/thâm niên | Luôn hiển thị khoảng sai số ($SE$); kiểm định DIF; cho phép khiếu nại và đánh giá lại |
| **Đề xuất lộ trình học tập (30-60-90 ngày)** | Thấp – Trung bình | Gợi ý khóa học không sát vị trí việc làm | Tách trọng số AHP theo 5 nhóm vị trí việc làm; hiển thị rõ lý do gợi ý |
| **Dự báo tiêu chí công việc (Criterion ML)** | **Cao** (nếu dùng sai mục đích) | Ảnh hưởng trực tiếp quyền lợi nghề nghiệp nếu dùng để xếp hạng nhân sự | Chỉ chạy ở mức nghiên cứu kiểm chứng giá trị tiêu chí; **không** dùng xếp hạng cá nhân |
| **AI Cố vấn quy định (RAG)** | Trung bình – Cao | Đưa thông tin pháp lý sai hoặc trích dẫn văn bản hết hiệu lực | Quản lý vòng đời hiệu lực văn bản; bắt buộc trích dẫn điều/khoản; từ chối khi thiếu nguồn; gắn nhãn *"Không thay thế tư vấn pháp lý"* |
| **Dashboard Tổ chức** | Trung bình – Cao | Suy ngược danh tính cá nhân khi lọc chéo nhiều chiều | Ngưỡng tối thiểu $n \ge 5$, áp dụng *cell suppression* & *complementary suppression* |

---

## 3. Kiểm soát Dữ liệu Cá nhân & Chuyển dữ liệu Xuyên biên giới
- Lập **Hồ sơ đánh giá tác động xử lý dữ liệu cá nhân (DPIA)** theo quy định của Luật 91/2025/QH15 trước khi thu thập dữ liệu sơ cấp.
- **Không gửi dữ liệu định danh cá nhân ra các dịch vụ LLM bên ngoài lãnh thổ Việt Nam.** Nếu triển khai RAG dùng API nước ngoài, chỉ được gửi văn bản quy phạm công khai hoặc câu hỏi đã ẩn danh hoàn toàn; ưu tiên mô hình chạy cục bộ (*on-premise*).
- Thiết lập cơ chế **AI Kill-Switch**: Quản trị viên có thể tắt khẩn cấp mô-đun RAG hoặc Criterion ML ngay lập tức khi phát hiện sai lệch nghiêm trọng.

---

## 4. Quy trình Khiếu nại & Can thiệp của Con người (Human Review)
1. Người dùng xem điểm từng nhóm kèm **khoảng sai số ($SE$)** và **lý do cấu thành điểm**.
2. Người dùng có quyền yêu cầu **đính chính thông tin sai** hoặc gửi **khiếu nại kết quả** kèm minh chứng bổ sung.
3. Chuyên viên Tổ chức – Cán bộ / Hội đồng chuyên môn kiểm tra hồ sơ và đưa ra quyết định cuối cùng.
4. Mọi điều chỉnh điểm đều được lưu vết bất biến trong `audit_log` (người duyệt, thời điểm, lý do, minh chứng).
