# 🔐 Tài Liệu Bảo Mật

## Tổng Quan Bảo Mật

Hệ thống này được thiết kế với các nguyên tắc bảo mật cao, tập trung vào:
- **Confidentiality**: Bảo mật dữ liệu
- **Integrity**: Đảm bảo tính toàn vẹn
- **Availability**: Đảm bảo tính khả dụng
- **Authentication**: Xác thực người dùng
- **Authorization**: Phân quyền truy cập
- **Non-repudiation**: Chống từ chối (audit logs)

## Các Lớp Bảo Mật

### 1. Authentication Layer

#### JWT (JSON Web Tokens)
- **Algorithm**: HS256
- **Expiration**: 24 giờ
- **Secret Key**: Lưu trong environment variable
- **Validation**: Kiểm tra signature và expiration

**Implementation:**
```python
# Tạo token
token = jwt.encode({
    'user_id': user_id,
    'username': username,
    'role': role,
    'exp': datetime.utcnow() + timedelta(hours=24),
    'iat': datetime.utcnow()
}, JWT_SECRET_KEY, algorithm='HS256')

# Verify token
payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
```

#### Password Hashing
- **Algorithm**: bcrypt
- **Salt**: Tự động generate
- **Rounds**: 12 (cost factor)

**Implementation:**
```python
# Hash password
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))

# Verify password
is_valid = bcrypt.checkpw(password.encode(), password_hash.encode())
```

### 2. Encryption Layer

#### AES-256-CBC Encryption
- **Key Size**: 256 bits (32 bytes)
- **IV Size**: 128 bits (16 bytes)
- **Mode**: CBC (Cipher Block Chaining)
- **Padding**: PKCS7

**Key Derivation:**
- **Algorithm**: PBKDF2-HMAC-SHA256
- **Iterations**: 100,000
- **Salt**: Fixed salt (trong production nên random per device)

**Implementation:**
```python
# Mã hóa
iv = urandom(16)
cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
encryptor = cipher.encryptor()
ciphertext = encryptor.update(padded_data) + encryptor.finalize()

# Giải mã
decryptor = cipher.decryptor()
plaintext = decryptor.update(ciphertext) + decryptor.finalize()
```

### 3. Replay Attack Protection

#### Nonce + Timestamp
- **Nonce**: SHA256 hash của (device_id:timestamp:counter)
- **Timestamp**: Unix timestamp (milliseconds)
- **Validation**: 
  - Nonce chưa được sử dụng
  - Timestamp trong khoảng ±5 phút

**Implementation:**
```python
# Generate nonce
nonce = hashlib.sha256(f"{device_id}:{timestamp}:{counter}".encode()).hexdigest()[:16]

# Verify
if nonce in used_nonces:
    return False  # Replay attack
if abs(current_time - timestamp) > 300000:
    return False  # Timestamp too old/new
```

### 4. Authorization Layer

#### Role-Based Access Control (RBAC)
- **Roles**: `admin`, `user`
- **Admin**: Full access (gửi lệnh, xem logs, xem dữ liệu)
- **User**: Limited access

**Implementation:**
```python
@require_auth
@require_role('admin')
def admin_endpoint():
    # Chỉ admin mới truy cập được
    pass
```

### 5. Audit Logging

#### Logged Events
- User registration
- Login attempts (success/failure)
- Command issuance
- Data reception
- File access
- Administrative actions

**Log Fields:**
- `user_id`: ID người dùng
- `device_id`: ID thiết bị
- `action`: Hành động
- `details`: Chi tiết (JSON)
- `ip_address`: IP của client
- `timestamp`: Thời gian

## Luồng Bảo Mật

### 1. Authentication Flow

```
Client                    Server
  |                          |
  |-- username, password -->|
  |                          |-- Hash password
  |                          |-- Compare with DB
  |                          |-- Generate JWT
  |<-- JWT token ------------|
  |                          |
```

### 2. Data Transmission Flow

```
Client                    Server
  |                          |
  |-- Collect data           |
  |-- Encrypt (AES-256)      |
  |-- Add nonce + timestamp  |
  |                          |
  |-- POST /api/client/data->|
  |   + JWT token            |
  |                          |-- Verify JWT
  |                          |-- Verify nonce
  |                          |-- Decrypt data
  |                          |-- Save to DB
  |                          |-- Audit log
  |<-- Success --------------|
  |                          |
```

### 3. Command Execution Flow

```
Admin                     Server                    Client
  |                          |                         |
  |-- POST /admin/commands -->|                         |
  |   + JWT (admin)           |-- Verify JWT + role     |
  |   + device_id, command     |-- Save to DB            |
  |                          |                         |
  |<-- Command ID -----------|                         |
  |                          |                         |
  |                          |<-- GET /client/commands-|
  |                          |   + JWT                  |
  |                          |-- Verify JWT             |
  |                          |-- Return commands ------>|
  |                          |                         |
  |                          |<-- POST /client/data ----|
  |                          |   + Encrypted data       |
  |                          |-- Decrypt & save         |
  |                          |                         |
```

## Best Practices

### 1. Secret Management
- ✅ Lưu JWT_SECRET_KEY trong environment variable
- ✅ Không commit secrets vào git
- ✅ Sử dụng key management system (AWS KMS, Vault) trong production

### 2. Key Management
- ⚠️ **Hiện tại**: Dùng password để derive key (demo)
- ✅ **Production**: 
  - Mỗi device có key riêng
  - Lưu keys trong encrypted database
  - Sử dụng key rotation

### 3. HTTPS/TLS
- ⚠️ **Hiện tại**: HTTP (chỉ cho demo)
- ✅ **Production**: 
  - Bắt buộc HTTPS
  - Sử dụng TLS 1.3
  - Certificate từ CA uy tín

### 4. Rate Limiting
- ⚠️ **Hiện tại**: Chưa có
- ✅ **Production**: 
  - Rate limiting cho login (chống brute force)
  - Rate limiting cho API endpoints
  - IP-based blocking

### 5. Input Validation
- ✅ Validate device_id format
- ✅ Validate command types
- ✅ Sanitize file paths
- ✅ Validate JSON structure

### 6. Error Handling
- ✅ Không expose thông tin nhạy cảm trong error messages
- ✅ Log errors đầy đủ
- ✅ Return generic errors cho client

## Security Checklist cho Production

- [ ] Thay đổi JWT_SECRET_KEY thành giá trị ngẫu nhiên mạnh
- [ ] Bật HTTPS/TLS
- [ ] Implement rate limiting
- [ ] Sử dụng key management system cho encryption keys
- [ ] Nâng cấp database (PostgreSQL/MySQL với encryption)
- [ ] Implement proper CORS policy
- [ ] Add input validation và sanitization
- [ ] Implement session management
- [ ] Add monitoring và alerting
- [ ] Regular security audits
- [ ] Penetration testing
- [ ] Backup và disaster recovery plan

## Known Limitations (Demo)

1. **Encryption Key Management**: 
   - Dùng password để derive key (không an toàn cho production)
   - Nên dùng key exchange protocol (RSA, ECDH)

2. **Nonce Storage**: 
   - Lưu trong memory (mất khi restart)
   - Nên dùng Redis với TTL

3. **Database**: 
   - SQLite không phù hợp cho production
   - Nên dùng PostgreSQL/MySQL với encryption

4. **HTTPS**: 
   - Chỉ HTTP trong demo
   - Bắt buộc HTTPS trong production

5. **CORS**: 
   - Cho phép tất cả origins
   - Nên cấu hình chặt chẽ hơn

## Compliance

Hệ thống này được thiết kế với các nguyên tắc:
- **GDPR**: User consent, data encryption, right to deletion
- **Privacy by Design**: Bảo vệ privacy từ đầu
- **Security by Design**: Bảo mật được tích hợp sẵn

## Reporting Security Issues

Nếu phát hiện lỗ hổng bảo mật, vui lòng:
1. Không công khai lỗ hổng
2. Báo cáo cho maintainer
3. Cung cấp thông tin chi tiết
4. Đợi patch trước khi công khai

---

**⚠️ Cảnh báo**: Hệ thống này chỉ dùng cho mục đích giáo dục. Không sử dụng trong production mà không có review và hardening đầy đủ.
