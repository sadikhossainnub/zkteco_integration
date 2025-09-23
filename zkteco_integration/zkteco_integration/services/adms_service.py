import socket
import struct
import frappe
from datetime import datetime
import time

class ADMSService:
    # ADMS Protocol Commands
    CMD_CONNECT = 1000
    CMD_EXIT = 1001
    CMD_ENABLEDEVICE = 1002
    CMD_DISABLEDEVICE = 1003
    CMD_ACK_OK = 2000
    CMD_ACK_ERROR = 2001
    CMD_ACK_DATA = 2002
    CMD_PREPARE_DATA = 1500
    CMD_DATA = 1501
    CMD_FREE_DATA = 1502
    CMD_ATTLOG_RRQ = 1100
    CMD_CLEAR_DATA = 1503
    CMD_CLEAR_ATTLOG = 1504
    CMD_DELETE_USER = 1105
    CMD_DELETE_USERTEMP = 1106
    CMD_CLEAR_ADMIN = 1107
    CMD_USERTEMP_RRQ = 1108
    CMD_USERTEMP_WRQ = 1109
    CMD_OPTIONS_RRQ = 1110
    CMD_OPTIONS_WRQ = 1111
    CMD_CLEAR_LCD = 1112
    CMD_WRITE_LCD = 1113
    CMD_CLEAR_SCR = 1114
    CMD_ENABLECLOCK = 1115
    CMD_STARTVERIFY = 1116
    CMD_STARTENROLL = 1117
    CMD_CANCELCAPTURE = 1118
    CMD_STATE_RRQ = 1119
    CMD_WRITE_SMS = 1120
    CMD_DELETE_SMS = 1121
    CMD_GET_TIME = 1201
    CMD_SET_TIME = 1202
    
    def __init__(self, ip=None, port=4370, password="", timeout=10, config=None):
        self.config = config or self._get_default_config()

        # Use config values if available, otherwise fallback to direct arguments
        self.ip = getattr(self.config, 'server_address', ip) if self.config else ip
        self.port = int(getattr(self.config, 'port', port)) if self.config else int(port)
        
        if not self.ip:
            frappe.throw("ADMS Server Address is not configured.")

        self.password = password
        self.timeout = getattr(self.config, 'timeout', timeout)
        self.socket = None
        self.session_id = 0
        self.reply_id = 0
        self.is_connected = False
        self.retry_count = 0
        self.max_retries = getattr(self.config, 'retry_attempts', 3)
        self.packet_size = getattr(self.config, 'packet_size', 1024)
        self.buffer_size = getattr(self.config, 'buffer_size', 65535)
        self.record_size = getattr(self.config, 'record_size', 40)
        self._load_command_mappings()
    
    def connect(self):
        """Connect to ZKTeco device using ADMS protocol"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.settimeout(self.timeout)
            
            # Send ADMS connect command
            command = self._create_command(self.CMD_CONNECT, b'')
            self.socket.sendto(command, (self.ip, self.port))
            
            reply = self.socket.recv(1024)
            if self._parse_reply(reply):
                self.is_connected = True
                # Disable device for data transfer
                self._send_command(self.CMD_DISABLEDEVICE)
                return True
            return False
        except Exception as e:
            frappe.log_error(f"ADMS connection error: {str(e)}")
            if self.socket:
                self.socket.close()
            return False
    
    def disconnect(self):
        """Disconnect from device"""
        if self.socket and self.is_connected:
            try:
                # Enable device before disconnect
                if not self._send_command(self.CMD_ENABLEDEVICE):
                    frappe.log_warning("Failed to enable device before disconnecting.")
                # Send exit command
                if not self._send_command(self.CMD_EXIT):
                    frappe.log_warning("Failed to send exit command during disconnect.")
                self.socket.close()
                self.is_connected = False
            except Exception as e:
                frappe.log_error(f"Error disconnecting from ADMS: {str(e)}")
    
    def get_attendance_data(self):
        """Get attendance records using ADMS protocol"""
        if not self.is_connected:
            return []
        
        try:
            # Request attendance log data
            if not self._send_command(self.CMD_ATTLOG_RRQ):
                return []
            
            # Prepare to receive data
            if not self._send_command(self.CMD_PREPARE_DATA):
                return []
            
            records = []
            while True:
                # Request data packet
                if not self._send_command(self.CMD_DATA):
                    break
                
                reply = self.socket.recv(65535)
                if not reply:
                    break
                
                # Parse reply
                cmd, data = self._parse_data_reply(reply)
                if cmd == self.CMD_DATA and data:
                    # Parse attendance records from data
                    batch_records = self._parse_attendance_batch(data)
                    records.extend(batch_records)
                elif cmd == self.CMD_ACK_OK:
                    # No more data
                    break
            
            # Free data buffer
            self._send_command(self.CMD_FREE_DATA)
            return records
            
        except Exception as e:
            frappe.log_error(f"Error getting ADMS attendance data: {str(e)}")
            return []
    
    def _create_command(self, command, data=b''):
        """Create ADMS protocol command packet"""
        # ADMS packet structure: [Command][Checksum][SessionID][ReplyID][Data]
        checksum = 0  # Simple checksum
        
        header = struct.pack('<HHHH', 
                           command,           # Command
                           checksum,          # Checksum  
                           self.session_id,   # Session ID
                           self.reply_id)     # Reply ID
        
        return header + data
    
    def _send_command(self, command, data=b''):
        """Send command and wait for ACK"""
        try:
            packet = self._create_command(command, data)
            self.socket.sendto(packet, (self.ip, self.port))
            
            reply = self.socket.recv(1024)
            return self._parse_reply(reply)
        except Exception as e:
            frappe.log_error(f"Error sending command: {str(e)}")
            return False
    
    def _parse_reply(self, reply):
        """Parse ADMS reply packet"""
        if len(reply) < 8:
            return False
        
        command, checksum, session_id, reply_id = struct.unpack('<HHHH', reply[:8])
        
        if command == self.CMD_ACK_OK:
            self.session_id = session_id
            self.reply_id = reply_id + 1
            return True
        elif command == self.CMD_ACK_ERROR:
            return False
        elif command == self.CMD_ACK_DATA:
            self.session_id = session_id
            self.reply_id = reply_id + 1
            return True
        
        return False
    
    def _parse_data_reply(self, reply):
        """Parse data reply packet"""
        if len(reply) < 8:
            return None, None
        
        command, checksum, session_id, reply_id = struct.unpack('<HHHH', reply[:8])
        data = reply[8:] if len(reply) > 8 else b''
        
        return command, data
    
    def _parse_attendance_batch(self, data):
        """Parse batch of attendance records from ADMS data"""
        records = []
        record_size = 40  # Standard ADMS attendance record size
        
        for i in range(0, len(data), record_size):
            if i + record_size <= len(data):
                record_data = data[i:i+record_size]
                record = self._parse_attendance_record(record_data)
                if record:
                    records.append(record)
        
        return records
    
    def _parse_attendance_record(self, data):
        """Parse single attendance record from ADMS format"""
        try:
            if len(data) < 16:
                return None
            
            # ADMS attendance record format
            user_id = struct.unpack('<I', data[0:4])[0]
            timestamp = struct.unpack('<I', data[4:8])[0] 
            verify_type = struct.unpack('<B', data[8:9])[0]
            in_out_mode = struct.unpack('<B', data[9:10])[0]
            work_code = struct.unpack('<B', data[10:11])[0]
            
            # Convert timestamp (Unix timestamp)
            dt = datetime.fromtimestamp(timestamp)
            
            return {
                'user_id': str(user_id),
                'timestamp': dt,
                'verify_type': verify_type,
                'in_out_mode': in_out_mode,
                'work_code': work_code
            }
        except Exception as e:
            frappe.log_error(f"Error parsing ADMS record: {str(e)}")
            return None
    
    def _get_default_config(self):
        """Get default ADMS configuration"""
        try:
            from zkteco_integration.zkteco_integration.doctype.adms_configuration.adms_configuration import ADMSConfiguration
            return ADMSConfiguration.get_default_config()
        except ImportError:
            # ADMSConfiguration not found, likely not installed or configured
            frappe.log_warning("ADMSConfiguration doctype not found. Using default values.")
            return None
        except Exception as e:
            frappe.log_error(f"Error getting default ADMS configuration: {str(e)}")
            return None
    
    def _load_command_mappings(self):
        """Load custom command mappings from configuration"""
        if not self.config or not hasattr(self.config, 'command_mappings'):
            return
        
        for mapping in self.config.command_mappings:
            command_name = f"CMD_{mapping.command_name}"
            if hasattr(self, command_name):
                setattr(self, command_name, mapping.command_code)
    
    def get_device_time(self):
        """Get device current time"""
        if not self.is_connected:
            return None
        
        try:
            if self._send_command(self.CMD_GET_TIME):
                reply = self.socket.recv(self.packet_size)
                cmd, data = self._parse_data_reply(reply)
                if cmd == self.CMD_ACK_DATA and len(data) >= 4:
                    timestamp = struct.unpack('<I', data[:4])[0]
                    return datetime.fromtimestamp(timestamp)
        except Exception as e:
            frappe.log_error(f"Error getting device time: {str(e)}")
        return None
    
    def set_device_time(self, dt=None):
        """Set device time"""
        if not self.is_connected:
            return False
        
        if dt is None:
            dt = datetime.now()
        
        try:
            timestamp = int(dt.timestamp())
            data = struct.pack('<I', timestamp)
            if not self._send_command(self.CMD_SET_TIME, data):
                frappe.log_error("Failed to send set device time command.")
                return False
            return True
        except Exception as e:
            frappe.log_error(f"Error setting device time: {str(e)}")
            return False
    
    def clear_attendance_log(self):
        """Clear all attendance logs from device"""
        if not self.is_connected:
            return False
        
        try:
            if not self._send_command(self.CMD_CLEAR_ATTLOG):
                frappe.log_error("Failed to send clear attendance log command.")
                return False
            return True
        except Exception as e:
            frappe.log_error(f"Error clearing attendance log: {str(e)}")
            return False
    
        def test_connection(self):
            """Test connection to ADMS device"""
            try:
                if self.connect():
                    self.disconnect()
                    return True
                return False
            except Exception as e:
                frappe.log_error(f"ADMS test connection error: {str(e)}")
                return False
    
    def get_device_info(self):
        """Get device information"""
        if not self.is_connected:
            return None
        
        try:
            if self._send_command(self.CMD_OPTIONS_RRQ):
                reply = self.socket.recv(self.packet_size)
                cmd, data = self._parse_data_reply(reply)
                if cmd == self.CMD_ACK_DATA:
                    return self._parse_device_info(data)
        except Exception as e:
            frappe.log_error(f"Error getting device info: {str(e)}")
        return None
    
    def _parse_device_info(self, data):
        """Parse device information from data"""
        try:
            info = {
                'firmware_version': 'Unknown',
                'device_name': 'Unknown',
                'serial_number': 'Unknown'
            }
            return info
        except Exception as e:
            frappe.log_error(f"Error parsing device info: {str(e)}")
            return None
    
    def connect_with_retry(self):
        """Connect with retry mechanism"""
        for attempt in range(self.max_retries):
            if self.connect():
                return True
            self.retry_count += 1
            if attempt < self.max_retries - 1:
                time.sleep(2 ** attempt)
        return False