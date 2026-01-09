"""
Consent Manager - Quản lý sự đồng ý của người dùng
Tuân thủ nguyên tắc Privacy by Design - User phải đồng ý rõ ràng trước khi thu thập dữ liệu
"""
import os
import json
from datetime import datetime


class ConsentManager:
    """
    Quản lý consent của người dùng
    Lưu trữ consent vào file JSON để đảm bảo tính bền vững
    """
    
    def __init__(self, consent_file='consent.json'):
        """
        Khởi tạo ConsentManager
        Args:
            consent_file: Đường dẫn file lưu consent (mặc định: consent.json trong thư mục client)
        """
        # Lưu file consent trong thư mục client
        self.consent_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), consent_file)
    
    def has_consent(self, device_id):
        """
        Kiểm tra xem device đã có consent chưa
        Args:
            device_id: ID của thiết bị
        Returns:
            bool: True nếu đã có consent, False nếu chưa
        """
        if not os.path.exists(self.consent_file):
            return False
        
        try:
            with open(self.consent_file, 'r', encoding='utf-8') as f:
                consent_data = json.load(f)
            
            # Kiểm tra device_id và consent status
            if consent_data.get('device_id') == device_id:
                return consent_data.get('consent', False)
            return False
        except Exception as e:
            print(f"[!] Lỗi đọc consent file: {e}")
            return False
    
    def save_consent(self, device_id, consent=True):
        """
        Lưu consent vào file
        Args:
            device_id: ID của thiết bị
            consent: Trạng thái consent (True/False)
        Returns:
            bool: True nếu lưu thành công
        """
        try:
            consent_data = {
                'device_id': device_id,
                'consent': consent,
                'timestamp': datetime.now().isoformat(),
                'consent_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            with open(self.consent_file, 'w', encoding='utf-8') as f:
                json.dump(consent_data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"[!] Lỗi lưu consent file: {e}")
            return False
    
    def get_consent_info(self, device_id):
        """
        Lấy thông tin consent của device
        Args:
            device_id: ID của thiết bị
        Returns:
            dict: Thông tin consent hoặc None nếu chưa có
        """
        if not os.path.exists(self.consent_file):
            return None
        
        try:
            with open(self.consent_file, 'r', encoding='utf-8') as f:
                consent_data = json.load(f)
            
            if consent_data.get('device_id') == device_id:
                return consent_data
            return None
        except Exception as e:
            print(f"[!] Lỗi đọc consent file: {e}")
            return None
    
    def request_consent(self, device_id):
        """
        Yêu cầu người dùng đồng ý (chỉ gọi khi chưa có consent)
        Hiển thị thông báo rõ ràng về dữ liệu sẽ thu thập
        Args:
            device_id: ID của thiết bị
        Returns:
            bool: True nếu user đồng ý, False nếu không đồng ý
        """
        print("\n" + "="*70)
        print("🔒 YÊU CẦU ĐỒNG Ý - PRIVACY CONSENT")
        print("="*70)
        print("\nỨng dụng giám sát thiết bị cần sự đồng ý của bạn để hoạt động.")
        print("\n📋 DỮ LIỆU SẼ ĐƯỢC THU THẬP:")
        print("   • Trạng thái kết nối Internet")
        print("   • Ảnh chụp màn hình (khi có lệnh từ server)")
        print("   • Ảnh từ camera (khi có lệnh từ server)")
        print("   • Vị trí địa lý (latitude, longitude)")
        print("\n🎯 MỤC ĐÍCH:")
        print("   • Giám sát an toàn thông tin")
        print("   • Phát hiện rủi ro bảo mật")
        print("   • Bảo vệ thiết bị khỏi các mối đe dọa")
        print("\n⚠️  LƯU Ý:")
        print("   • Dữ liệu được mã hóa AES-256 trước khi gửi")
        print("   • Chỉ gửi dữ liệu khi có lệnh hợp lệ từ server")
        print("   • Bạn có thể dừng ứng dụng bất cứ lúc nào")
        print("\n" + "="*70)
        
        while True:
            response = input("\nBạn có đồng ý cho phép ứng dụng thu thập dữ liệu? (yes/no): ").strip().lower()
            
            if response in ['yes', 'y', 'có', 'co']:
                # Lưu consent
                if self.save_consent(device_id, True):
                    print("\n[✓] Đã lưu sự đồng ý của bạn.")
                    print("[✓] Ứng dụng sẽ bắt đầu hoạt động.\n")
                    return True
                else:
                    print("\n[✗] Lỗi khi lưu consent. Vui lòng thử lại.\n")
                    return False
            
            elif response in ['no', 'n', 'không', 'khong']:
                print("\n[✗] Bạn đã từ chối đồng ý.")
                print("[✗] Ứng dụng sẽ không hoạt động và sẽ thoát.\n")
                return False
            
            else:
                print("[!] Vui lòng nhập 'yes' hoặc 'no'")
    
    def check_and_request_consent(self, device_id):
        """
        Kiểm tra consent, nếu chưa có thì yêu cầu
        Args:
            device_id: ID của thiết bị
        Returns:
            bool: True nếu có consent (hoặc đã được cấp), False nếu không
        """
        # Kiểm tra xem đã có consent chưa
        if self.has_consent(device_id):
            consent_info = self.get_consent_info(device_id)
            if consent_info:
                print(f"\n[✓] Đã có sự đồng ý từ trước (ngày: {consent_info.get('consent_date', 'N/A')})")
                print("[✓] Ứng dụng sẽ tiếp tục hoạt động.\n")
                return True
        
        # Chưa có consent, yêu cầu người dùng
        return self.request_consent(device_id)
