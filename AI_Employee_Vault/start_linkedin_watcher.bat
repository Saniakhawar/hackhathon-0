@echo off
REM Start LinkedIn Watcher - Silver Tier
REM This script starts the LinkedIn watcher to monitor for notifications and messages

echo.
echo ========================================
echo   AI Employee - LinkedIn Watcher
echo ========================================
echo.

cd /d "%~dp0"

echo Starting LinkedIn Watcher...
echo Vault: %CD%
echo Session: %CD%\.linkedin_session
echo.
echo NOTE: First run will require LinkedIn login
echo Session will be saved for future runs
echo.

python watchers\linkedin_watcher.py "%CD%"

if errorlevel 1 (
    echo.
    echo LinkedIn Watcher exited with error.
    echo Check the logs above for details.
    pause
)
