import frappe
import random
from datetime import datetime, timedelta

class VirtualZKTecoDevice:
    """Virtual ZKTeco device for testing"""
    
    def __init__(self, device_name):
        self.device_name = device_name
        self.users = self._get_mapped_users()
    
    def _get_mapped_users(self):
        """Get users mapped to this device"""
        device = frappe.get_doc("ZKTeco Device", self.device_name)
        return [mapping.zkteco_user_id for mapping in device.employee_mapping]
    
    def generate_sample_attendance(self, days=7):
        """Generate sample attendance data for testing"""
        records = []
        
        for user_id in self.users:
            for day in range(days):
                date = datetime.now() - timedelta(days=day)
                
                # Morning check-in (8:00-9:30 AM)
                checkin_time = date.replace(
                    hour=random.randint(8, 9),
                    minute=random.randint(0, 30),
                    second=random.randint(0, 59)
                )
                
                records.append({
                    'user_id': user_id,
                    'timestamp': checkin_time,
                    'verify_type': 1,
                    'in_out_mode': 0,  # Check In
                    'work_code': 0
                })
                
                # Evening check-out (5:00-7:00 PM)
                checkout_time = date.replace(
                    hour=random.randint(17, 19),
                    minute=random.randint(0, 59),
                    second=random.randint(0, 59)
                )
                
                records.append({
                    'user_id': user_id,
                    'timestamp': checkout_time,
                    'verify_type': 1,
                    'in_out_mode': 1,  # Check Out
                    'work_code': 0
                })
        
        return records
    
    def generate_realtime_attendance(self):
        """Generate real-time attendance for current time"""
        if not self.users:
            return []
        
        user_id = random.choice(self.users)
        now = datetime.now()
        
        return [{
            'user_id': user_id,
            'timestamp': now,
            'verify_type': 1,
            'in_out_mode': random.choice([0, 1]),  # Random In/Out
            'work_code': 0
        }]