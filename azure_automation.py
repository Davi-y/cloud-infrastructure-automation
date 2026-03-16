#!/usr/bin/env python3
"""
Azure Cloud Infrastructure Automation & Monitoring Platform
Author: Diksha Yadav
Description: Enterprise-grade automation framework for Azure resource deployment and monitoring
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import subprocess
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('azure_automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AzureAutomation:
    """Main class for Azure infrastructure automation and monitoring"""
    
    def __init__(self, subscription_id: str, resource_group: str, location: str = "eastus"):
        self.subscription_id = subscription_id
        self.resource_group = resource_group
        self.location = location
        self.deployment_history = []
        
    def execute_az_command(self, command: List[str]) -> Dict:
        """Execute Azure CLI command and return JSON output"""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )
            
            if result.stdout.strip():
                return {
                    'success': True,
                    'data': json.loads(result.stdout) if result.stdout else None,
                    'message': 'Command executed successfully'
                }
            return {'success': True, 'data': None, 'message': 'Command completed'}
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Command failed: {e.stderr}")
            return {
                'success': False,
                'error': e.stderr,
                'message': 'Command execution failed'
            }
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {str(e)}")
            return {
                'success': True,
                'data': result.stdout,
                'message': 'Non-JSON output received'
            }
    
    def create_resource_group(self) -> bool:
        """Create Azure resource group"""
        logger.info(f"Creating resource group: {self.resource_group}")
        
        command = [
            'az', 'group', 'create',
            '--name', self.resource_group,
            '--location', self.location,
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        if result['success']:
            logger.info(f"Resource group created: {self.resource_group}")
            self.deployment_history.append({
                'timestamp': datetime.now().isoformat(),
                'action': 'create_resource_group',
                'resource': self.resource_group,
                'status': 'success'
            })
            return True
        
        logger.error(f"Failed to create resource group: {result.get('error')}")
        return False
    
    def deploy_virtual_machine(self, vm_name: str, vm_size: str = "Standard_B2s",
                               image: str = "UbuntuLTS", admin_username: str = "azureuser") -> Dict:
        """Deploy Azure Virtual Machine"""
        logger.info(f"Deploying VM: {vm_name}")
        
        command = [
            'az', 'vm', 'create',
            '--resource-group', self.resource_group,
            '--name', vm_name,
            '--image', image,
            '--size', vm_size,
            '--admin-username', admin_username,
            '--generate-ssh-keys',
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        if result['success']:
            logger.info(f"VM deployed successfully: {vm_name}")
            self.deployment_history.append({
                'timestamp': datetime.now().isoformat(),
                'action': 'deploy_vm',
                'resource': vm_name,
                'status': 'success',
                'details': result['data']
            })
            return result['data']
        
        logger.error(f"VM deployment failed: {result.get('error')}")
        return None
    
    def deploy_storage_account(self, storage_name: str, sku: str = "Standard_LRS") -> Dict:
        """Deploy Azure Storage Account"""
        logger.info(f"Deploying storage account: {storage_name}")
        
        command = [
            'az', 'storage', 'account', 'create',
            '--name', storage_name,
            '--resource-group', self.resource_group,
            '--location', self.location,
            '--sku', sku,
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        if result['success']:
            logger.info(f"Storage account created: {storage_name}")
            self.deployment_history.append({
                'timestamp': datetime.now().isoformat(),
                'action': 'deploy_storage',
                'resource': storage_name,
                'status': 'success'
            })
            return result['data']
        
        logger.error(f"Storage deployment failed: {result.get('error')}")
        return None
    
    def create_virtual_network(self, vnet_name: str, address_prefix: str = "10.0.0.0/16",
                               subnet_name: str = "default", subnet_prefix: str = "10.0.1.0/24") -> bool:
        """Create Azure Virtual Network"""
        logger.info(f"Creating VNet: {vnet_name}")
        
        command = [
            'az', 'network', 'vnet', 'create',
            '--resource-group', self.resource_group,
            '--name', vnet_name,
            '--address-prefix', address_prefix,
            '--subnet-name', subnet_name,
            '--subnet-prefix', subnet_prefix,
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        if result['success']:
            logger.info(f"VNet created: {vnet_name}")
            return True
        
        return False
    
    def get_resource_metrics(self, resource_id: str, metric_names: List[str],
                            time_grain: str = "PT1M", start_time: Optional[datetime] = None) -> Dict:
        """Retrieve Azure Monitor metrics for a resource"""
        
        if start_time is None:
            start_time = datetime.utcnow() - timedelta(hours=1)
        
        end_time = datetime.utcnow()
        
        command = [
            'az', 'monitor', 'metrics', 'list',
            '--resource', resource_id,
            '--metric', ','.join(metric_names),
            '--interval', time_grain,
            '--start-time', start_time.isoformat(),
            '--end-time', end_time.isoformat(),
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        if result['success']:
            return result['data']
        
        return None
    
    def create_alert_rule(self, alert_name: str, resource_id: str,
                         metric_name: str, threshold: float, operator: str = "GreaterThan") -> bool:
        """Create Azure Monitor alert rule"""
        logger.info(f"Creating alert rule: {alert_name}")
        
        command = [
            'az', 'monitor', 'metrics', 'alert', 'create',
            '--name', alert_name,
            '--resource-group', self.resource_group,
            '--scopes', resource_id,
            '--condition', f"avg {metric_name} {operator} {threshold}",
            '--description', f"Alert when {metric_name} {operator} {threshold}",
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        return result['success']
    
    def list_resources(self) -> List[Dict]:
        """List all resources in the resource group"""
        command = [
            'az', 'resource', 'list',
            '--resource-group', self.resource_group,
            '--output', 'json'
        ]
        
        result = self.execute_az_command(command)
        
        if result['success'] and result['data']:
            return result['data']
        
        return []
    
    def monitor_resource_health(self) -> Dict:
        """Monitor health status of all resources"""
        resources = self.list_resources()
        health_report = {
            'timestamp': datetime.now().isoformat(),
            'total_resources': len(resources),
            'resources': []
        }
        
        for resource in resources:
            health_report['resources'].append({
                'name': resource.get('name'),
                'type': resource.get('type'),
                'location': resource.get('location'),
                'provisioning_state': resource.get('provisioningState', 'Unknown')
            })
        
        logger.info(f"Health check completed: {len(resources)} resources monitored")
        return health_report
    
    def generate_deployment_report(self) -> Dict:
        """Generate comprehensive deployment report"""
        report = {
            'report_generated': datetime.now().isoformat(),
            'subscription_id': self.subscription_id,
            'resource_group': self.resource_group,
            'location': self.location,
            'deployment_history': self.deployment_history,
            'current_resources': self.list_resources(),
            'health_status': self.monitor_resource_health()
        }
        
        # Save report to file
        report_filename = f"deployment_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Deployment report saved: {report_filename}")
        return report
    
    def cleanup_resources(self, confirm: bool = False) -> bool:
        """Delete resource group and all resources"""
        if not confirm:
            logger.warning("Cleanup requires confirmation. Set confirm=True to proceed.")
            return False
        
        logger.info(f"Deleting resource group: {self.resource_group}")
        
        command = [
            'az', 'group', 'delete',
            '--name', self.resource_group,
            '--yes',
            '--no-wait'
        ]
        
        result = self.execute_az_command(command)
        return result['success']


class MonitoringDashboard:
    """Real-time monitoring dashboard for Azure resources"""
    
    def __init__(self, automation: AzureAutomation):
        self.automation = automation
        self.alerts = []
    
    def check_vm_cpu_utilization(self, vm_resource_id: str, threshold: float = 80.0) -> Dict:
        """Monitor VM CPU utilization"""
        metrics = self.automation.get_resource_metrics(
            vm_resource_id,
            ['Percentage CPU'],
            time_grain='PT5M'
        )
        
        if not metrics:
            return {'status': 'error', 'message': 'Failed to retrieve metrics'}
        
        alert_triggered = False
        max_cpu = 0.0
        
        for metric in metrics.get('value', []):
            for timeseries in metric.get('timeseries', []):
                for data_point in timeseries.get('data', []):
                    cpu_value = data_point.get('average', 0)
                    if cpu_value > max_cpu:
                        max_cpu = cpu_value
                    
                    if cpu_value > threshold:
                        alert_triggered = True
        
        result = {
            'resource_id': vm_resource_id,
            'metric': 'CPU',
            'max_value': max_cpu,
            'threshold': threshold,
            'alert_triggered': alert_triggered,
            'timestamp': datetime.now().isoformat()
        }
        
        if alert_triggered:
            self.alerts.append(result)
            logger.warning(f"ALERT: CPU utilization exceeded threshold: {max_cpu}%")
        
        return result
    
    def generate_monitoring_report(self) -> Dict:
        """Generate comprehensive monitoring report"""
        health_status = self.automation.monitor_resource_health()
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'health_status': health_status,
            'active_alerts': self.alerts,
            'alert_count': len(self.alerts)
        }
        
        return report


def main():
    """Main execution function with example usage"""
    
    # Configuration
    SUBSCRIPTION_ID = "your-subscription-id"
    RESOURCE_GROUP = "rg-demo-automation"
    LOCATION = "eastus"
    
    print("=" * 80)
    print("Azure Cloud Infrastructure Automation & Monitoring Platform")
    print("Author: Diksha Yadav")
    print("=" * 80)
    print()
    
    # Initialize automation
    azure = AzureAutomation(SUBSCRIPTION_ID, RESOURCE_GROUP, LOCATION)
    
    print("1. Creating Resource Group...")
    # azure.create_resource_group()
    print("   [DEMO MODE] Resource group creation simulated")
    
    print("\n2. Deploying Virtual Network...")
    # azure.create_virtual_network("vnet-demo", "10.0.0.0/16")
    print("   [DEMO MODE] VNet creation simulated")
    
    print("\n3. Deploying Virtual Machine...")
    # vm_details = azure.deploy_virtual_machine("vm-demo-web", "Standard_B2s")
    print("   [DEMO MODE] VM deployment simulated")
    
    print("\n4. Deploying Storage Account...")
    # storage = azure.deploy_storage_account("stdemostorage001")
    print("   [DEMO MODE] Storage deployment simulated")
    
    print("\n5. Monitoring Resource Health...")
    # health = azure.monitor_resource_health()
    print("   [DEMO MODE] Health monitoring simulated")
    
    print("\n6. Generating Deployment Report...")
    # report = azure.generate_deployment_report()
    print("   [DEMO MODE] Report generation simulated")
    
    # Initialize monitoring dashboard
    dashboard = MonitoringDashboard(azure)
    
    print("\n7. Setting up Monitoring Dashboard...")
    print("   [DEMO MODE] Dashboard initialized")
    
    print("\n" + "=" * 80)
    print("AUTOMATION COMPLETE")
    print("=" * 80)
    print("\nFeatures Demonstrated:")
    print("  ✓ Resource group management")
    print("  ✓ VM deployment automation")
    print("  ✓ Storage account provisioning")
    print("  ✓ Virtual network configuration")
    print("  ✓ Azure Monitor integration")
    print("  ✓ Alert rule creation")
    print("  ✓ Health monitoring")
    print("  ✓ Automated reporting")
    print("\nNote: Uncomment Azure CLI commands for actual deployment")
    print("      Ensure you're logged in with 'az login' first")


if __name__ == "__main__":
    main()
