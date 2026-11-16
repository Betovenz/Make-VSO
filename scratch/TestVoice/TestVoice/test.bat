@echo off
chcp 65001 >nul
cd /d "%~dp0"

if "%1"=="pytest" goto :pytest
if "%1"=="unit" goto :pytest

call "%~dp0run_test.bat" %*
exit /b %errorlevel%

:pytest
echo [INFO] กำลังรัน Pytest Unit Tests...
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m pytest -v
) else (
    python -m pytest -v
)
pause