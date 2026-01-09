# 🚀 Hướng Dẫn Nhanh

## Bước 1: Cài đặt

```bash
pip install -r requirements.txt
```

## Bước 2: Chạy Server

Mở terminal 1:

```bash
python server/app.py
```

Bạn sẽ thấy:
```
[*] Server đang chạy tại http://localhost:5000
[*] Đã tạo admin user: admin/admin123
```

## Bước 3: Chạy Client Agent

Mở terminal 2:

```bash
python client/agent.py --device-id DEVICE001 --username admin --password admin123 --poll
```

Bạn sẽ thấy:
```
[✓] Đăng nhập thành công. Device ID: DEVICE001
[*] Bắt đầu polling lệnh từ server (interval: 5s)...
```

## Bước 4: Sử dụng Web Admin

1. Mở trình duyệt: `http://localhost:5000`
2. Đăng nhập:
   - Username: `admin`
   - Password: `admin123`
3. Gửi lệnh:
   - Nhập Device ID: `DEVICE001`
   - Chọn lệnh (screenshot, camera, location, check_internet)
   - Click "Gửi Lệnh"
4. Xem kết quả trong phần "Dữ Liệu Giám Sát"

## 🎯 Demo Script

Chạy script demo tự động:

```bash
python demo.py
```

Script sẽ test các API endpoints cơ bản.

## 📋 Các Lệnh Client

### Chạy với polling (tự động nhận lệnh):
```bash
python client/agent.py --device-id DEVICE001 --username admin --password admin123 --poll --interval 5
```

### Chạy một lần (không polling):
```bash
python client/agent.py --device-id DEVICE001 --username admin --password admin123
```

### Tham số:
- `--device-id`: ID thiết bị (bắt buộc)
- `--username`: Username (bắt buộc)
- `--password`: Password (bắt buộc)
- `--server`: URL server (mặc định: http://localhost:5000)
- `--poll`: Bật polling
- `--interval`: Khoảng thời gian polling (giây)

## 🔍 Kiểm Tra

### Health Check:
```bash
curl http://localhost:5000/api/health
```

### Test Login (với curl):
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

## ⚠️ Troubleshooting

### Port đã được sử dụng:
Thay đổi port trong `config.py`:
```python
SERVER_PORT = 5001
```

### Module not found:
```bash
pip install -r requirements.txt
```

### Client không kết nối được:
- Kiểm tra server đã chạy chưa
- Kiểm tra firewall
- Kiểm tra URL trong `--server` parameter
