# Backend - Giai đoạn 2

Server Python FastAPI giúp kết nối với Binance WebSocket, lấy giá Live, tổ chức dữ liệu thành Time-Series (lưu MongoDB) và chia sẻ cho Frontend.

## Hướng dẫn khởi chạy

**1. Cài đặt MongoDB**
Đảm bảo bạn đã cài đặt MongoDB Compass và MongoDB server đang chạy trên máy ở cổng `27017` (Mặc định).
Bạn không cần tạo collection thủ công, hệ thống sẽ tự động khởi tạo chuẩn Time-Series Database.

**2. Khởi động môi trường ảo & Server**
Mở 1 Terminal mới (Riêng biệt với Terminal đang chạy Frontend), gọi lệnh sau:

```bash
cd backend
venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

Nếu thành công, bạn sẽ thấy Terminal in ra nhật ký: `Connected to Binance WebSocket!` và liên tục kéo số liệu giá về.
