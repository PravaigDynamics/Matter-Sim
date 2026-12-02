@echo off
REM Quick Fix - Transfer files and run automated setup

echo =========================================
echo MatterSim Quick Fix
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set SERVER_PASSWORD=<YOUR_SERVER_PASSWORD>
set REMOTE_DIR=mattersim-deployment

echo Step 1: Transferring CPU-only requirements...
scp mattersim-app\requirements-cpu.txt %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/mattersim-app/
echo.

echo Step 2: Transferring automated setup script...
scp deployment\server-setup-auto.sh %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/deployment/
echo.

echo Step 3: Running automated installation...
echo This will take 10-15 minutes. The script handles passwords automatically.
echo.
ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && chmod +x deployment/server-setup-auto.sh && bash deployment/server-setup-auto.sh"

echo.
echo =========================================
echo Installation Complete!
echo =========================================
echo.
echo Application should be at: http://%SERVER_IP%:8501
echo.

set /p OPEN_BROWSER="Open in browser? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" start http://%SERVER_IP%:8501

pause
