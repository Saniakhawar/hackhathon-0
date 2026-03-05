@echo off
REM LinkedIn Manual Poster - Generate posts without automation
echo.
echo ========================================
echo   LinkedIn Post Generator
echo ========================================
echo.
echo This tool generates LinkedIn posts that you can
echo copy and paste directly to LinkedIn.
echo.
echo NO browser automation, NO login issues!
echo.

cd /d "%~dp0"

python mcp_servers\linkedin_manual_poster.py "%CD%"

echo.
echo ========================================
echo  Posts Generated!
echo ========================================
echo.
echo To view and use your posts:
echo.
echo 1. Open the generated files in:
echo    Business\LinkedIn_Posts\
echo.
echo 2. Copy the content from the code block
echo.
echo 3. Go to https://www.linkedin.com
echo.
echo 4. Click "Start a post" and paste
echo.
echo ========================================
echo.
