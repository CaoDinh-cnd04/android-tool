"""
Script de xoa device khoi database
Su dung: python delete_device.py ANDROID_EMU_001
"""
import sys
import os

# Fix encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Them thu muc goc vao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server.database import Database

def delete_device(device_id):
    """Xoa device va tat ca du lieu lien quan"""
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    print(f"[*] Dang xoa device: {device_id}")
    
    # Xoa cac ban ghi lien quan
    # 1. Xoa commands
    cursor.execute('DELETE FROM commands WHERE device_id = ?', (device_id,))
    commands_deleted = cursor.rowcount
    print(f"[*] Da xoa {commands_deleted} commands")
    
    # 2. Xoa monitoring data
    cursor.execute('DELETE FROM monitoring_data WHERE device_id = ?', (device_id,))
    data_deleted = cursor.rowcount
    print(f"[*] Da xoa {data_deleted} monitoring data")
    
    # 3. Xoa geofence alerts
    cursor.execute('DELETE FROM geofence_alerts WHERE device_id = ?', (device_id,))
    alerts_deleted = cursor.rowcount
    print(f"[*] Da xoa {alerts_deleted} geofence alerts")
    
    # 4. Xoa audit logs
    cursor.execute('DELETE FROM audit_logs WHERE device_id = ?', (device_id,))
    logs_deleted = cursor.rowcount
    print(f"[*] Da xoa {logs_deleted} audit logs")
    
    # 5. Xoa device
    cursor.execute('DELETE FROM devices WHERE device_id = ?', (device_id,))
    device_deleted = cursor.rowcount
    
    conn.commit()
    conn.close()
    
    if device_deleted > 0:
        print(f"[OK] Da xoa device {device_id} thanh cong!")
        print(f"[OK] Tong cong da xoa:")
        print(f"    - {commands_deleted} commands")
        print(f"    - {data_deleted} monitoring data")
        print(f"    - {alerts_deleted} geofence alerts")
        print(f"    - {logs_deleted} audit logs")
        print(f"    - 1 device")
    else:
        print(f"[!] Khong tim thay device {device_id} trong database")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Su dung: python delete_device.py <device_id>")
        print("Vi du: python delete_device.py ANDROID_EMU_001")
        sys.exit(1)
    
    device_id = sys.argv[1]
    delete_device(device_id)
