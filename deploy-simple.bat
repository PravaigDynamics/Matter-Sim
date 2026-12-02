@echo off
REM Simple deployment script for MatterSim
REM This is a simplified version that uses WinSCP or manual file transfer

echo =========================================
echo MatterSim Deployment Helper (Windows)
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set SERVER_PASSWORD=<YOUR_SERVER_PASSWORD>
set REMOTE_DIR=mattersim-deployment

echo Target Server: %SERVER_IP%
echo User: %SERVER_USER%
echo.
echo This script will guide you through the deployment process.
echo.

REM Check if WinSCP is installed
where winscp.com >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo WinSCP found! Using automated transfer...
    goto :winscp_transfer
) else (
    echo WinSCP not found. Using manual instructions...
    goto :manual_instructions
)

:winscp_transfer
echo Creating WinSCP script...
set WINSCP_SCRIPT=%TEMP%\mattersim-winscp.txt

echo option batch abort > %WINSCP_SCRIPT%
echo option confirm off >> %WINSCP_SCRIPT%
echo open scp://%SERVER_USER%:%SERVER_PASSWORD%@%SERVER_IP% >> %WINSCP_SCRIPT%
echo mkdir %REMOTE_DIR% >> %WINSCP_SCRIPT%
echo cd %REMOTE_DIR% >> %WINSCP_SCRIPT%
echo put -r mattersim >> %WINSCP_SCRIPT%
echo put -r mattersim-app >> %WINSCP_SCRIPT%
echo put -r deployment >> %WINSCP_SCRIPT%
echo exit >> %WINSCP_SCRIPT%

echo Transferring files...
winscp.com /script=%WINSCP_SCRIPT%

if %ERRORLEVEL% EQU 0 (
    echo Files transferred successfully!
    del %WINSCP_SCRIPT%
    goto :run_setup
) else (
    echo Transfer failed!
    del %WINSCP_SCRIPT%
    goto :manual_instructions
)

:manual_instructions
echo.
echo =========================================
echo Manual Deployment Instructions
echo =========================================
echo.
echo Since automated transfer is not available, please follow these steps:
echo.
echo 1. Download and install WinSCP from: https://winscp.net/
echo    OR use FileZilla from: https://filezilla-project.org/
echo.
echo 2. Connect to the server:
echo    - Protocol: SFTP or SCP
echo    - Host: %SERVER_IP%
echo    - Username: %SERVER_USER%
echo    - Password: %SERVER_PASSWORD%
echo.
echo 3. Create a directory: %REMOTE_DIR%
echo.
echo 4. Upload these folders to the server:
echo    - mattersim
echo    - mattersim-app
echo    - deployment
echo.
echo 5. Open PuTTY or Windows Terminal and SSH to the server:
echo    ssh %SERVER_USER%@%SERVER_IP%
echo.
echo 6. Run the setup script:
echo    cd ~/%REMOTE_DIR%
echo    chmod +x deployment/server-setup.sh
echo    bash deployment/server-setup.sh
echo.
echo 7. Once complete, access the application at:
echo    http://%SERVER_IP%:8501
echo.
pause
exit /b 0

:run_setup
echo.
echo Running setup script on server...
echo This will take several minutes...
echo.

REM Try to run setup via SSH
where ssh.exe >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo | ssh -o StrictHostKeyChecking=no %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && chmod +x deployment/server-setup.sh && bash deployment/server-setup.sh"
    if %ERRORLEVEL% EQU 0 (
        goto :success
    ) else (
        echo Setup script failed. Please run manually.
        goto :manual_setup
    )
) else (
    echo SSH not found in PATH.
    goto :manual_setup
)

:manual_setup
echo.
echo Please complete the setup manually:
echo.
echo 1. Open PuTTY or Windows Terminal
echo 2. Connect to: ssh %SERVER_USER%@%SERVER_IP%
echo 3. Run these commands:
echo    cd ~/%REMOTE_DIR%
echo    chmod +x deployment/server-setup.sh
echo    bash deployment/server-setup.sh
echo.
pause
exit /b 0

:success
echo.
echo =========================================
echo Deployment Complete!
echo =========================================
echo.
echo Application is accessible at:
echo    http://%SERVER_IP%:8501
echo.
echo To manage the service, SSH to the server and use:
echo    sudo systemctl status mattersim    (check status)
echo    sudo systemctl restart mattersim   (restart)
echo    sudo journalctl -u mattersim -f    (view logs)
echo.

REM Ask to open browser
set /p OPEN_BROWSER="Open application in browser? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" (
    start http://%SERVER_IP%:8501
)

pause
