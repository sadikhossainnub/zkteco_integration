import frappe
from frappe import _

@frappe.whitelist()
def generate_sample_attendance(device_name, days=7):
    """Generate sample attendance for virtual testing"""
    try:
        device = frappe.get_doc("ZKTeco Device", device_name)
        
        if not getattr(device, 'virtual_mode', False):
            return {"status": "error", "message": "Device not in virtual mode"}
        
        from zkteco_integration.zkteco_integration.services.virtual_device import VirtualZKTecoDevice
        virtual_device = VirtualZKTecoDevice(device_name)
        
        records = virtual_device.generate_sample_attendance(int(days))
        
        from zkteco_integration.zkteco_integration.services.attendance_sync import process_attendance_record
        for record in records:
            process_attendance_record(device, record)
        
        frappe.db.commit()
        return {"status": "success", "message": f"Generated {len(records)} sample records"}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def simulate_realtime_checkin(device_name, user_id=None, log_type="IN"):
    """Simulate real-time check-in for testing"""
    try:
        device = frappe.get_doc("ZKTeco Device", device_name)
        
        if not getattr(device, 'virtual_mode', False):
            return {"status": "error", "message": "Device not in virtual mode"}
        
        # Get user_id from mapping if not provided
        if not user_id and device.employee_mapping:
            user_id = device.employee_mapping[0].zkteco_user_id
        
        if not user_id:
            return {"status": "error", "message": "No user mapping found"}
        
        from datetime import datetime
        record = {
            'user_id': user_id,
            'timestamp': datetime.now(),
            'verify_type': 1,
            'in_out_mode': 0 if log_type == "IN" else 1,
            'work_code': 0
        }
        
        from zkteco_integration.zkteco_integration.services.attendance_sync import process_attendance_record
        process_attendance_record(device, record)
        
        frappe.db.commit()
        return {"status": "success", "message": f"Simulated {log_type} for user {user_id}"}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}