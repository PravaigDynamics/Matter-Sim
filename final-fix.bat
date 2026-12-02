@echo off
REM Final Fix - Clean everything and install CPU-only properly

echo =========================================
echo MatterSim FINAL FIX - CPU Only
echo =========================================
echo.

set SERVER_IP=192.168.0.236
set SERVER_USER=giritharan
set REMOTE_DIR=mattersim-deployment

echo WARNING: This will clean up everything and start fresh!
echo Press Ctrl+C to cancel, or
pause

echo.
echo Step 1: Cleaning up server (removing venv and pip cache)...
ssh %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && rm -rf venv && python3 -m pip cache purge"

echo.
echo Step 2: Checking disk space...
ssh %SERVER_USER%@%SERVER_IP% "df -h | grep -E 'Filesystem|/$'"

echo.
echo Step 3: Transferring corrected files...
scp mattersim-app\requirements-cpu.txt %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/mattersim-app/
scp deployment\server-setup-auto.sh %SERVER_USER%@%SERVER_IP%:~/%REMOTE_DIR%/deployment/

echo.
echo Step 4: Running installation with EXPLICIT CPU-ONLY PyTorch...
echo This will take 10-15 minutes.
echo.
ssh -tt %SERVER_USER%@%SERVER_IP% "cd ~/%REMOTE_DIR% && chmod +x deployment/server-setup-auto.sh && bash deployment/server-setup-auto.sh"

echo.
echo =========================================
echo Done!
echo =========================================
echo.
echo Application should be at: http://%SERVER_IP%:8501
echo.

set /p OPEN_BROWSER="Open in browser? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" start http://%SERVER_IP%:8501

pause
