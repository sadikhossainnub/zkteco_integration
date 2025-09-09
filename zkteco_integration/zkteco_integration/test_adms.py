#!/usr/bin/env python3
"""
ADMS Protocol Test Script
Run this to test ADMS connection to your ZKTeco device
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.adms_service import ADMSService

def test_adms_connection(ip, port=4370, password=""):
    """Test ADMS connection to device"""
    print(f"Testing ADMS connection to {ip}:{port}")
    
    adms = ADMSService(ip, port, password)
    
    try:
        print("Connecting...")
        if adms.connect():
            print("✓ Connected successfully")
            
            print("Getting attendance data...")
            records = adms.get_attendance_data()
            print(f"✓ Retrieved {len(records)} attendance records")
            
            if records:
                print("Sample records:")
                for i, record in enumerate(records[:3]):
                    print(f"  {i+1}. User: {record['user_id']}, Time: {record['timestamp']}, Type: {record.get('in_out_mode', 'N/A')}")
            
            adms.disconnect()
            print("✓ Disconnected")
            return True
        else:
            print("✗ Connection failed")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_adms.py <device_ip> [port] [password]")
        print("Example: python test_adms.py 192.168.1.100")
        sys.exit(1)
    
    ip = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 4370
    password = sys.argv[3] if len(sys.argv) > 3 else ""
    
    test_adms_connection(ip, port, password)