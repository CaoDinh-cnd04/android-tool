# 📱 Hướng Dẫn Nhanh - Chạy Trên Android Emulator

## ⚡ Cách Nhanh Nhất

### Bước 1: Chạy Script Tự Động

```powershell
.\run_android_demo.ps1
```

Script sẽ tự động:
- ✅ Khởi động Server
- ✅ Khởi động Client Agent
- ✅ Hiển thị hướng dẫn

### Bước 2: Mở Android Emulator

1. Mở Android Emulator (Android Studio AVD hoặc Genymotion)
2. Mở trình duyệt trong emulator
3. Truy cập: **`http://10.0.2.2:5000`**

**Lưu ý**: `10.0.2.2` là IP đặc biệt của Android Emulator để truy cập `localhost` của máy host.

### Bước 3: Đăng Nhập và Sử Dụng

- **Username**: `admin`
- **Password**: `admin123`
- **Device ID**: `ANDROID_EMU_001`

### Bước 4: Gửi Lệnh Giám Sát

1. Chọn device: `ANDROID_EMU_001`
2. Chọn lệnh:
   - `check_internet` - Kiểm tra kết nối Internet
   - `screenshot` - Chụp ảnh màn hình
   - `camera` - Chụp ảnh camera
   - `location` - Lấy vị trí GPS
3. Click "Gửi Lệnh"
4. Xem kết quả trong "Dữ Liệu Giám Sát"

---

## 🔧 Chạy Thủ Công

### Terminal 1: Server

```powershell
cd D:\DAMH
python server/app.py
```

### Terminal 2: Client Agent

```powershell
cd D:\DAMH
python client/agent.py --device-id ANDROID_EMU_001 --username admin --password admin123 --poll
```

### Android Emulator: Web Admin

Mở browser và truy cập: `http://10.0.2.2:5000`

---

## 📊 Thu Thập Thông Tin Theo Đề Tài

Hệ thống mô phỏng các chức năng:

### ✅ Giám Sát Truy Cập Internet
- **Lệnh**: `check_internet`
- **Kết quả**: Trạng thái kết nối Internet (connected/disconnected)

### ✅ Chụp Ảnh Màn Hình
- **Lệnh**: `screenshot`
- **Kết quả**: Ảnh PNG được lưu trong `uploads/screenshots/`

### ✅ Điều Khiển Camera
- **Lệnh**: `camera`
- **Kết quả**: Ảnh JPEG được lưu trong `uploads/camera/`

### ✅ Xác Định Vị Trí
- **Lệnh**: `location`
- **Kết quả**: Tọa độ GPS (latitude, longitude, accuracy)

### ✅ Cài Đặt Bằng Tay Với Đồng Ý
- Yêu cầu username/password để authenticate
- JWT token được cấp sau khi đăng nhập thành công
- Mọi hành động đều được ghi audit log

---

## 🔐 Bảo Mật

- ✅ **Mã hóa AES-256**: Tất cả dữ liệu được mã hóa trước khi gửi
- ✅ **JWT Authentication**: Xác thực bằng token
- ✅ **Replay Attack Protection**: Nonce + Timestamp
- ✅ **Audit Logging**: Ghi lại mọi hành động

---

## 🌐 Cấu Hình Mạng

### Android Emulator
- **Server URL**: `http://10.0.2.2:5000`
- `10.0.2.2` là IP đặc biệt để truy cập host machine

### Máy Host
- **Server URL**: `http://localhost:5000`

### Thiết Bị Thật (cùng mạng WiFi)
- **Server URL**: `http://192.168.110.216:5000`
- Thay đổi IP theo IP máy của bạn

---

## ❓ Troubleshooting

### Không kết nối được từ Android Emulator

1. **Kiểm tra Server đang chạy**:
   ```powershell
   # Trên máy host
   curl http://localhost:5000/api/health
   ```

2. **Kiểm tra Firewall**:
   - Cho phép Python qua Windows Firewall
   - Hoặc tắt firewall tạm thời (chỉ cho test)

3. **Kiểm tra Server Host**:
   - Server phải bind `0.0.0.0` (đã cấu hình trong `.env`)

### Client không nhận được lệnh

1. Kiểm tra client đang chạy với `--poll`
2. Kiểm tra device ID khớp với device ID trong admin panel
3. Kiểm tra JWT token còn hợp lệ

---

## 📝 File .env

File `.env` đã được tạo tự động với cấu hình:
- `SERVER_HOST=0.0.0.0` - Cho phép truy cập từ mọi interface
- `SERVER_PORT=5000` - Port mặc định
- `JWT_SECRET_KEY` - Secret key cho JWT

Nếu cần thay đổi, sửa file `.env` và restart server.

---

## 🎯 Demo Workflow

1. ✅ Khởi động server
2. ✅ Khởi động client agent
3. ✅ Mở Android Emulator
4. ✅ Truy cập admin panel: `http://10.0.2.2:5000`
5. ✅ Đăng nhập: `admin` / `admin123`
6. ✅ Gửi lệnh giám sát
7. ✅ Xem dữ liệu thu thập được
8. ✅ Xem audit logs

---

**Chúc bạn demo thành công! 🚀**
