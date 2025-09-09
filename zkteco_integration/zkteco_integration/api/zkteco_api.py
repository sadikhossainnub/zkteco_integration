import frappe
from frappe import _
from zkteco_integration.zkteco_integration.services.attendance_sync import sync_device_attendance, sync_all_devices

@frappe.whitelist()
def sync_device(device_name):
    """Manual sync for specific device"""
    try:
        sync_device_attendance(device_name)
        return {"status": "success", "message": _("Attendance synced successfully")}
    except Exception as e:
        frappe.log_error(f"Manual sync failed: {str(e)}")
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def sync_all():
    """Manual sync for all devices"""
    try:
        sync_all_devices()
        return {"status": "success", "message": _("All devices synced successfully")}
    except Exception as e:
        frappe.log_error(f"Manual sync all failed: {str(e)}")
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def test_device_connection(device_name):
    """Test device connection"""
    try:
        device = frappe.get_doc("ZKTeco Device", device_name)
        device.test_connection()
        return {"status": "success", "message": _("Connection successful")}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def sync_device_time(device_name):
    """Sync device time with server"""
    try:
        device = frappe.get_doc("ZKTeco Device", device_name)
        if device.sync_device_time():
            return {"status": "success", "message": _("Device time synchronized")}
        else:
            return {"status": "error", "message": _("Time sync failed")}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def get_device_info(device_name):
    """Get device information"""
    try:
        device = frappe.get_doc("ZKTeco Device", device_name)
        info = device.get_device_info()
        if info:
            return {"status": "success", "data": info}
        else:
            return {"status": "error", "message": _("Failed to get device info")}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def clear_device_attendance(device_name):
    """Clear attendance log from device"""
    try:
        device = frappe.get_doc("ZKTeco Device", device_name)
        config = device.get_adms_config()
        timeout = getattr(device, 'timeout', 10)
        
        from zkteco_integration.zkteco_integration.services.adms_service import ADMSService
        adms = ADMSService(device.ip_address, device.port, device.password, timeout, config)
        
        if adms.connect():
            result = adms.clear_attendance_log()
            adms.disconnect()
            if result:
                return {"status": "success", "message": _("Attendance log cleared")}
        
        return {"status": "error", "message": _("Failed to clear attendance log")}
    except Exception as e:
        return {"status": "error", "message": str(e)}