import frappe
from zkteco_integration.zkteco_integration.services.attendance_sync import sync_all_devices

def sync_attendance_data():
    """Scheduled task to sync attendance from all devices"""
    try:
        sync_all_devices()
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"Scheduled attendance sync failed: {str(e)}")

def cleanup_old_logs():
    """Clean up old sync logs"""
    try:
        # Delete error logs older than 30 days
        frappe.db.sql("""
            DELETE FROM `tabError Log` 
            WHERE creation < DATE_SUB(NOW(), INTERVAL 30 DAY)
            AND error LIKE '%ZKTeco%'
        """)
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"Log cleanup failed: {str(e)}")