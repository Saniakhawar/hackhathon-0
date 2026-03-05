@echo off
REM WhatsApp Watcher Startup Script
REM Silver Tier - AI Employee

echo.
echo ========================================
echo   AI Employee - WhatsApp Watcher
echo ========================================
echo.

REM Check for Playwright
python -c "import playwright" 2>nul
if errorlevel 1 (
    echo ERROR: Playwright not installed
    echo.
    echo Install with: pip install playwright
    echo Then run: playwright install
    echo.
    pause
    exit /b 1
)

REM Run watcher
cd /d "%~dp0"
python watchers\whatsapp_watcher.py

echo.
echo WhatsApp Watcher stopped.
pause
