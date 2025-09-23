import frappe
from frappe.utils import now, get_datetime
from zkteco_integration.zkteco_integration.services.adms_service import ADMSService

def sync_device_attendance(device_name):
    """Sync attendance data from a specific device"""
    device = frappe.get_doc("ZKTeco Device", device_name)
    
    if not device.is_active:
        return
    
    # Check if virtual mode
    if getattr(device, 'virtual_mode', False):
        sync_virtual_attendance(device)
        return
    
    config = device.get_adms_config()
    timeout = getattr(device, 'timeout', 10)
    adms = ADMSService(device.ip_address, device.port, device.password, timeout, config)
    
    try:
        if not adms.connect_with_retry():
            frappe.log_error(f"Failed to connect to device {device_name}")
            return
        
        # Get attendance records
        records = adms.get_attendance_data()
        
        # Limit records if max_records is set
        max_records = getattr(device, 'max_records', 1000)
        if max_records and len(records) > max_records:
            records = records[:max_records]
        
        # Process each record
        for record in records:
            process_attendance_record(device, record)
        
        frappe.db.commit()
        
    except Exception as e:
        frappe.log_error(f"Attendance sync error for {device_name}: {str(e)}")
    finally:
        adms.disconnect()

def process_attendance_record(device, record):
    """Process individual attendance record"""
    try:
        # Find employee mapping
        employee = get_employee_from_mapping(device.name, record['user_id'])
        
        if not employee:
            frappe.log_error(f"No employee mapping found for user ID {record['user_id']} on device {device.device_name}")
            return
        
        # Check if record already exists
        existing = frappe.db.exists("Employee Checkin", {
            "employee": employee,
            "time": record['timestamp']
        })
        
        if existing:
            return
        
        # Create attendance record
        checkin = frappe.new_doc("Employee Checkin")
        checkin.employee = employee
        checkin.time = record['timestamp']
        
        # Determine log type from ADMS data
        # in_out_mode: 0=Check In, 1=Check Out, 2=Break Out, 3=Break In, 4=OT In, 5=OT Out
        if 'in_out_mode' in record:
            checkin.log_type = "OUT" if record['in_out_mode'] in [1, 2, 5] else "IN"
        else:
            # Fallback to verify_type
            checkin.log_type = "IN" if record['verify_type'] == 1 else "OUT"
        
        # Set device_id if field exists
        if hasattr(checkin, 'device_id'):
            checkin.device_id = device.device_name
            
        checkin.insert(ignore_permissions=True)
        
    except Exception as e:
        frappe.log_error(f"Error processing attendance record: {str(e)}")

def get_employee_from_mapping(device_name, user_id):
    """Get employee from ZKTeco user ID mapping"""
    device = frappe.get_doc("ZKTeco Device", device_name)
    
    for mapping in device.employee_mapping:
        if mapping.zkteco_user_id == str(user_id):
            return mapping.employee
    
    return None

def sync_all_devices():
    """Sync attendance from all active devices"""
    devices = frappe.get_all("ZKTeco Device", 
                           filters={"is_active": 1}, 
                           fields=["name"])
    
    for device in devices:
        sync_device_attendance(device.name)

def sync_virtual_attendance(device):
    """Sync virtual attendance data for testing"""
    try:
        from zkteco_integration.zkteco_integration.services.virtual_device import VirtualZKTecoDevice
        
        virtual_device = VirtualZKTecoDevice(device.name)
        
        # Generate sample data if no recent sync
        if not device.last_sync:
            records = virtual_device.generate_sample_attendance(days=7)
        else:
            # Generate real-time attendance
            records = virtual_device.generate_realtime_attendance()
        
        # Process records
        for record in records:
            process_attendance_record(device, record)
        
        device.last_sync = frappe.utils.now()
        device.save()
        frappe.db.commit()
        
    except Exception as e:
        frappe.log_error(f"Virtual attendance sync error for {device.device_name}: {str(e)}")