@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ======================================================================
echo   Make VSO - Build Dist (Protected / Obfuscated Build)
echo ======================================================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.
    pause
    exit /b 1
)

python build_obfuscated.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Build failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
pause
