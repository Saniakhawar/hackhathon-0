@echo off
REM LinkedIn Watcher Test - First Run with Visible Browser
REM This script runs LinkedIn watcher with visible browser for first-time login

echo.
echo ========================================
echo   LinkedIn Watcher - First Run Test
echo ========================================
echo.
echo This will open a VISIBLE browser window for you to log in.
echo.
echo Steps:
echo 1. Browser window will open
echo 2. LinkedIn.com will load
echo 3. Log in with your credentials
echo 4. Once logged in, watcher will save session
echo 5. Browser will close automatically
echo 6. Future runs will be automatic (no login needed)
echo.
echo Press Ctrl+C to stop the watcher after login.
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak >nul

cd /d "%~dp0"

REM Run LinkedIn watcher - it will detect no session and open visible browser
python watchers\linkedin_watcher.py "%CD%"

if errorlevel 1 (
    echo.
    echo LinkedIn Watcher exited with error.
    echo Check logs above for details.
    pause
)
