@echo off
REM Complete the installation - install remaining packages and start service

echo =========================================
echo Completing MatterSim Installation
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set REMOTE_DIR=mattersim-deployment

echo Step 1: Installing remaining web app dependencies...
ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && source venv/bin/activate && cd mattersim-app && pip install streamlit plotly py3Dmol loguru tqdm e3nn pydantic"

echo.
echo Step 2: Creating systemd service...
ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && sudo cp deployment/mattersim.service /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable mattersim && sudo systemctl restart mattersim"

echo.
echo Step 3: Checking service status...
timeout /t 5 /nobreak >nul
ssh %SERVER_USER%@%SERVER_IP% "sudo systemctl status mattersim --no-pager"

echo.
echo Step 4: Opening firewall port...
ssh %SERVER_USER%@%SERVER_IP% "sudo ufw allow 8501/tcp 2>/dev/null || echo 'Firewall not active'"

echo.
echo =========================================
echo Installation Complete!
echo =========================================
echo.
echo Application is at: http://%SERVER_IP%:8501
echo.

set /p OPEN="Open in browser? (Y/N): "
if /i "%OPEN%"=="Y" start http://%SERVER_IP%:8501

pause
