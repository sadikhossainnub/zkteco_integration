import frappe
from frappe.model.document import Document

class ADMSConfiguration(Document):
    def validate(self):
        if self.is_default:
            # Ensure only one default configuration
            existing_default = frappe.db.exists("ADMS Configuration", 
                                              {"is_default": 1, "name": ["!=", self.name]})
            if existing_default:
                frappe.throw("Only one default ADMS configuration is allowed")
    
    def on_update(self):
        if self.is_default:
            # Update all devices to use this configuration
            self.update_devices()
    
    def update_devices(self):
        """Update all devices to use this configuration"""
        devices = frappe.get_all("ZKTeco Device", fields=["name"])
        for device in devices:
            device_doc = frappe.get_doc("ZKTeco Device", device.name)
            device_doc.adms_configuration = self.name
            device_doc.save(ignore_permissions=True)
    
    @staticmethod
    def get_default_config():
        """Get default ADMS configuration"""
        default_config = frappe.db.get_value("ADMS Configuration", 
                                           {"is_default": 1}, "*")
        if default_config:
            return frappe.get_doc("ADMS Configuration", default_config.name)
        return None