# MatterSim Deployment Script for Windows
# PowerShell script to deploy MatterSim to Ubuntu server

param(
    [string]$ServerIP = "192.168.0.236",
    [string]$ServerUser = "giritharan",
    [string]$ServerPassword = "<YOUR_SERVER_PASSWORD>"
)

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "MatterSim Deployment Script (Windows)" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Target Server: $ServerIP"
Write-Host "User: $ServerUser"
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

$RemoteAppDir = "mattersim-deployment"
$CurrentDir = Get-Location

# Check if required tools are available
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check for SSH
if (!(Get-Command ssh -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: SSH not found. Please install OpenSSH Client:" -ForegroundColor Red
    Write-Host "  Settings > Apps > Optional Features > OpenSSH Client"
    exit 1
}

# Check for SCP
if (!(Get-Command scp -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: SCP not found. Please install OpenSSH Client:" -ForegroundColor Red
    exit 1
}

Write-Host "Prerequisites OK!" -ForegroundColor Green
Write-Host ""

# Function to execute SSH command
function Invoke-SSHCommand {
    param(
        [string]$Command
    )

    $env:SSHPASS = $ServerPassword
    $sshCommand = "ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null ${ServerUser}@${ServerIP} `"$Command`""

    Write-Host "Executing: $Command" -ForegroundColor Gray
    & cmd /c "echo $ServerPassword | ssh -o StrictHostKeyChecking=no ${ServerUser}@${ServerIP} `"$Command`""

    if ($LASTEXITCODE -ne 0) {
        throw "SSH command failed: $Command"
    }
}

# Step 1: Test SSH connection
Write-Host "Step 1: Testing SSH connection..." -ForegroundColor Yellow
try {
    $testResult = & cmd /c "echo $ServerPassword | ssh -o StrictHostKeyChecking=no ${ServerUser}@${ServerIP} `"echo 'SSH connection successful!'`""
    Write-Host $testResult -ForegroundColor Green
} catch {
    Write-Host "ERROR: Cannot connect to server. Please check:" -ForegroundColor Red
    Write-Host "  1. Server IP address is correct"
    Write-Host "  2. Username and password are correct"
    Write-Host "  3. Server is reachable from your network"
    Write-Host "  4. SSH service is running on the server"
    exit 1
}

Write-Host ""

# Step 2: Create deployment directory on server
Write-Host "Step 2: Creating deployment directory on server..." -ForegroundColor Yellow
try {
    Invoke-SSHCommand "mkdir -p ~/${RemoteAppDir}"
    Write-Host "Directory created successfully!" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to create directory" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Step 3: Transfer files
Write-Host "Step 3: Preparing files for transfer..." -ForegroundColor Yellow

# Create temporary deployment directory
$TempDir = Join-Path $env:TEMP "mattersim-deploy-$(Get-Date -Format 'yyyyMMddHHmmss')"
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null

Write-Host "Temporary directory: $TempDir" -ForegroundColor Gray

# Copy mattersim-app
Write-Host "Copying mattersim-app..." -ForegroundColor Gray
Copy-Item -Path ".\mattersim-app" -Destination $TempDir -Recurse -Force

# Copy mattersim core
Write-Host "Copying mattersim..." -ForegroundColor Gray
Copy-Item -Path ".\mattersim" -Destination $TempDir -Recurse -Force

# Copy deployment scripts
Write-Host "Copying deployment scripts..." -ForegroundColor Gray
Copy-Item -Path ".\deployment" -Destination $TempDir -Recurse -Force

Write-Host ""
Write-Host "Transferring files to server (this may take several minutes)..." -ForegroundColor Yellow

# Transfer using SCP
$scpSource = Join-Path $TempDir "*"
$scpDest = "${ServerUser}@${ServerIP}:~/${RemoteAppDir}/"

# Use pscp if available (PuTTY), otherwise use Windows SCP
try {
    # Create a temporary batch file to handle password input
    $batchFile = Join-Path $env:TEMP "deploy-scp.bat"
    @"
@echo off
cd /d "$TempDir"
echo $ServerPassword | scp -r -o StrictHostKeyChecking=no * ${ServerUser}@${ServerIP}:~/${RemoteAppDir}/
"@ | Out-File -FilePath $batchFile -Encoding ASCII

    & cmd /c $batchFile

    if ($LASTEXITCODE -ne 0) {
        throw "SCP transfer failed"
    }

    Remove-Item $batchFile -Force
    Write-Host "Files transferred successfully!" -ForegroundColor Green
} catch {
    Write-Host "ERROR: File transfer failed" -ForegroundColor Red
    Write-Host "You may need to transfer files manually using WinSCP or FileZilla" -ForegroundColor Yellow
    Write-Host "Alternative: Use WSL (Windows Subsystem for Linux) and run deploy.sh" -ForegroundColor Yellow
}

# Clean up temporary directory
Write-Host "Cleaning up temporary files..." -ForegroundColor Gray
Remove-Item -Path $TempDir -Recurse -Force

Write-Host ""

# Step 4: Run setup script on server
Write-Host "Step 4: Running setup script on server..." -ForegroundColor Yellow
Write-Host "This will take several minutes as it installs dependencies..." -ForegroundColor Yellow
try {
    Invoke-SSHCommand "cd ~/${RemoteAppDir} && chmod +x deployment/server-setup.sh && bash deployment/server-setup.sh"
    Write-Host "Setup completed successfully!" -ForegroundColor Green
} catch {
    Write-Host "WARNING: Setup script encountered issues" -ForegroundColor Yellow
    Write-Host "You may need to run it manually:" -ForegroundColor Yellow
    Write-Host "  ssh ${ServerUser}@${ServerIP}" -ForegroundColor Gray
    Write-Host "  cd ~/${RemoteAppDir}" -ForegroundColor Gray
    Write-Host "  bash deployment/server-setup.sh" -ForegroundColor Gray
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Application should be accessible at:" -ForegroundColor Yellow
Write-Host "  http://${ServerIP}:8501" -ForegroundColor Cyan
Write-Host ""
Write-Host "To check the service status:" -ForegroundColor Yellow
Write-Host "  ssh ${ServerUser}@${ServerIP}" -ForegroundColor Gray
Write-Host "  sudo systemctl status mattersim" -ForegroundColor Gray
Write-Host ""
Write-Host "To view logs:" -ForegroundColor Yellow
Write-Host "  ssh ${ServerUser}@${ServerIP}" -ForegroundColor Gray
Write-Host "  sudo journalctl -u mattersim -f" -ForegroundColor Gray
Write-Host ""
Write-Host "To restart the service:" -ForegroundColor Yellow
Write-Host "  ssh ${ServerUser}@${ServerIP}" -ForegroundColor Gray
Write-Host "  sudo systemctl restart mattersim" -ForegroundColor Gray
Write-Host ""

# Optionally open browser
$openBrowser = Read-Host "Would you like to open the application in your browser? (Y/N)"
if ($openBrowser -eq "Y" -or $openBrowser -eq "y") {
    Start-Process "http://${ServerIP}:8501"
}
