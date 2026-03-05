@echo off
REM Start Gmail Watcher - Silver Tier
REM This script starts the Gmail watcher to monitor for new emails

echo.
echo ========================================
echo   AI Employee - Gmail Watcher
echo ========================================
echo.

cd /d "%~dp0"

REM Check if credentials exist (in parent directory)
if not exist "..\credentials.json" (
    echo ERROR: credentials.json not found!
    echo.
    echo Please ensure credentials.json is in the parent directory:
    echo C:\Users\hp\Desktop\FTE_AI_Employee\credentials.json
    echo.
    pause
    exit /b 1
)

echo Starting Gmail Watcher...
echo Credentials: ..\credentials.json
echo Vault: %CD%
echo.
echo NOTE: First run will require OAuth authentication
echo       Visit the URL shown in console to authorize
echo.

python watchers\gmail_watcher.py "%CD%" "..\credentials.json"

if errorlevel 1 (
    echo.
    echo Gmail Watcher exited with error.
    echo Check the logs above for details.
    pause
)
