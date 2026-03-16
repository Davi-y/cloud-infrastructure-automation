# Azure Infrastructure Deployment Automation Script
# Author: Diksha Yadav
# Description: PowerShell script for automated Azure resource deployment

param(
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroupName,
    
    [Parameter(Mandatory=$true)]
    [string]$Location,
    
    [Parameter(Mandatory=$false)]
    [string]$Environment = "Dev",
    
    [Parameter(Mandatory=$false)]
    [switch]$DeployVM,
    
    [Parameter(Mandatory=$false)]
    [switch]$DeployStorage,
    
    [Parameter(Mandatory=$false)]
    [switch]$DeployVNet
)

# Function to write colored output
function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}

# Function to log actions
function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "$timestamp - $Message"
    Add-Content -Path "deployment.log" -Value $logMessage
    Write-ColorOutput $logMessage "Cyan"
}

# Main deployment script
Write-ColorOutput "`n========================================" "Yellow"
Write-ColorOutput "Azure Infrastructure Deployment" "Yellow"
Write-ColorOutput "========================================`n" "Yellow"

Write-Log "Starting deployment to Resource Group: $ResourceGroupName in $Location"

# Check if Azure CLI is installed
try {
    $azVersion = az --version
    Write-ColorOutput "✓ Azure CLI detected" "Green"
}
catch {
    Write-ColorOutput "✗ Azure CLI not found. Please install Azure CLI." "Red"
    exit 1
}

# Create Resource Group
Write-Log "Creating Resource Group: $ResourceGroupName"
$rgExists = az group exists --name $ResourceGroupName
if ($rgExists -eq "false") {
    az group create --name $ResourceGroupName --location $Location
    Write-ColorOutput "✓ Resource Group created successfully" "Green"
}
else {
    Write-ColorOutput "✓ Resource Group already exists" "Yellow"
}

# Deploy Virtual Network if requested
if ($DeployVNet) {
    Write-Log "Deploying Virtual Network"
    $vnetName = "$ResourceGroupName-vnet"
    
    az network vnet create `
        --resource-group $ResourceGroupName `
        --name $vnetName `
        --address-prefix 10.0.0.0/16 `
        --subnet-name default `
        --subnet-prefix 10.0.1.0/24
    
    Write-ColorOutput "✓ Virtual Network deployed: $vnetName" "Green"
}

# Deploy Storage Account if requested
if ($DeployStorage) {
    Write-Log "Deploying Storage Account"
    $storageName = "$($ResourceGroupName.ToLower() -replace '[^a-z0-9]','')storage"
    
    # Ensure storage name is valid (3-24 chars, lowercase alphanumeric)
    if ($storageName.Length -gt 24) {
        $storageName = $storageName.Substring(0, 24)
    }
    
    az storage account create `
        --name $storageName `
        --resource-group $ResourceGroupName `
        --location $Location `
        --sku Standard_LRS `
        --kind StorageV2
    
    Write-ColorOutput "✓ Storage Account deployed: $storageName" "Green"
}

# Deploy Virtual Machine if requested
if ($DeployVM) {
    Write-Log "Deploying Virtual Machine"
    $vmName = "$ResourceGroupName-vm"
    
    az vm create `
        --resource-group $ResourceGroupName `
        --name $vmName `
        --image UbuntuLTS `
        --size Standard_B2s `
        --admin-username azureuser `
        --generate-ssh-keys `
        --public-ip-sku Standard
    
    Write-ColorOutput "✓ Virtual Machine deployed: $vmName" "Green"
}

# Generate deployment summary
Write-ColorOutput "`n========================================" "Yellow"
Write-ColorOutput "Deployment Summary" "Yellow"
Write-ColorOutput "========================================" "Yellow"

$resources = az resource list --resource-group $ResourceGroupName | ConvertFrom-Json
Write-ColorOutput "`nTotal Resources: $($resources.Count)" "Cyan"

foreach ($resource in $resources) {
    Write-ColorOutput "  - $($resource.name) ($($resource.type))" "White"
}

Write-Log "Deployment completed successfully"
Write-ColorOutput "`n✓ Deployment Complete!`n" "Green"

# Export deployment information
$deploymentInfo = @{
    ResourceGroup = $ResourceGroupName
    Location = $Location
    Environment = $Environment
    DeploymentTime = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    ResourceCount = $resources.Count
    Resources = $resources | Select-Object name, type, location
}

$deploymentInfo | ConvertTo-Json -Depth 10 | Out-File "deployment_summary.json"
Write-ColorOutput "Deployment summary saved to deployment_summary.json" "Cyan"
