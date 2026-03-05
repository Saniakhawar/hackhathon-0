@echo off
REM LinkedIn Login and Auto Post - Complete Workflow
REM This script:
REM 1. Opens LinkedIn in visible browser
REM 2. Waits for you to log in
REM 3. Automatically posts after you're logged in

echo.
echo ============================================================
echo   LINKEDIN AUTO POST - COMPLETE WORKFLOW
echo ============================================================
echo.
echo This will:
echo   1. Open LinkedIn in a browser window
echo   2. You log in with your email/password
echo   3. After login, the script will automatically post
echo.
echo The browser will stay open for 2 minutes for you to log in.
echo.
pause

cd /d "%~dp0"

REM Step 1: Open LinkedIn and wait for login
echo.
echo [STEP 1/3] Opening LinkedIn for login...
echo.
python login_linkedin.py

if errorlevel 1 (
    echo.
    echo Login failed or was cancelled.
    pause
    exit /b 1
)

echo.
echo [STEP 2/3] Now posting to LinkedIn...
echo.

REM Step 2: Post to LinkedIn
python linkedin_auto_post_login.py

if errorlevel 1 (
    echo.
    echo [STEP 3/3] Posting failed. Please check errors above.
    echo.
    pause
    exit /b 1
)

echo.
echo [STEP 3/3] Complete!
echo.
pause
