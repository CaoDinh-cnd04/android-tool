"""
Client Agent - Mô phỏng thiết bị di động
Thu thập dữ liệu giám sát và gửi về server với mã hóa bảo mật
"""
import os
import sys
import time
import json
import base64
import hashlib
import requests
from datetime import datetime
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from PIL import Image, ImageDraw, ImageFont
import io

# Thêm thư mục gốc vào path để import config
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config import SERVER_URL, AES_KEY_SIZE, AES_IV_SIZE
from client.consent_manager import ConsentManager


class SecurityAgent:
    """Agent giám sát với các tính năng bảo mật"""
    
    def __init__(self, device_id, server_url=SERVER_URL):
        self.device_id = device_id
        self.server_url = server_url
        self.session_token = None
        self.encryption_key = None
        self.nonce_counter = 0
        self.consent_manager = ConsentManager()  # Quản lý consent
        self.geofences = []  # Danh sách geofences
        self.geofence_states = {}  # Trạng thái: device đang ở trong geofence nào {geofence_id: True/False}
        
    def generate_encryption_key(self, password):
        """
        Tạo khóa mã hóa AES-256 từ password
        Sử dụng PBKDF2 để tăng cường bảo mật
        """
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
        
        salt = b'device_monitoring_salt'  # Trong thực tế, salt nên được lưu an toàn
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=AES_KEY_SIZE,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        self.encryption_key = kdf.derive(password.encode())
        return self.encryption_key
    
    def encrypt_data(self, plaintext):
        """
        Mã hóa dữ liệu bằng AES-256-CBC
        Trả về: base64(IV + ciphertext)
        """
        if not self.encryption_key:
            raise ValueError("Encryption key chưa được khởi tạo")
        
        # Tạo IV ngẫu nhiên cho mỗi lần mã hóa
        from cryptography.hazmat.primitives import padding
        from os import urandom
        
        iv = urandom(AES_IV_SIZE)
        
        # Padding dữ liệu
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(plaintext.encode() if isinstance(plaintext, str) else plaintext)
        padded_data += padder.finalize()
        
        # Mã hóa
        cipher = Cipher(algorithms.AES(self.encryption_key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        # Kết hợp IV và ciphertext, encode base64
        encrypted_data = iv + ciphertext
        return base64.b64encode(encrypted_data).decode()
    
    def decrypt_data(self, encrypted_data):
        """
        Giải mã dữ liệu đã được mã hóa bằng AES-256-CBC
        """
        if not self.encryption_key:
            raise ValueError("Encryption key chưa được khởi tạo")
        
        # Decode base64
        encrypted_bytes = base64.b64decode(encrypted_data)
        
        # Tách IV và ciphertext
        iv = encrypted_bytes[:AES_IV_SIZE]
        ciphertext = encrypted_bytes[AES_IV_SIZE:]
        
        # Giải mã
        cipher = Cipher(algorithms.AES(self.encryption_key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Unpadding
        unpadder = padding.PKCS7(128).unpadder()
        plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
        
        return plaintext.decode()
    
    def generate_nonce(self):
        """
        Tạo nonce để chống replay attack
        Kết hợp timestamp và counter
        """
        self.nonce_counter += 1
        timestamp = int(time.time() * 1000)  # milliseconds
        nonce_data = f"{self.device_id}:{timestamp}:{self.nonce_counter}"
        nonce = hashlib.sha256(nonce_data.encode()).hexdigest()[:16]
        return nonce, timestamp
    
    def authenticate(self, username, password, has_consent=False, consent_timestamp=None):
        """
        Xác thực với server và nhận JWT token
        Gửi kèm thông tin consent để server kiểm tra
        Args:
            username: Username để đăng nhập
            password: Password
            has_consent: Trạng thái consent (True/False)
            consent_timestamp: Timestamp của consent (ISO format)
        """
        try:
            # Kiểm tra consent trước khi authenticate
            if not has_consent:
                print("[✗] Chưa có consent. Không thể đăng nhập.")
                return False
            
            response = requests.post(
                f"{self.server_url}/api/auth/login",
                json={
                    "username": username,
                    "password": password,
                    "device_id": self.device_id,
                    "has_consent": has_consent,
                    "consent_timestamp": consent_timestamp
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.session_token = data.get('token')
                # Tạo encryption key từ password
                self.generate_encryption_key(password)
                print(f"[✓] Đăng nhập thành công. Device ID: {self.device_id}")
                return True
            else:
                print(f"[✗] Đăng nhập thất bại: {response.text}")
                return False
        except Exception as e:
            print(f"[✗] Lỗi kết nối server: {e}")
            return False
    
    def check_internet_connection(self):
        """
        Kiểm tra trạng thái kết nối Internet
        """
        try:
            # Thử kết nối đến server
            response = requests.get(f"{self.server_url}/api/health", timeout=5)
            status = "connected" if response.status_code == 200 else "disconnected"
        except:
            status = "disconnected"
        
        return {
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "device_id": self.device_id
        }
    
    def capture_screenshot(self):
        """
        Chụp ảnh màn hình
        Thử chụp thật từ Android Emulator qua ADB, nếu không được thì mô phỏng
        """
        # Thử chụp thật từ Android Emulator qua ADB
        try:
            import subprocess
            import tempfile
            
            # Kiểm tra ADB có sẵn không
            result = subprocess.run(['adb', 'version'], capture_output=True, timeout=2)
            if result.returncode == 0:
                # Kiểm tra có device kết nối không
                devices_result = subprocess.run(['adb', 'devices'], capture_output=True, timeout=2, text=True)
                if 'device' in devices_result.stdout:
                    # Tạo file tạm
                    temp_file = os.path.join(tempfile.gettempdir(), f'screenshot_{self.device_id}_{int(time.time())}.png')
                    
                    # Chụp màn hình từ emulator
                    subprocess.run(['adb', 'shell', 'screencap', '-p', '/sdcard/screenshot.png'], 
                                 timeout=5, check=True, capture_output=True)
                    
                    # Pull file về máy
                    subprocess.run(['adb', 'pull', '/sdcard/screenshot.png', temp_file], 
                                 timeout=5, check=True, capture_output=True)
                    
                    # Đọc file ảnh thật
                    if os.path.exists(temp_file):
                        with open(temp_file, 'rb') as f:
                            img_data = f.read()
                        # Xóa file tạm
                        try:
                            os.remove(temp_file)
                            subprocess.run(['adb', 'shell', 'rm', '/sdcard/screenshot.png'], 
                                         timeout=2, capture_output=True)
                        except:
                            pass
                        print(f"[✓] Đã chụp màn hình thật từ Android Emulator")
                        return img_data
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError, Exception) as e:
            # ADB không có hoặc không kết nối được, dùng mô phỏng
            print(f"[*] Không thể chụp màn hình thật (ADB không khả dụng), dùng mô phỏng")
        
        # Mô phỏng: Tạo ảnh giả
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        
        # Vẽ một số nội dung mô phỏng
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        draw.text((50, 50), f"Device: {self.device_id}", fill='black', font=font)
        draw.text((50, 100), f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", fill='black', font=font)
        draw.text((50, 150), "Screenshot Simulation", fill='blue', font=font)
        draw.text((50, 200), "(ADB not available - using simulation)", fill='gray', font=font)
        
        # Chuyển thành bytes
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        return img_bytes.getvalue()
    
    def capture_camera(self):
        """
        Chụp ảnh từ camera
        Thử chụp thật từ Android Emulator qua ADB, nếu không được thì mô phỏng
        """
        # Thử chụp camera thật từ Android Emulator
        try:
            import subprocess
            # Kiểm tra ADB có sẵn không
            result = subprocess.run(['adb', 'version'], capture_output=True, timeout=2)
            if result.returncode == 0:
                # Thử mở camera và chụp (phức tạp hơn, cần app hỗ trợ)
                # Tạm thời: thử lấy ảnh từ camera app nếu có
                # Note: Android Emulator thường không có camera thật
                print("[*] Camera thật không khả dụng trên emulator, dùng mô phỏng")
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError, Exception) as e:
            # ADB không có, dùng mô phỏng
            pass
        
        # Mô phỏng: Tạo ảnh giả
        img = Image.new('RGB', (640, 480), color='gray')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        draw.text((50, 50), f"Camera View - {self.device_id}", fill='white', font=font)
        draw.text((50, 100), f"Time: {datetime.now().strftime('%H:%M:%S')}", fill='white', font=font)
        draw.ellipse([200, 150, 440, 330], outline='white', width=3)
        draw.text((250, 400), "Camera Simulation", fill='white', font=font)
        draw.text((200, 350), "(ADB not available)", fill='lightgray', font=font)
        draw.text((200, 350), "(ADB not available)", fill='lightgray', font=font)
        
        # Chuyển thành bytes
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        return img_bytes.getvalue()
    
    def get_location(self):
        """
        Lấy vị trí thiết bị thực tế
        Ưu tiên: Android emulator (qua ADB) > IP geolocation > Mô phỏng
        """
        # ============================================
        # BƯỚC 1: Thử lấy từ Android emulator qua ADB
        # ============================================
        if 'ANDROID' in self.device_id.upper() or 'EMU' in self.device_id.upper():
            try:
                import subprocess
                # Lấy vị trí từ Android emulator qua ADB
                result = subprocess.run(
                    ['adb', 'shell', 'dumpsys', 'location'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0:
                    # Parse output để lấy GPS location (nếu có)
                    # Note: Android emulator có thể không có GPS thật
                    # Nên sẽ fallback về IP geolocation
                    print("[*] Đang thử lấy vị trí từ Android emulator...")
            except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
                # ADB không khả dụng hoặc không có Android emulator
                pass
        
        # ============================================
        # BƯỚC 2: Lấy từ IP geolocation (máy host)
        # ============================================
        try:
            # Lấy IP của máy host (Windows) - KHÔNG phải IP của Android emulator
            response = requests.get('http://ip-api.com/json/', timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    latitude = data.get('lat')
                    longitude = data.get('lon')
                    city = data.get('city', 'Unknown')
                    country = data.get('country', 'Unknown')
                    ip_address = data.get('query', 'Unknown')
                    
                    # Ghi chú: IP này là IP của máy Windows, không phải Android emulator
                    print(f"[*] Lấy vị trí từ IP geolocation (IP máy host: {ip_address})")
                    
                    return {
                        "latitude": round(latitude, 6),
                        "longitude": round(longitude, 6),
                        "accuracy": 1000,  # IP geolocation có độ chính xác ~1km
                        "timestamp": datetime.now().isoformat(),
                        "device_id": self.device_id,
                        "source": "ip_geolocation_host",  # Ghi chú: từ máy host
                        "city": city,
                        "country": country,
                        "ip": ip_address,
                        "note": "IP từ máy Windows host, không phải từ Android emulator"
                    }
        except Exception as e:
            print(f"[!] Không thể lấy vị trí từ IP geolocation: {e}")
        
        # Fallback: Mô phỏng vị trí nếu API không hoạt động
        import random
        print("[!] Sử dụng vị trí mô phỏng (API không khả dụng)")
        latitude = 21.0285 + random.uniform(-0.1, 0.1)
        longitude = 105.8542 + random.uniform(-0.1, 0.1)
        
        return {
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6),
            "accuracy": round(random.uniform(10, 50), 2),
            "timestamp": datetime.now().isoformat(),
            "device_id": self.device_id,
            "source": "simulated_fallback"
        }
    
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        Tính khoảng cách giữa 2 điểm địa lý bằng công thức Haversine
        Args:
            lat1, lon1: Tọa độ điểm 1
            lat2, lon2: Tọa độ điểm 2
        Returns:
            float: Khoảng cách tính bằng mét
        """
        import math
        
        # Bán kính Trái Đất (mét)
        R = 6371000
        
        # Chuyển độ sang radian
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        
        # Công thức Haversine
        a = math.sin(delta_phi / 2) ** 2 + \
            math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = R * c
        return distance
    
    def check_geofences(self, latitude, longitude):
        """
        Kiểm tra vị trí có nằm trong geofence nào không
        Args:
            latitude: Vĩ độ hiện tại
            longitude: Kinh độ hiện tại
        Returns:
            list: Danh sách geofences mà device đang ở trong/ra ngoài
        """
        alerts = []
        
        for geofence in self.geofences:
            geofence_id = geofence['id']
            geofence_lat = geofence['latitude']
            geofence_lon = geofence['longitude']
            radius = geofence['radius']
            
            # Tính khoảng cách đến tâm geofence
            distance = self.haversine_distance(latitude, longitude, geofence_lat, geofence_lon)
            
            # Kiểm tra device có trong geofence không
            is_inside = distance <= radius
            
            # Lấy trạng thái trước đó
            was_inside = self.geofence_states.get(geofence_id, False)
            
            # Nếu trạng thái thay đổi, tạo alert
            if is_inside != was_inside:
                alert_type = 'enter' if is_inside else 'exit'
                alerts.append({
                    'geofence_id': geofence_id,
                    'geofence_name': geofence['name'],
                    'alert_type': alert_type,
                    'latitude': latitude,
                    'longitude': longitude,
                    'distance': round(distance, 2)
                })
                
                # Cập nhật trạng thái
                self.geofence_states[geofence_id] = is_inside
                
                print(f"[GEOFENCE] Device {self.device_id} {alert_type} geofence '{geofence['name']}' (ID: {geofence_id})")
                print(f"         Distance: {distance:.2f}m, Radius: {radius}m")
        
        return alerts
    
    def load_geofences(self):
        """
        Tải danh sách geofences từ server
        """
        if not self.session_token:
            return False
        
        try:
            response = requests.get(
                f"{self.server_url}/api/client/geofences",
                headers={"Authorization": f"Bearer {self.session_token}"},
                params={"device_id": self.device_id},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.geofences = data.get('geofences', [])
                print(f"[✓] Đã tải {len(self.geofences)} geofences")
                return True
            else:
                print(f"[!] Không thể tải geofences: {response.status_code}")
                return False
        except Exception as e:
            print(f"[!] Lỗi khi tải geofences: {e}")
            return False
    
    def update_monitoring_status(self, is_monitoring):
        """
        Cập nhật trạng thái giám sát lên server
        Args:
            is_monitoring: True = bắt đầu giám sát, False = dừng giám sát
        """
        if not self.session_token:
            print("[!] Chưa đăng nhập. Không thể cập nhật trạng thái giám sát.")
            return False
        
        try:
            response = requests.post(
                f"{self.server_url}/api/client/monitoring-status",
                json={
                    "device_id": self.device_id,
                    "is_monitoring": is_monitoring
                },
                headers={"Authorization": f"Bearer {self.session_token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                status_text = "bắt đầu" if is_monitoring else "dừng"
                print(f"[✓] Đã {status_text} giám sát trên server")
                return True
            else:
                print(f"[!] Không thể cập nhật trạng thái giám sát: {response.text}")
                return False
        except Exception as e:
            print(f"[!] Lỗi cập nhật trạng thái giám sát: {e}")
            return False
    
    def send_data_to_server(self, data_type, data):
        """
        Gửi dữ liệu đã mã hóa về server
        Bao gồm nonce và timestamp để chống replay attack
        """
        if not self.session_token:
            print("[✗] Chưa đăng nhập. Vui lòng authenticate trước.")
            return False
        
        if not self.encryption_key:
            print("[✗] Encryption key chưa được khởi tạo. Vui lòng authenticate lại.")
            return False
        
        nonce, timestamp = self.generate_nonce()
        
        # Chuẩn bị payload
        payload = {
            "device_id": self.device_id,
            "data_type": data_type,
            "timestamp": timestamp,
            "nonce": nonce,
            "data": data
        }
        
        # Mã hóa payload
        try:
            encrypted_payload = self.encrypt_data(json.dumps(payload))
        except Exception as e:
            print(f"[✗] Lỗi mã hóa dữ liệu: {e}")
            return False
        
        # Gửi về server
        try:
            response = requests.post(
                f"{self.server_url}/api/client/data",
                json={
                    "encrypted_data": encrypted_payload,
                    "device_id": self.device_id
                },
                headers={"Authorization": f"Bearer {self.session_token}"},
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"[✓] Gửi {data_type} thành công")
                return True
            elif response.status_code == 400:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('error', 'Unknown error')
                    if 'Encryption key not found' in error_msg:
                        print(f"[✗] Encryption key không tìm thấy. Đang thử đăng nhập lại...")
                        # Thử đăng nhập lại (cần username/password - không có trong context này)
                        # Tạm thời: yêu cầu restart
                        print(f"[*] Vui lòng dừng client và chạy lại để đăng nhập lại.")
                        self.session_token = None
                        self.encryption_key = None
                    print(f"[✗] Gửi dữ liệu thất bại: {error_msg}")
                except:
                    print(f"[✗] Gửi dữ liệu thất bại: {response.text}")
                return False
            elif response.status_code == 401:
                print(f"[✗] Token hết hạn. Cần đăng nhập lại.")
                print(f"[*] Vui lòng dừng client và chạy lại để đăng nhập lại.")
                self.session_token = None
                self.encryption_key = None
                return False
            else:
                print(f"[✗] Gửi dữ liệu thất bại: {response.text}")
                return False
        except Exception as e:
            print(f"[✗] Lỗi gửi dữ liệu: {e}")
            return False
    
    def execute_command(self, command):
        """
        Thực thi lệnh từ server
        """
        if command == "check_internet":
            data = self.check_internet_connection()
            return self.send_data_to_server("internet_status", data)
        
        elif command == "screenshot":
            screenshot_bytes = self.capture_screenshot()
            screenshot_b64 = base64.b64encode(screenshot_bytes).decode()
            return self.send_data_to_server("screenshot", screenshot_b64)
        
        elif command == "camera":
            camera_bytes = self.capture_camera()
            camera_b64 = base64.b64encode(camera_bytes).decode()
            return self.send_data_to_server("camera", camera_b64)
        
        elif command == "location":
            location_data = self.get_location()
            return self.send_data_to_server("location", location_data)
        
        else:
            print(f"[✗] Lệnh không hợp lệ: {command}")
            return False
    
    def poll_commands(self, interval=5):
        """
        Polling để nhận lệnh từ server
        Có xử lý offline và retry
        Tích hợp kiểm tra geofence
        """
        if not self.session_token:
            print("[✗] Chưa đăng nhập. Vui lòng authenticate trước.")
            return
        
        print(f"[*] Bắt đầu polling lệnh từ server (interval: {interval}s)...")
        
        # Tải geofences khi bắt đầu polling
        self.load_geofences()
        
        # Nếu có geofences, bắt đầu kiểm tra định kỳ
        geofence_check_interval = 10  # Kiểm tra geofence mỗi 10 giây
        last_geofence_check = 0
        
        consecutive_errors = 0
        max_retries = 3
        poll_count = 0
        
        while True:
            poll_count += 1
            try:
                # Kiểm tra trạng thái giám sát từ Android app
                # Python client chỉ polling nếu Android app đang giám sát
                try:
                    status_response = requests.get(
                        f"{self.server_url}/api/client/monitoring-status",
                        headers={"Authorization": f"Bearer {self.session_token}"},
                        params={"device_id": self.device_id},
                        timeout=5
                    )
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        is_monitoring = status_data.get('is_monitoring', False)
                        if not is_monitoring:
                            print("[!] Android app đã dừng giám sát. Client tạm dừng polling...")
                            print("[*] Chờ app bắt đầu giám sát lại...")
                            time.sleep(interval * 2)  # Đợi lâu hơn khi app dừng
                            continue  # Bỏ qua polling lần này
                    else:
                        print(f"[!] Không thể kiểm tra trạng thái (status {status_response.status_code})")
                except Exception as e:
                    print(f"[!] Lỗi kiểm tra trạng thái: {e}")
                    # Nếu không kiểm tra được, tiếp tục polling (tương thích ngược)
                    pass
                
                response = requests.get(
                    f"{self.server_url}/api/client/commands",
                    headers={"Authorization": f"Bearer {self.session_token}"},
                    params={"device_id": self.device_id},
                    timeout=10
                )
                
                if response.status_code == 200:
                    consecutive_errors = 0  # Reset error counter
                    commands = response.json().get('commands', [])
                    for cmd in commands:
                        print(f"[*] Nhận lệnh: {cmd['command']}")
                        success = self.execute_command(cmd['command'])
                        # Đánh dấu lệnh đã thực thi (chỉ nếu thành công)
                        if success:
                            try:
                                complete_response = requests.post(
                                    f"{self.server_url}/api/client/commands/{cmd['id']}/complete",
                                    headers={"Authorization": f"Bearer {self.session_token}"},
                                    timeout=10
                                )
                                if complete_response.status_code == 401:
                                    print("[✗] Token hết hạn khi đánh dấu lệnh hoàn thành")
                                    self.session_token = None
                                    self.encryption_key = None
                                    break
                            except Exception as e:
                                print(f"[!] Không thể đánh dấu lệnh hoàn thành: {e}")
                    
                    # ============================================
                    # KIỂM TRA GEOFENCE (mỗi geofence_check_interval giây)
                    # ============================================
                    if len(self.geofences) > 0 and (poll_count * interval) >= (last_geofence_check + geofence_check_interval):
                        try:
                            # Lấy vị trí hiện tại
                            location = self.get_location()
                            lat = location['latitude']
                            lon = location['longitude']
                            
                            # Kiểm tra geofences
                            alerts = self.check_geofences(lat, lon)
                            
                            # Gửi alerts nếu có
                            for alert in alerts:
                                alert_data = {
                                    'geofence_id': alert['geofence_id'],
                                    'alert_type': alert['alert_type'],
                                    'latitude': lat,
                                    'longitude': lon,
                                    'distance': alert['distance']
                                }
                                self.send_data_to_server('geofence_alert', alert_data)
                            
                            last_geofence_check = poll_count * interval
                        except Exception as e:
                            print(f"[!] Lỗi khi kiểm tra geofence: {e}")
                    
                    # Reload geofences mỗi 60 giây (để cập nhật nếu admin thêm/xóa)
                    if poll_count * interval >= 60 and (poll_count * interval) % 60 == 0:
                        self.load_geofences()
                elif response.status_code == 401:
                    print("[✗] Token hết hạn. Cần đăng nhập lại.")
                    print("[*] Vui lòng dừng client và chạy lại.")
                    self.session_token = None
                    self.encryption_key = None
                    break
                else:
                    consecutive_errors += 1
                    print(f"[!] Lỗi khi lấy lệnh (status {response.status_code}). Retry {consecutive_errors}/{max_retries}")
                    if consecutive_errors >= max_retries:
                        print("[✗] Quá nhiều lỗi liên tiếp. Client có thể đang offline.")
                        print("[*] Đang thử kết nối lại...")
                        time.sleep(interval * 2)
                        consecutive_errors = 0
                
                time.sleep(interval)
                
            except requests.exceptions.ConnectionError:
                consecutive_errors += 1
                print(f"[✗] Không thể kết nối đến server. Client đang offline. Retry {consecutive_errors}/{max_retries}")
                if consecutive_errors >= max_retries:
                    print("[✗] Server không phản hồi. Client đang offline.")
                    print("[*] Đang thử kết nối lại sau 30 giây...")
                    time.sleep(30)
                    consecutive_errors = 0
                else:
                    time.sleep(interval)
            except requests.exceptions.Timeout:
                consecutive_errors += 1
                print(f"[✗] Timeout khi kết nối server. Retry {consecutive_errors}/{max_retries}")
                time.sleep(interval)
            except KeyboardInterrupt:
                print("\n[*] Dừng polling...")
                break
            except Exception as e:
                consecutive_errors += 1
                print(f"[✗] Lỗi polling: {e}")
                if consecutive_errors >= max_retries:
                    print("[✗] Quá nhiều lỗi. Đang thử kết nối lại sau 30 giây...")
                    time.sleep(30)
                    consecutive_errors = 0
                else:
                    time.sleep(interval)


def main():
    """
    Hàm main để chạy client agent
    Có tích hợp Privacy by Design - User Consent
    BẮT BUỘC phải có consent trước khi hoạt động
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Client Agent - Giám sát thiết bị')
    parser.add_argument('--device-id', type=str, required=True, help='Device ID')
    parser.add_argument('--username', type=str, required=True, help='Username để đăng nhập')
    parser.add_argument('--password', type=str, required=True, help='Password để đăng nhập')
    parser.add_argument('--server', type=str, default=SERVER_URL, help='Server URL')
    parser.add_argument('--poll', action='store_true', help='Bật chế độ polling lệnh')
    parser.add_argument('--interval', type=int, default=5, help='Interval cho polling (giây)')
    
    args = parser.parse_args()
    
    # Khởi tạo agent
    agent = SecurityAgent(args.device_id, args.server)
    
    # ============================================
    # BƯỚC 1: KIỂM TRA VÀ YÊU CẦU CONSENT
    # ============================================
    # Đây là điều kiện BẮT BUỘC trước khi client hoạt động
    # Tuân thủ nguyên tắc Privacy by Design
    print("\n" + "="*70)
    print("🔒 PRIVACY BY DESIGN - USER CONSENT CHECK")
    print("="*70)
    
    # Kiểm tra consent
    if not agent.consent_manager.check_and_request_consent(args.device_id):
        # User không đồng ý hoặc từ chối
        print("\n[✗] Ứng dụng sẽ không hoạt động vì thiếu consent.")
        print("[✗] Client đang thoát...\n")
        return  # Thoát chương trình
    
    # Lấy thông tin consent để gửi lên server
    consent_info = agent.consent_manager.get_consent_info(args.device_id)
    has_consent = consent_info.get('consent', False) if consent_info else False
    consent_timestamp = consent_info.get('timestamp') if consent_info else None
    
    if not has_consent:
        print("\n[✗] Consent không hợp lệ. Client đang thoát...\n")
        return
    
    # ============================================
    # BƯỚC 2: ĐĂNG NHẬP TẠM THỜI ĐỂ KIỂM TRA TRẠNG THÁI
    # ============================================
    # Đăng nhập tạm thời để có token kiểm tra trạng thái giám sát
    print("\n[*] Đang đăng nhập tạm thời để kiểm tra trạng thái...")
    if not agent.authenticate(args.username, args.password, has_consent, consent_timestamp):
        print("[✗] Không thể đăng nhập. Thoát...")
        return
    
    # ============================================
    # BƯỚC 3: CHỜ ANDROID APP BẬT GIÁM SÁT
    # ============================================
    # Python client chỉ hoạt động khi Android app đã bật giám sát
    # Chờ app bật giám sát trước khi bắt đầu polling
    print("\n[*] Đang kiểm tra trạng thái giám sát từ Android app...")
    print("[*] Python client sẽ chờ Android app bật giám sát...")
    
    # Chờ Android app bật giám sát
    max_wait_time = 300  # Tối đa 5 phút
    check_interval = 5  # Kiểm tra mỗi 5 giây
    waited_time = 0
    
    while waited_time < max_wait_time:
        try:
            status_response = requests.get(
                f"{agent.server_url}/api/client/monitoring-status",
                headers={"Authorization": f"Bearer {agent.session_token}"},
                params={"device_id": args.device_id},
                timeout=5
            )
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                is_monitoring = status_data.get('is_monitoring', False)
                
                if is_monitoring:
                    print("[✓] Android app đã bật giám sát!")
                    print("[✓] Python client sẽ bắt đầu kết nối...")
                    break
                else:
                    print(f"[*] Đang chờ Android app bật giám sát... ({waited_time}/{max_wait_time}s)")
            else:
                print(f"[!] Không thể kiểm tra trạng thái (status {status_response.status_code})")
        except Exception as e:
            print(f"[!] Lỗi kiểm tra trạng thái: {e}")
        
        time.sleep(check_interval)
        waited_time += check_interval
    
    if waited_time >= max_wait_time:
        print("[✗] Hết thời gian chờ. Android app chưa bật giám sát.")
        print("[✗] Vui lòng bật giám sát trong Android app và chạy lại Python client.")
        return
    
    # Nếu có flag --poll, chạy polling
    if args.poll:
        agent.poll_commands(args.interval)
    else:
        # Chạy một lần và chờ lệnh thủ công
        print("[*] Agent đã sẵn sàng. Sử dụng --poll để tự động nhận lệnh.")
        print("[*] Hoặc gửi lệnh từ server admin panel.")


if __name__ == "__main__":
    main()
