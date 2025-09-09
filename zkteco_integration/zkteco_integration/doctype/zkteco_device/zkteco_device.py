import frappe
from frappe.model.document import Document
from zkteco_integration.zkteco_integration.services.adms_service import ADMSService

class ZKTecoDevice(Document):
    def validate(self):
        if self.is_active:
            self.test_connection()
    
    def test_connection(self):
        """Test device connection"""
        try:
            config = self.get_adms_config()
            timeout = getattr(self, 'timeout', 10)
            adms = ADMSService(self.ip_address, self.port, self.password, timeout, config)
            if not adms.connect_with_retry():
                frappe.throw(f"Cannot connect to device {self.device_name}")
            adms.disconnect()
        except Exception as e:
            frappe.throw(f"Connection error: {str(e)}")
    
    def get_adms_config(self):
        """Get ADMS configuration for this device"""
        if self.adms_configuration:
            return frappe.get_doc("ADMS Configuration", self.adms_configuration)
        else:
            # Get default configuration
            from zkteco_integration.zkteco_integration.doctype.adms_configuration.adms_configuration import ADMSConfiguration
            return ADMSConfiguration.get_default_config()
    
    def sync_device_time(self):
        """Sync device time with server time"""
        try:
            config = self.get_adms_config()
            timeout = getattr(self, 'timeout', 10)
            adms = ADMSService(self.ip_address, self.port, self.password, timeout, config)
            if adms.connect():
                result = adms.set_device_time()
                adms.disconnect()
                return result
        except Exception as e:
            frappe.log_error(f"Time sync failed for {self.device_name}: {str(e)}")
        return False
    
    def get_device_info(self):
        """Get device information"""
        try:
            config = self.get_adms_config()
            timeout = getattr(self, 'timeout', 10)
            adms = ADMSService(self.ip_address, self.port, self.password, timeout, config)
            if adms.connect():
                info = adms.get_device_info()
                adms.disconnect()
                return info
        except Exception as e:
            frappe.log_error(f"Get device info failed for {self.device_name}: {str(e)}")
        return None
    
    def sync_attendance(self):
        """Sync attendance data from device"""
        if not self.is_active:
            return
        
        try:
            from zkteco_integration.zkteco_integration.services.attendance_sync import sync_device_attendance
            sync_device_attendance(self.name)
            self.last_sync = frappe.utils.now()
            self.save()
        except Exception as e:
            frappe.log_error(f"Attendance sync failed for {self.device_name}: {str(e)}")