@echo off
REM Test Gmail Watcher

echo.
echo ========================================
echo   Testing Gmail Watcher
echo ========================================
echo.

cd /d "%~dp0"

echo Checking credentials...
if exist "..\credentials.json" (
    echo [OK] credentials.json found
    echo.
    echo Starting Gmail Watcher...
    echo.
    python watchers\gmail_watcher.py "%CD%" "..\credentials.json"
) else (
    echo [ERROR] credentials.json NOT found
    echo.
    dir ..\*.json
)

if errorlevel 1 (
    echo.
    echo Test failed.
    pause
)
