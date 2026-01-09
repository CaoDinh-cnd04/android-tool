"""
Script tao admin user
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server.database import Database
from server.auth import hash_password

db = Database()

# Kiem tra admin da ton tai chua
admin_user = db.get_user('admin')
if admin_user:
    print("[!] Admin user da ton tai!")
    print(f"    User ID: {admin_user['id']}")
    print(f"    Role: {admin_user['role']}")
else:
    # Tao admin user
    password_hash = hash_password('admin123')
    user_id = db.create_user('admin', password_hash, 'admin')
    if user_id:
        print("[OK] Da tao admin user thanh cong!")
        print("    Username: admin")
        print("    Password: admin123")
        print(f"    User ID: {user_id}")
    else:
        print("[X] Loi khi tao admin user")
