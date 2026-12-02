@echo off
REM MatterSim - Automated Fix and Redeploy (Batch Version)
REM Fixes disk space issue by using CPU-only PyTorch

echo =========================================
echo MatterSim Automated Fix ^& Redeploy
echo =========================================
echo This script will:
echo   1. Clean up failed installation
echo   2. Transfer CPU-only requirements
echo   3. Retry deployment with smaller packages
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set SERVER_PASSWORD=<YOUR_SERVER_PASSWORD>
set REMOTE_DIR=mattersim-deployment

REM Check if we're in the right directory
if not exist "mattersim-app" (
    echo ERROR: Please run this script from D:\Mattersim directory
    pause
    exit /b 1
)

REM Step 1: Clean up on server
echo Step 1: Cleaning up failed installation on server...
echo.

echo Removing old virtual environment...
echo %SERVER_PASSWORD%| ssh -o StrictHostKeyChecking=no %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && rm -rf venv"

echo Clearing pip cache...
echo %SERVER_PASSWORD%| ssh -o StrictHostKeyChecking=no %SERVER_USER%@%SERVER_IP% "python3 -m pip cache purge 2>/dev/null || true"

echo Checking disk space...
echo %SERVER_PASSWORD%| ssh -o StrictHostKeyChecking=no %SERVER_USER%@%SERVER_IP% "df -h | grep -E 'Filesystem|/$'"

echo.
echo Cleanup completed!
echo.

REM Step 2: Transfer updated files
echo Step 2: Transferring CPU-only requirements file...
echo.

echo Transferring requirements-cpu.txt...
echo %SERVER_PASSWORD%| scp -o StrictHostKeyChecking=no mattersim-app\requirements-cpu.txt %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/mattersim-app/

if %ERRORLEVEL% EQU 0 (
    echo OK requirements-cpu.txt transferred
) else (
    echo ERROR: Failed to transfer requirements-cpu.txt
    pause
    exit /b 1
)

echo Transferring updated setup script...
echo %SERVER_PASSWORD%| scp -o StrictHostKeyChecking=no deployment\server-setup.sh %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/deployment/

if %ERRORLEVEL% EQU 0 (
    echo OK server-setup.sh transferred
) else (
    echo ERROR: Failed to transfer server-setup.sh
    pause
    exit /b 1
)

echo.
echo Files transferred successfully!
echo.

REM Step 3: Run setup script
echo Step 3: Running installation with CPU-only packages...
echo This will take 10-15 minutes. Please wait...
echo.

echo %SERVER_PASSWORD%| ssh -o StrictHostKeyChecking=no -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && chmod +x deployment/server-setup.sh && bash deployment/server-setup.sh"

echo.
echo.

REM Step 4: Verify installation
echo Step 4: Verifying installation...
echo.

timeout /t 3 /nobreak >nul

echo Checking service status...
echo %SERVER_PASSWORD%| ssh -o StrictHostKeyChecking=no %SERVER_USER%@%SERVER_IP% "sudo systemctl status mattersim --no-pager || true"

echo.
echo =========================================
echo Deployment Process Complete!
echo =========================================
echo.
echo Application should be accessible at:
echo   http://%SERVER_IP%:8501
echo.
echo To check status:
echo   ssh %SERVER_USER%@%SERVER_IP%
echo   sudo systemctl status mattersim
echo.
echo To view logs:
echo   ssh %SERVER_USER%@%SERVER_IP%
echo   sudo journalctl -u mattersim -f
echo.

set /p OPEN_BROWSER="Open application in browser? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" (
    start http://%SERVER_IP%:8501
)

pause
