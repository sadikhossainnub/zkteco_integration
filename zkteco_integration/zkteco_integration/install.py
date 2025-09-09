import frappe

def after_install():
    """Setup after app installation"""
    create_custom_fields()
    setup_permissions()
    create_default_adms_config()
    install_workspace()

def create_custom_fields():
    """Create custom fields if needed"""
    # Check if device_id field exists in Employee Checkin doctype
    meta = frappe.get_meta("Employee Checkin")
    existing_fields = [field.fieldname for field in meta.fields]
    
    if "device_id" not in existing_fields:
        # Only create if field doesn't exist in doctype
        if not frappe.db.exists("Custom Field", {"dt": "Employee Checkin", "fieldname": "device_id"}):
            custom_field = frappe.new_doc("Custom Field")
            custom_field.dt = "Employee Checkin"
            custom_field.fieldname = "device_id"
            custom_field.label = "Device ID"
            custom_field.fieldtype = "Data"
            custom_field.insert_after = "log_type"
            custom_field.read_only = 1
            custom_field.insert(ignore_permissions=True)

def setup_permissions():
    """Setup role permissions"""
    roles = ["HR Manager", "HR User", "System Manager"]
    
    for role in roles:
        if not frappe.db.exists("Custom DocPerm", {"parent": "ZKTeco Device", "role": role}):
            perm = frappe.new_doc("Custom DocPerm")
            perm.parent = "ZKTeco Device"
            perm.parenttype = "DocType"
            perm.parentfield = "permissions"
            perm.role = role
            perm.read = 1
            perm.write = 1
            perm.create = 1
            perm.delete = 1 if role == "System Manager" else 0
            perm.insert(ignore_permissions=True)

def create_default_adms_config():
    """Create default ADMS configuration"""
    if not frappe.db.exists("ADMS Configuration", "Default ADMS Config"):
        config = frappe.new_doc("ADMS Configuration")
        config.configuration_name = "Default ADMS Config"
        config.is_default = 1
        config.timeout = 10
        config.retry_attempts = 3
        config.packet_size = 1024
        config.buffer_size = 65535
        config.record_size = 40
        config.user_id_offset = 0
        config.timestamp_offset = 4
        config.verify_type_offset = 8
        config.in_out_mode_offset = 9
        config.work_code_offset = 10
        config.auto_reconnect = 1
        config.keep_alive_interval = 30
        
        # Add default command mappings
        commands = [
            {"command_name": "CONNECT", "command_code": 1000, "description": "Connect to device"},
            {"command_name": "EXIT", "command_code": 1001, "description": "Disconnect from device"},
            {"command_name": "ENABLEDEVICE", "command_code": 1002, "description": "Enable device"},
            {"command_name": "DISABLEDEVICE", "command_code": 1003, "description": "Disable device"},
            {"command_name": "ATTLOG_RRQ", "command_code": 1100, "description": "Request attendance log"},
            {"command_name": "PREPARE_DATA", "command_code": 1500, "description": "Prepare data transfer"},
            {"command_name": "DATA", "command_code": 1501, "description": "Data transfer"},
            {"command_name": "FREE_DATA", "command_code": 1502, "description": "Free data buffer"},
            {"command_name": "CLEAR_ATTLOG", "command_code": 1504, "description": "Clear attendance log"},
            {"command_name": "GET_TIME", "command_code": 1201, "description": "Get device time"},
            {"command_name": "SET_TIME", "command_code": 1202, "description": "Set device time"}
        ]
        
        for cmd in commands:
            config.append("command_mappings", cmd)
        
        config.insert(ignore_permissions=True)

def install_workspace():
    """Install ZKTeco Integration workspace"""
    if not frappe.db.exists("Workspace", "ZKTeco Integration"):
        from frappe.desk.doctype.workspace.workspace import new_workspace
        workspace = frappe.new_doc("Workspace")
        workspace.label = "ZKTeco Integration"
        workspace.title = "ZKTeco Integration"
        workspace.icon = "fingerprint"
        workspace.module = "Zkteco Integration"
        workspace.public = 1
        
        # Add links
        links = [
            {"label": "Device Management", "link_to": "ZKTeco Device", "link_type": "DocType", "type": "Link"},
            {"label": "ADMS Configuration", "link_to": "ADMS Configuration", "link_type": "DocType", "type": "Link"},
            {"label": "Employee Checkin", "link_to": "Employee Checkin", "link_type": "DocType", "type": "Link"},
            {"label": "Attendance", "link_to": "Attendance", "link_type": "DocType", "type": "Link"}
        ]
        
        for link in links:
            workspace.append("links", link)
        
        # Add shortcuts
        shortcuts = [
            {"label": "ZKTeco Device", "link_to": "ZKTeco Device", "type": "DocType", "color": "Blue", "doc_view": "List"},
            {"label": "ADMS Config", "link_to": "ADMS Configuration", "type": "DocType", "color": "Green", "doc_view": "List"},
            {"label": "Employee Checkin", "link_to": "Employee Checkin", "type": "DocType", "color": "Orange", "doc_view": "List"}
        ]
        
        for shortcut in shortcuts:
            workspace.append("shortcuts", shortcut)
        
        workspace.insert(ignore_permissions=True)