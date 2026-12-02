@echo off
REM FINAL FIX - Install PyTorch CPU BEFORE MatterSim

echo =========================================
echo MatterSim FINAL FIX - Correct Order
echo =========================================
echo.
echo This fixes the installation order:
echo   1. Clean everything
echo   2. Install PyTorch CPU FIRST
echo   3. Then install MatterSim (without deps)
echo   4. Then install other packages
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set REMOTE_DIR=mattersim-deployment

echo WARNING: This will clean everything and reinstall!
pause

echo.
echo Step 1: Cleaning server completely...
ssh %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && rm -rf venv && python3 -m pip cache purge && sudo apt-get clean"

echo.
echo Step 2: Checking disk space after cleanup...
ssh %SERVER_USER%@%SERVER_IP% "df -h | grep -E 'Filesystem|/$'"

echo.
echo Step 3: Transferring corrected installation script...
scp deployment\server-setup-auto.sh %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/deployment/
scp mattersim-app\requirements-cpu.txt %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/mattersim-app/

echo.
echo Step 4: Running corrected installation (PyTorch CPU installed FIRST)...
echo This will take 10-15 minutes...
echo.
ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && chmod +x deployment/server-setup-auto.sh && bash deployment/server-setup-auto.sh"

echo.
echo =========================================
echo Installation Complete!
echo =========================================
echo.
echo Application at: http://%SERVER_IP%:8501
echo.

set /p OPEN="Open browser? (Y/N): "
if /i "%OPEN%"=="Y" start http://%SERVER_IP%:8501

pause
