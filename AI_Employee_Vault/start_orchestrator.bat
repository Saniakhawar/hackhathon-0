@echo off
REM AI Employee - Start Orchestrator
REM Processes all pending items in Needs_Action folder

cd /d "%~dp0"

echo.
echo ========================================
echo  AI Employee - Orchestrator
echo ========================================
echo.

REM Check if Claude CLI is available
where claude >nul 2>&1
if errorlevel 1 (
    where qwen >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Neither claude nor qwen CLI found
        echo Please install: npm install -g @anthropic-ai/claude-code
        pause
        exit /b 1
    )
    set CLAUDE_CMD=qwen
) else (
    set CLAUDE_CMD=claude
)

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo Using AI: %CLAUDE_CMD%
echo Processing pending items...
echo.

REM Run orchestrator once
python orchestrator.py "%CD%" --qwen %CLAUDE_CMD%

echo.
echo Done.
pause
