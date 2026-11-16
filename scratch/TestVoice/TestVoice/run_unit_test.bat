@echo off
chcp 65001 >nul
title Voice Sandbox - Pytest Unit Tests
cd /d "%~dp0"

echo ========================================================
echo         Voice Sandbox - Pytest Unit Tests
echo ========================================================
echo.

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m pytest -v
) else (
    python -m pytest -v
)

echo.
pause
