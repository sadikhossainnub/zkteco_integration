# ZKTeco Device Network Configuration Guide

## Device IP and Port Setup

### Default Settings
- **Default Port**: 4370 (ADMS Protocol)
- **IP Address**: Must be configured on device

### Device Configuration Steps

#### 1. Access Device Menu
- Press **MENU** on device
- Navigate to **Comm** → **Ethernet**

#### 2. Network Settings
```
IP Address: 192.168.1.100  (example)
Subnet Mask: 255.255.255.0
Gateway: 192.168.1.1
```

#### 3. ADMS Settings
```
Server IP: [Your ERPNext Server IP]
Port: 4370
Protocol: ADMS
```

#### 4. Common Device IPs
- **Static IP**: 192.168.1.100-199
- **DHCP**: Check router for assigned IP
- **Default**: 192.168.1.201 (some models)

### Network Requirements
- Device and server must be on same network
- Port 4370 must be open
- No firewall blocking communication

### Troubleshooting
1. **Ping Test**: `ping [device_ip]`
2. **Port Test**: `telnet [device_ip] 4370`
3. **Check Device Display**: Shows current IP
4. **Reset Network**: Menu → System → Factory Reset → Network Only