# ZKTeco Integration Setup Guide

## Installation

1. Install the app:
```bash
bench get-app zkteco_integration
bench install-app zkteco_integration
```

2. Restart bench:
```bash
bench restart
```

## Configuration

### 1. Create ZKTeco Device
- Go to ZKTeco Integration > ZKTeco Device
- Create new device with:
  - Device Name
  - IP Address
  - Port (default: 4370)
  - Password (if required)

### 2. Employee Mapping
- In the device form, map ZKTeco User IDs to ERPNext Employees
- Each ZKTeco user must be mapped to an ERPNext employee

### 3. Test Connection
- Use "Test Connection" button to verify device connectivity
- Use "Sync Now" button for manual sync

## Features

- **Automatic Sync**: Runs every 15 minutes
- **Manual Sync**: Available via buttons
- **Employee Mapping**: Map ZKTeco users to ERPNext employees
- **Error Logging**: All errors are logged for troubleshooting
- **ADMS Protocol**: Uses ADMS protocol for communication

## Troubleshooting

1. **Connection Issues**:
   - Verify IP address and port
   - Check network connectivity
   - Ensure device is powered on

2. **No Attendance Records**:
   - Check employee mapping
   - Verify device has attendance data
   - Check error logs

3. **Sync Issues**:
   - Check scheduled jobs are running
   - Verify device connectivity
   - Check error logs in Error Log doctype