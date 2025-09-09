import frappe
import socket
from concurrent.futures import ThreadPoolExecutor

@frappe.whitelist()
def discover_devices(network_range="192.168.1.1-254"):
    """Discover ZKTeco devices on network"""
    def check_device(ip):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(2)
            command = b'\xe8\x03\x00\x00\x00\x00\x00\x00'
            sock.sendto(command, (ip, 4370))
            reply = sock.recv(1024)
            sock.close()
            if len(reply) >= 8:
                return ip
        except:
            pass
        return None
    
    try:
        if "-" in network_range:
            base_ip, range_part = network_range.rsplit(".", 1)
            start, end = map(int, range_part.split("-"))
            ips = [f"{base_ip}.{i}" for i in range(start, end + 1)]
        else:
            ips = [network_range]
        
        devices = []
        with ThreadPoolExecutor(max_workers=50) as executor:
            results = executor.map(check_device, ips)
            devices = [ip for ip in results if ip]
        
        return {"status": "success", "devices": devices}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def get_server_ip():
    """Get server IP address for device configuration"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return {"status": "success", "server_ip": ip}
    except Exception as e:
        return {"status": "error", "message": str(e)}