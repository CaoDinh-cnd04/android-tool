# Hướng Dẫn Demo Chức Năng User Consent

## 🎯 Mục Đích

Demo chức năng **User Consent** - Tuân thủ nguyên tắc **Privacy by Design**. Client chỉ hoạt động khi người dùng đồng ý rõ ràng.

## ⏱️ Demo 30 Giây

### Bước 1: Chạy Server (Terminal 1)

```powershell
cd D:\DAMH\server
python run.py
```

### Bước 2: Chạy Client Lần Đầu (Terminal 2)

```powershell
cd D:\DAMH\client
python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
```

**Kết quả mong đợi:**
- Client hiển thị thông báo consent rõ ràng
- Yêu cầu người dùng nhập `yes` hoặc `no`
- Nếu nhập `yes`: Client tiếp tục và đăng nhập
- Nếu nhập `no`: Client thoát ngay lập tức

### Bước 3: Chạy Client Lần 2 (Đã Có Consent)

```powershell
cd D:\DAMH\client
python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
```

**Kết quả mong đợi:**
- Client tự động phát hiện đã có consent
- Không hỏi lại, tiếp tục đăng nhập ngay

### Bước 4: Xem Audit Logs

Truy cập Web Admin: `http://localhost:5000`

Vào phần **Audit Logs** để xem:
- `user_consent_granted`: Thời điểm user đồng ý
- `login_denied_no_consent`: Trường hợp bị từ chối vì chưa consent
- `get_commands_denied_no_consent`: Từ chối lệnh vì chưa consent
- `data_received_denied_no_consent`: Từ chối dữ liệu vì chưa consent

## 📋 Kịch Bản Demo Chi Tiết

### Kịch Bản 1: User Đồng Ý

1. **Chạy client lần đầu**
   ```
   python agent.py --device-id DEVICE001 --username admin --password admin123 --poll
   ```

2. **Xem thông báo consent:**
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

3. **Nhập `yes`**
   - Client lưu consent vào `consent.json`
   - Tiếp tục đăng nhập
   - Bắt đầu polling lệnh

### Kịch Bản 2: User Từ Chối

1. **Chạy client lần đầu**
2. **Nhập `no` khi được hỏi**
3. **Kết quả:**
   ```
   [✗] Bạn đã từ chối đồng ý.
   [✗] Ứng dụng sẽ không hoạt động và sẽ thoát.
   
   [✗] Ứng dụng sẽ không hoạt động vì thiếu consent.
   [✗] Client đang thoát...
   ```

### Kịch Bản 3: Client Đã Có Consent

1. **Chạy client lần 2** (sau khi đã đồng ý lần 1)
2. **Kết quả:**
   ```
   [✓] Đã có sự đồng ý từ trước (ngày: 2024-01-15 10:30:45)
   [✓] Ứng dụng sẽ tiếp tục hoạt động.
   
   [*] Đang đăng nhập với consent...
   [✓] Đăng nhập thành công. Device ID: DEVICE001
   ```

### Kịch Bản 4: Server Từ Chối (Không Có Consent)

1. **Xóa file consent.json** (mô phỏng device chưa có consent)
2. **Chạy client nhưng bỏ qua consent check** (giả lập)
3. **Server sẽ từ chối:**
   - Login: HTTP 403 với message "Device consent required"
   - Get commands: HTTP 403
   - Receive data: HTTP 403

## 🔍 Kiểm Tra Consent

### File Consent (Client)

File: `client/consent.json`

```json
{
  "device_id": "DEVICE001",
  "consent": true,
  "timestamp": "2024-01-15T10:30:45.123456",
  "consent_date": "2024-01-15 10:30:45"
}
```

### Database (Server)

Bảng `devices` có 2 cột mới:
- `has_consent`: INTEGER (0 hoặc 1)
- `consent_timestamp`: TEXT (ISO format)

## 🔒 Bảo Mật

### Điểm Kiểm Tra Consent

1. **Client Side:**
   - Kiểm tra consent trước khi authenticate
   - Yêu cầu consent nếu chưa có
   - Thoát nếu user từ chối

2. **Server Side:**
   - Kiểm tra consent trong `/api/auth/login`
   - Kiểm tra consent trong `/api/client/commands`
   - Kiểm tra consent trong `/api/client/data`
   - Ghi audit log cho mọi trường hợp từ chối

### Audit Logs

Các sự kiện được ghi log:
- `user_consent_granted`: User đồng ý
- `login_denied_no_consent`: Từ chối login
- `get_commands_denied_no_consent`: Từ chối lệnh
- `data_received_denied_no_consent`: Từ chối dữ liệu

## ✅ Checklist Demo

- [ ] Server đang chạy
- [ ] Chạy client lần đầu → Xem thông báo consent
- [ ] Nhập `yes` → Client hoạt động
- [ ] Chạy client lần 2 → Tự động phát hiện consent
- [ ] Xem audit logs trong Web Admin
- [ ] Test từ chối: Nhập `no` → Client thoát
- [ ] Xóa consent.json → Chạy lại → Phải hỏi lại

---

**Lưu ý**: Đây là tính năng bảo mật quan trọng, đảm bảo tuân thủ nguyên tắc Privacy by Design và tránh spyware.
