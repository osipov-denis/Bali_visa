@echo off
setlocal enabledelayedexpansion

REM ============================================================
REM AFK Beads Agent Runner - Windows Version
REM ============================================================
REM Executes ONE beads task per run
REM Usage: afk-beads.bat [iterations]
REM   If iterations provided, runs in loop
REM   Otherwise, runs ONCE and exits
REM ============================================================

cd /d "%~dp0"

echo.
echo ============================================================
echo     Beads Task Executor - Windows
echo ============================================================
echo.
echo Working: %CD%
echo Beads DB: .beads\metadata.json
echo.

REM Check if bd command exists
where bd >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: 'bd' command not found
    echo Install from: https://github.com/Beclotide/beads
    exit /b 1
)

REM Get iterations count
set ITERATIONS=1
if not "%1"=="" set ITERATIONS=%1

echo Will execute up to %ITERATIONS% task(s)
echo.

REM Loop for specified iterations
for /L %%i in (1,1,%ITERATIONS%) do (
    echo.
    echo === Iteration %%i of %ITERATIONS% ===
    echo.

    REM Check ready tasks
    cd telegram_bot
    bd ready > ..\ready_tasks.txt
    set /p READY_TASKS=<..\ready_tasks.txt

    echo Ready tasks:
    type ..\ready_tasks.txt
    echo.

    REM Check if any tasks ready
    findstr /C:"Bali_visa-" ..\ready_tasks.txt >nul
    if %errorlevel% neq 0 (
        echo.
        echo ============================================================
        echo     ALL TASKS COMPLETE!
        echo ============================================================
        del ..\ready_tasks.txt
        exit /b 0
    )

    REM Extract first task ID
    for /f "tokens=2" %%a in ('findstr "Bali_visa-" ..\ready_tasks.txt ^| findstr /N "^" ^| findstr "^1:"') do (
        set TASK_ID=%%a
        goto :found_task
    )

    :found_task
    echo Task to execute: !TASK_ID!
    echo.

    REM Create prompt file for this task
    echo # Execute Beads Task: !TASK_ID! > ..\claude_prompt.txt
    echo. >> ..\claude_prompt.txt
    echo Task ID: !TASK_ID! >> ..\claude_prompt.txt
    echo Working Directory: %CD% >> ..\claude_prompt.txt
    echo. >> ..\claude_prompt.txt
    echo ## TDD Workflow: >> ..\claude_prompt.txt
    echo 1. Read: bd show !TASK_ID! >> ..\claude_prompt.txt
    echo 2. Read plan: cat docs/plans/2026-02-03-telegram-bot-mvp.md >> ..\claude_prompt.txt
    echo 3. For each step: Write test -^> FAIL -^> Write code -^> PASS -^> Commit >> ..\claude_prompt.txt
    echo 4. Close: bd update !TASK_ID! --status closed >> ..\claude_prompt.txt
    echo. >> ..\claude_prompt.txt
    echo IMPORTANT: Work only in telegram_bot/, follow TDD strictly >> ..\claude_prompt.txt

    echo.
    echo ============================================================
    echo PROMPT CREATED: ..\claude_prompt.txt
    echo ============================================================
    echo.
    echo Copy this prompt to Claude Code to execute the task.
    echo.
    type ..\claude_prompt.txt
    echo.
    echo ============================================================
    echo.
    echo Press ANY KEY to continue to next task (or Ctrl+C to exit)...
    pause >nul

    cd ..
)

del ready_tasks.txt 2>nul
echo.
echo ============================================================
echo     Completed %ITERATIONS% iteration(s)
echo ============================================================
echo.
