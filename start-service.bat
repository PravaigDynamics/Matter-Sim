@echo off
REM Start the MatterSim service

echo =========================================
echo Starting MatterSim Service
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan

echo This will:
echo  1. Copy systemd service file
echo  2. Enable and start the service
echo  3. Open firewall port
echo  4. Check service status
echo.

echo Transferring and starting service...
ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/mattersim-deployment && echo '<YOUR_SERVER_PASSWORD>' | sudo -S cp deployment/mattersim.service /etc/systemd/system/ && echo '<YOUR_SERVER_PASSWORD>' | sudo -S systemctl daemon-reload && echo '<YOUR_SERVER_PASSWORD>' | sudo -S systemctl enable mattersim && echo '<YOUR_SERVER_PASSWORD>' | sudo -S systemctl restart mattersim && sleep 3 && echo '<YOUR_SERVER_PASSWORD>' | sudo -S systemctl status mattersim --no-pager"

echo.
echo Opening firewall port...
ssh %SERVER_USER%@%SERVER_IP% "sudo ufw allow 8501/tcp 2>/dev/null || echo 'Firewall not active'"

echo.
echo =========================================
echo Service Started!
echo =========================================
echo.
echo Application is at: http://%SERVER_IP%:8501
echo.
echo Opening in browser...
timeout /t 2 /nobreak >nul
start http://%SERVER_IP%:8501

pause
