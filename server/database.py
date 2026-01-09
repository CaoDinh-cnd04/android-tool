"""
Database models và utilities
Sử dụng SQLite cho demo (có thể nâng cấp lên PostgreSQL/MySQL)
"""
import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH


class Database:
    """Quản lý kết nối database"""
    
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Lấy connection đến database"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Khởi tạo database và các bảng"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Bảng users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL,
                last_login TEXT
            )
        ''')
        
        # Bảng devices
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT UNIQUE NOT NULL,
                user_id INTEGER,
                registered_at TEXT NOT NULL,
                last_seen TEXT,
                status TEXT DEFAULT 'active',
                has_consent INTEGER DEFAULT 0,
                consent_timestamp TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Thêm cột consent nếu bảng đã tồn tại (migration)
        try:
            cursor.execute('ALTER TABLE devices ADD COLUMN has_consent INTEGER DEFAULT 0')
        except sqlite3.OperationalError:
            pass  # Cột đã tồn tại
        
        try:
            cursor.execute('ALTER TABLE devices ADD COLUMN consent_timestamp TEXT')
        except sqlite3.OperationalError:
            pass  # Cột đã tồn tại
        
        # Thêm cột is_monitoring để theo dõi trạng thái giám sát từ Android app
        try:
            cursor.execute('ALTER TABLE devices ADD COLUMN is_monitoring INTEGER DEFAULT 0')
        except sqlite3.OperationalError:
            pass  # Cột đã tồn tại
        
        # Bảng commands
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                command TEXT NOT NULL,
                issued_by INTEGER,
                issued_at TEXT NOT NULL,
                completed_at TEXT,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (issued_by) REFERENCES users(id)
            )
        ''')
        
        # Bảng audit_logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                device_id TEXT,
                action TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Bảng geofences (Hàng rào địa lý)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS geofences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                radius REAL NOT NULL,
                created_by INTEGER,
                created_at TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        ''')
        
        # Bảng geofence_alerts (Cảnh báo geofence)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS geofence_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                geofence_id INTEGER NOT NULL,
                device_id TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                distance REAL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (geofence_id) REFERENCES geofences(id)
            )
        ''')
        
        # Bảng monitoring_data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS monitoring_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                data_type TEXT NOT NULL,
                data_content TEXT,
                received_at TEXT NOT NULL,
                file_path TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_user(self, username, password_hash, role='user'):
        """Tạo user mới"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (username, password_hash, role, created_at)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, role, datetime.now().isoformat()))
            conn.commit()
            user_id = cursor.lastrowid
            return user_id
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_user(self, username):
        """Lấy thông tin user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def update_last_login(self, username):
        """Cập nhật thời gian đăng nhập cuối"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users SET last_login = ? WHERE username = ?
        ''', (datetime.now().isoformat(), username))
        conn.commit()
        conn.close()
    
    def register_device(self, device_id, user_id, has_consent=False, consent_timestamp=None):
        """
        Đăng ký thiết bị với thông tin consent
        Args:
            device_id: ID của thiết bị
            user_id: ID của user sở hữu
            has_consent: Trạng thái consent (True/False)
            consent_timestamp: Timestamp của consent (ISO format)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO devices (device_id, user_id, registered_at, last_seen, has_consent, consent_timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (device_id, user_id, datetime.now().isoformat(), datetime.now().isoformat(), 
                  1 if has_consent else 0, consent_timestamp))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # Device đã tồn tại, cập nhật last_seen và consent
            cursor.execute('''
                UPDATE devices SET last_seen = ?, user_id = ?, has_consent = ?, consent_timestamp = ? 
                WHERE device_id = ?
            ''', (datetime.now().isoformat(), user_id, 1 if has_consent else 0, consent_timestamp, device_id))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def has_device_consent(self, device_id):
        """
        Kiểm tra device có consent không
        Args:
            device_id: ID của thiết bị
        Returns:
            bool: True nếu có consent, False nếu không
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT has_consent FROM devices WHERE device_id = ?', (device_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return bool(result['has_consent'])
        return False
    
    def get_device_consent_info(self, device_id):
        """
        Lấy thông tin consent của device
        Args:
            device_id: ID của thiết bị
        Returns:
            dict: Thông tin consent hoặc None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT has_consent, consent_timestamp FROM devices WHERE device_id = ?', (device_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'has_consent': bool(result['has_consent']),
                'consent_timestamp': result['consent_timestamp']
            }
        return None
    
    def create_command(self, device_id, command, issued_by):
        """Tạo lệnh cho thiết bị"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO commands (device_id, command, issued_by, issued_at, status)
            VALUES (?, ?, ?, ?, 'pending')
        ''', (device_id, command, issued_by, datetime.now().isoformat()))
        conn.commit()
        command_id = cursor.lastrowid
        conn.close()
        return command_id
    
    def get_pending_commands(self, device_id, limit=10):
        """Lấy các lệnh pending cho thiết bị"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM commands 
            WHERE device_id = ? AND status = 'pending'
            ORDER BY issued_at ASC
            LIMIT ?
        ''', (device_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_device_status(self, device_id):
        """
        Lấy trạng thái thiết bị (online/offline) dựa trên last_seen VÀ is_monitoring
        Chỉ hiển thị online nếu:
        1. is_monitoring = True (Android app đang giám sát)
        2. last_seen trong vòng 2 phút
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT last_seen, is_monitoring FROM devices WHERE device_id = ?', (device_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return 'unknown'
        
        # Kiểm tra is_monitoring trước
        is_monitoring = row['is_monitoring'] if row['is_monitoring'] is not None else 0
        if not is_monitoring:
            # Nếu Android app không giám sát, coi là offline
            return 'offline'
        
        last_seen_str = row['last_seen']
        if not last_seen_str:
            return 'offline'
        
        try:
            from datetime import datetime, timedelta
            last_seen = datetime.fromisoformat(last_seen_str)
            now = datetime.now()
            # Nếu last_seen cách đây hơn 2 phút, coi là offline
            if (now - last_seen) > timedelta(minutes=2):
                return 'offline'
            else:
                return 'online'
        except:
            return 'unknown'
    
    def complete_command(self, command_id):
        """Đánh dấu lệnh đã hoàn thành"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE commands 
            SET status = 'completed', completed_at = ?
            WHERE id = ?
        ''', (datetime.now().isoformat(), command_id))
        conn.commit()
        conn.close()
    
    def log_audit(self, user_id, device_id, action, details, ip_address):
        """Ghi audit log"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO audit_logs (user_id, device_id, action, details, ip_address, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, device_id, action, json.dumps(details) if details else None, 
              ip_address, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def save_monitoring_data(self, device_id, data_type, data_content, file_path=None):
        """Lưu dữ liệu giám sát"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO monitoring_data (device_id, data_type, data_content, received_at, file_path)
            VALUES (?, ?, ?, ?, ?)
        ''', (device_id, data_type, json.dumps(data_content) if isinstance(data_content, dict) else data_content,
              datetime.now().isoformat(), file_path))
        conn.commit()
        data_id = cursor.lastrowid
        conn.close()
        return data_id
    
    def get_audit_logs(self, limit=100, user_id=None, device_id=None):
        """Lấy audit logs với thông tin user (username)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Join với users table để lấy username
        query = '''
            SELECT 
                al.*,
                u.username
            FROM audit_logs al
            LEFT JOIN users u ON al.user_id = u.id
            WHERE 1=1
        '''
        params = []
        
        if user_id:
            query += ' AND al.user_id = ?'
            params.append(user_id)
        
        if device_id:
            query += ' AND al.device_id = ?'
            params.append(device_id)
        
        query += ' ORDER BY al.timestamp DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_monitoring_data(self, device_id=None, data_type=None, limit=50):
        """Lấy dữ liệu giám sát"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = 'SELECT * FROM monitoring_data WHERE 1=1'
        params = []
        
        if device_id:
            query += ' AND device_id = ?'
            params.append(device_id)
        
        if data_type:
            query += ' AND data_type = ?'
            params.append(data_type)
        
        query += ' ORDER BY received_at DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def create_geofence(self, name, latitude, longitude, radius, created_by):
        """
        Tạo geofence mới
        Args:
            name: Tên geofence
            latitude: Vĩ độ
            longitude: Kinh độ
            radius: Bán kính (mét)
            created_by: User ID tạo geofence
        Returns:
            int: ID của geofence mới tạo
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO geofences (name, latitude, longitude, radius, created_by, created_at, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        ''', (name, latitude, longitude, radius, created_by, datetime.now().isoformat()))
        
        conn.commit()
        geofence_id = cursor.lastrowid
        conn.close()
        return geofence_id
    
    def get_all_geofences(self, active_only=True):
        """
        Lấy tất cả geofences
        Args:
            active_only: Chỉ lấy geofences đang active
        Returns:
            list: Danh sách geofences
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if active_only:
            cursor.execute('''
                SELECT g.*, u.username as created_by_username
                FROM geofences g
                LEFT JOIN users u ON g.created_by = u.id
                WHERE g.is_active = 1
                ORDER BY g.created_at DESC
            ''')
        else:
            cursor.execute('''
                SELECT g.*, u.username as created_by_username
                FROM geofences g
                LEFT JOIN users u ON g.created_by = u.id
                ORDER BY g.created_at DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def delete_geofence(self, geofence_id):
        """
        Xóa geofence (soft delete - set is_active = 0)
        Args:
            geofence_id: ID của geofence
        Returns:
            bool: True nếu thành công
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE geofences SET is_active = 0 WHERE id = ?
        ''', (geofence_id,))
        
        conn.commit()
        conn.close()
        return True
    
    def save_geofence_alert(self, geofence_id, device_id, alert_type, latitude, longitude, distance):
        """
        Lưu geofence alert
        Args:
            geofence_id: ID của geofence
            device_id: ID của thiết bị
            alert_type: 'enter' hoặc 'exit'
            latitude: Vĩ độ của thiết bị
            longitude: Kinh độ của thiết bị
            distance: Khoảng cách đến tâm geofence (mét)
        Returns:
            int: ID của alert mới tạo
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO geofence_alerts (geofence_id, device_id, alert_type, latitude, longitude, distance, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (geofence_id, device_id, alert_type, latitude, longitude, distance, datetime.now().isoformat()))
        
        conn.commit()
        alert_id = cursor.lastrowid
        conn.close()
        return alert_id
    
    def get_geofence_alerts(self, limit=50, device_id=None):
        """
        Lấy geofence alerts
        Args:
            limit: Số lượng alerts tối đa
            device_id: Lọc theo device_id (tùy chọn)
        Returns:
            list: Danh sách alerts
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if device_id:
            cursor.execute('''
                SELECT a.*, g.name as geofence_name, g.latitude as geofence_lat, g.longitude as geofence_lon
                FROM geofence_alerts a
                JOIN geofences g ON a.geofence_id = g.id
                WHERE a.device_id = ?
                ORDER BY a.timestamp DESC
                LIMIT ?
            ''', (device_id, limit))
        else:
            cursor.execute('''
                SELECT a.*, g.name as geofence_name, g.latitude as geofence_lat, g.longitude as geofence_lon
                FROM geofence_alerts a
                JOIN geofences g ON a.geofence_id = g.id
                ORDER BY a.timestamp DESC
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
