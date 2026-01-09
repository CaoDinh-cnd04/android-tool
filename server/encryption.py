"""
Encryption/Decryption utilities
Xử lý mã hóa và giải mã dữ liệu từ client
"""
import base64
import json
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from config import AES_KEY_SIZE, AES_IV_SIZE


class EncryptionManager:
    """
    Quản lý mã hóa/giải mã
    Lưu ý: Trong thực tế, cần lưu encryption key an toàn cho mỗi device
    """
    
    def __init__(self):
        # Trong demo, dùng key chung (KHÔNG AN TOÀN cho production)
        # Production: lưu key riêng cho mỗi device trong database
        self.device_keys = {}
    
    def set_device_key(self, device_id, encryption_key):
        """
        Lưu encryption key cho device
        """
        self.device_keys[device_id] = encryption_key
    
    def get_device_key(self, device_id, password=None):
        """
        Lấy encryption key cho device
        Nếu chưa có, tạo từ password (giống client)
        """
        if device_id in self.device_keys:
            return self.device_keys[device_id]
        
        if password:
            # Tạo key từ password (giống client)
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            
            salt = b'device_monitoring_salt'
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=AES_KEY_SIZE,
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )
            key = kdf.derive(password.encode())
            self.device_keys[device_id] = key
            return key
        
        return None
    
    def decrypt_data(self, encrypted_data, encryption_key):
        """
        Giải mã dữ liệu đã được mã hóa bằng AES-256-CBC
        """
        try:
            # Decode base64
            encrypted_bytes = base64.b64decode(encrypted_data)
            
            # Tách IV và ciphertext
            iv = encrypted_bytes[:AES_IV_SIZE]
            ciphertext = encrypted_bytes[AES_IV_SIZE:]
            
            # Giải mã
            cipher = Cipher(algorithms.AES(encryption_key), modes.CBC(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Unpadding
            unpadder = padding.PKCS7(128).unpadder()
            plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
            
            return plaintext.decode()
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")
    
    def verify_nonce(self, device_id, nonce, timestamp, stored_nonces=None):
        """
        Kiểm tra nonce để chống replay attack
        Trong thực tế, cần lưu nonces đã dùng trong cache/DB
        """
        if stored_nonces is None:
            stored_nonces = set()
        
        # Kiểm tra nonce đã được dùng chưa
        if nonce in stored_nonces:
            return False
        
        # Kiểm tra timestamp (không quá cũ, không quá mới)
        from time import time
        current_time = int(time() * 1000)
        time_diff = abs(current_time - timestamp)
        
        # Cho phép chênh lệch tối đa 5 phút
        if time_diff > 300000:  # 5 minutes in milliseconds
            return False
        
        # Lưu nonce đã dùng
        stored_nonces.add(nonce)
        return True


# Global instance
encryption_manager = EncryptionManager()
