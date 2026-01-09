# 📱 Hướng Dẫn Cài Đặt và Chạy Hệ Thống Giám Sát Thiết Bị

## 📋 Yêu Cầu Hệ Thống

- **Hệ điều hành**: Windows 10/11
- **Python**: 3.8 trở lên
- **RAM**: Tối thiểu 2GB
- **Dung lượng**: ~500MB

## 🔧 Bước 1: Cài Đặt Python

### Cách 1: Tự Động (Khuyến Nghị)

1. Chạy file `check_and_install_adb.ps1` (nếu có)
2. Hoặc tải Python từ: https://www.python.org/downloads/
3. Khi cài đặt, **NHỚ TÍCH** vào "Add Python to PATH"

### Cách 2: Kiểm Tra Python Đã Cài

Mở PowerShell và chạy:
```powershell
python --version
```

Nếu thấy version (ví dụ: `Python 3.11.0`), Python đã được cài đặt.

## 📦 Bước 2: Cài Đặt Thư Viện

1. Mở PowerShell trong thư mục dự án
2. Chạy lệnh:
```powershell
pip install -r requirements.txt
```

**Lưu ý**: Nếu lỗi "pip không được nhận diện", thử:
```powershell
python -m pip install -r requirements.txt
```

## 🗄️ Bước 3: Tạo Database và Admin User

Chạy lệnh để tạo admin user mặc định:
```powershell
python create_admin.py
```

**Thông tin đăng nhập mặc định:**
- Username: `admin`
- Password: `admin123`

## 🚀 Bước 4: Chạy Hệ Thống

### Cách 1: Chạy Tự Động (Khuyến Nghị)

Chạy script tự động:
```powershell
.\run_android_demo.ps1
```

Script sẽ tự động:
- ✅ Khởi động Server
- ✅ Khởi động Client Agent
- ✅ Hiển thị hướng dẫn

### Cách 2: Chạy Thủ Công

**Terminal 1 - Server:**
```powershell
.\start_server.ps1
```

**Terminal 2 - Client:**
```powershell
.\start_client.ps1
```

## 🌐 Bước 5: Truy Cập Web Admin

1. Mở trình duyệt (Chrome, Edge, Firefox)
2. Truy cập: **`http://localhost:5000`**
3. Đăng nhập với:
   - Username: `admin`
   - Password: `admin123`

## 📱 Bước 6: Sử Dụng (Android Emulator - Tùy Chọn)

Nếu muốn test trên Android Emulator:

1. **Cài Android Studio** và tạo AVD (Android Virtual Device)
2. **Cài ADB** (thường có sẵn trong Android Studio SDK)
3. **Chạy Android Emulator**
4. **Truy cập từ emulator**: `http://10.0.2.2:5000`

**Lưu ý**: `10.0.2.2` là IP đặc biệt của Android Emulator để truy cập `localhost` của máy host.

## ⚙️ Cấu Hình

### Thay Đổi Port Server

Mở file `config.py` và sửa:
```python
SERVER_PORT = 5000  # Đổi thành port khác nếu cần
```

### Thay Đổi Device ID

Khi chạy client, có thể chỉ định Device ID:
```powershell
python client/agent.py --device-id MY_DEVICE_001 --username admin --password admin123 --poll
```

## 🔒 Bảo Mật

### Đổi Mật Khẩu Admin

1. Đăng nhập vào web admin
2. Hoặc chạy script tạo user mới:
```powershell
python create_admin.py
```

### Cấu Hình HTTPS (Production)

Trong file `server/run.py`, thêm SSL:
```python
app.run(host='0.0.0.0', port=5000, ssl_context='adhoc')
```

## 🐛 Xử Lý Lỗi

### Lỗi: "Module not found"

**Giải pháp**: Cài lại thư viện
```powershell
pip install -r requirements.txt
```

### Lỗi: "Port already in use"

**Giải pháp**: Đổi port trong `config.py` hoặc đóng ứng dụng đang dùng port 5000

### Lỗi: "Database locked"

**Giải pháp**: Đảm bảo chỉ có 1 instance server đang chạy

### Lỗi: "ADB not found" (Khi chụp ảnh thật)

**Giải pháp**: 
1. Cài Android Studio
2. Thêm ADB vào PATH
3. Hoặc hệ thống sẽ tự động dùng mô phỏng

## 📊 Cấu Trúc Thư Mục

```
DAMH/
├── client/              # Client Agent
│   └── agent.py
├── server/              # Backend Server
│   ├── app.py
│   ├── database.py
│   ├── auth.py
│   ├── encryption.py
│   ├── anomaly_detector.py
│   ├── run.py
│   └── templates/
│       └── index.html
├── uploads/             # Thư mục lưu ảnh
│   ├── screenshots/
│   └── camera/
├── logs/                # Log files
├── config.py            # Cấu hình chung
├── requirements.txt     # Dependencies
├── create_admin.py      # Script tạo admin
└── HUONG_DAN_CAI_DAT.md # File này
```

## 🎯 Tính Năng Chính

1. **Giám Sát Thiết Bị**
   - Kiểm tra Internet
   - Chụp màn hình
   - Chụp camera
   - Lấy vị trí GPS

2. **Bảo Mật**
   - JWT Authentication
   - AES-256 Encryption
   - Rate Limiting
   - Brute Force Detection
   - Audit Logging

3. **Quản Lý**
   - Web Admin Panel
   - Device Management
   - Command Queue
   - Offline Support

## 📞 Hỗ Trợ

Nếu gặp vấn đề, kiểm tra:
1. File `logs/anomaly.log` (nếu có)
2. Console output của server và client
3. Browser console (F12) khi truy cập web admin

## ✅ Checklist Cài Đặt

- [ ] Python đã cài và có trong PATH
- [ ] Đã cài đặt thư viện (`pip install -r requirements.txt`)
- [ ] Đã tạo admin user (`python create_admin.py`)
- [ ] Server đang chạy (port 5000)
- [ ] Client đang chạy và đã đăng nhập
- [ ] Web admin truy cập được (`http://localhost:5000`)

---

**Chúc bạn sử dụng thành công!** 🎉
