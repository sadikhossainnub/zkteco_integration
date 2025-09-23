frappe.ui.form.on('ZKTeco Device', {
    refresh: function(frm) {
        // Add network discovery buttons for new records
        if (frm.doc.__islocal) {
            frm.add_custom_button(__('Discover Devices'), function() {
                let d = new frappe.ui.Dialog({
                    title: __('Network Discovery'),
                    fields: [
                        {
                            fieldname: 'network_range',
                            fieldtype: 'Data',
                            label: __('Network Range'),
                            default: '192.168.1.1-254',
                            description: __('IP range to scan (e.g., 192.168.1.1-254)')
                        }
                    ],
                    primary_action_label: __('Scan'),
                    primary_action: function() {
                        let values = d.get_values();
                        frappe.call({
                            method: 'zkteco_integration.zkteco_integration.api.network_discovery.discover_devices',
                            args: {
                                network_range: values.network_range
                            },
                            callback: function(r) {
                                if (r.message.status === 'success') {
                                    if (r.message.devices.length > 0) {
                                        let device_list = r.message.devices.join('<br>');
                                        frappe.msgprint({
                                            title: __('Devices Found'),
                                            message: __('Found {0} device(s):<br>{1}', [r.message.devices.length, device_list])
                                        });
                                    } else {
                                        frappe.msgprint(__('No devices found on network'));
                                    }
                                } else {
                                    frappe.msgprint(__('Discovery failed: ') + r.message.message);
                                }
                            }
                        });
                        d.hide();
                    }
                });
                d.show();
            });
            
            frm.add_custom_button(__('Get Server IP'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.network_discovery.get_server_ip',
                    callback: function(r) {
                        if (r.message.status === 'success') {
                            frappe.msgprint({
                                title: __('Server IP Address'),
                                message: __('Configure this IP on your ZKTeco device:<br><strong>{0}</strong><br><br>Device Settings:<br>Menu → Comm → Ethernet → Server IP: {0}', [r.message.server_ip])
                            });
                        } else {
                            frappe.msgprint(__('Failed to get server IP: ') + r.message.message);
                        }
                    }
                });
            });
            
            frm.add_custom_button(__('Setup Guide'), function() {
                let d = new frappe.ui.Dialog({
                    title: __('ZKTeco Device Setup Guide'),
                    size: 'large',
                    fields: [
                        {
                            fieldtype: 'HTML',
                            options: `
                                <div class="setup-guide">
                                    <h4>Step 1: Device Network Configuration</h4>
                                    <ol>
                                        <li>On ZKTeco device, press <strong>MENU</strong></li>
                                        <li>Navigate to <strong>Comm → Ethernet</strong></li>
                                        <li>Configure:
                                            <ul>
                                                <li><strong>IP Address:</strong> 192.168.1.100 (example)</li>
                                                <li><strong>Subnet Mask:</strong> 255.255.255.0</li>
                                                <li><strong>Gateway:</strong> 192.168.1.1</li>
                                            </ul>
                                        </li>
                                    </ol>
                                    
                                    <h4>Step 2: ADMS Protocol Settings</h4>
                                    <ol>
                                        <li>Go to <strong>Comm → ADMS</strong></li>
                                        <li>Set:
                                            <ul>
                                                <li><strong>Server IP:</strong> [ERPNext Server IP]</li>
                                                <li><strong>Port:</strong> 4370</li>
                                                <li><strong>Protocol:</strong> ADMS</li>
                                            </ul>
                                        </li>
                                    </ol>
                                    
                                    <h4>Common Device IPs</h4>
                                    <table class="table table-bordered table-sm">
                                        <tr><th>Type</th><th>IP Range</th><th>Notes</th></tr>
                                        <tr><td>Static</td><td>192.168.1.100-199</td><td>Manual config</td></tr>
                                        <tr><td>DHCP</td><td>Varies</td><td>Check router</td></tr>
                                        <tr><td>Default</td><td>192.168.1.201</td><td>Some models</td></tr>
                                    </table>
                                    
                                    <h4>Troubleshooting</h4>
                                    <ul>
                                        <li><strong>Test connectivity:</strong> <code>ping [device_ip]</code></li>
                                        <li><strong>Test port:</strong> <code>telnet [device_ip] 4370</code></li>
                                        <li><strong>Reset network:</strong> Menu → System → Factory Reset → Network Only</li>
                                    </ul>
                                </div>
                            `
                        }
                    ]
                });
                d.show();
            });
            
            frm.add_custom_button(__('IP/Port Help'), function() {
                frappe.msgprint({
                    title: __('Device IP and Port Configuration'),
                    message: `
                        <div class="alert alert-info">
                            <h5>Required Settings:</h5>
                            <ul>
                                <li><strong>Device IP:</strong> Configure in device Menu → Comm → Ethernet</li>
                                <li><strong>Port:</strong> 4370 (ADMS protocol default)</li>
                                <li><strong>Server IP:</strong> Set ERPNext server IP in device ADMS settings</li>
                            </ul>
                            
                            <h5>Quick Steps:</h5>
                            <ol>
                                <li>Set device IP: 192.168.1.100 (example)</li>
                                <li>Set server IP in device: [Use 'Get Server IP' button]</li>
                                <li>Keep port as 4370</li>
                                <li>Test connection</li>
                            </ol>
                        </div>
                    `,
                    wide: true
                });
            });
        }
        
        if (!frm.doc.__islocal) {
            frm.add_custom_button(__('Test Connection'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.zkteco_api.test_device_connection',
                    args: {
                        device_name: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message.status === 'success') {
                            frappe.msgprint(__('Connection successful'));
                        } else {
                            frappe.msgprint(__('Connection failed: ') + r.message.message);
                        }
                    }
                });
            });
            
            frm.add_custom_button(__('Sync Now'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.zkteco_api.sync_device',
                    args: {
                        device_name: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message.status === 'success') {
                            frappe.msgprint(__('Sync completed successfully'));
                            frm.reload_doc();
                        } else {
                            frappe.msgprint(__('Sync failed: ') + r.message.message);
                        }
                    }
                });
            });
            
            frm.add_custom_button(__('Sync Time'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.zkteco_api.sync_device_time',
                    args: {
                        device_name: frm.doc.name
                    },
                    callback: function(r) {
                        frappe.msgprint(r.message.message);
                    }
                });
            });
            
            frm.add_custom_button(__('Device Info'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.zkteco_api.get_device_info',
                    args: {
                        device_name: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message.status === 'success') {
                            frappe.msgprint({
                                title: __('Device Information'),
                                message: '<pre>' + JSON.stringify(r.message.data, null, 2) + '</pre>'
                            });
                        } else {
                            frappe.msgprint(r.message.message);
                        }
                    }
                });
            });
            
            frm.add_custom_button(__('Clear Attendance'), function() {
                frappe.confirm(
                    __('This will permanently delete all attendance records from the device. Continue?'),
                    function() {
                        frappe.call({
                            method: 'zkteco_integration.zkteco_integration.api.zkteco_api.clear_device_attendance',
                            args: {
                                device_name: frm.doc.name
                            },
                            callback: function(r) {
                                frappe.msgprint(r.message.message);
                            }
                        });
                    }
                );
            });
        }
        
        // Virtual mode testing buttons
        if (!frm.doc.__islocal && frm.doc.virtual_mode) {
            frm.add_custom_button(__('Generate Sample Data'), function() {
                let d = new frappe.ui.Dialog({
                    title: __('Generate Sample Attendance'),
                    fields: [
                        {
                            fieldname: 'days',
                            fieldtype: 'Int',
                            label: __('Days'),
                            default: 7,
                            description: __('Number of days to generate sample data')
                        }
                    ],
                    primary_action_label: __('Generate'),
                    primary_action: function() {
                        let values = d.get_values();
                        frappe.call({
                            method: 'zkteco_integration.zkteco_integration.api.virtual_testing.generate_sample_attendance',
                            args: {
                                device_name: frm.doc.name,
                                days: values.days
                            },
                            callback: function(r) {
                                frappe.msgprint(r.message.message);
                                if (r.message.status === 'success') {
                                    frm.reload_doc();
                                }
                            }
                        });
                        d.hide();
                    }
                });
                d.show();
            }, __('Virtual Testing'));
            
            frm.add_custom_button(__('Simulate Check-In'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.virtual_testing.simulate_realtime_checkin',
                    args: {
                        device_name: frm.doc.name,
                        log_type: 'IN'
                    },
                    callback: function(r) {
                        frappe.msgprint(r.message.message);
                    }
                });
            }, __('Virtual Testing'));
            
            frm.add_custom_button(__('Simulate Check-Out'), function() {
                frappe.call({
                    method: 'zkteco_integration.zkteco_integration.api.virtual_testing.simulate_realtime_checkin',
                    args: {
                        device_name: frm.doc.name,
                        log_type: 'OUT'
                    },
                    callback: function(r) {
                        frappe.msgprint(r.message.message);
                    }
                });
            }, __('Virtual Testing'));
        }
    }
});