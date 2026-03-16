#!/usr/bin/env python3
"""
Azure Monitor Alert Automation System
Author: Diksha Yadav
Description: Automated alerting system for resource utilization and security events
"""

import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertingSystem:
    """Automated alerting for Azure Monitor events"""
    
    def __init__(self, config_file: str = "alert_config.json"):
        self.config = self.load_config(config_file)
        self.alert_history = []
        self.notification_handlers = {
            'email': self.send_email_alert,
            'log': self.log_alert,
            'webhook': self.send_webhook_alert
        }
    
    def load_config(self, config_file: str) -> Dict:
        """Load alert configuration"""
        default_config = {
            "alert_rules": [
                {
                    "name": "high_cpu_alert",
                    "resource_type": "VM",
                    "metric": "Percentage CPU",
                    "threshold": 80,
                    "operator": "GreaterThan",
                    "severity": "Warning",
                    "notification_channels": ["email", "log"]
                },
                {
                    "name": "high_memory_alert",
                    "resource_type": "VM",
                    "metric": "Available Memory Bytes",
                    "threshold": 1073741824,  # 1 GB
                    "operator": "LessThan",
                    "severity": "Critical",
                    "notification_channels": ["email", "log"]
                },
                {
                    "name": "storage_capacity_alert",
                    "resource_type": "StorageAccount",
                    "metric": "UsedCapacity",
                    "threshold": 85,
                    "operator": "GreaterThan",
                    "severity": "Warning",
                    "notification_channels": ["log"]
                },
                {
                    "name": "failed_login_alert",
                    "resource_type": "SecurityEvent",
                    "metric": "FailedLoginAttempts",
                    "threshold": 5,
                    "operator": "GreaterThan",
                    "severity": "Critical",
                    "notification_channels": ["email", "log"]
                }
            ],
            "email_config": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender": "alerts@company.com",
                "recipients": ["admin@company.com"]
            }
        }
        
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.info("Config file not found, using defaults")
            # Save default config
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            return default_config
    
    def evaluate_metric(self, metric_value: float, threshold: float,
                       operator: str) -> bool:
        """Evaluate if metric triggers alert"""
        operators = {
            'GreaterThan': lambda x, y: x > y,
            'LessThan': lambda x, y: x < y,
            'Equals': lambda x, y: x == y,
            'GreaterThanOrEqual': lambda x, y: x >= y,
            'LessThanOrEqual': lambda x, y: x <= y
        }
        
        if operator in operators:
            return operators[operator](metric_value, threshold)
        
        return False
    
    def process_metric_data(self, resource_id: str, resource_type: str,
                           metric_name: str, metric_value: float) -> List[Dict]:
        """Process metric and check against alert rules"""
        triggered_alerts = []
        
        for rule in self.config['alert_rules']:
            if (rule['resource_type'] == resource_type and 
                rule['metric'] == metric_name):
                
                if self.evaluate_metric(metric_value, rule['threshold'],
                                      rule['operator']):
                    alert = {
                        'alert_name': rule['name'],
                        'resource_id': resource_id,
                        'resource_type': resource_type,
                        'metric': metric_name,
                        'current_value': metric_value,
                        'threshold': rule['threshold'],
                        'operator': rule['operator'],
                        'severity': rule['severity'],
                        'timestamp': datetime.now().isoformat(),
                        'notification_channels': rule['notification_channels']
                    }
                    
                    triggered_alerts.append(alert)
                    self.alert_history.append(alert)
                    
                    # Send notifications
                    self.send_notifications(alert)
        
        return triggered_alerts
    
    def send_notifications(self, alert: Dict):
        """Send alert through configured channels"""
        for channel in alert['notification_channels']:
            if channel in self.notification_handlers:
                try:
                    self.notification_handlers[channel](alert)
                except Exception as e:
                    logger.error(f"Failed to send alert via {channel}: {str(e)}")
    
    def send_email_alert(self, alert: Dict):
        """Send email notification"""
        email_config = self.config.get('email_config', {})
        
        subject = f"[{alert['severity']}] Azure Alert: {alert['alert_name']}"
        
        body = f"""
Azure Monitor Alert Triggered

Alert Name: {alert['alert_name']}
Severity: {alert['severity']}
Resource: {alert['resource_id']}
Resource Type: {alert['resource_type']}

Metric: {alert['metric']}
Current Value: {alert['current_value']}
Threshold: {alert['threshold']}
Condition: {alert['operator']}

Timestamp: {alert['timestamp']}

This is an automated alert from Azure Monitor.
Please investigate and take appropriate action.
"""
        
        logger.info(f"Email alert prepared: {subject}")
        # In production, actually send email here
        # msg = MIMEMultipart()
        # msg['From'] = email_config['sender']
        # msg['To'] = ', '.join(email_config['recipients'])
        # msg['Subject'] = subject
        # msg.attach(MIMEText(body, 'plain'))
    
    def log_alert(self, alert: Dict):
        """Log alert to file and console"""
        logger.warning(f"ALERT TRIGGERED: {json.dumps(alert, indent=2)}")
        
        # Write to alert log file
        with open('alerts.log', 'a') as f:
            f.write(json.dumps(alert) + '\n')
    
    def send_webhook_alert(self, alert: Dict):
        """Send alert to webhook endpoint"""
        logger.info(f"Webhook alert would be sent: {alert['alert_name']}")
        # In production, send POST request to webhook URL
    
    def generate_alert_report(self, time_window_hours: int = 24) -> Dict:
        """Generate alert summary report"""
        cutoff_time = datetime.now() - timedelta(hours=time_window_hours)
        
        recent_alerts = [
            alert for alert in self.alert_history
            if datetime.fromisoformat(alert['timestamp']) > cutoff_time
        ]
        
        # Categorize by severity
        severity_counts = {}
        resource_counts = {}
        
        for alert in recent_alerts:
            severity = alert['severity']
            resource = alert['resource_type']
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            resource_counts[resource] = resource_counts.get(resource, 0) + 1
        
        report = {
            'report_period_hours': time_window_hours,
            'total_alerts': len(recent_alerts),
            'alerts_by_severity': severity_counts,
            'alerts_by_resource_type': resource_counts,
            'recent_alerts': recent_alerts[-10:],  # Last 10 alerts
            'generated_at': datetime.now().isoformat()
        }
        
        # Save report
        report_file = f"alert_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Alert report generated: {report_file}")
        return report


def simulate_monitoring_scenario():
    """Simulate real-world monitoring scenario"""
    print("=" * 80)
    print("Azure Monitor Alert Automation System - Demo")
    print("=" * 80)
    print()
    
    alerting = AlertingSystem()
    
    # Simulate various metric scenarios
    test_scenarios = [
        {
            'resource_id': '/subscriptions/xxx/resourceGroups/rg-prod/providers/Microsoft.Compute/virtualMachines/vm-web-01',
            'resource_type': 'VM',
            'metric': 'Percentage CPU',
            'value': 85.5
        },
        {
            'resource_id': '/subscriptions/xxx/resourceGroups/rg-prod/providers/Microsoft.Compute/virtualMachines/vm-db-01',
            'resource_type': 'VM',
            'metric': 'Available Memory Bytes',
            'value': 536870912  # 512 MB (below 1GB threshold)
        },
        {
            'resource_id': '/subscriptions/xxx/resourceGroups/rg-prod/providers/Microsoft.Storage/storageAccounts/prodstore001',
            'resource_type': 'StorageAccount',
            'metric': 'UsedCapacity',
            'value': 90.2
        },
        {
            'resource_id': '/subscriptions/xxx/resourceGroups/rg-prod/providers/Microsoft.Security/events',
            'resource_type': 'SecurityEvent',
            'metric': 'FailedLoginAttempts',
            'value': 7
        }
    ]
    
    print("Processing Metrics and Evaluating Alert Rules...")
    print()
    
    for scenario in test_scenarios:
        print(f"Resource: {scenario['resource_id'].split('/')[-1]}")
        print(f"Metric: {scenario['metric']} = {scenario['value']}")
        
        alerts = alerting.process_metric_data(
            scenario['resource_id'],
            scenario['resource_type'],
            scenario['metric'],
            scenario['value']
        )
        
        if alerts:
            print(f"  ⚠️  ALERT TRIGGERED: {alerts[0]['alert_name']} ({alerts[0]['severity']})")
        else:
            print("  ✓ No alerts triggered")
        print()
    
    # Generate report
    print("\nGenerating Alert Report...")
    report = alerting.generate_alert_report(time_window_hours=24)
    
    print(f"\nAlert Summary (Last 24 hours):")
    print(f"  Total Alerts: {report['total_alerts']}")
    print(f"  By Severity: {report['alerts_by_severity']}")
    print(f"  By Resource Type: {report['alerts_by_resource_type']}")
    
    print("\n" + "=" * 80)
    print("Demo Complete - Check alert_config.json and alerts.log for details")
    print("=" * 80)


if __name__ == "__main__":
    simulate_monitoring_scenario()
