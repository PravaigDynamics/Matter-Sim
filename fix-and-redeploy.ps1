# MatterSim - Automated Fix and Redeploy Script
# Fixes disk space issue by using CPU-only PyTorch

param(
    [string]$ServerIP = "192.168.0.236",
    [string]$ServerUser = "giritharan",
    [string]$ServerPassword = "<YOUR_SERVER_PASSWORD>"
)

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "MatterSim Automated Fix & Redeploy" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "This script will:" -ForegroundColor Yellow
Write-Host "  1. Clean up failed installation" -ForegroundColor Yellow
Write-Host "  2. Transfer CPU-only requirements" -ForegroundColor Yellow
Write-Host "  3. Retry deployment with smaller packages" -ForegroundColor Yellow
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

$RemoteAppDir = "mattersim-deployment"

# Function to execute SSH command
function Invoke-SSHCommand {
    param(
        [string]$Command,
        [string]$Description
    )

    if ($Description) {
        Write-Host $Description -ForegroundColor Yellow
    }

    Write-Host "Executing: $Command" -ForegroundColor Gray

    # Create a temporary expect-like script to handle password
    $result = & cmd /c "echo $ServerPassword | ssh -o StrictHostKeyChecking=no -tt ${ServerUser}@${ServerIP} `"$Command`" 2>&1"

    if ($LASTEXITCODE -ne 0 -and $LASTEXITCODE -ne 255) {
        Write-Host "Warning: Command returned exit code $LASTEXITCODE" -ForegroundColor Yellow
    }

    return $result
}

# Step 1: Clean up failed installation on server
Write-Host "Step 1: Cleaning up failed installation on server..." -ForegroundColor Green
Write-Host ""

$cleanupCommands = @(
    "cd ~/${RemoteAppDir} && rm -rf venv",
    "python3 -m pip cache purge 2>/dev/null || true",
    "df -h | grep -E 'Filesystem|/$'"
)

foreach ($cmd in $cleanupCommands) {
    Invoke-SSHCommand -Command $cmd
    Start-Sleep -Seconds 1
}

Write-Host ""
Write-Host "Cleanup completed!" -ForegroundColor Green
Write-Host ""

# Step 2: Transfer updated files
Write-Host "Step 2: Transferring CPU-only requirements file..." -ForegroundColor Green

try {
    # Transfer CPU requirements
    $scpCmd = "echo $ServerPassword | scp -o StrictHostKeyChecking=no mattersim-app\requirements-cpu.txt ${ServerUser}@${ServerIP}:~/${RemoteAppDir}/mattersim-app/"
    Write-Host "Transferring requirements-cpu.txt..." -ForegroundColor Gray
    & cmd /c $scpCmd

    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ requirements-cpu.txt transferred" -ForegroundColor Green
    }

    # Transfer updated setup script
    $scpCmd = "echo $ServerPassword | scp -o StrictHostKeyChecking=no deployment\server-setup.sh ${ServerUser}@${ServerIP}:~/${RemoteAppDir}/deployment/"
    Write-Host "Transferring updated setup script..." -ForegroundColor Gray
    & cmd /c $scpCmd

    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ server-setup.sh transferred" -ForegroundColor Green
    }

} catch {
    Write-Host "ERROR: File transfer failed" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Files transferred successfully!" -ForegroundColor Green
Write-Host ""

# Step 3: Run the setup script again
Write-Host "Step 3: Running installation with CPU-only packages..." -ForegroundColor Green
Write-Host "This will take 10-15 minutes. Please wait..." -ForegroundColor Yellow
Write-Host ""

$setupCommand = "cd ~/${RemoteAppDir} && chmod +x deployment/server-setup.sh && bash deployment/server-setup.sh"

Write-Host "Starting installation..." -ForegroundColor Yellow
Write-Host ""

# Run the setup script and show output in real-time
$pinfo = New-Object System.Diagnostics.ProcessStartInfo
$pinfo.FileName = "cmd.exe"
$pinfo.Arguments = "/c echo $ServerPassword | ssh -o StrictHostKeyChecking=no -tt ${ServerUser}@${ServerIP} `"$setupCommand`""
$pinfo.UseShellExecute = $false
$pinfo.RedirectStandardOutput = $false
$pinfo.RedirectStandardError = $false

$p = New-Object System.Diagnostics.Process
$p.StartInfo = $pinfo
$p.Start() | Out-Null
$p.WaitForExit()

Write-Host ""

# Step 4: Verify installation
Write-Host "Step 4: Verifying installation..." -ForegroundColor Green
Write-Host ""

Start-Sleep -Seconds 3

$statusCheck = Invoke-SSHCommand -Command "sudo systemctl status mattersim --no-pager || true" -Description "Checking service status..."

if ($statusCheck -match "active \(running\)") {
    Write-Host ""
    Write-Host "=========================================" -ForegroundColor Green
    Write-Host "SUCCESS! Deployment Complete!" -ForegroundColor Green
    Write-Host "=========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Application is running at:" -ForegroundColor Yellow
    Write-Host "  http://${ServerIP}:8501" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Opening in browser..." -ForegroundColor Yellow
    Start-Sleep -Seconds 2
    Start-Process "http://${ServerIP}:8501"
} else {
    Write-Host ""
    Write-Host "=========================================" -ForegroundColor Yellow
    Write-Host "Installation completed but service may need attention" -ForegroundColor Yellow
    Write-Host "=========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please check the logs:" -ForegroundColor Yellow
    Write-Host "  ssh ${ServerUser}@${ServerIP}" -ForegroundColor Gray
    Write-Host "  sudo journalctl -u mattersim -n 50" -ForegroundColor Gray
    Write-Host ""
}

Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Yellow
Write-Host "  Check status:  ssh ${ServerUser}@${ServerIP} 'sudo systemctl status mattersim'" -ForegroundColor Gray
Write-Host "  View logs:     ssh ${ServerUser}@${ServerIP} 'sudo journalctl -u mattersim -f'" -ForegroundColor Gray
Write-Host "  Restart:       ssh ${ServerUser}@${ServerIP} 'sudo systemctl restart mattersim'" -ForegroundColor Gray
Write-Host ""
