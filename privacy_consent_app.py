"""
Ứng dụng Demo: Privacy Consent Management
Mục đích: Demo cho đồ án Bảo mật thông tin
Nguyên tắc: Privacy by Design - User kiểm soát quyền truy cập dữ liệu
"""

from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import json
import os
import requests
from datetime import datetime
import cv2
import base64
import io
from PIL import Image
import threading
import time

app = Flask(__name__)
CORS(app)

# File lưu trạng thái consent
CONSENT_FILE = 'consent.json'
LOG_FILE = 'activity_log.json'

# Camera object (global để có thể truy cập từ nhiều request)
camera = None
camera_lock = threading.Lock()


def init_consent_file():
    """Khởi tạo file consent nếu chưa có"""
    if not os.path.exists(CONSENT_FILE):
        default_consent = {
            'location_consent': False,
            'camera_consent': False,
            'last_updated': None
        }
        save_consent(default_consent)
    return load_consent()


def load_consent():
    """Đọc trạng thái consent từ file"""
    try:
        if os.path.exists(CONSENT_FILE):
            with open(CONSENT_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"[ERROR] Lỗi đọc consent file: {e}")
    return {
        'location_consent': False,
        'camera_consent': False,
        'last_updated': None
    }


def save_consent(consent_data):
    """Lưu trạng thái consent vào file"""
    try:
        consent_data['last_updated'] = datetime.now().isoformat()
        with open(CONSENT_FILE, 'w', encoding='utf-8') as f:
            json.dump(consent_data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[ERROR] Lỗi ghi consent file: {e}")
        return False


def load_logs():
    """Đọc activity logs"""
    try:
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return {'activities': []}


def save_log(activity_type, details):
    """Ghi log hoạt động"""
    logs = load_logs()
    activity = {
        'type': activity_type,
        'timestamp': datetime.now().isoformat(),
        'details': details
    }
    logs['activities'].append(activity)
    
    # Giữ tối đa 100 log entries
    if len(logs['activities']) > 100:
        logs['activities'] = logs['activities'][-100:]
    
    try:
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[ERROR] Lỗi ghi log: {e}")


def get_location_by_ip():
    """
    Lấy vị trí địa lý thông qua IP
    Returns: (latitude, longitude) hoặc (None, None) nếu lỗi
    """
    try:
        response = requests.get('http://ip-api.com/json/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return data.get('lat'), data.get('lon')
    except Exception as e:
        print(f"[ERROR] Lỗi lấy vị trí: {e}")
    return None, None


def capture_webcam_image():
    """
    Chụp ảnh từ webcam
    Returns: base64 encoded image hoặc None nếu lỗi
    """
    global camera
    
    try:
        with camera_lock:
            # Mở camera nếu chưa mở
            if camera is None:
                camera = cv2.VideoCapture(0)
                if not camera.isOpened():
                    return None
                # Đợi camera khởi động
                time.sleep(0.5)
            
            # Chụp ảnh
            ret, frame = camera.read()
            if not ret:
                return None
            
            # Chuyển BGR sang RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Chuyển sang PIL Image
            img = Image.fromarray(frame_rgb)
            
            # Chuyển sang base64
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='JPEG')
            img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
            
            return img_base64
    
    except Exception as e:
        print(f"[ERROR] Lỗi chụp ảnh: {e}")
        return None


def release_camera():
    """Giải phóng camera"""
    global camera
    try:
        with camera_lock:
            if camera is not None:
                camera.release()
                camera = None
    except Exception:
        pass


# ============================================================
# ROUTES - Giao diện
# ============================================================

@app.route('/')
def index():
    """Trang chủ - chọn vai trò"""
    return render_template('index.html')


@app.route('/user')
def user_interface():
    """Giao diện USER - Quản lý consent"""
    return render_template('user.html')


@app.route('/admin')
def admin_interface():
    """Giao diện ADMIN - Xem dữ liệu"""
    return render_template('admin.html')


# ============================================================
# API ENDPOINTS - USER
# ============================================================

@app.route('/api/user/consent', methods=['GET'])
def get_consent_status():
    """Lấy trạng thái consent hiện tại"""
    consent = load_consent()
    return jsonify(consent), 200


@app.route('/api/user/consent', methods=['POST'])
def update_consent():
    """
    Cập nhật trạng thái consent
    Body: {'location_consent': bool, 'camera_consent': bool}
    """
    data = request.get_json()
    
    consent = {
        'location_consent': data.get('location_consent', False),
        'camera_consent': data.get('camera_consent', False),
        'last_updated': datetime.now().isoformat()
    }
    
    if save_consent(consent):
        # Ghi log
        save_log('consent_updated', {
            'location_consent': consent['location_consent'],
            'camera_consent': consent['camera_consent']
        })
        
        return jsonify({
            'success': True,
            'message': 'Đã lưu cài đặt thành công',
            'consent': consent
        }), 200
    else:
        return jsonify({
            'success': False,
            'message': 'Lỗi khi lưu cài đặt'
        }), 500


# ============================================================
# API ENDPOINTS - ADMIN
# ============================================================

@app.route('/api/admin/consent-status', methods=['GET'])
def get_admin_consent_status():
    """Admin: Lấy trạng thái consent để hiển thị"""
    consent = load_consent()
    return jsonify({
        'location_consent': consent.get('location_consent', False),
        'camera_consent': consent.get('camera_consent', False),
        'last_updated': consent.get('last_updated')
    }), 200


@app.route('/api/admin/get-location', methods=['POST'])
def admin_get_location():
    """
    Admin: Lấy vị trí
    Chỉ hoạt động nếu user đã đồng ý
    """
    consent = load_consent()
    
    # Kiểm tra consent
    if not consent.get('location_consent', False):
        return jsonify({
            'success': False,
            'error': 'User chưa đồng ý cho phép truy cập vị trí',
            'message': 'Vui lòng yêu cầu user cấp quyền trong giao diện USER'
        }), 403  # Forbidden
    
    # Lấy vị trí
    latitude, longitude = get_location_by_ip()
    
    if latitude is None or longitude is None:
        return jsonify({
            'success': False,
            'error': 'Không thể lấy vị trí'
        }), 500
    
    # Ghi log
    save_log('location_accessed', {
        'latitude': latitude,
        'longitude': longitude
    })
    
    return jsonify({
        'success': True,
        'latitude': latitude,
        'longitude': longitude,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/admin/capture-image', methods=['POST'])
def admin_capture_image():
    """
    Admin: Chụp ảnh từ webcam
    Chỉ hoạt động nếu user đã đồng ý
    """
    consent = load_consent()
    
    # Kiểm tra consent
    if not consent.get('camera_consent', False):
        return jsonify({
            'success': False,
            'error': 'User chưa đồng ý cho phép chụp ảnh',
            'message': 'Vui lòng yêu cầu user cấp quyền trong giao diện USER'
        }), 403  # Forbidden
    
    # Chụp ảnh
    img_base64 = capture_webcam_image()
    
    if img_base64 is None:
        return jsonify({
            'success': False,
            'error': 'Không thể chụp ảnh. Kiểm tra webcam có được kết nối không.'
        }), 500
    
    # Ghi log
    save_log('image_captured', {
        'image_size': len(img_base64),
        'timestamp': datetime.now().isoformat()
    })
    
    return jsonify({
        'success': True,
        'image': img_base64,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/admin/logs', methods=['GET'])
def get_admin_logs():
    """Admin: Lấy activity logs"""
    logs = load_logs()
    return jsonify(logs), 200


# ============================================================
# CLEANUP
# ============================================================

@app.teardown_appcontext
def cleanup(exception):
    """Giải phóng camera khi app shutdown"""
    release_camera()


if __name__ == '__main__':
    # Khởi tạo consent file
    init_consent_file()
    
    print("="*70)
    print("  Ứng dụng Privacy Consent Management")
    print("="*70)
    print("\n📱 Giao diện USER: http://localhost:5001/user")
    print("👨‍💼 Giao diện ADMIN: http://localhost:5001/admin")
    print("\n⚠️  Lưu ý: Đảm bảo webcam được kết nối để test chức năng chụp ảnh")
    print("="*70)
    print()
    
    app.run(host='0.0.0.0', port=5001, debug=True)
