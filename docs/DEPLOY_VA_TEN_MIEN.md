# Hướng dẫn Đưa Web lên Mạng (Deploy) & Gắn Tên miền Riêng

## 1. Triển khai miễn phí để lấy link Demo (`https://...`) qua Render
Kho mã nguồn đã tích hợp sẵn `Dockerfile` và `render.yaml`:
1. Đăng nhập [Render](https://render.com) bằng tài khoản GitHub (`CongAnhNguyn1916`).
2. Chọn **New + → Blueprint** (hoặc **Web Service**) và trỏ tới repository `khnangluc-chuyenvien-csgddh`.
3. Render sẽ tự đọc `render.yaml` và `Dockerfile`, cấp sẵn link `https://khnangluc-chuyenvien-csgddh.onrender.com`:
   - Trang chọn cổng: `/`
   - Cổng Quản trị: `/admin`
   - Cổng Tự đánh giá: `/hocvien`
> **Lưu ý gói Free:** Máy chủ miễn phí sẽ tạm ngủ sau ~15 phút không có truy cập; dữ liệu SQLite trong `storage/` chỉ lưu tạm thời trên gói free.

## 2. Gắn Tên miền Riêng (`.id.vn`, `.io.vn`, `.com` hoặc Subdomain Trường)
1. Ở trang quản trị Render → **Settings → Custom Domains → Add Custom Domain**, nhập tên miền (ví dụ `nangluc.tentruong.edu.vn` hoặc `khnangluc.io.vn`).
2. Tại nhà cung cấp tên miền (Tenten, iNET, Nhân Hòa, Cloudflare...), tạo bản ghi **CNAME** trỏ về địa chỉ Render cấp.
3. Render tự động cấp chứng chỉ SSL (`HTTPS`) miễn phí sau vài phút.

## 3. Triển khai Chính thức trên VPS tại Việt Nam (Tuân thủ Luật 91/2025/QH15)
Khi thu thập dữ liệu thật của cán bộ/giáo viên/sinh viên, chạy Docker trên VPS đặt tại Việt Nam để đảm bảo dữ liệu lưu trong nước:
```bash
docker build -t khnangluc-app .
docker run -d -p 8080:8080 -v $(pwd)/storage:/app/storage --restart unless-stopped khnangluc-app
```
Sau đó dùng Nginx/Caddy làm Reverse Proxy và bật SSL Let's Encrypt cho tên miền của đơn vị.
