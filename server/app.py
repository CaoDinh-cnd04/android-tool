"""
Backend Server - Flask Application
Cung cấp REST API bảo mật cho hệ thống giám sát thiết bị
"""
import os
import base64
import json
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from datetime import datetime
from config import SCREENSHOTS_FOLDER, CAMERA_FOLDER
import os

# Đảm bảo đường dẫn là absolute path
SCREENSHOTS_FOLDER_ABS = os.path.abspath(SCREENSHOTS_FOLDER)
CAMERA_FOLDER_ABS = os.path.abspath(CAMERA_FOLDER)
from server.database import Database
from server.auth import (
    hash_password, verify_password, generate_jwt_token,
    require_auth, require_role, get_client_ip
)
from server.encryption import encryption_manager
from server.anomaly_detector import anomaly_detector

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})  # Cho phép CORS (trong production nên cấu hình chặt chẽ hơn)

db = Database()
used_nonces = set()  # Lưu nonces đã dùng (trong production dùng Redis)


@app.route('/')
def index():
    """Serve web admin panel"""
    return render_template('index.html')


@app.route('/api/admin/anomaly-stats', methods=['GET'])
@require_auth
@require_role('admin')
def get_anomaly_stats():
    """
    Admin: Lấy thống kê anomaly detection
    """
    try:
        stats = anomaly_detector.get_stats()
        return jsonify({'stats': stats}), 200
    except NameError:
        return jsonify({'error': 'Anomaly detector not available'}), 503


@app.route('/api/auth/register', methods=['POST'])
def register():
    """
    Đăng ký user mới
    """
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 'user')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    # Hash password
    password_hash = hash_password(password)
    
    # Tạo user
    user_id = db.create_user(username, password_hash, role)
    if not user_id:
        return jsonify({'error': 'Username already exists'}), 400
    
    # Ghi audit log
    db.log_audit(user_id, None, 'user_registered', {'username': username}, get_client_ip())
    
    return jsonify({'message': 'User registered successfully', 'user_id': user_id}), 201


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint để kiểm tra server có đang chạy không
    """
    return jsonify({'status': 'ok', 'message': 'Server is running'}), 200


@app.route('/api/auth/login', methods=['POST'])
def login():
    """
    Đăng nhập và nhận JWT token
    BẮT BUỘC phải có consent trước khi đăng nhập
    """
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    device_id = data.get('device_id')
    has_consent = data.get('has_consent', False)
    consent_timestamp = data.get('consent_timestamp')
    client_ip = get_client_ip()
    
    # Debug logging
    print(f"[DEBUG] Login attempt from {client_ip}")
    print(f"[DEBUG] Username: {username}")
    print(f"[DEBUG] Device ID: {device_id}")
    print(f"[DEBUG] Has Consent: {has_consent}")
    print(f"[DEBUG] Password length: {len(password) if password else 0}")
    
    if not username or not password:
        print(f"[DEBUG] Missing username or password")
        return jsonify({'error': 'Username and password required'}), 400
    
    # ============================================
    # KIỂM TRA CONSENT - ĐIỀU KIỆN BẮT BUỘC
    # ============================================
    if device_id:
        if not has_consent:
            # Ghi audit log: từ chối vì chưa có consent
            db.log_audit(
                None,
                device_id,
                'login_denied_no_consent',
                {'username': username, 'ip': client_ip, 'reason': 'No consent provided'},
                client_ip
            )
            print(f"[SECURITY] Login denied for device {device_id}: No consent")
            return jsonify({
                'error': 'Device consent required. Please provide consent before login.',
                'code': 'CONSENT_REQUIRED'
            }), 403  # Forbidden
    
    # Lấy user từ database
    user = db.get_user(username)
    if not user:
        print(f"[DEBUG] User not found: {username}")
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Xác thực password
    password_valid = verify_password(password, user['password_hash'])
    print(f"[DEBUG] Password valid: {password_valid}")
    
    if not password_valid:
        # Ghi nhận failed login và kiểm tra brute force
        try:
            should_block, block_msg = anomaly_detector.record_failed_login(client_ip, username)
            db.log_audit(user['id'], None, 'login_failed', {'username': username, 'ip': client_ip}, client_ip)
            
            if should_block:
                return jsonify({'error': block_msg}), 429  # Too Many Requests
        except NameError:
            # Fallback nếu anomaly_detector chưa được import
            db.log_audit(user['id'], None, 'login_failed', {'username': username, 'ip': client_ip}, client_ip)
        
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Login thành công - reset failed login counter
    try:
        anomaly_detector.reset_failed_logins(client_ip)
    except NameError:
        pass  # Fallback nếu anomaly_detector chưa được import
    
    # Login thành công - reset failed login counter
    try:
        anomaly_detector.reset_failed_logins(client_ip)
    except NameError:
        pass  # Fallback nếu anomaly_detector chưa được import
    
    # Tạo JWT token
    token = generate_jwt_token(user['id'], user['username'], user['role'])
    
    # Cập nhật last login
    db.update_last_login(username)
    
    # Lưu encryption key cho device (nếu có device_id)
    if device_id:
        # Tạo encryption key từ password (giống client)
        encryption_key = encryption_manager.get_device_key(device_id, password)
        if encryption_key:
            encryption_manager.set_device_key(device_id, encryption_key)
            print(f"[DEBUG] Encryption key saved for device: {device_id}")
        # Đăng ký device với consent info
        db.register_device(device_id, user['id'], has_consent, consent_timestamp)
        
        # Ghi audit log: user đã đồng ý
        if has_consent and consent_timestamp:
            db.log_audit(
                user['id'],
                device_id,
                'user_consent_granted',
                {'consent_timestamp': consent_timestamp, 'ip': client_ip},
                client_ip
            )
            print(f"[SECURITY] User consent granted for device {device_id} at {consent_timestamp}")
    
    # Ghi audit log
    # Lưu ý: device_id có thể là None nếu login từ web admin (không phải từ client)
    # Trong trường hợp đó, lưu thông tin vào details để phân biệt
    login_details = {'username': username}
    if device_id:
        login_details['device_id'] = device_id
        login_details['source'] = 'client'
    else:
        login_details['source'] = 'web_admin'
    
    db.log_audit(user['id'], device_id, 'login_success', login_details, get_client_ip())
    
    return jsonify({
        'token': token,
        'user_id': user['id'],
        'username': user['username'],
        'role': user['role']
    }), 200


@app.route('/api/client/geofences', methods=['GET'])
@require_auth
def get_geofences_for_client():
    """
    Client: Lấy danh sách geofences đang active
    Client cần danh sách này để kiểm tra vị trí
    """
    device_id = request.args.get('device_id')
    if not device_id:
        return jsonify({'error': 'device_id required'}), 400
    
    # Kiểm tra consent
    if not db.has_device_consent(device_id):
        return jsonify({'error': 'Device consent required'}), 403
    
    # Lấy tất cả geofences active
    geofences = db.get_all_geofences(active_only=True)
    
    # Chỉ trả về thông tin cần thiết (không cần created_by)
    geofences_data = [
        {
            'id': g['id'],
            'name': g['name'],
            'latitude': g['latitude'],
            'longitude': g['longitude'],
            'radius': g['radius']
        }
        for g in geofences
    ]
    
    return jsonify({'geofences': geofences_data}), 200


@app.route('/api/client/commands', methods=['GET'])
@require_auth
def get_commands():
    """
    Client lấy các lệnh pending
    Cập nhật last_seen để đánh dấu device online
    Có kiểm tra rate limiting để phát hiện hành vi bất thường
    """
    device_id = request.args.get('device_id')
    if not device_id:
        return jsonify({'error': 'device_id required'}), 400
    
    # ============================================
    # KIỂM TRA CONSENT - ĐIỀU KIỆN BẮT BUỘC
    # ============================================
    if not db.has_device_consent(device_id):
        # Ghi audit log: từ chối vì chưa có consent
        db.log_audit(
            request.current_user['user_id'],
            device_id,
            'get_commands_denied_no_consent',
            {'reason': 'Device has no consent'},
            get_client_ip()
        )
        print(f"[SECURITY] Get commands denied for device {device_id}: No consent")
        return jsonify({
            'error': 'Device consent required. Please provide consent before receiving commands.',
            'code': 'CONSENT_REQUIRED'
        }), 403  # Forbidden
    
    ip_address = get_client_ip()
    
    # Kiểm tra rate limit (30 requests/phút cho polling endpoint)
    # Lưu ý: get_commands là endpoint polling nên cần rate limit cao hơn
    warning = False
    try:
        # Sử dụng rate limit riêng cho polling endpoint (30 req/min thay vì 10)
        allowed, warning, rate_msg = anomaly_detector.check_rate_limit(
            ip_address, 
            device_id=device_id,
            endpoint='/api/client/commands',
            max_requests_per_minute=30  # Cho phép polling thường xuyên hơn
        )
        
        if not allowed:
            # Ghi audit log cho rate limit violation
            db.log_audit(
                request.current_user['user_id'],
                device_id,
                'rate_limit_exceeded',
                {'message': rate_msg, 'endpoint': '/api/client/commands'},
                ip_address
            )
            return jsonify({'error': rate_msg}), 429  # Too Many Requests
        
        # Cảnh báo nếu gần ngưỡng
        if warning:
            print(f"[WARNING] {rate_msg} from device {device_id}")
    except NameError:
        # Fallback nếu anomaly_detector chưa được import
        print("[WARNING] anomaly_detector not available, skipping rate limit check")
        allowed = True
    
    # Kiểm tra trạng thái giám sát từ Android app
    # Chỉ cập nhật last_seen nếu app đang giám sát
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT is_monitoring FROM devices WHERE device_id = ?', (device_id,))
    device_row = cursor.fetchone()
    
    if device_row:
        is_monitoring = device_row['is_monitoring'] if device_row['is_monitoring'] is not None else 0
        # Chỉ cập nhật last_seen nếu app đang giám sát
        if is_monitoring:
            cursor.execute('''
                UPDATE devices SET last_seen = ? WHERE device_id = ?
            ''', (datetime.now().isoformat(), device_id))
        # Nếu không giám sát, không cập nhật last_seen (device sẽ hiển thị offline)
    else:
        # Device chưa tồn tại, tạo mới với is_monitoring = 0
        cursor.execute('''
            INSERT OR IGNORE INTO devices (device_id, registered_at, last_seen, is_monitoring)
            VALUES (?, ?, ?, 0)
        ''', (device_id, datetime.now().isoformat(), None))
    
    conn.commit()
    conn.close()
    
    commands = db.get_pending_commands(device_id)
    
    # Ghi audit log
    db.log_audit(
        request.current_user['user_id'],
        device_id,
        'get_commands',
        {'count': len(commands), 'rate_warning': warning},
        ip_address
    )
    
    return jsonify({'commands': commands}), 200


@app.route('/api/client/commands/<int:command_id>/complete', methods=['POST'])
@require_auth
def complete_command(command_id):
    """
    Client đánh dấu lệnh đã hoàn thành
    """
    db.complete_command(command_id)
    
    # Ghi audit log
    db.log_audit(
        request.current_user['user_id'],
        None,
        'command_completed',
        {'command_id': command_id},
        get_client_ip()
    )
    
    return jsonify({'message': 'Command marked as completed'}), 200


@app.route('/api/client/monitoring-status', methods=['GET', 'POST'])
@require_auth
def monitoring_status():
    """
    GET: Client Python kiểm tra trạng thái giám sát
    POST: Android app báo trạng thái giám sát (start/stop)
    """
    device_id = request.args.get('device_id') or (request.get_json() or {}).get('device_id')
    
    if not device_id:
        return jsonify({'error': 'device_id required'}), 400
    
    # Kiểm tra consent
    if not db.has_device_consent(device_id):
        return jsonify({
            'error': 'Device consent required',
            'code': 'CONSENT_REQUIRED'
        }), 403
    
    if request.method == 'GET':
        # GET: Trả về trạng thái hiện tại
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT is_monitoring FROM devices WHERE device_id = ?', (device_id,))
        row = cursor.fetchone()
        conn.close()
        
        is_monitoring = 0
        if row and row['is_monitoring'] is not None:
            is_monitoring = row['is_monitoring']
        
        return jsonify({
            'device_id': device_id,
            'is_monitoring': bool(is_monitoring)
        }), 200
    
    else:  # POST
        # POST: Cập nhật trạng thái giám sát từ Android app
        data = request.get_json()
        is_monitoring = data.get('is_monitoring', False)  # True = đang giám sát, False = đã dừng
        
        # Cập nhật trạng thái giám sát
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE devices SET is_monitoring = ? WHERE device_id = ?
        ''', (1 if is_monitoring else 0, device_id))
        
        # Nếu bắt đầu giám sát, cập nhật last_seen
        if is_monitoring:
            cursor.execute('''
                UPDATE devices SET last_seen = ? WHERE device_id = ?
            ''', (datetime.now().isoformat(), device_id))
        
        conn.commit()
        conn.close()
        
        # Ghi audit log
        db.log_audit(
            request.current_user['user_id'],
            device_id,
            'monitoring_status_changed',
            {'is_monitoring': is_monitoring},
            get_client_ip()
        )
        
        status_text = "bắt đầu" if is_monitoring else "dừng"
        print(f"[MONITORING] Device {device_id} đã {status_text} giám sát")
        
        return jsonify({
            'message': f'Monitoring status updated: {"started" if is_monitoring else "stopped"}',
            'is_monitoring': is_monitoring
        }), 200


@app.route('/api/client/data', methods=['POST'])
@require_auth
def receive_client_data():
    """
    Nhận dữ liệu đã mã hóa từ client
    Giải mã và lưu vào database
    BẮT BUỘC phải có consent trước khi nhận dữ liệu
    """
    data = request.get_json()
    encrypted_data = data.get('encrypted_data')
    device_id = data.get('device_id')
    
    if not encrypted_data or not device_id:
        return jsonify({'error': 'encrypted_data and device_id required'}), 400
    
    # ============================================
    # KIỂM TRA CONSENT - ĐIỀU KIỆN BẮT BUỘC
    # ============================================
    if not db.has_device_consent(device_id):
        # Ghi audit log: từ chối vì chưa có consent
        db.log_audit(
            request.current_user['user_id'],
            device_id,
            'data_received_denied_no_consent',
            {'reason': 'Device has no consent'},
            get_client_ip()
        )
        print(f"[SECURITY] Data receive denied for device {device_id}: No consent")
        return jsonify({
            'error': 'Device consent required. Please provide consent before sending data.',
            'code': 'CONSENT_REQUIRED'
        }), 403  # Forbidden
    
    # Lấy encryption key cho device
    # Lưu ý: Trong thực tế, cần lưu key trong DB hoặc key management system
    encryption_key = encryption_manager.get_device_key(device_id)
    
    # Debug: kiểm tra key
    print(f"[DEBUG] Getting encryption key for device: {device_id}")
    print(f"[DEBUG] Key exists: {encryption_key is not None}")
    print(f"[DEBUG] Stored device keys: {list(encryption_manager.device_keys.keys())}")
    
    if not encryption_key:
        # Thử tạo key từ password mặc định (chỉ cho demo - KHÔNG AN TOÀN)
        # Trong production, cần lưu key trong DB
        print(f"[DEBUG] Key not found, trying to recreate from default password...")
        # Dùng password mặc định để tạo key (chỉ cho demo)
        # Lưu ý: Trong thực tế, cần lưu key riêng cho mỗi device
        try:
            encryption_key = encryption_manager.get_device_key(device_id, 'admin123')
            if encryption_key:
                encryption_manager.set_device_key(device_id, encryption_key)
                print(f"[DEBUG] Recreated encryption key for device: {device_id}")
            else:
                return jsonify({
                    'error': 'Encryption key not found for device. Please login again.',
                    'hint': 'The encryption key was lost (possibly due to server restart). Client needs to re-authenticate.'
                }), 400
        except Exception as e:
            print(f"[DEBUG] Failed to recreate key: {e}")
            return jsonify({
                'error': 'Encryption key not found for device. Please login again.',
                'hint': 'The encryption key was lost (possibly due to server restart). Client needs to re-authenticate.'
            }), 400
    
    try:
        # Giải mã dữ liệu
        decrypted_data = encryption_manager.decrypt_data(encrypted_data, encryption_key)
        payload = json.loads(decrypted_data)
        
        # Kiểm tra nonce để chống replay attack
        nonce = payload.get('nonce')
        timestamp = payload.get('timestamp')
        
        if not encryption_manager.verify_nonce(device_id, nonce, timestamp, used_nonces):
            return jsonify({'error': 'Invalid or replayed request'}), 400
        
        # Lấy thông tin từ payload
        data_type = payload.get('data_type')
        data_content = payload.get('data')
        
        # Xử lý dữ liệu theo loại
        file_path = None
        
        if data_type == 'geofence_alert':
            # Xử lý geofence alert
            alert_data = data_content if isinstance(data_content, dict) else json.loads(data_content) if isinstance(data_content, str) else data_content
            geofence_id = alert_data.get('geofence_id')
            alert_type = alert_data.get('alert_type')  # 'enter' hoặc 'exit'
            device_lat = alert_data.get('latitude')
            device_lon = alert_data.get('longitude')
            distance = alert_data.get('distance')
            
            if geofence_id and alert_type and device_lat and device_lon:
                # Lưu alert vào database
                db.save_geofence_alert(geofence_id, device_id, alert_type, device_lat, device_lon, distance)
                
                # Ghi audit log
                db.log_audit(
                    request.current_user['user_id'],
                    device_id,
                    'geofence_alert',
                    {
                        'geofence_id': geofence_id,
                        'alert_type': alert_type,
                        'latitude': device_lat,
                        'longitude': device_lon,
                        'distance': distance
                    },
                    get_client_ip()
                )
                
                print(f"[GEOFENCE] Device {device_id} {alert_type} geofence {geofence_id} at ({device_lat}, {device_lon}), distance: {distance}m")
            
            return jsonify({'message': 'Geofence alert received'}), 200
        
        if data_type == 'screenshot':
            # Lưu ảnh screenshot
            screenshot_bytes = base64.b64decode(data_content)
            filename = f"{device_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            file_path = os.path.join(SCREENSHOTS_FOLDER_ABS, filename)
            with open(file_path, 'wb') as f:
                f.write(screenshot_bytes)
            data_content = {'filename': filename, 'size': len(screenshot_bytes)}
        
        elif data_type == 'camera':
            # Lưu ảnh camera
            camera_bytes = base64.b64decode(data_content)
            filename = f"{device_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            file_path = os.path.join(CAMERA_FOLDER_ABS, filename)
            with open(file_path, 'wb') as f:
                f.write(camera_bytes)
            data_content = {'filename': filename, 'size': len(camera_bytes)}
        
        # Lưu vào database
        db.save_monitoring_data(device_id, data_type, data_content, file_path)
        
        # Ghi audit log
        db.log_audit(
            request.current_user['user_id'],
            device_id,
            'data_received',
            {'data_type': data_type},
            get_client_ip()
        )
        
        return jsonify({'message': 'Data received and saved successfully'}), 200
        
    except ValueError as e:
        return jsonify({'error': f'Decryption failed: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Error processing data: {str(e)}'}), 500


@app.route('/api/admin/devices', methods=['GET'])
@require_auth
@require_role('admin')
def list_devices():
    """
    Admin: Liệt kê tất cả thiết bị
    """
    # Lấy từ database
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM devices ORDER BY last_seen DESC')
    devices = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    # Thêm trạng thái online/offline cho mỗi device
    for device in devices:
        device['status'] = db.get_device_status(device['device_id'])
        # Đếm số lệnh pending
        pending_commands = db.get_pending_commands(device['device_id'])
        device['pending_commands_count'] = len(pending_commands)
        
        # Thêm anomaly stats
        try:
            device_id = device['device_id']
            identifier = f"device:{device_id}"
            anomaly_stats = anomaly_detector.get_stats(identifier)
            device['anomaly_stats'] = {
                'request_count_1min': anomaly_stats.get('request_count_1min', 0),
                'is_blocked': anomaly_stats.get('is_blocked', False),
                'blocked_until': anomaly_stats.get('blocked_until')
            }
        except NameError:
            # Fallback nếu anomaly_detector chưa được import
            device['anomaly_stats'] = {
                'request_count_1min': 0,
                'is_blocked': False,
                'blocked_until': None
            }
    
    return jsonify({'devices': devices}), 200


@app.route('/api/admin/commands', methods=['POST'])
@require_auth
@require_role('admin')
def issue_command():
    """
    Admin: Gửi lệnh đến thiết bị
    Lệnh sẽ được queue nếu device offline
    """
    data = request.get_json()
    device_id = data.get('device_id')
    command = data.get('command')
    
    if not device_id or not command:
        return jsonify({'error': 'device_id and command required'}), 400
    
    # Kiểm tra lệnh hợp lệ
    valid_commands = ['check_internet', 'screenshot', 'camera', 'location']
    if command not in valid_commands:
        return jsonify({'error': f'Invalid command. Valid: {valid_commands}'}), 400
    
    # Kiểm tra device có tồn tại không
    device_status = db.get_device_status(device_id)
    
    # Tạo lệnh (sẽ được queue nếu device offline)
    command_id = db.create_command(device_id, command, request.current_user['user_id'])
    
    # Ghi audit log
    db.log_audit(
        request.current_user['user_id'],
        device_id,
        'command_issued',
        {'command': command, 'command_id': command_id, 'device_status': device_status},
        get_client_ip()
    )
    
    message = 'Command issued successfully'
    if device_status == 'offline':
        message += '. Device is offline, command will be executed when device comes online.'
    
    return jsonify({
        'message': message,
        'command_id': command_id,
        'device_status': device_status
    }), 201


@app.route('/api/admin/monitoring-data', methods=['GET'])
@require_auth
@require_role('admin')
def get_monitoring_data():
    """
    Admin: Xem dữ liệu giám sát
    """
    device_id = request.args.get('device_id')
    data_type = request.args.get('data_type')
    limit = int(request.args.get('limit', 50))
    
    data = db.get_monitoring_data(device_id, data_type, limit)
    
    return jsonify({'data': data}), 200


@app.route('/api/admin/audit-logs', methods=['GET'])
@require_auth
@require_role('admin')
def get_audit_logs():
    """
    Admin: Xem audit logs
    """
    user_id = request.args.get('user_id', type=int)
    device_id = request.args.get('device_id')
    limit = int(request.args.get('limit', 100))
    
    logs = db.get_audit_logs(limit, user_id, device_id)
    
    # Parse details JSON
    for log in logs:
        if log.get('details'):
            try:
                log['details'] = json.loads(log['details'])
            except:
                pass
    
    return jsonify({'logs': logs}), 200


@app.route('/api/admin/geofences', methods=['POST'])
@require_auth
@require_role('admin')
def create_geofence():
    """
    Admin: Tạo geofence mới
    Body: {name, latitude, longitude, radius}
    """
    data = request.get_json()
    name = data.get('name')
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    radius = data.get('radius')  # Bán kính tính bằng mét
    
    if not all([name, latitude, longitude, radius]):
        return jsonify({'error': 'name, latitude, longitude, and radius are required'}), 400
    
    if not isinstance(radius, (int, float)) or radius <= 0:
        return jsonify({'error': 'radius must be a positive number'}), 400
    
    # Tạo geofence
    geofence_id = db.create_geofence(name, latitude, longitude, radius, request.current_user['user_id'])
    
    # Ghi audit log
    db.log_audit(
        request.current_user['user_id'],
        None,
        'geofence_created',
        {'geofence_id': geofence_id, 'name': name, 'latitude': latitude, 'longitude': longitude, 'radius': radius},
        get_client_ip()
    )
    
    return jsonify({
        'message': 'Geofence created successfully',
        'geofence_id': geofence_id
    }), 201


@app.route('/api/admin/geofences', methods=['GET'])
@require_auth
@require_role('admin')
def list_geofences():
    """
    Admin: Lấy danh sách tất cả geofences
    """
    active_only = request.args.get('active_only', 'true').lower() == 'true'
    geofences = db.get_all_geofences(active_only=active_only)
    
    return jsonify({'geofences': geofences}), 200


@app.route('/api/admin/geofences/<int:geofence_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_geofence(geofence_id):
    """
    Admin: Xóa geofence
    """
    if db.delete_geofence(geofence_id):
        # Ghi audit log
        db.log_audit(
            request.current_user['user_id'],
            None,
            'geofence_deleted',
            {'geofence_id': geofence_id},
            get_client_ip()
        )
        return jsonify({'message': 'Geofence deleted successfully'}), 200
    else:
        return jsonify({'error': 'Geofence not found'}), 404


@app.route('/api/admin/geofence-alerts', methods=['GET'])
@require_auth
@require_role('admin')
def get_geofence_alerts():
    """
    Admin: Lấy geofence alerts
    """
    limit = int(request.args.get('limit', 50))
    device_id = request.args.get('device_id')
    
    alerts = db.get_geofence_alerts(limit=limit, device_id=device_id)
    
    return jsonify({'alerts': alerts}), 200


@app.route('/api/admin/files/<path:filename>', methods=['GET'])
@require_auth
@require_role('admin')
def get_file(filename):
    """
    Admin: Tải file (screenshot, camera image)
    """
    # Normalize filename (remove path if included)
    filename = os.path.basename(filename)
    
    # Kiểm tra file có trong thư mục uploads không
    file_path = None
    for folder in [SCREENSHOTS_FOLDER_ABS, CAMERA_FOLDER_ABS]:
        potential_path = os.path.join(folder, filename)
        if os.path.exists(potential_path):
            file_path = potential_path
            break
    
    if not file_path:
        # Debug: list files in folders
        print(f"[DEBUG] File not found: {filename}")
        print(f"[DEBUG] Screenshots folder: {SCREENSHOTS_FOLDER_ABS}")
        print(f"[DEBUG] Camera folder: {CAMERA_FOLDER_ABS}")
        if os.path.exists(SCREENSHOTS_FOLDER_ABS):
            print(f"[DEBUG] Files in screenshots: {os.listdir(SCREENSHOTS_FOLDER_ABS)}")
        if os.path.exists(CAMERA_FOLDER_ABS):
            print(f"[DEBUG] Files in camera: {os.listdir(CAMERA_FOLDER_ABS)}")
        return jsonify({'error': 'File not found'}), 404
    
    # Ghi audit log
    db.log_audit(
        request.current_user['user_id'],
        None,
        'file_access',
        {'filename': filename},
        get_client_ip()
    )
    
    return send_file(file_path)


if __name__ == '__main__':
    # Tạo admin user mặc định nếu chưa có
    admin_user = db.get_user('admin')
    if not admin_user:
        password_hash = hash_password('admin123')
        db.create_user('admin', password_hash, 'admin')
        print("[*] Đã tạo admin user: admin/admin123")
    
    print(f"[*] Server đang chạy tại http://localhost:5000")
    print(f"[*] API Documentation:")
    print(f"    - POST /api/auth/register - Đăng ký user")
    print(f"    - POST /api/auth/login - Đăng nhập")
    print(f"    - GET  /api/client/commands?device_id=xxx - Client lấy lệnh")
    print(f"    - POST /api/client/data - Client gửi dữ liệu")
    print(f"    - POST /api/admin/commands - Admin gửi lệnh")
    print(f"    - GET  /api/admin/monitoring-data - Admin xem dữ liệu")
    print(f"    - GET  /api/admin/audit-logs - Admin xem logs")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
