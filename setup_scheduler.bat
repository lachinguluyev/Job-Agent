@echo off
echo =========================================
echo   Job Agent - Windows Task Scheduler
echo =========================================
echo.

set SCRIPT_DIR=%~dp0
set TASK_NAME=JobAgentDaily

echo Task will run every day at 09:00 AM
echo Script: %SCRIPT_DIR%main.py
echo.

schtasks /create ^
  /tn "%TASK_NAME%" ^
  /tr "python \"%SCRIPT_DIR%main.py\"" ^
  /sc daily ^
  /st 09:00 ^
  /f

if %ERRORLEVEL% == 0 (
    echo.
    echo [OK] Scheduler created! Job Agent will run daily at 9:00 AM.
    echo.
    echo To run manually right now:
    echo   python main.py
    echo.
    echo To change the time, edit Task Scheduler in Windows.
) else (
    echo.
    echo [ERROR] Could not create scheduler. Try running as Administrator.
)

pause
