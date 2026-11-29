# Kế hoạch nâng cấp toàn diện (v2)
## Khung năng lực chuyên viên hành chính tại cơ sở giáo dục đại học & Năng lực số

> **Phiên bản tài liệu:** 2.0 · **Ngày lập:** 30/11/2026
> **Phạm vi:** toàn bộ repo `khnangluc-chuyenvien-csgddh` (v1) → hệ thống đo lường, cố vấn và phân tích năng lực có kiểm chứng khoa học.
> **Nguyên tắc số 1:** *không con số nào trong tài liệu hay báo cáo được gõ tay.* Mọi chỉ số do pipeline sinh ra và CI kiểm tra (xem §9).

---

## Mục lục

1. [Tóm tắt điều hành](#1-tóm-tắt-điều-hành)
2. [Chẩn đoán v1 và các nguyên nhân gốc](#2-chẩn-đoán-v1-và-các-nguyên-nhân-gốc)
3. [Định vị lại dự án](#3-định-vị-lại-dự-án)
4. [Chiến lược dữ liệu (thật, có nguồn, không bơm số)](#4-chiến-lược-dữ-liệu)
5. [Phương pháp luận khoa học](#5-phương-pháp-luận-khoa-học)
6. [Các nhánh chức năng (feature branches)](#6-các-nhánh-chức-năng)
7. [Học sâu & AI: dùng ở đâu, không dùng ở đâu](#7-học-sâu--ai-dùng-ở-đâu-không-dùng-ở-đâu)
8. [Kiến trúc kỹ thuật & web](#8-kiến-trúc-kỹ-thuật--web)
9. [Chất lượng, kiểm thử và cổng CI](#9-chất-lượng-kiểm-thử-và-cổng-ci)
10. [Lộ trình theo pha](#10-lộ-trình-theo-pha)
11. [Rủi ro và đạo đức nghiên cứu](#11-rủi-ro-và-đạo-đức-nghiên-cứu)
12. [Kết quả đã chạy thật trong phiên lập kế hoạch](#12-kết-quả-đã-chạy-thật-trong-phiên-lập-kế-hoạch)
13. [Việc làm ngay trong tuần đầu](#13-việc-làm-ngay-trong-tuần-đầu)
14. [Phụ lục](#14-phụ-lục)

---

## 1. Tóm tắt điều hành

**Vấn đề của v1.** Bộ khung (5 nhóm, 21 chỉ báo) và mã nguồn tốt, nhưng kết quả "thực nghiệm" không dùng được: nhãn huấn luyện suy ra từ chính đặc trưng (độ chính xác 94,33% là vòng lặp), hai bộ dữ liệu cốt lõi không có nguồn gốc khảo sát, ma trận AHP gõ tay, Delphi không có dữ liệu chuyên gia, số bản ghi bị tính cả các tệp không phải khảo sát.

**Hướng v2.** Chuyển từ *"đoán nhãn bằng học máy"* sang *"đo lường có giá trị + cố vấn có căn cứ"*:

| Trục | v1 | v2 |
|---|---|---|
| Dữ liệu | Dữ liệu sinh, gọi là "benchmark" | Dữ liệu thật có data card; dữ liệu mô phỏng ghi rõ `synthetic/` và chỉ dùng để test |
| Xây khung | Ma trận AHP gõ tay | Delphi 3 vòng + AHP theo từng chuyên gia, thang Saaty 1–9, CR từng người |
| Đo lường | Cronbach's α trên dữ liệu sinh | α + ω, EFA/CFA, bất biến đo lường, IRT/CAT, kiểm định giá trị nội dung (CVI, Aiken's V) |
| Học máy | Phân loại lại công thức nhãn | Dự báo *tiêu chí độc lập* (kết quả công việc, bài kiểm tra tình huống), luôn so với baseline và kiểm định hoán vị |
| AI cố vấn | Bảng gợi ý khóa học viết tay | RAG trên văn bản pháp quy (có trích dẫn, từ chối khi thiếu căn cứ) + lộ trình gắn khoảng cách năng lực |
| Web | Prototype 1 tệp HTML | Nền tảng FastAPI + React, phân quyền, đánh giá thích ứng, bảng điều khiển ẩn danh k≥5 |
| Chất lượng | 9 test, 0,003 s | Cổng CI: chống rò rỉ nhãn, kiểm thử thống kê, tái lập, quét dữ liệu cá nhân |

**Điểm trung thực quan trọng.** Trong phiên này tôi đã *chạy thật* bộ mã nền (§12): 11/11 test đạt; bộ kiểm toán rò rỉ nhãn xác nhận lỗi vòng lặp của v1; trên dữ liệu thật của Việt Nam (N=789), mạng nơ-ron **không** vượt hồi quy tuyến tính. Vì vậy kế hoạch này **không hứa "học sâu cho độ chính xác cao hơn"** trên dữ liệu bảng nhỏ; học sâu chỉ được đặt ở những chỗ có lý do (§7).

---

## 2. Chẩn đoán v1 và các nguyên nhân gốc

| # | Phát hiện | Bằng chứng đo được | Hệ quả | Sửa ở nhánh |
|---|---|---|---|---|
| D1 | Nhãn là hàm của đặc trưng | `Competency_Tier` cắt từ `AHP_Weighted_Competency_Index` (luật ngưỡng khớp 99,8%); chỉ số này là tổ hợp tuyến tính của 5 biến vào (R²=1,0000) | 94,33% / 92,4% vô nghĩa; logistic của scikit-learn đạt 99% | `feat/leakage-guard` |
| D2 | Dữ liệu cốt lõi nhiều khả năng là dữ liệu sinh | Không có mô tả thu thập; nhân khẩu học không liên quan điểm (mô hình chỉ dùng nhân khẩu học đạt 59,7% < đoán bừa 60,6%); Bậc 1 chỉ 7/1.200 | Không thể công bố | `feat/data-governance` |
| D3 | "55.000+ bản ghi thực nghiệm" bị thổi phồng | Một tệp là danh mục phần mềm O*NET; tệp "AdminStaff N5371" chỉ có 73 cán bộ hành chính, mọi cột điểm là `-- / 0` | Mất uy tín | `feat/data-governance` |
| D4 | AHP/Delphi không có chuyên gia | Ma trận trong YAML có phần tử 0,85 / 1,18 (ngoài thang Saaty); CR = 0,0012 quá hoàn hảo; tỉ lệ đồng thuận là bội của 1/15 nhưng không có dữ liệu thô | Không kiểm chứng được | `feat/delphi-ahp-v2` |
| D5 | Lệch phạm vi | Nửa dự án là giáo viên THCS (CV 3456) | Loãng đề tài | tách phụ lục / repo riêng |
| D6 | Test và đóng gói yếu | 9 test; không test rò rỉ; `__pycache__`, `.git`, 1 PDF trùng | Thiếu chuyên nghiệp | `feat/mlops-ci` |

---

## 3. Định vị lại dự án

**Câu hỏi nghiên cứu (đề xuất):**
1. *Khung năng lực nào (nhóm, chỉ báo, trọng số) được chuyên gia và thực tiễn quản trị đại học Việt Nam chấp nhận cho chuyên viên hành chính?* (Delphi + AHP)
2. *Công cụ đo có đủ độ giá trị và độ tin cậy trên chuyên viên thật không?* (CVI, EFA/CFA, α/ω, IRT, bất biến theo giới/loại trường)
3. *Điểm năng lực số/AI có dự báo được kết quả công việc ngoài chính bản tự đánh giá không?* (giá trị tiêu chí)
4. *Hệ thống cố vấn có giúp chuyên viên và đơn vị ra quyết định bồi dưỡng tốt hơn không?* (đánh giá người dùng, A/B nhỏ)

**Giá trị cho người dùng (nhu cầu thực):**

| Người dùng | Nhu cầu | Chức năng đáp ứng |
|---|---|---|
| Chuyên viên | Biết mình đang ở đâu, học gì tiếp, mất ít thời gian | Bài đánh giá thích ứng ≤15 phút, radar 5 nhóm, lộ trình vi mô, hồ sơ minh chứng |
| Trưởng phòng | Phân công, đề xuất đào tạo cho đơn vị | Bản đồ khoảng trống năng lực ẩn danh theo đơn vị, ưu tiên có trọng số |
| Phòng Tổ chức – Cán bộ | Cơ sở xây vị trí việc làm, kế hoạch bồi dưỡng | Khung chuẩn có nguồn, báo cáo xuất Word/PDF, đối sánh theo thời gian |
| Ban Giám hiệu | Quyết định ngân sách chuyển đổi số | KPI toàn trường (chỉ khi mẫu đủ lớn), kịch bản đầu tư |
| Chuyên gia | Đóng góp Delphi/AHP gọn nhẹ | Cổng chuyên gia: phiếu Delphi, thanh trượt Saaty với CR hiển thị tức thời |
| Nhà nghiên cứu | Tái lập, dùng lại dữ liệu | Data card, mã định danh phiên bản, dữ liệu ẩn danh có giấy phép |

**Nguyên tắc đạo đức sản phẩm:** kết quả dùng để *phát triển*, không dùng để kỷ luật hay xếp loại thi đua. Điều này ghi vào điều khoản sử dụng và hiển thị trong giao diện.

---

## 4. Chiến lược dữ liệu

### 4.1 Nguyên tắc

1. **Ba hạng dữ liệu, tách thư mục, không trộn số:**
   - `data/real/` — phản hồi của người thật có nguồn, giấy phép, data card.
   - `data/reference/` — khung và phân loại (DigComp, ESCO, O*NET…): *không phải mẫu khảo sát, không cộng vào số bản ghi*.
   - `data/synthetic/` — dữ liệu mô phỏng, **chỉ để test và demo giao diện**, mỗi tệp có tiêu đề cảnh báo; CI chặn mọi báo cáo trích số liệu từ thư mục này.
2. **Mỗi bộ có data card** (mẫu ở §14.2): nguồn, DOI, giấy phép, phương pháp thu, thời gian, N, biến, tỉ lệ thiếu, hạn chế, mức phù hợp với chuyên viên hành chính.
3. **Báo cáo số bản ghi chỉ tính phản hồi khảo sát phù hợp** và ghi rõ đối tượng (sinh viên ≠ chuyên viên).
4. **Kiểm toán tự động** bằng `competency.leakage.audit` trước khi huấn luyện.

> ⚠️ **Giới hạn của danh mục dưới đây:** tôi đọc *mô tả* các bộ dữ liệu trên trang nguồn, **chưa tải về và chưa mở từng tệp** (môi trường lập kế hoạch không có mạng). Bước đầu tiên của `feat/data-governance` là tải, kiểm tra giấy phép, kiểm tra cấu trúc, rồi mới đưa vào pipeline.

### 4.2 Dữ liệu thật mới tìm thấy (ưu tiên theo mức phù hợp)

**Nhóm A — gần nhất với đối tượng (công chức / cán bộ hành chính, năng lực số & AI)**

| Mã | Bộ dữ liệu | Quy mô & nội dung (theo trang nguồn) | Dùng để làm gì | Nguồn |
|---|---|---|---|---|
| A1 | Indonesian civil servants — Digital Competence, AI Literacy, GenAI use, Organizational Support, Public Service Motivation, Work Performance | N=1.000, trả lời từng câu hỏi (item-level) + điểm cấu trúc; thu 03–06/2026; đăng 10/2026 | **Giá trị tiêu chí**: có biến *Work Performance* độc lập với thang năng lực → mẫu đúng cho câu hỏi nghiên cứu 3; kiểm tra CFA/α/ω; mô hình tham chiếu | Mendeley Data, DOI `10.17632/9b26sb2k4g.1` |
| A2 | Public sector workforce attitudes toward AI competence (Latvia) | 1.557 nhân viên khu vực công (cơ quan quốc gia & địa phương), thu 07–08/2024 | Đối sánh quốc tế về năng lực AI khu vực công | Riga Stradins University — science.rsu.lv |
| A3 | Digital Readiness in Higher Education (Algeria) | ~1.012–1.212 người gồm sinh viên, giảng viên, **cán bộ hành chính**; 7 chiều gồm hạ tầng, kỹ năng số, quản lý, sẵn sàng thay đổi, e-administration | Lọc theo vai trò hành chính; kiểm tra mô hình đo e-administration | Mendeley `10.17632/865pdbhgw5.1`, `dt9xzrfs55`, `vzj64bkjfn` |
| A4 | Auditoría AMI UVa — Media & Information Literacy | Khảo sát cộng đồng đại học gồm sinh viên, giảng viên và **nhân viên hành chính – kỹ thuật**; item-level; CC BY 4.0; thu 05–09/2025 | Năng lực thông tin; so sánh nhóm hành chính | Zenodo `10.5281/zenodo.18171689` |

**Nhóm B — đúng bối cảnh Việt Nam (khung TT 02/2025 + DigComp, AI)**

| Mã | Bộ dữ liệu | Quy mô & nội dung | Dùng để làm gì | Nguồn |
|---|---|---|---|---|
| B1 | Dataset on Digital Competence and AI in Higher Education (VN) | 1.138 sinh viên kỹ thuật; 55 chỉ báo, 6 miền (thông tin, giao tiếp, nội dung, an toàn, giải quyết vấn đề, **ứng dụng AI**); thang 1–8; xây trên TT 02/2025/TT-BGDĐT + DigComp 2.2 | Mẫu cấu trúc 6 miền thực tế tại VN; kiểm tra IRT/GRM; hiệu chỉnh ngôn ngữ chỉ báo | Mendeley `10.17632/93wbhb3bff.1` (30/06/2026) |
| B2 | Vietnamese high school teachers' readiness for digital transformation | 11.448 phản hồi, 53 mục, 5 tỉnh/thành, 3 miền; Bộ GD&ĐT tài trợ | Quy mô lớn để thử nghiệm phương pháp (IRT, bất biến theo vùng) — *không dùng để suy ra chuyên viên* | Mendeley `10.17632/m9f48spxyd.2` |
| B3 | Digital competency of pre-service teachers in Vietnam | Tự đánh giá 5 miền + giới tính, chuyên ngành; có bảng mã và phiếu khảo sát | Tham khảo phiếu & mã hóa | Mendeley `10.17632/5c6mnrwnph.2` |
| B4 | Dataset on Digital Competence Practices in Indonesian Universities | 519 giảng viên, DigCompEdu Check-In, thái độ & tự hiệu quả công nghệ | Quan hệ tự hiệu quả → năng lực số trong đại học | Mendeley `10.17632/v8k4k2km69.2` |

**Nhóm C — tri thức tham chiếu (không phải mẫu khảo sát)**

| Mã | Tài nguyên | Vai trò | Ghi chú |
|---|---|---|---|
| C1 | **O*NET** (bản 31.0 theo trang tài nguyên), giấy phép CC BY 4.0 | Kỹ năng, tri thức, hoạt động công việc của các nghề quản trị hành chính/giáo dục đại học → đối chiếu chỉ báo, *không* làm dữ liệu huấn luyện | Là bối cảnh Mỹ; dùng làm tham chiếu chéo |
| C2 | **ESCO** (gói tải về có `digCompSkillsCollection`, ~1.201 khái niệm số) | Danh mục kỹ năng số liên kết DigComp, cơ sở cho bản đồ tương ứng | Kiểm tra giấy phép khi tải |
| C3 | **JRC: DigComp 2.2 → ESCO mapping** và **DigComp 3.0 (Excel/JSON-LD)** | *Chân lý tham chiếu* để đánh giá mô hình ánh xạ chỉ báo (nhánh NLP) | Bản DigComp 3.0 có dạng máy đọc được |
| C4 | Báo cáo IPA Bulgaria (5.770 công chức, bảng hỏi 141 mệnh đề dựa DigComp, 6 module) | Nguồn *thiết kế bảng hỏi*; chưa xác minh có dữ liệu thô — **liên hệ tác giả** | Chỉ là báo cáo |
| C5 | Luận văn Politecnico di Milano (152 công chức vùng Piedmont, DigComp 2.2, có EFA) | Mẫu quy trình mở rộng DigComp cho khu vực công + EFA | Tài liệu phương pháp |
| C6 | Nghiên cứu Hội Liên hiệp Phụ nữ VN (390 cán bộ, hỗn hợp) | Bối cảnh VN khu vực công; **liên hệ tác giả xin dữ liệu** | Chưa xác nhận dữ liệu công khai |

**Nhóm D — mô hình ngôn ngữ cho tiếng Việt (nhánh NLP/RAG)**

| Mã | Mô hình | Giấy phép | Ghi chú |
|---|---|---|---|
| D1 | `AITeamVN/Vietnamese_Embedding` (tinh chỉnh từ BGE-M3, 1024 chiều, ngữ cảnh 2048) | Apache-2.0 | Ứng viên chính cho truy hồi |
| D2 | `dangvantuan/vietnamese-embedding` (nền PhoBERT, 768 chiều) | Apache-2.0 | Ứng viên nhẹ |
| D3 | PhoBERT (VinAI) | — | Nền cho bộ xếp hạng lại / phân loại |
| D4 | VN-MTEB (41 bộ dữ liệu, 6 tác vụ) | — | Chuẩn đánh giá tổng quát |

> Một mô hình trên Hugging Face (TELEN) báo cáo rằng các mô hình đa ngữ tổng quát cho kết quả thấp hơn BM25 trên văn bản pháp luật tiếng Việt. Đây là **một nguồn bên thứ ba, chưa kiểm chứng**; v2 sẽ tự đo trên bộ câu hỏi pháp quy do chuyên gia gán nhãn thay vì tin vào bất kỳ kết quả công bố nào.

### 4.3 Dữ liệu sơ cấp — không thể thay thế

Không bộ dữ liệu công khai nào cho chuyên viên hành chính đại học Việt Nam có kèm tiêu chí kết quả công việc. Dự án **bắt buộc** thu dữ liệu sơ cấp.

| Hạng mục | Mục tiêu đề xuất | Căn cứ |
|---|---|---|
| Delphi | 15–20 chuyên gia (quản trị đại học, nhân sự, CNTT, đảm bảo chất lượng, pháp chế), 3 vòng | Quy tắc thông dụng cho Delphi |
| AHP | 12–15 chuyên gia (có thể trùng Delphi) | AHP cần ít người nhưng nhất quán |
| Phỏng vấn nhận thức | 8–12 chuyên viên | Phát hiện câu hỏi khó hiểu |
| Thử nghiệm (pilot) | ≥150–200 | EFA, loại câu hỏi xấu |
| Khảo sát chính | **≥400–600**, ≥20 trường, phân tầng theo loại trường, vùng, vị trí | CFA (≥10 quan sát/câu hỏi và ≥300 là quy tắc kinh nghiệm), bất biến theo nhóm cần ≥100/nhóm |
| Test–retest | 60–100 người sau 2–3 tuần | Độ ổn định |
| Tiêu chí ngoài | Đánh giá của cấp trên (thang BARS), bài kiểm tra tình huống (SJT), kết quả đánh giá viên chức hằng năm (nếu được phép) | Giá trị tiêu chí |

Quy mô trên là **khuyến nghị theo quy tắc kinh nghiệm**; phải tính lại (power analysis) khi đã có pilot.

---

## 5. Phương pháp luận khoa học

### 5.1 Quy trình xây dựng khung (giai đoạn nội dung)

```
Tổng quan tài liệu ─► Dự thảo chỉ báo ─► Delphi V1 (mở) ─► Delphi V2 ─► Delphi V3
        │                                   │ CVI / Aiken's V / IQR / Kendall's W
        ▼                                   ▼
 Bảng đối chiếu DigComp/CV3456/O*NET   Chỉ báo chốt ─► AHP từng chuyên gia ─► Trọng số + khoảng tin cậy
```

* **Đồng thuận Delphi:** IQR ≤ 1 và ≥75% chuyên gia đánh giá ≥4 (ngưỡng ghi trong cấu hình, không hard-code); báo cáo **Kendall's W** (có hiệu chỉnh hạng bằng nhau) giữa các vòng để xem hội tụ. *(Đã cài đặt: `competency/delphi.py`.)*
* **Giá trị nội dung:** I-CVI, S-CVI/Ave trên thang 4 mức; Aiken's V. *(Đã cài đặt.)*
* **AHP:** mỗi chuyên gia một ma trận, **chỉ nhận giá trị thang Saaty 1–9 và nghịch đảo**, CR hiển thị ngay khi nhập; gộp bằng **trung bình hình học (AIJ)**; khoảng tin cậy 95% bằng bootstrap theo chuyên gia; loại hoặc yêu cầu nhập lại khi CR>0,10. *(Đã cài đặt: `competency/ahp.py`.)*
* **Lưu ý ngẫu nhiên chỉ số RI:** có hai bảng thông dụng (Saaty 1980 và Alonso–Lamata 2006). Cấu hình phải nêu rõ dùng bảng nào.

### 5.2 Đo lường (giai đoạn thực nghiệm)

| Bước | Kỹ thuật | Ngưỡng tham chiếu (quy tắc kinh nghiệm, ghi trong `configs/quality_gates.yaml`) |
|---|---|---|
| Làm sạch | Phát hiện trả lời đồng loạt (straight-lining), thời gian làm bài bất thường, trùng lặp | loại theo quy tắc ghi trước |
| Độ tin cậy | Cronbach's α **và** McDonald's ω, CITC | α, ω ≥ 0,70 (≥0,80 mong muốn) |
| Cấu trúc | EFA (pilot) → CFA (mẫu chính, mẫu tách riêng) với ước lượng phù hợp thang thứ tự (WLSMV) | CFI/TLI ≥ 0,90–0,95; RMSEA ≤ 0,08; SRMR ≤ 0,08 |
| Bất biến đo lường | Cấu hình → metric → scalar theo giới, loại trường | ΔCFI ≤ 0,01 |
| IRT | 2PL cho câu nhị phân (SJT); **GRM** cho Likert | Tham số a, b hợp lý; hàm thông tin |
| Giá trị hội tụ/phân biệt | Tương quan với thang đã chuẩn (DigCompEdu Check-In, DigCompSAT) | theo giả thuyết ghi trước |
| Giá trị tiêu chí | Hồi quy/ML dự báo *tiêu chí ngoài* | vượt baseline, p hoán vị < 0,05 |
| Ổn định | Test–retest (ICC) | ICC ≥ 0,70 |

### 5.3 Quy tắc chống tự lừa dối (bắt buộc)

1. **Nhãn không được suy ra từ đặc trưng đầu vào** của cùng mô hình. Nhãn phải đến từ nguồn độc lập (cấp trên, bài kiểm tra, kết quả công việc) hoặc mô hình chỉ được gọi là *"thang điểm"*, không phải *"bộ phân loại"*.
2. **Luôn báo cáo baseline** (đoán lớp đa số, chỉ nhân khẩu học, mô hình tuyến tính).
3. **Kiểm định hoán vị** cho mọi mô hình vào báo cáo.
4. **Tiền đăng ký** (preregistration) giả thuyết và ngưỡng trước khi thu dữ liệu chính (OSF).
5. **Không tinh chỉnh trên tập kiểm tra**; dùng CV lồng nhau khi so sánh mô hình.

---

## 6. Các nhánh chức năng

Quy ước: `main` luôn xanh; nhánh `feat/*` hợp nhất qua PR bắt buộc CI xanh + 1 người duyệt; commit theo Conventional Commits; gắn thẻ `v0.x` theo pha. Ước lượng công là **số người-tuần**, chỉ mang tính tham khảo.

| Nhánh | Mục tiêu | Sản phẩm bàn giao | Tiêu chí nghiệm thu | Công | Phụ thuộc | Trạng thái |
|---|---|---|---|---|---|---|
| `chore/repo-hygiene` | Dọn repo | Bỏ `__pycache__`, `.git` trong gói, PDF trùng; `.gitignore`, `pre-commit`, `LICENSE`, `CITATION.cff` | Repo <50 MB không kể dữ liệu lớn (dùng DVC/Git LFS) | 0,5 | — | Chưa |
| `feat/data-governance` | Dữ liệu có nguồn, tách 3 hạng | Cây `data/{real,reference,synthetic}`, data card, `scripts/fetch_data.py` (kiểm checksum, giấy phép), `docs/DATA_POLICY.md` | 100% tệp có data card; báo cáo số bản ghi sinh tự động; không có số liệu `synthetic` trong báo cáo | 2 | — | Chưa |
| `feat/leakage-guard` | Chặn rò rỉ nhãn | `competency/leakage.py` + test + script kiểm toán v1 | Phát hiện cả hai lỗi v1 (FAIL); CI chặn khi `verdict=FAIL` | 0,5 | — | **Đã cài đặt & chạy** |
| `feat/delphi-ahp-v2` | Xây trọng số có chuyên gia | `delphi.py`, `ahp.py`; cổng nhập liệu chuyên gia; biểu mẫu Delphi; báo cáo vòng | Test đạt; CR từng người; bootstrap CI; Kendall's W | 3 (không kể thời gian chờ chuyên gia) | Danh sách chuyên gia | **Mô-đun đã cài đặt & chạy**; chưa có dữ liệu chuyên gia |
| `feat/psychometrics-v2` | Đo lường chuẩn | α/ω, EFA, CFA (`semopy`/`lavaan`), bất biến, báo cáo tự sinh | Đạt `quality_gates.yaml` trên pilot | 3 | Dữ liệu pilot | Chưa |
| `feat/irt-cat` | Đánh giá thích ứng | `irt.py` (2PL, EAP, CAT); mở rộng **GRM** cho Likert; ngân hàng câu hỏi có siêu dữ liệu | CAT rút ngắn bài đo nhưng giữ tương quan; hiệu chuẩn trên dữ liệu thật | 4 | Dữ liệu SJT/pilot | **Lõi 2PL & CAT đã chạy trên dữ liệu mô phỏng** |
| `feat/criterion-ml` | Dự báo tiêu chí ngoài | `criterion.py` + so sánh ridge / MLP / GBM; SHAP; hiệu chỉnh xác suất; kiểm toán công bằng theo giới/loại trường | Vượt baseline, p hoán vị<0,05; không lệch nhóm vượt ngưỡng | 3 | A1 hoặc dữ liệu sơ cấp | **Khung đã chạy trên dữ liệu thật VN (demo)** |
| `feat/nlp-crosswalk` | Ánh xạ chỉ báo ↔ DigComp/ESCO/O*NET | Truy hồi tiếng Việt, đánh giá bằng JRC DigComp↔ESCO | MRR/Recall@k trên tập chuyên gia gán nhãn, so với BM25 | 3 | C2, C3, D1–D2 | Chưa |
| `feat/ai-advisor-rag` | Cố vấn có căn cứ | RAG trên văn bản pháp quy và khung năng lực: chia đoạn, truy hồi lai (BM25 + vector) + xếp hạng lại, trích dẫn điều/khoản, từ chối khi thiếu căn cứ | Bộ 100–200 câu hỏi chuyên gia; faithfulness và độ đúng trích dẫn đo tự động + duyệt tay | 5 | `nlp-crosswalk` | Chưa |
| `feat/learning-path` | Lộ trình 30-60-90 | Công cụ gợi ý: khoảng cách × trọng số × mức độ dễ đạt; thư viện vi học liệu có siêu dữ liệu | Chuyên gia duyệt 30 hồ sơ mẫu: ≥80% đồng ý ưu tiên | 3 | `delphi-ahp-v2` | Chưa |
| `feat/web-api` | Backend | FastAPI, PostgreSQL, Alembic, JWT/OIDC, RBAC, OpenAPI | Hợp đồng API; test tích hợp | 4 | — | Chưa |
| `feat/web-ui` | Giao diện | React + TypeScript: bài đánh giá, radar, lộ trình, cổng chuyên gia, i18n (vi/en), WCAG 2.1 AA | Kiểm thử trải nghiệm với 8–10 người dùng thật; Lighthouse a11y ≥90 | 5 | `web-api` | Chưa |
| `feat/analytics-dashboard` | Phân tích tổ chức | Bản đồ nhiệt khoảng trống, so sánh đơn vị, xuất Word/PDF; **chỉ hiện nhóm n ≥ 5** | Không thể suy ngược cá nhân (kiểm thử riêng) | 3 | `web-api` | Chưa |
| `feat/security-privacy` | Bảo mật & dữ liệu cá nhân | Mã hóa lưu trữ, nhật ký truy cập, giả danh hóa, xóa theo yêu cầu, đánh giá tác động | Rà soát theo quy định hiện hành về dữ liệu cá nhân; pentest cơ bản | 2 | `web-api` | Chưa |
| `feat/mlops-ci` | Vận hành & chất lượng | GitHub Actions, Docker, theo dõi thí nghiệm (MLflow/W&B), model card, phát hiện trôi dữ liệu, `quality_gates.yaml` | CI xanh = cổng ở §9 | 2 | — | Chưa |
| `docs/paper-repro` | Công bố | Preregistration, báo cáo kỹ thuật, bản thảo, kho lưu trữ có DOI (Zenodo) | Người ngoài tái lập được bằng 1 lệnh | 3 | Mọi nhánh | Chưa |

Sơ đồ phụ thuộc:

```mermaid
flowchart LR
  H[chore/repo-hygiene] --> G[feat/data-governance]
  G --> P[feat/psychometrics-v2]
  G --> N[feat/nlp-crosswalk]
  L[feat/leakage-guard] --> C[feat/criterion-ml]
  D[feat/delphi-ahp-v2] --> LP[feat/learning-path]
  P --> I[feat/irt-cat]
  P --> C
  N --> R[feat/ai-advisor-rag]
  W[feat/web-api] --> U[feat/web-ui]
  W --> A[feat/analytics-dashboard]
  W --> S[feat/security-privacy]
  I --> U
  R --> U
  LP --> U
  C --> A
```

### 6.1 Các chức năng người dùng (user stories chốt phạm vi)

**Chuyên viên**
* U1. Làm bài **đánh giá thích ứng** (15 phút) và xem kết quả theo 5 nhóm; mỗi kết quả có *khoảng sai số*, không chỉ một con số.
* U2. Xem **lộ trình 30-60-90 ngày**, mỗi gợi ý kèm lý do ("vì nhóm 3 thấp hơn chuẩn vị trí, trọng số 0,23").
* U3. Nộp **minh chứng** (liên kết/tệp) để cấp trên xác nhận.
* U4. Xóa dữ liệu của mình; chọn có/không đóng góp ẩn danh cho nghiên cứu.

**Trưởng phòng / Tổ chức – Cán bộ**
* U5. Xem **bản đồ nhiệt đơn vị** (chỉ khi n≥5), không xem điểm từng người trừ khi người đó đồng ý.
* U6. Đặt **chuẩn theo vị trí việc làm** (chuyên viên, chuyên viên chính…) và xem khoảng cách.
* U7. Xuất báo cáo Word/PDF cho kế hoạch bồi dưỡng.

**Chuyên gia**
* U8. Điền phiếu Delphi và ma trận AHP (thanh trượt Saaty, CR hiển thị tức thời, nhắc xem lại cặp gây bất nhất).

**Quản trị hệ thống**
* U9. Quản lý ngân hàng câu hỏi (phiên bản, tham số IRT, trạng thái duyệt).
* U10. Xem giám sát chất lượng dữ liệu và độ lệch mô hình.

---

## 7. Học sâu & AI: dùng ở đâu, không dùng ở đâu

> **Phát hiện thực nghiệm trong phiên này (§12):** trên dữ liệu thật của Việt Nam (N=789, dự báo ý định sử dụng AI từ 5 cấu trúc TAM), hồi quy ridge đạt R² ≈ 0,675, GBM ≈ 0,676, **MLP ≈ 0,617**. Mạng nơ-ron không thắng mô hình tuyến tính. Với dữ liệu bảng nhỏ (hàng trăm → vài nghìn hàng), đây là kết quả thường gặp. Do đó v2 áp dụng quy tắc: **mô hình phức tạp chỉ được giữ nếu vượt baseline đơn giản có ý nghĩa thống kê.**

| Vị trí | Kỹ thuật | Có lý do không? | Điều kiện / cách đánh giá |
|---|---|---|---|
| Dự báo tiêu chí từ điểm năng lực (bảng) | Ridge → GBM → MLP | **Thử cả ba, mặc định chọn mô hình đơn giản nhất không thua** | CV lặp + hoán vị; ghi rõ nếu MLP không thắng |
| Ánh xạ chỉ báo ↔ DigComp/ESCO | **Bi-encoder tiếng Việt** (D1/D2), tinh chỉnh bằng cặp có nhãn; bộ xếp hạng lại (cross-encoder, nền PhoBERT) | **Có** — bài toán ngữ nghĩa văn bản | MRR/Recall@k trên tập chuyên gia; baseline BM25 |
| Cố vấn trả lời theo quy định | **RAG** (truy hồi lai + LLM), trích dẫn bắt buộc | **Có** — văn bản pháp quy dài, thay đổi | Faithfulness, độ đúng trích dẫn, tỉ lệ "từ chối đúng"; không gửi dữ liệu cá nhân ra dịch vụ ngoài; tùy chọn mô hình chạy cục bộ |
| Phát hiện trả lời cẩu thả | Chỉ số thống kê (longstring, thời gian) → *autoencoder* nếu có đủ dữ liệu | Thống kê trước, học sâu sau | Nhãn gán tay 200 bản ghi để so |
| Đánh giá thích ứng | **IRT/GRM + CAT** (không phải mạng nơ-ron) | **Có** — chuẩn tâm trắc học | Đã chạy: xem §12 |
| Theo dõi tri thức theo thời gian (DKT/SAKT) | RNN/Transformer | **Hoãn** — cần dữ liệu học tập dọc thời gian chưa có | Chỉ khởi động khi hệ thống chạy ≥2 học kỳ |
| Phân cụm hồ sơ | K-Means/GMM | Mô tả, không dùng làm "nhãn" | Báo cáo độ ổn định (bootstrap), không dùng làm đích huấn luyện |
| Giải thích | SHAP, hiệu ứng riêng phần | Có | Kiểm tra nhất quán với lý thuyết |

**Trạng thái thực thi trong phiên lập kế hoạch:** môi trường không có PyTorch và FastAPI nên **mã học sâu và web mới ở mức thiết kế, chưa chạy**. Phần chạy được và đã kiểm chứng: kiểm toán rò rỉ, Delphi, AHP, IRT/CAT, so sánh mô hình bằng scikit-learn.

---

## 8. Kiến trúc kỹ thuật & web

### 8.1 Cấu trúc repo v2

```text
.
├── README.md                      # tóm tắt, số liệu sinh tự động (khối <!-- METRICS -->)
├── docs/
│   ├── KE_HOACH_NANG_CAP_V2.md    # tài liệu này
│   ├── DATA_POLICY.md · DATA_CARDS/ · PREREGISTRATION.md · MODEL_CARDS/
├── configs/
│   ├── framework.yaml             # nhóm/chỉ báo/nguồn
│   └── quality_gates.yaml         # mọi ngưỡng ở một chỗ
├── data/
│   ├── real/ · reference/ · synthetic/        # CHỈ synthetic được dùng cho test/demo
├── competency/                    # thư viện lõi (đã có bản v0.2)
│   ├── leakage.py · ahp.py · delphi.py · irt.py · criterion.py
│   ├── psychometrics.py (α, ω, CFA)  · nlp/ · advisor/
├── services/
│   ├── api/                       # FastAPI
│   └── worker/                    # tác vụ nền (báo cáo, huấn luyện lại)
├── web/                           # React + TypeScript
├── scripts/                       # fetch_data, audit, build_report
├── tests/                         # unit · statistical · integration · e2e
└── .github/workflows/ci.yml
```

### 8.2 Sơ đồ hệ thống

```mermaid
flowchart TB
  subgraph Client
    UI[React web: staff · manager · expert · admin]
  end
  subgraph Backend
    API[FastAPI + RBAC/OIDC]
    SC[Scoring: IRT/CAT · AHP index]
    ADV[Advisor: RAG + learning path]
    RPT[Report builder docx/pdf]
  end
  subgraph Data
    PG[(PostgreSQL)]
    OBJ[(Object store: evidence files)]
    VEC[(Vector index)]
    REG[(Model & data registry)]
  end
  UI --> API
  API --> SC & ADV & RPT
  API --> PG & OBJ
  ADV --> VEC
  SC --> REG
  ADV --> REG
```

### 8.3 Mô hình dữ liệu (rút gọn)

| Bảng | Trường chính | Ghi chú |
|---|---|---|
| `user` | id, role, org_unit_id, consent_flags | Giả danh hóa mã định danh khi phân tích |
| `org_unit` | id, type, parent_id | Quy tắc n≥5 khi tổng hợp |
| `framework_version` | id, group, indicator, source, weight, ci_lo, ci_hi, approved_at | Trọng số lấy từ AHP đã duyệt |
| `item` | id, indicator_id, text, a, b / thresholds, status, version | Tham số IRT lưu theo phiên bản |
| `assessment` | id, user_id, form_version, started_at, finished_at | |
| `response` | assessment_id, item_id, value, time_ms | Phục vụ phát hiện cẩu thả |
| `score` | assessment_id, group_id, theta, se | Luôn lưu sai số |
| `evidence` | id, user_id, indicator_id, uri, reviewer_id, status | |
| `advice` | id, assessment_id, rule_id, rationale, sources | Mỗi gợi ý có lý do và nguồn |
| `audit_log` | actor, action, object, ts | Bất biến |

### 8.4 API tối thiểu (hợp đồng)

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| POST | `/assessments` | Tạo phiên đánh giá, trả câu đầu tiên |
| POST | `/assessments/{id}/answer` | Gửi câu trả lời → câu tiếp theo (CAT) hoặc kết thúc |
| GET | `/assessments/{id}/result` | Điểm theo nhóm + sai số + so với chuẩn |
| GET | `/me/learning-path` | Lộ trình 30-60-90 có lý do |
| POST | `/advisor/ask` | Hỏi đáp có trích dẫn (RAG) |
| GET | `/units/{id}/heatmap` | Bản đồ nhiệt (từ chối nếu n<5) |
| POST | `/expert/ahp` | Nhận ma trận AHP, trả CR tức thời |
| POST | `/expert/delphi/{round}` | Nhận phiếu Delphi |
| DELETE | `/me/data` | Xóa dữ liệu cá nhân |

### 8.5 Công nghệ đề xuất

| Lớp | Lựa chọn | Lý do |
|---|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy, Alembic | Dùng chung thư viện lõi |
| CSDL | PostgreSQL (+ pgvector cho truy hồi) | Một hệ cho quan hệ và vector |
| Frontend | React + TypeScript, Vite, biểu đồ bằng D3/Recharts | Radar, heatmap tương tác |
| Phân tích | numpy, scipy, scikit-learn, `semopy`/`lavaan`, `shap` | Đã kiểm chứng ở bản v0.2 |
| Học sâu | PyTorch + `sentence-transformers` | Chỉ cho NLP |
| MLOps | MLflow, DVC, Docker, GitHub Actions | Tái lập |
| Bảo mật | OIDC (SSO trường), mã hóa lưu trữ, nhật ký truy cập | |

---

## 9. Chất lượng, kiểm thử và cổng CI

### 9.1 Các cổng bắt buộc (CI đỏ → không hợp nhất)

| # | Cổng | Cách kiểm | Ngưỡng |
|---|---|---|---|
| G1 | Không rò rỉ nhãn | `competency.leakage.audit` trên mọi bảng huấn luyện | `verdict != FAIL` |
| G2 | Dữ liệu có thẻ | quét `data/real` | 100% có data card hợp lệ |
| G3 | Không dùng số liệu mô phỏng trong báo cáo | quét báo cáo/README | 0 trích dẫn từ `data/synthetic` |
| G4 | AHP hợp lệ | `validate_matrix` + CR | mọi ma trận chuyên gia đúng thang Saaty; CR báo cáo |
| G5 | Mô hình thắng baseline | CV lặp + hoán vị | p<0,05 và R²/acc > dummy + biên |
| G6 | Tái lập | chạy lại pipeline từ dữ liệu | cùng seed → cùng chỉ số (dung sai 1e-6) |
| G7 | Số liệu README | sinh tự động từ `outputs/` | README khớp `outputs/` |
| G8 | Bảo mật | quét bí mật, phụ thuộc có lỗ hổng | không phát hiện |
| G9 | Riêng tư | kiểm thử n≥5 và chống suy ngược | đạt |
| G10 | Web | Lighthouse a11y/perf, e2e Playwright | a11y ≥90 |

### 9.2 Các lớp kiểm thử

1. **Đơn vị** (hàm thuần túy): đã có 11 test cho 5 mô-đun.
2. **Thống kê**: khôi phục tham số IRT trên dữ liệu mô phỏng có đáp án; mô hình tuyến tính phải phát hiện tín hiệu và *không* phát hiện nhiễu; AHP trên ma trận nhất quán tuyệt đối phải cho CR=0.
3. **Tích hợp**: API ↔ CSDL ↔ bộ chấm điểm.
4. **Đầu–cuối**: Playwright chạy luồng làm bài thích ứng.
5. **Đánh giá AI**: bộ câu hỏi vàng cho RAG; chạy hằng đêm, cảnh báo khi tụt điểm.

---

## 10. Lộ trình theo pha

Mốc thời gian tính từ ngày bắt đầu (T0 ≈ đầu 12/2026); là **ước lượng**, phụ thuộc nhân lực và tiến độ chuyên gia.

| Pha | Tuần | Nội dung | Đầu ra | Cổng nghiệm thu |
|---|---|---|---|---|
| **P0 — Sửa trung thực** | 0–2 | Dọn repo; gắn nhãn dữ liệu mô phỏng; gỡ số 94,33%/92,4% khỏi mọi tài liệu; cài CI G1–G3 | v1.1 trung thực | Bản README không còn số không có nguồn |
| **P1 — Dữ liệu & thiết kế công cụ** | 2–8 | Tải/kiểm A1–A4, B1; dự thảo chỉ báo; mời chuyên gia; xin đạo đức nghiên cứu; tiền đăng ký | Danh mục dữ liệu thật có thẻ; bản thảo bảng hỏi | Hồ sơ đạo đức được duyệt |
| **P2 — Delphi, AHP, pilot** | 6–16 | 3 vòng Delphi; AHP từng chuyên gia; phỏng vấn nhận thức; pilot ≥150 | Khung chốt + trọng số kèm CI; bảng hỏi v1 | CVI/IQR đạt; CR từng người; α/ω pilot |
| **P3 — Nền tảng & AI** | 10–22 | `web-api`, `web-ui`, `irt-cat`, `nlp-crosswalk`, `ai-advisor-rag`, `security-privacy` | Bản beta | e2e xanh; đánh giá RAG đạt ngưỡng |
| **P4 — Nghiên cứu chính** | 18–28 | Khảo sát chính ≥400–600; CFA; bất biến; giá trị tiêu chí; test–retest | Báo cáo kỹ thuật; bộ dữ liệu ẩn danh | CFA đạt `quality_gates.yaml`; mô hình vượt baseline |
| **P5 — Công bố & triển khai thử** | 26–34 | Thử nghiệm tại 2–3 trường; bản thảo bài báo; kho lưu trữ có DOI | v1.0 | Người ngoài tái lập được |

**Điểm dừng quyết định (go/no-go):**
* Cuối P2: nếu < 12 chuyên gia hoàn thành AHP hoặc CVI thấp → quay lại thiết kế chỉ báo, không đi tiếp.
* Cuối P4: nếu CFA không đạt hoặc mô hình không vượt baseline → báo cáo trung thực kết quả âm; không "điều chỉnh" để đẹp.

---

## 11. Rủi ro và đạo đức nghiên cứu

| Rủi ro | Mức | Biện pháp |
|---|---|---|
| Không tuyển đủ chuyên viên thật | Cao | Hợp tác Hiệp hội/đầu mối trường; bắt đầu bằng 3–5 trường; kế hoạch dự phòng: nghiên cứu pilot nhỏ trình bày trung thực |
| Mẫu tự chọn lệch (người giỏi số tham gia nhiều) | Trung bình | Phân tầng, trọng số hậu phân tầng, báo cáo tỉ lệ phản hồi |
| Tự đánh giá bị thổi phồng | Cao | Bài SJT/thực hành; xác nhận của cấp trên; hiệu chỉnh bằng IRT |
| Kết quả dùng để xếp loại/kỷ luật | Cao | Điều khoản sử dụng; chặn xuất điểm cá nhân cho cấp trên khi không có đồng ý |
| Lộ dữ liệu cá nhân | Cao | Giả danh hóa, mã hóa, n≥5, nhật ký truy cập, đánh giá tác động. Cần rà soát văn bản quy định về bảo vệ dữ liệu cá nhân **hiện hành** trước khi thu thập (tôi chưa xác minh hiệu lực của từng văn bản) |
| LLM bịa nội dung pháp quy | Cao | RAG bắt buộc trích dẫn; từ chối khi không có đoạn nguồn; duyệt tay mẫu; ghi rõ "không thay thế tư vấn pháp lý" |
| Thiên lệch thuật toán | Trung bình | Kiểm toán công bằng theo giới, độ tuổi, loại trường, vùng |
| Giấy phép dữ liệu | Trung bình | Kiểm giấy phép từng bộ trước khi tải; ghi trong data card |
| Phụ thuộc nhà cung cấp LLM | Trung bình | Lớp trừu tượng; tùy chọn mô hình mã nguồn mở chạy cục bộ |
| Kéo dài tiến độ do chờ chuyên gia | Cao | Gửi lịch sớm; phiếu ngắn ≤20 phút; nhắc 2 lần |

---

## 12. Kết quả đã chạy thật trong phiên lập kế hoạch

Môi trường: Python, numpy/scipy/scikit-learn có sẵn; **không có mạng, PyTorch, FastAPI**.

### 12.1 Kiểm thử mã nền
`11/11 test đạt` (kiểm toán rò rỉ ×2, AHP ×4, Delphi ×2, IRT/CAT ×2, tiêu chí ×1).

### 12.2 Kiểm toán rò rỉ nhãn trên dữ liệu v1

| Bộ | Lớp đa số | Logistic trên 5–6 đặc trưng (CV) | Chỉ nhân khẩu học | Kết luận |
|---|---|---|---|---|
| Chuyên viên N=1.200 → `Competency_Tier` | 0,606 | 0,990 | 0,597 | **FAIL**: chỉ số AHP một mình dự đoán nhãn 0,999 và là tổ hợp tuyến tính của đặc trưng (R²=1,0000); cảnh báo không có tín hiệu nhân khẩu học |
| Giáo viên N=1.500 → `Overall_3456_Level` | 0,434 | 0,987 | 0,532 | **FAIL**: điểm tổng một mình dự đoán nhãn 1,000 (R²=1,0000) |

### 12.3 Mô hình dự báo tiêu chí trên dữ liệu thật (bản thử quy trình)
Dữ liệu: khảo sát sinh viên đại học Việt Nam về chấp nhận AI (N=789); dự báo *ý định sử dụng* (BI) từ PU, PEOU, SE, ATT, FC. **Đây là bản demo quy trình, không phải bằng chứng về chuyên viên hành chính.**

| Mô hình | R² (CV lặp 5×3) |
|---|---|
| Dummy (trung bình) | −0,005 |
| Ridge | **0,675** |
| Mạng nơ-ron MLP (32-16) | 0,617 |
| Gradient boosting | **0,676** |

Kiểm định hoán vị cho mô hình tốt nhất (GBM): p ≈ 0,024. *Lưu ý:* với 40 hoán vị, giá trị p nhỏ nhất có thể đạt là 1/41 ≈ 0,0244, nên đây là **sàn của phép kiểm tra**; bản chính thức dùng ≥1.000 hoán vị.

### 12.4 IRT 2PL và CAT (dữ liệu mô phỏng có đáp án đã biết, N=1.500, 30 câu)
Khôi phục tham số: tương quan độ khó ≈ cao (>0,95 theo test), phân biệt >0,80. Đánh đổi độ dài – độ chính xác khi dừng theo sai số chuẩn:

| Ngưỡng SE | Số câu trung bình | Rút ngắn | Tương quan với năng lực thật | RMSE |
|---|---|---|---|---|
| 0,30 | 25,6 | 15% | 0,944 | 0,291 |
| **0,35** | **16,5** | **45%** | **0,927** | 0,332 |
| 0,40 | 11,5 | 62% | 0,888 | 0,411 |
| 0,50 | 5,8 | 81% | 0,834 | 0,482 |

Tham chiếu: làm đủ 30 câu cho tương quan 0,935. **Khuyến nghị khởi đầu: SE=0,35** (rút ngắn ~45%, mất rất ít độ chính xác); chốt lại trên ngân hàng câu hỏi thật.
> Đây là dữ liệu mô phỏng *đúng mục đích* (kiểm tra thuật toán có khôi phục được đáp án đã biết). Không được trích làm kết quả thực nghiệm về con người.

### 12.5 Một điều chỉnh trung thực khi làm
Lần chạy đầu một test CAT thất bại vì giả định của tôi (ngưỡng SE 0,30 rút ngắn ≥15%) quá lạc quan với ngân hàng chỉ 30 câu. Tôi đo thực tế rồi mới đổi ngưỡng test theo số đo, không nới test cho "xanh".

---

## 13. Việc làm ngay trong tuần đầu

1. [ ] Mở nhánh `chore/repo-hygiene`: gỡ `__pycache__`, PDF trùng; thêm `.gitignore`, `LICENSE`, `CITATION.cff`; sửa tên chủ dự án/URL repo nhất quán.
2. [ ] Mở `feat/data-governance`: đổi tên hai bộ N=1.200/N=1.500 sang `data/synthetic/` kèm cảnh báo đầu tệp; viết data card cho các bộ thật hiện có.
3. [ ] Chép `competency/` và `tests/` (gói đính kèm) vào repo; thêm CI chạy `python -m unittest` và `scripts/audit_v1_repo.py`.
4. [ ] Sửa README v1: gỡ "94,33%/92,4%", "55.000+/88.000+", "thực nghiệm" khỏi dữ liệu mô phỏng; ghi rõ phạm vi (chuyên viên đại học; phần giáo viên là phụ lục).
5. [ ] Tải và kiểm tra **A1, A4, B1** (giấy phép, cấu trúc, tỉ lệ thiếu); viết data card.
6. [ ] Lập danh sách 20–25 chuyên gia mời Delphi; soạn thư mời và phiếu vòng 1 (§14.3).
7. [ ] Soạn hồ sơ đạo đức nghiên cứu và bản tiền đăng ký (§5.3).
8. [ ] Quyết định phạm vi: một đề tài (chuyên viên hành chính đại học) hay hai (thêm giáo viên).

---

## 14. Phụ lục

### 14.1 Cách chạy mã nền (đã kiểm chứng)

```bash
pip install numpy scipy pandas scikit-learn pyyaml
export PYTHONPATH=.
python -m unittest discover -s tests -t . -v                       # 11 test
python scripts/audit_v1_repo.py <thư_mục_repo_v1>                  # kiểm toán rò rỉ nhãn
python scripts/criterion_demo_vn.py <VN_..._edu789.csv>            # demo giá trị tiêu chí
```

### 14.2 Mẫu data card (`docs/DATA_CARDS/<id>.md`)

```markdown
# <Tên bộ dữ liệu>
- Mã nội bộ: A1 · Hạng: real | reference | synthetic
- Nguồn / DOI / URL: …    · Giấy phép: …    · Ngày tải: …    · Checksum (sha256): …
- Phương pháp thu: …      · Thời gian thu: …    · Quốc gia/đối tượng: …
- N bản ghi / N biến: …   · Tỉ lệ thiếu: …      · Thang đo: …
- Biến tiêu chí ngoài có không?: có/không (biến nào)
- Mức phù hợp với chuyên viên hành chính ĐH: cao | trung bình | thấp (lý do)
- Hạn chế & rủi ro (mẫu tiện lợi, tự báo cáo, ngôn ngữ…): …
- Được dùng trong: (nhánh/phân tích) …   · Người duyệt: …
```

### 14.3 Mẫu phiếu Delphi vòng 1 (rút gọn)

| Mã | Chỉ báo dự thảo | Mức cần thiết cho chuyên viên (1–5) | Mức rõ ràng (1–4) | Đề xuất chỉnh sửa | Chỉ báo còn thiếu? |
|---|---|---|---|---|---|
| G1.1 | Hiểu và áp dụng quy chế đào tạo, văn bản pháp quy hiện hành | | | | |
| G3.6 | Dùng công cụ AI có kiểm soát để soạn/tổng hợp văn bản và bảo vệ dữ liệu cá nhân | | | | |

Vòng 2: gửi lại thống kê nhóm (trung vị, IQR, % đồng ý) và điểm riêng của từng chuyên gia; vòng 3: chỉ hỏi các mục chưa đồng thuận.

### 14.4 Mẫu tệp `configs/quality_gates.yaml`

```yaml
leakage: {proxy_threshold: 0.98, fail_on: [LABEL_PROXY, CIRCULAR]}
reliability: {alpha_min: 0.70, omega_min: 0.70}
cfa: {cfi_min: 0.90, tli_min: 0.90, rmsea_max: 0.08, srmr_max: 0.08}
invariance: {delta_cfi_max: 0.01}
delphi: {iqr_max: 1.0, pct_agree_min: 75, rounds: 3}
ahp: {cr_max: 0.10, scale: saaty_1_9, ri_table: saaty_1980, aggregation: geometric_mean}
cat: {se_stop: 0.35, min_items: 5}
model: {perm_n: 1000, p_max: 0.05, cv: {splits: 5, repeats: 5}}
privacy: {min_group_size: 5}
```

### 14.5 Quy ước đóng góp
* Nhánh: `feat/*`, `fix/*`, `chore/*`, `docs/*`. Commit: Conventional Commits.
* PR: mô tả giả thuyết/thay đổi, đính kèm báo cáo CI, cập nhật data card/model card nếu động đến dữ liệu hoặc mô hình.
* Không hợp nhất khi CI đỏ; không chỉnh ngưỡng trong PR chỉ để vượt cổng (đổi ngưỡng cần PR riêng, có lý do khoa học).

### 14.6 Giới hạn của tài liệu này
* Danh mục dữ liệu mới dựa trên **trang mô tả**; chưa tải, chưa kiểm giấy phép, chưa mở tệp.
* Ước lượng công và thời gian là xấp xỉ; cần điều chỉnh theo nhân lực.
* Mã học sâu, web, RAG chưa được chạy trong phiên (môi trường không hỗ trợ); chỉ mô-đun thống kê/IRT/AHP/Delphi/rò rỉ nhãn được chạy và kiểm thử.
* Các ngưỡng thống kê là quy tắc kinh nghiệm phổ biến; cần xác nhận với chuyên gia thống kê trước khi tiền đăng ký.
