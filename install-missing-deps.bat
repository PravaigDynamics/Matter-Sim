@echo off
REM Install missing MatterSim dependencies

echo =========================================
echo Installing Missing MatterSim Dependencies
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan

echo Installing the missing packages needed for calculations...
echo.

ssh %SERVER_USER%@%SERVER_IP% "cd ~/mattersim-deployment && source venv/bin/activate && pip install deprecated torch-ema torch_geometric torch_runstats torchmetrics scikit-learn"

echo.
echo Restarting service to apply changes...
ssh %SERVER_USER%@%SERVER_IP% "echo '<YOUR_SERVER_PASSWORD>' | sudo -S systemctl restart mattersim"

echo.
echo Waiting for service to restart...
timeout /t 5 /nobreak >nul

echo.
echo =========================================
echo Dependencies Installed!
echo =========================================
echo.
echo The app should now work properly.
echo Refresh your browser: http://%SERVER_IP%:8501
echo.

pause
