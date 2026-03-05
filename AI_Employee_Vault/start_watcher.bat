@echo off
REM AI Employee - Start File System Watcher (Bronze Tier)
REM This script starts the file system watcher that monitors the Inbox folder

cd /d "%~dp0"

echo.
echo ========================================
echo  AI Employee - File System Watcher
echo  Bronze Tier - Foundation
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

REM Check if watchdog is installed
python -c "import watchdog" >nul 2>&1
if errorlevel 1 (
    echo Installing watchdog dependency...
    pip install watchdog
)

echo Starting watcher...
echo Watching: %CD%\Inbox
echo Action files: %CD%\Needs_Action
echo.
echo Press Ctrl+C to stop
echo.

REM Start the watcher
python watchers\filesystem_watcher.py "%CD%"

pause
