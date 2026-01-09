# 🔒 Hệ Thống Giám Sát Thiết Bị - Bảo Mật Thông Tin

Hệ thống giám sát thiết bị di động (mô phỏng) tập trung vào **bảo mật thông tin**, được xây dựng bằng Python với các tính năng bảo mật cao cấp và tuân thủ nguyên tắc **Privacy by Design**.

## 📋 Mục Lục

- [Tổng Quan](#-tổng-quan)
- [Yêu Cầu Hệ Thống](#-yêu-cầu-hệ-thống)
- [Cài Đặt](#-cài-đặt)
- [Hướng Dẫn Chạy](#-hướng-dẫn-chạy)
- [Kiến Trúc Hệ Thống](#-kiến-trúc-hệ-thống)
- [Tính Năng Bảo Mật](#-tính-năng-bảo-mật)
- [User Consent](#-user-consent)
- [Demo Workflow](#-demo-workflow)
- [Cấu Trúc Dự Án](#-cấu-trúc-dự-án)
- [API Endpoints](#-api-endpoints)
- [Troubleshooting](#-troubleshooting)

## 🎯 Tổng Quan

Hệ thống này mô phỏng một giải pháp giám sát thiết bị di động với các nguyên tắc:

- ✅ **User Consent**: Yêu cầu sự đồng ý rõ ràng của người dùng trước khi thu thập dữ liệu
- ✅ **Privacy by Design**: Thiết kế bảo vệ quyền riêng tư từ đầu
- ✅ **Không sử dụng root/jailbreak**: Tuân thủ các quy định pháp lý
- ✅ **Mã hóa end-to-end**: Dữ liệu được mã hóa AES-256 trước khi truyền
- ✅ **Audit Logging**: Ghi lại tất cả hành động quan trọng
- ✅ **Anomaly Detection**: Phát hiện hành vi bất thường (rate limiting, brute force)

## 💻 Yêu Cầu Hệ Thống

### Phần Mềm

- **Python 3.8+** (khuyến nghị Python 3.10 hoặc cao hơn)
- **pip** (Python package manager)
- **Git** (tùy chọn, để clone repository)

### Hệ Điều Hành

- **Windows 10/11** (đã test)
- **Linux** (Ubuntu/Debian)
- **macOS**

### Dung Lượng

- Tối thiểu: **100 MB** cho code và dependencies
- Khuyến nghị: **500 MB** cho database và logs

## 📦 Cài Đặt

### Bước 1: Kiểm Tra Python

Mở terminal/command prompt và chạy:

```bash
python --version
```

Hoặc:

```bash
python3 --version
```

**Kết quả mong đợi**: `Python 3.8.x` hoặc cao hơn

**Nếu chưa có Python:**
- Windows: Tải từ [python.org](https://www.python.org/downloads/)
- Linux: `sudo apt-get install python3 python3-pip` (Ubuntu/Debian)
- macOS: `brew install python3`

**Lưu ý**: Khi cài Python trên Windows, nhớ tick vào **"Add Python to PATH"**

### Bước 2: Tải Dự Án

**Cách 1: Clone từ Git (nếu có)**
```bash
git clone <repository-url>
cd DAMH
```

**Cách 2: Giải nén file ZIP**
- Giải nén file ZIP vào thư mục `DAMH`
- Mở terminal trong thư mục `DAMH`

### Bước 3: Cài Đặt Dependencies

Mở terminal trong thư mục `DAMH` và chạy:

```bash
pip install -r requirements.txt
```

Hoặc nếu dùng Python 3:

```bash
pip3 install -r requirements.txt
```

**Các thư viện sẽ được cài đặt:**
- Flask (Web framework)
- Flask-CORS (CORS support)
- PyJWT (JWT authentication)
- bcrypt (Password hashing)
- cryptography (AES encryption)
- Pillow (Image processing)
- requests (HTTP client)

**Thời gian cài đặt**: Khoảng 2-5 phút tùy tốc độ mạng

### Bước 4: Tạo Admin User (Tùy Chọn)

Hệ thống sẽ tự động tạo admin user mặc định khi chạy lần đầu:
- Username: `admin`
- Password: `admin123`

**Hoặc tạo thủ công:**

```bash
python create_admin.py
```

### Bước 5: Cấu Hình (Tùy Chọn)

Tạo file `.env` trong thư mục gốc để tùy chỉnh cấu hình:

```env
SERVER_HOST=localhost
SERVER_PORT=5000
JWT_SECRET_KEY=your-very-secret-key-change-in-production
```

**Lưu ý**: Nếu không có file `.env`, hệ thống sẽ dùng giá trị mặc định từ `config.py`

## 🚀 Hướng Dẫn Chạy

### Terminal 1: Khởi Động Server

Mở terminal đầu tiên và chạy:

```bash
cd DAMH
cd server
python run.py
```

Hoặc:

```bash
cd DAMH/server
python run.py
```

**Kết quả mong đợi:**
```
========================================
🔒 HỆ THỐNG GIÁM SÁT THIẾT BỊ - BẢO MẬT
========================================

[*] Đang khởi động server...
[✓] Database đã sẵn sàng
[✓] Server đang chạy tại: http://localhost:5000
[✓] Web Admin Panel: http://localhost:5000

========================================
```

**Lưu ý**: Giữ terminal này mở, không đóng!

### Terminal 2: Chạy Client Agent

Mở terminal thứ hai và chạy:

```bash
cd DAMH
cd client
python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
```

**Giải thích tham số:**
- `--device-id DEVICE001`: ID của thiết bị (có thể đặt tên khác)
- `--username admin`: Username để đăng nhập
- `--password admin123`: Password
- `--poll`: Bật chế độ polling để tự động nhận lệnh từ server
- `--interval 5`: Khoảng thời gian polling (giây, mặc định: 5)

**Kết quả mong đợi (lần đầu chạy):**
```
======================================================================
🔒 YÊU CẦU ĐỒNG Ý - PRIVACY CONSENT
======================================================================

Ứng dụng giám sát thiết bị cần sự đồng ý của bạn để hoạt động.

📋 DỮ LIỆU SẼ ĐƯỢC THU THẬP:
   • Trạng thái kết nối Internet
   • Ảnh chụp màn hình (khi có lệnh từ server)
   • Ảnh từ camera (khi có lệnh từ server)
   • Vị trí địa lý (latitude, longitude)

🎯 MỤC ĐÍCH:
   • Giám sát an toàn thông tin
   • Phát hiện rủi ro bảo mật
   • Bảo vệ thiết bị khỏi các mối đe dọa

⚠️  LƯU Ý:
   • Dữ liệu được mã hóa AES-256 trước khi gửi
   • Chỉ gửi dữ liệu khi có lệnh hợp lệ từ server
   • Bạn có thể dừng ứng dụng bất cứ lúc nào

======================================================================

Bạn có đồng ý cho phép ứng dụng thu thập dữ liệu? (yes/no): 
```

**Nhập `yes` để đồng ý:**
```
[✓] Đã lưu sự đồng ý của bạn.
[✓] Ứng dụng sẽ bắt đầu hoạt động.

[*] Đang đăng nhập với consent...
[✓] Đăng nhập thành công. Device ID: DEVICE001
[*] Bắt đầu polling lệnh từ server (interval: 5s)...
```

**Lưu ý**: 
- Nếu nhập `no`, client sẽ thoát ngay lập tức
- Các lần chạy sau sẽ tự động phát hiện consent (không hỏi lại)

### Terminal 3: Truy Cập Web Admin Panel

Mở trình duyệt (Chrome, Firefox, Edge) và truy cập:

```
http://localhost:5000
```

**Đăng nhập:**
- Username: `admin`
- Password: `admin123`

**Giao diện Web Admin bao gồm:**
- 📱 **Quản Lý Thiết Bị**: Xem danh sách thiết bị đang online
- 📤 **Gửi Lệnh**: Gửi lệnh giám sát đến thiết bị
- 📊 **Dữ Liệu Giám Sát**: Xem dữ liệu đã thu thập
- 📝 **Audit Logs**: Xem nhật ký hoạt động

## 🏗️ Kiến Trúc Hệ Thống

### 1. Client Agent (`client/agent.py`)

**Chức năng:**
- Chạy trên máy người dùng (mô phỏng thiết bị di động)
- Thu thập dữ liệu: Internet status, Screenshot, Camera, Location
- Mã hóa dữ liệu bằng AES-256 trước khi gửi
- Nhận và thực thi lệnh từ server
- **User Consent**: Yêu cầu sự đồng ý trước khi hoạt động

**File liên quan:**
- `client/consent_manager.py`: Quản lý consent của người dùng

### 2. Backend Server (`server/app.py`)

**Chức năng:**
- REST API bảo mật với Flask
- JWT Authentication
- Phân quyền Admin/User
- Audit logging đầy đủ
- Giải mã và lưu trữ dữ liệu
- **Consent Validation**: Kiểm tra consent trước khi chấp nhận dữ liệu

**Các module:**
- `server/auth.py`: Authentication utilities
- `server/database.py`: Database models và operations
- `server/encryption.py`: Encryption/Decryption
- `server/anomaly_detector.py`: Phát hiện hành vi bất thường

### 3. Web Admin Panel (`server/templates/index.html`)

**Chức năng:**
- Giao diện web để quản lý thiết bị
- Gửi lệnh giám sát
- Xem dữ liệu và audit logs
- Tải file (screenshot, camera images)

## 🔐 Tính Năng Bảo Mật

### 1. **JWT Authentication**
- Token-based authentication
- Expiration time: 24 giờ
- Secure secret key
- Token được gửi trong header: `Authorization: Bearer <token>`

### 2. **AES-256 Encryption**
- Mã hóa dữ liệu nhạy cảm trước khi truyền
- Sử dụng CBC mode với IV ngẫu nhiên
- PBKDF2 key derivation (100,000 iterations)
- Mỗi lần mã hóa có IV khác nhau

### 3. **Bcrypt Password Hashing**
- Salt tự động
- Cost factor: 12 rounds
- Chống rainbow table attacks
- Không thể reverse password từ hash

### 4. **Replay Attack Protection**
- Nonce + Timestamp trong mỗi request
- Kiểm tra timestamp (cho phép chênh lệch tối đa 5 phút)
- Lưu trữ nonces đã sử dụng (trong production dùng Redis)

### 5. **Audit Logging**
- Ghi lại tất cả hành động quan trọng
- Bao gồm: user_id, device_id, action, IP address, timestamp
- Có thể xem trong Web Admin Panel
- Export logs để phân tích

### 6. **Role-Based Access Control (RBAC)**
- Phân quyền Admin/User
- Admin có quyền gửi lệnh và xem logs
- User chỉ có quyền giới hạn
- Kiểm tra role trong mỗi request

### 7. **Anomaly Detection**
- **Rate Limiting**: Giới hạn số request/phút (10 requests/phút)
- **Brute Force Detection**: Phát hiện đăng nhập thất bại nhiều lần
- **Auto-blocking**: Tự động chặn IP sau nhiều lần thất bại
- Ghi log vào `logs/anomaly.log`

## 🔒 User Consent

### Tổng Quan

Hệ thống tuân thủ nguyên tắc **Privacy by Design** - yêu cầu sự đồng ý rõ ràng của người dùng trước khi thu thập dữ liệu.

### Quy Trình Consent

1. **Lần đầu chạy client:**
   - Client hiển thị thông báo consent rõ ràng
   - Liệt kê dữ liệu sẽ thu thập
   - Giải thích mục đích sử dụng
   - Yêu cầu người dùng nhập `yes` hoặc `no`

2. **Nếu đồng ý (`yes`):**
   - Lưu consent vào file `client/consent.json`
   - Lưu: `device_id`, `consent: true`, `timestamp`
   - Tiếp tục đăng nhập và hoạt động

3. **Nếu từ chối (`no`):**
   - Client thoát ngay lập tức
   - Không gửi bất kỳ dữ liệu nào
   - Không đăng nhập

4. **Các lần chạy sau:**
   - Tự động phát hiện consent đã có
   - Không hỏi lại
   - Tiếp tục hoạt động bình thường

### Server-Side Validation

Server kiểm tra consent trong các endpoint:
- `/api/auth/login`: Từ chối nếu không có consent
- `/api/client/commands`: Từ chối nếu không có consent
- `/api/client/data`: Từ chối nếu không có consent

**Audit Logs:**
- `user_consent_granted`: Thời điểm user đồng ý
- `login_denied_no_consent`: Từ chối login vì chưa consent
- `get_commands_denied_no_consent`: Từ chối lệnh vì chưa consent
- `data_received_denied_no_consent`: Từ chối dữ liệu vì chưa consent

## 🎬 Demo Workflow

### Demo Cơ Bản (5 phút)

1. **Khởi động server** (Terminal 1)
   ```bash
   cd DAMH/server
   python run.py
   ```

2. **Chạy client** (Terminal 2)
   ```bash
   cd DAMH/client
   python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
   ```
   - Nhập `yes` khi được hỏi consent

3. **Mở Web Admin** (Trình duyệt)
   - Truy cập: `http://localhost:5000`
   - Đăng nhập: `admin` / `admin123`

4. **Gửi lệnh từ Web Admin:**
   - Vào phần "Gửi Lệnh"
   - Device ID: `DEVICE001`
   - Chọn lệnh: `screenshot`
   - Click "Gửi Lệnh"

5. **Xem kết quả:**
   - Client tự động nhận lệnh và thực thi
   - Vào phần "Dữ Liệu Giám Sát" để xem ảnh screenshot
   - Click "Xem file" để xem ảnh

### Demo User Consent (2 phút)

1. **Chạy client lần đầu:**
   ```bash
   python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
   ```
   - Xem thông báo consent
   - Nhập `yes` → Client hoạt động
   - Nhập `no` → Client thoát

2. **Chạy client lần 2:**
   ```bash
   python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
   ```
   - Tự động phát hiện consent
   - Không hỏi lại, tiếp tục hoạt động

3. **Xem Audit Logs:**
   - Vào Web Admin → Audit Logs
   - Tìm log `user_consent_granted`

## 📁 Cấu Trúc Dự Án

```
DAMH/
├── client/
│   ├── __init__.py
│   ├── agent.py              # Client Agent (main)
│   └── consent_manager.py   # Quản lý User Consent
├── server/
│   ├── __init__.py
│   ├── app.py                # Flask Server (main)
│   ├── auth.py               # Authentication utilities
│   ├── database.py           # Database models
│   ├── encryption.py         # Encryption/Decryption
│   ├── anomaly_detector.py  # Anomaly detection
│   ├── run.py                # Server runner
│   └── templates/
│       └── index.html        # Web Admin Panel
├── uploads/
│   ├── screenshots/          # Screenshot files
│   └── camera/               # Camera images
├── logs/                     # Log files
│   └── anomaly.log          # Anomaly detection logs
├── config.py                 # Configuration
├── create_admin.py           # Script tạo admin user
├── requirements.txt          # Dependencies
├── README.md                 # Documentation (file này)
├── DEMO_CONSENT.md           # Hướng dẫn demo User Consent
├── HUONG_DAN_CAI_DAT.md     # Hướng dẫn cài đặt chi tiết
└── .env                      # Environment variables (optional)
```

## 🔧 API Endpoints

### Authentication

- `POST /api/auth/register` - Đăng ký user mới
- `POST /api/auth/login` - Đăng nhập và nhận JWT
  - Body: `{username, password, device_id?, has_consent?, consent_timestamp?}`
  - Response: `{token, user_id, username, role}`

### Client Endpoints (cần JWT)

- `GET /api/client/commands?device_id=xxx` - Lấy lệnh pending
  - Headers: `Authorization: Bearer <token>`
  - Response: `{commands: [...]}`
  
- `POST /api/client/commands/<id>/complete` - Đánh dấu lệnh đã hoàn thành
  - Headers: `Authorization: Bearer <token>`
  
- `POST /api/client/data` - Gửi dữ liệu đã mã hóa
  - Headers: `Authorization: Bearer <token>`
  - Body: `{encrypted_data, device_id}`
  - **Lưu ý**: Server sẽ kiểm tra consent trước khi chấp nhận

### Admin Endpoints (cần JWT + Admin role)

- `GET /api/admin/devices` - Liệt kê thiết bị
- `POST /api/admin/commands` - Gửi lệnh đến thiết bị
  - Body: `{device_id, command}`
  - Commands: `screenshot`, `camera`, `location`, `check_internet`
  
- `GET /api/admin/monitoring-data` - Xem dữ liệu giám sát
- `GET /api/admin/audit-logs?limit=50` - Xem audit logs
- `GET /api/admin/files/<filename>` - Tải file (screenshot, camera)
- `GET /api/admin/anomaly-stats` - Xem thống kê anomaly

## 🐛 Troubleshooting

### Lỗi "Module not found"

**Nguyên nhân**: Chưa cài đặt dependencies

**Giải pháp**:
```bash
pip install -r requirements.txt
```

### Lỗi "Port already in use"

**Nguyên nhân**: Port 5000 đang được sử dụng bởi ứng dụng khác

**Giải pháp**:
1. Đóng ứng dụng đang dùng port 5000
2. Hoặc thay đổi port trong `config.py` hoặc `.env`:
   ```env
   SERVER_PORT=5001
   ```

### Client không kết nối được server

**Nguyên nhân**: Server chưa chạy hoặc firewall chặn

**Giải pháp**:
1. Kiểm tra server đã chạy chưa: `http://localhost:5000/api/health`
2. Kiểm tra firewall Windows
3. Kiểm tra URL server trong tham số `--server`:
   ```bash
   python agent.py --device-id DEVICE001 --username admin --password admin123 --server http://localhost:5000 --poll
   ```

### Lỗi "Encryption key not found"

**Nguyên nhân**: Server restart làm mất encryption key trong memory

**Giải pháp**:
1. Dừng client (Ctrl+C)
2. Chạy lại client để đăng nhập lại và tạo key mới

### Lỗi "Device consent required"

**Nguyên nhân**: Client chưa có consent hoặc consent không hợp lệ

**Giải pháp**:
1. Xóa file `client/consent.json` (nếu có)
2. Chạy lại client và nhập `yes` khi được hỏi consent

### Lỗi "Python not found" (Windows)

**Nguyên nhân**: Python chưa được thêm vào PATH

**Giải pháp**:
1. Cài lại Python và tick vào "Add Python to PATH"
2. Hoặc thêm Python vào PATH thủ công:
   - Tìm đường dẫn Python (thường: `C:\Users\<user>\AppData\Local\Programs\Python\Python3xx\`)
   - Thêm vào System PATH

### Lỗi "pip not found"

**Nguyên nhân**: pip chưa được cài đặt

**Giải pháp**:
```bash
python -m ensurepip --upgrade
```

## ⚠️ Lưu Ý Bảo Mật

### Production Deployment

1. **Thay đổi JWT_SECRET_KEY**: Sử dụng secret key mạnh và ngẫu nhiên
2. **HTTPS/TLS**: Bật HTTPS cho tất cả kết nối
3. **Database**: Nâng cấp từ SQLite lên PostgreSQL/MySQL
4. **Key Management**: Lưu encryption keys trong key management system (AWS KMS, HashiCorp Vault)
5. **Rate Limiting**: Đã có sẵn, có thể tùy chỉnh trong `server/anomaly_detector.py`
6. **Input Validation**: Validate và sanitize tất cả input
7. **CORS**: Cấu hình CORS chặt chẽ hơn trong `server/app.py`
8. **Nonce Storage**: Dùng Redis để lưu nonces thay vì in-memory

### Legal & Ethical

- ⚠️ **Chỉ sử dụng với sự đồng ý của người dùng**
- ⚠️ **Tuân thủ các quy định về bảo vệ dữ liệu cá nhân (GDPR, etc.)**
- ⚠️ **Không sử dụng để theo dõi trái phép**
- ⚠️ **User Consent là bắt buộc** - không thể bỏ qua

## 📚 Tài Liệu Tham Khảo

- `DEMO_CONSENT.md`: Hướng dẫn demo chức năng User Consent
- `HUONG_DAN_CAI_DAT.md`: Hướng dẫn cài đặt chi tiết
- `HUONG_DAN_ANDROID.md`: Hướng dẫn chạy trên Android Emulator
- `SECURITY.md`: Tài liệu bảo mật chi tiết

## 📝 License

Dự án này được tạo cho mục đích giáo dục và nghiên cứu.

## 👨‍💻 Tác Giả

Hệ thống được xây dựng với mục tiêu học tập và nghiên cứu về bảo mật thông tin, tuân thủ nguyên tắc Privacy by Design.

---

## 🚀 Quick Start (Tóm Tắt Nhanh)

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Chạy server (Terminal 1)
cd server
python run.py

# 3. Chạy client (Terminal 2)
cd client
python agent.py --device-id DEVICE001 --username admin --password admin123 --poll

# 4. Mở trình duyệt
# http://localhost:5000
# Login: admin / admin123
```

**⚠️ Cảnh báo**: Hệ thống này chỉ dùng cho mục đích giáo dục và nghiên cứu. Không sử dụng để theo dõi người khác mà không có sự đồng ý.
