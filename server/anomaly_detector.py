"""
Anomaly Detection Module
Phát hiện hành vi bất thường: rate limiting, brute force, suspicious activity
"""
from datetime import datetime, timedelta
from collections import defaultdict
import threading

class AnomalyDetector:
    """
    Phát hiện hành vi bất thường trong hệ thống
    """
    
    def __init__(self):
        # Lưu trữ request history: {identifier: [timestamps]}
        self.request_history = defaultdict(list)
        # Lưu trữ failed login attempts: {ip: [timestamps]}
        self.failed_logins = defaultdict(list)
        # Blocked IPs/Devices: {identifier: block_until}
        self.blocked = {}
        # Lock để thread-safe
        self.lock = threading.Lock()
        
        # Cấu hình thresholds
        self.MAX_REQUESTS_PER_MINUTE = 10  # 10 requests/phút
        self.MAX_FAILED_LOGINS = 5  # 5 lần login thất bại
        self.BLOCK_DURATION_MINUTES = 15  # Block 15 phút nếu vượt ngưỡng
        
    def _clean_old_entries(self, timestamps, window_minutes=1):
        """Xóa các entry cũ hơn window"""
        cutoff = datetime.now() - timedelta(minutes=window_minutes)
        return [ts for ts in timestamps if ts > cutoff]
    
    def _get_identifier(self, ip_address, device_id=None):
        """Tạo identifier duy nhất cho tracking"""
        if device_id:
            return f"device:{device_id}"
        return f"ip:{ip_address}"
    
    def check_rate_limit(self, ip_address, device_id=None, endpoint=None, max_requests_per_minute=None):
        """
        Kiểm tra rate limit cho request
        Args:
            ip_address: IP address của client
            device_id: Device ID (optional)
            endpoint: Endpoint đang được gọi (optional)
            max_requests_per_minute: Override rate limit cho endpoint cụ thể (optional)
        Returns: (allowed: bool, warning: bool, message: str)
        """
        with self.lock:
            identifier = self._get_identifier(ip_address, device_id)
            
            # Sử dụng rate limit tùy chỉnh nếu có, nếu không thì dùng mặc định
            rate_limit = max_requests_per_minute if max_requests_per_minute is not None else self.MAX_REQUESTS_PER_MINUTE
            
            # Kiểm tra xem có bị block không
            if identifier in self.blocked:
                block_until = self.blocked[identifier]
                if datetime.now() < block_until:
                    remaining = (block_until - datetime.now()).total_seconds()
                    return False, True, f"Blocked due to suspicious activity. Retry after {int(remaining/60)} minutes."
                else:
                    # Hết thời gian block, xóa
                    del self.blocked[identifier]
            
            # Lấy lịch sử request trong 1 phút gần nhất
            now = datetime.now()
            self.request_history[identifier] = self._clean_old_entries(
                self.request_history[identifier], 
                window_minutes=1
            )
            
            # Thêm request hiện tại
            self.request_history[identifier].append(now)
            
            # Đếm số request trong 1 phút
            request_count = len(self.request_history[identifier])
            
            # Kiểm tra ngưỡng (sử dụng rate_limit đã được set)
            if request_count > rate_limit:
                # Block identifier này
                block_until = now + timedelta(minutes=self.BLOCK_DURATION_MINUTES)
                self.blocked[identifier] = block_until
                
                # Ghi log cảnh báo
                warning_msg = (
                    f"[SECURITY ALERT] Rate limit exceeded: {identifier} "
                    f"made {request_count} requests in 1 minute. "
                    f"Blocked until {block_until.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                print(warning_msg)
                
                # Log vào file nếu cần
                self._log_anomaly(identifier, 'rate_limit_exceeded', {
                    'request_count': request_count,
                    'endpoint': endpoint,
                    'blocked_until': block_until.isoformat()
                })
                
                return False, True, f"Rate limit exceeded ({request_count} requests/min, limit: {rate_limit}). Blocked for {self.BLOCK_DURATION_MINUTES} minutes."
            
            # Cảnh báo nếu gần ngưỡng
            if request_count >= rate_limit * 0.8:  # 80% ngưỡng
                warning_msg = (
                    f"[WARNING] High request rate: {identifier} "
                    f"made {request_count} requests in 1 minute"
                )
                print(warning_msg)
                return True, True, f"Warning: High request rate ({request_count} requests/min)"
            
            return True, False, "OK"
    
    def record_failed_login(self, ip_address, username=None):
        """
        Ghi nhận login thất bại
        Returns: (should_block: bool, message: str)
        """
        with self.lock:
            identifier = f"ip:{ip_address}"
            now = datetime.now()
            
            # Làm sạch các failed login cũ hơn 15 phút
            self.failed_logins[identifier] = self._clean_old_entries(
                self.failed_logins[identifier],
                window_minutes=15
            )
            
            # Thêm failed login hiện tại
            self.failed_logins[identifier].append(now)
            
            # Đếm số lần failed trong 15 phút
            failed_count = len(self.failed_logins[identifier])
            
            # Kiểm tra ngưỡng
            if failed_count >= self.MAX_FAILED_LOGINS:
                # Block IP này
                block_until = now + timedelta(minutes=self.BLOCK_DURATION_MINUTES)
                self.blocked[identifier] = block_until
                
                # Ghi log cảnh báo
                warning_msg = (
                    f"[SECURITY ALERT] Brute force detected: {identifier} "
                    f"failed login {failed_count} times. "
                    f"Blocked until {block_until.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                print(warning_msg)
                
                # Log vào file
                self._log_anomaly(identifier, 'brute_force_attack', {
                    'failed_count': failed_count,
                    'username': username,
                    'blocked_until': block_until.isoformat()
                })
                
                return True, f"Too many failed login attempts ({failed_count}). Blocked for {self.BLOCK_DURATION_MINUTES} minutes."
            
            # Cảnh báo nếu gần ngưỡng
            if failed_count >= self.MAX_FAILED_LOGINS * 0.6:  # 60% ngưỡng
                warning_msg = (
                    f"[WARNING] Multiple failed logins: {identifier} "
                    f"failed {failed_count} times"
                )
                print(warning_msg)
            
            return False, f"Failed login recorded ({failed_count}/{self.MAX_FAILED_LOGINS})"
    
    def reset_failed_logins(self, ip_address):
        """Reset failed login counter khi login thành công"""
        with self.lock:
            identifier = f"ip:{ip_address}"
            if identifier in self.failed_logins:
                del self.failed_logins[identifier]
    
    def _log_anomaly(self, identifier, anomaly_type, details):
        """
        Ghi log anomaly vào file (nếu cần)
        """
        try:
            import os
            log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
            os.makedirs(log_dir, exist_ok=True)
            
            log_file = os.path.join(log_dir, 'anomaly.log')
            with open(log_file, 'a', encoding='utf-8') as f:
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'identifier': identifier,
                    'type': anomaly_type,
                    'details': details
                }
                f.write(f"{log_entry}\n")
        except Exception as e:
            print(f"[ERROR] Failed to write anomaly log: {e}")
    
    def get_stats(self, identifier=None):
        """Lấy thống kê cho identifier hoặc tất cả"""
        with self.lock:
            if identifier:
                return {
                    'request_count_1min': len(self._clean_old_entries(
                        self.request_history.get(identifier, []), 1
                    )),
                    'failed_logins_15min': len(self._clean_old_entries(
                        self.failed_logins.get(identifier, []), 15
                    )),
                    'is_blocked': identifier in self.blocked,
                    'blocked_until': self.blocked.get(identifier).isoformat() if identifier in self.blocked else None
                }
            else:
                return {
                    'total_tracked': len(self.request_history),
                    'total_blocked': len(self.blocked),
                    'total_failed_login_ips': len(self.failed_logins)
                }

# Global instance
anomaly_detector = AnomalyDetector()
