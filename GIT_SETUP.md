# Hướng Dẫn Đẩy Dự Án Lên GitHub

## 📋 Bước 1: Tạo Repository Trên GitHub

1. Đăng nhập vào [GitHub](https://github.com)
2. Click vào dấu **+** ở góc trên bên phải → **New repository**
3. Đặt tên repository: **`android-tool`**
4. Chọn **Public** hoặc **Private** (tùy bạn)
5. **KHÔNG** tick vào "Initialize with README" (vì đã có code)
6. Click **Create repository**

## 🚀 Bước 2: Đẩy Code Lên GitHub

Sau khi tạo repository, GitHub sẽ hiển thị hướng dẫn. Chạy các lệnh sau trong terminal:

```bash
cd D:\DAMH

# Thêm remote repository (thay YOUR_USERNAME bằng username GitHub của bạn)
git remote add origin https://github.com/YOUR_USERNAME/android-tool.git

# Đổi tên branch chính thành main (nếu cần)
git branch -M main

# Đẩy code lên GitHub
git push -u origin main
```

**Ví dụ:**
```bash
git remote add origin https://github.com/yourusername/android-tool.git
git branch -M main
git push -u origin main
```

## 🔐 Bước 3: Xác Thực (Nếu Cần)

Nếu GitHub yêu cầu xác thực:
- Sử dụng **Personal Access Token** (không dùng password)
- Tạo token tại: https://github.com/settings/tokens
- Quyền: `repo` (full control)

## ✅ Kiểm Tra

Sau khi push thành công, truy cập:
```
https://github.com/YOUR_USERNAME/android-tool
```

Bạn sẽ thấy toàn bộ code đã được upload!

## 📝 Lần Sau (Khi Có Thay Đổi)

```bash
cd D:\DAMH
git add .
git commit -m "Mô tả thay đổi"
git push
```

## 🔄 Các Lệnh Git Hữu Ích

```bash
# Xem trạng thái
git status

# Xem lịch sử commit
git log

# Xem các file đã thay đổi
git diff

# Xem remote repository
git remote -v
```

---

**Lưu ý**: 
- File `.env` và `consent.json` đã được loại trừ (không commit)
- Database (`*.db`) cũng không được commit
- Uploads và logs không được commit
