# 🧪 Hướng Dẫn Test Demo Hệ Thống

## 📋 Chuẩn Bị

1. ✅ Python đã cài đặt
2. ✅ Dependencies đã cài (`pip install -r requirements.txt`)
3. ✅ Android Emulator đang chạy (hoặc có thể test trên browser máy host)

## 🚀 Các Bước Test Demo

### Bước 1: Khởi Động Server

Mở **Terminal 1** (PowerShell):

```powershell
cd D:\DAMH
.\start_server.ps1
```

**Kết quả mong đợi:**
```
 * Serving Flask app 'server.app'
 * Debug mode: on
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.110.216:5000
```

**Đợi 5-10 giây** để server khởi động hoàn toàn.

### Bước 2: Khởi Động Client Agent

Mở **Terminal 2** (PowerShell mới):

```powershell
cd D:\DAMH
.\start_client.ps1
```

**Kết quả mong đợi:**
```
[✓] Đăng nhập thành công. Device ID: ANDROID_EMU_001
[*] Bắt đầu polling lệnh từ server (interval: 5s)...
```

### Bước 3: Truy Cập Web Admin

#### Cách 1: Từ Android Emulator (Khuyến Nghị)

1. Mở **Chrome** trong Android Emulator
2. Nhập địa chỉ: `http://10.0.2.2:5000`
3. Bạn sẽ thấy trang đăng nhập

#### Cách 2: Từ Máy Host

1. Mở **Chrome** trên máy Windows
2. Nhập địa chỉ: `http://localhost:5000`
3. Bạn sẽ thấy trang đăng nhập

### Bước 4: Đăng Nhập

1. **Username**: `admin`
2. **Password**: `admin123`
3. Click nút **"Đăng Nhập"**

**Kết quả mong đợi:**
- Trang chuyển sang Admin Panel
- Hiển thị: "User: admin | Role: admin"
- Có các section: Quản Lý Thiết Bị, Gửi Lệnh, Dữ Liệu Giám Sát, Audit Logs

### Bước 5: Kiểm Tra Thiết Bị

1. Trong section **"📱 Quản Lý Thiết Bị"**
2. Click nút **"Tải Lại Danh Sách"**
3. Bạn sẽ thấy device: `ANDROID_EMU_001`

### Bước 6: Gửi Lệnh Giám Sát

1. Trong section **"⚡ Gửi Lệnh"**
2. Nhập **Device ID**: `ANDROID_EMU_001`
3. Chọn một trong các lệnh:
   - `check_internet` - Kiểm tra Internet
   - `screenshot` - Chụp màn hình
   - `camera` - Chụp camera
   - `location` - Lấy vị trí
4. Click **"Gửi Lệnh"**

**Kết quả mong đợi:**
- Thông báo: "Lệnh đã được gửi thành công!"
- Trong Terminal 2 (Client), bạn sẽ thấy:
  ```
  [*] Nhận lệnh: screenshot
  [✓] Gửi screenshot thành công
  ```

### Bước 7: Xem Dữ Liệu Giám Sát

1. Trong section **"📊 Dữ Liệu Giám Sát"**
2. Click **"Tải Dữ Liệu"**
3. Bạn sẽ thấy bảng dữ liệu với:
   - Device ID
   - Loại dữ liệu (screenshot, camera, location, internet_status)
   - Thời gian thu thập
   - Link để xem file (nếu có)

### Bước 8: Xem Audit Logs

1. Trong section **"📝 Audit Logs"**
2. Click **"Tải Logs"**
3. Bạn sẽ thấy bảng logs với:
   - Thời gian
   - User ID
   - Device ID
   - Hành động (login_success, command_issued, data_received, etc.)
   - IP Address

## 🎯 Test Cases Chi Tiết

### Test Case 1: Kiểm Tra Internet

1. Gửi lệnh `check_internet` đến `ANDROID_EMU_001`
2. **Kết quả mong đợi:**
   - Client nhận lệnh và thực thi
   - Dữ liệu được gửi về server
   - Trong "Dữ Liệu Giám Sát" thấy: `internet_status` với status `connected`

### Test Case 2: Chụp Màn Hình

1. Gửi lệnh `screenshot` đến `ANDROID_EMU_001`
2. **Kết quả mong đợi:**
   - Client tạo ảnh mô phỏng
   - Ảnh được mã hóa và gửi về server
   - File được lưu trong `uploads/screenshots/`
   - Trong "Dữ Liệu Giám Sát" có link "Xem file"

### Test Case 3: Chụp Camera

1. Gửi lệnh `camera` đến `ANDROID_EMU_001`
2. **Kết quả mong đợi:**
   - Client tạo ảnh camera mô phỏng
   - Ảnh được mã hóa và gửi về server
   - File được lưu trong `uploads/camera/`
   - Trong "Dữ Liệu Giám Sát" có link "Xem file"

### Test Case 4: Lấy Vị Trí

1. Gửi lệnh `location` đến `ANDROID_EMU_001`
2. **Kết quả mong đợi:**
   - Client tạo dữ liệu GPS mô phỏng
   - Dữ liệu được mã hóa và gửi về server
   - Trong "Dữ Liệu Giám Sát" thấy: `location` với latitude, longitude

### Test Case 5: Gửi Nhiều Lệnh Liên Tiếp

1. Gửi lần lượt: `check_internet`, `screenshot`, `camera`, `location`
2. **Kết quả mong đợi:**
   - Client xử lý từng lệnh một
   - Tất cả dữ liệu được lưu vào database
   - Trong "Dữ Liệu Giám Sát" thấy tất cả các loại dữ liệu

## 🔍 Kiểm Tra Bảo Mật

### Test Mã Hóa

1. Xem log trong Terminal 2 (Client)
2. Bạn sẽ thấy dữ liệu được mã hóa trước khi gửi
3. Server giải mã và lưu vào database

### Test JWT Authentication

1. Mở Developer Tools (F12) trong browser
2. Xem tab **Network**
3. Các request sau khi login sẽ có header: `Authorization: Bearer <token>`

### Test Audit Logging

1. Thực hiện các hành động: login, gửi lệnh, xem dữ liệu
2. Xem "Audit Logs"
3. Tất cả hành động đều được ghi log với IP và timestamp

## ❌ Troubleshooting

### Lỗi: "Failed to fetch"

**Nguyên nhân:**
- Server chưa khởi động
- Firewall chặn port 5000
- URL không đúng

**Giải pháp:**
1. Kiểm tra server đang chạy: `http://localhost:5000/api/health`
2. Kiểm tra firewall: Cho phép Python qua firewall
3. Kiểm tra URL: Android Emulator dùng `10.0.2.2`, máy host dùng `localhost`

### Lỗi: "Invalid credentials"

**Nguyên nhân:**
- Username/password sai
- Admin user chưa được tạo

**Giải pháp:**
1. Chạy: `python create_admin.py` để tạo admin user
2. Đảm bảo nhập đúng: `admin` / `admin123`

### Client không nhận lệnh

**Nguyên nhân:**
- Client chưa đăng nhập
- Device ID không khớp
- Server chưa tạo lệnh

**Giải pháp:**
1. Kiểm tra client đã đăng nhập: Terminal 2 phải có "[✓] Đăng nhập thành công"
2. Đảm bảo Device ID khớp: `ANDROID_EMU_001`
3. Kiểm tra lệnh đã được tạo trong database

### Không thấy dữ liệu

**Nguyên nhân:**
- Client chưa gửi dữ liệu về
- Lệnh chưa được thực thi

**Giải pháp:**
1. Kiểm tra Terminal 2 có log: "[✓] Gửi <loại> thành công"
2. Đợi vài giây rồi click "Tải Dữ Liệu" lại
3. Kiểm tra thư mục `uploads/` có file không

## 📊 Checklist Test

- [ ] Server khởi động thành công
- [ ] Client đăng nhập thành công
- [ ] Web admin truy cập được
- [ ] Đăng nhập web admin thành công
- [ ] Thấy device trong danh sách
- [ ] Gửi lệnh `check_internet` thành công
- [ ] Gửi lệnh `screenshot` thành công
- [ ] Gửi lệnh `camera` thành công
- [ ] Gửi lệnh `location` thành công
- [ ] Xem được dữ liệu giám sát
- [ ] Xem được audit logs
- [ ] Tải được file screenshot/camera

## 🎉 Kết Quả Mong Đợi

Sau khi test xong, bạn sẽ có:
- ✅ Server đang chạy và nhận requests
- ✅ Client agent đang polling và thực thi lệnh
- ✅ Web admin hiển thị đầy đủ chức năng
- ✅ Dữ liệu được thu thập và lưu trữ
- ✅ Audit logs ghi lại mọi hành động
- ✅ Mã hóa/giải mã hoạt động đúng

---

**Chúc bạn test thành công! 🚀**
