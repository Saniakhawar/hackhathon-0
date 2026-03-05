@echo off
REM LinkedIn Auto Poster - Generate and Auto-Post to LinkedIn

echo.
echo ========================================
echo   LinkedIn Auto Poster
echo ========================================
echo.
echo This tool will:
echo 1. Generate a LinkedIn post
echo 2. Create approval request
echo 3. When approved, auto-post to LinkedIn
echo.

cd /d "%~dp0"

:MENU
echo.
echo Select an option:
echo.
echo 1. Generate new LinkedIn post
echo 2. Check approved posts (auto-post now)
echo 3. Run auto-poster daemon (continuous)
echo 4. Exit
echo.
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto GENERATE
if "%choice%"=="2" goto CHECK
if "%choice%"=="3" goto DAEMON
if "%choice%"=="4" goto END
goto MENU

:GENERATE
echo.
python mcp_servers\linkedin_auto_poster.py --generate
echo.
echo Post created in Pending_Approval/ folder
echo Move it to Approved/ when ready to auto-post
pause
goto MENU

:CHECK
echo.
echo Checking for approved posts...
python mcp_servers\linkedin_auto_poster.py
echo.
pause
goto MENU

:DAEMON
echo.
echo Starting auto-poster daemon...
echo Move posts to Approved/ folder to auto-post
echo Press Ctrl+C to stop
echo.
python mcp_servers\linkedin_auto_poster.py --daemon --interval 30
goto MENU

:END
echo.
echo Done.
echo.
