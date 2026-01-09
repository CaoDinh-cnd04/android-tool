"""
Script để chạy server
"""
import sys
import os

# Thêm thư mục gốc vào Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Đổi working directory về project root để đường dẫn tương đối đúng
os.chdir(project_root)

from server.app import app

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
