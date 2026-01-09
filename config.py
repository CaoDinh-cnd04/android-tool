"""
Cấu hình chung cho hệ thống giám sát thiết bị
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Cấu hình Server
SERVER_HOST = os.getenv('SERVER_HOST', 'localhost')
SERVER_PORT = int(os.getenv('SERVER_PORT', 5000))
SERVER_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"

# Cấu hình JWT
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production-very-important')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# Cấu hình AES Encryption
AES_KEY_SIZE = 32  # 256 bits
AES_IV_SIZE = 16   # 128 bits

# Cấu hình Database (SQLite cho demo)
DATABASE_PATH = 'monitoring.db'

# Cấu hình thư mục lưu trữ
UPLOAD_FOLDER = 'uploads'
SCREENSHOTS_FOLDER = os.path.join(UPLOAD_FOLDER, 'screenshots')
CAMERA_FOLDER = os.path.join(UPLOAD_FOLDER, 'camera')
LOGS_FOLDER = 'logs'

# Tạo thư mục nếu chưa tồn tại
for folder in [UPLOAD_FOLDER, SCREENSHOTS_FOLDER, CAMERA_FOLDER, LOGS_FOLDER]:
    os.makedirs(folder, exist_ok=True)
