# Hướng Dẫn Cài Đặt Android App

## Yêu Cầu

1. **Android Studio** (bản mới nhất)
2. **Android SDK** (API 21+)
3. **Java 8+**
4. **Android Emulator** hoặc thiết bị thật

## Cài Đặt

### Bước 1: Mở Android Studio

1. Mở Android Studio
2. Chọn **File > New > Import Project**
3. Chọn thư mục `android_app/`
4. Đợi Gradle sync hoàn tất

### Bước 2: Cấu Hình

1. Mở `app/build.gradle`
2. Kiểm tra `compileSdk` và `targetSdk`
3. Sync Gradle lại

### Bước 3: Chạy App

1. Tạo Android Virtual Device (AVD) hoặc kết nối thiết bị thật
2. Click **Run** (Shift+F10)
3. Chọn emulator/device
4. App sẽ được cài đặt và chạy

## Cấu Hình Server

- **Server URL**: `http://10.0.2.2:5000/api` (từ Android emulator)
- **Username**: `admin`
- **Password**: `admin123`

## Tính Năng

### 1. Lấy IP từ Android

App sẽ lấy IP thực của Android emulator/device:
- Không phải IP của máy Windows
- IP của Android emulator (thường là `10.0.2.15` hoặc tương tự)

### 2. Lấy GPS Location

- Sử dụng Android Location Services
- Lấy GPS thật từ Android (nếu có)
- Fallback về Network location nếu GPS không khả dụng

### 3. Consent Management

- Yêu cầu consent khi mở app lần đầu
- Lưu consent vào SharedPreferences
- Tương tự như Python client

### 4. Gửi Dữ Liệu

- Gửi location về server
- Gửi internet status
- Hỗ trợ screenshot và camera (cần implement thêm)

## So Sánh với Python Client

| Tính Năng | Python Client | Android App |
|-----------|---------------|-------------|
| **Chạy ở đâu** | Windows (host) | Android emulator/device |
| **Lấy IP từ** | Máy Windows | Android emulator/device |
| **Lấy Location** | IP geolocation | GPS thật từ Android |
| **Screenshot** | ADB hoặc mô phỏng | Android API (cần root) |
| **Camera** | ADB hoặc mô phỏng | Android Camera API |

## Troubleshooting

### Lỗi kết nối server

- Kiểm tra server đang chạy: `http://localhost:5000`
- Kiểm tra emulator có thể truy cập: `http://10.0.2.2:5000`
- Kiểm tra `AndroidManifest.xml` có `usesCleartextTraffic="true"`

### Lỗi permission

- Kiểm tra permissions trong `AndroidManifest.xml`
- Cấp quyền khi app yêu cầu
- Kiểm tra Settings > Apps > Permissions

### Lỗi location

- Bật GPS trên emulator: Settings > Location
- Kiểm tra location permissions
- Test trên thiết bị thật (emulator có thể không có GPS)

## Lưu Ý

1. **IP Address**: Android emulator có IP riêng, không phải IP của máy Windows
2. **GPS Location**: Emulator có thể không có GPS thật, cần cấu hình trong AVD
3. **Screenshot**: Cần root hoặc accessibility service trên Android thường
4. **Camera**: Cần camera permission và implement camera activity
