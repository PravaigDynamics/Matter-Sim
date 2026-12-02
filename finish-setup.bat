@echo off
REM Finish setup by running the automated script that handles sudo passwords

echo =========================================
echo Finishing MatterSim Setup
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set REMOTE_DIR=mattersim-deployment

echo Transferring updated setup script...
scp deployment\server-setup-auto.sh %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/deployment/

echo.
echo Running final setup steps (service creation and startup)...
echo This will complete in about 1 minute...
echo.

ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && bash deployment/server-setup-auto.sh"

echo.
echo =========================================
echo Setup Complete!
echo =========================================
echo.
echo Application should be at: http://%SERVER_IP%:8501
echo.

timeout /t 3 /nobreak >nul
start http://%SERVER_IP%:8501

pause
