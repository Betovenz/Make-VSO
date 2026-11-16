@echo off
chcp 65001 >nul
title Voice Sandbox - Test Server
cd /d "%~dp0"

echo ========================================================
echo         Voice Sandbox - เริ่มต้นระบบทดสอบ (Test Server)
echo ========================================================
echo.

REM 1. Check Python
python --version >nul 2>&1
if not errorlevel 1 goto :python_ok
echo [ERROR] ไม่พบ Python ในเครื่อง กรุณาติดตั้ง Python 3.10 ขึ้นไป
echo และอย่าลืมติ๊กถูก "Add Python to PATH" ตอนติดตั้ง
echo.
pause
exit /b 1
:python_ok

REM 2. Check .env
if exist ".env" goto :env_ok
echo [INFO] ไม่พบไฟล์ .env ทำการคัดลอกจาก .env.example ให้อัตโนมัติ...
copy .env.example .env >nul
echo [!] สร้างไฟล์ .env สำเร็จ
echo.
:env_ok

REM Check GOOGLE_API_KEY
findstr /R "^GOOGLE_API_KEY=..*" .env >nul 2>&1
if not errorlevel 1 goto :key_ok
echo --------------------------------------------------------
echo [คำเตือน] ยังไม่ได้ใส่ GOOGLE_API_KEY ในไฟล์ .env
echo ขอรับ API key ฟรีได้ที่: https://aistudio.google.com/apikey
echo แล้วนำมาใส่ที่ GOOGLE_API_KEY= ในไฟล์ .env
echo --------------------------------------------------------
echo.
:key_ok

REM 3. Check .venv
if exist ".venv\Scripts\python.exe" goto :venv_ready
echo [INFO] กำลังสร้าง Virtual Environment (.venv)...
python -m venv .venv
if errorlevel 1 goto :venv_err
echo [INFO] กำลังติดตั้ง Dependencies...
call ".venv\Scripts\python.exe" -m pip install --upgrade pip
if exist "requirements-dev.txt" (
    call ".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
) else (
    call ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)
echo [INFO] ติดตั้ง Dependencies เรียบร้อยแล้ว!
echo.
goto :venv_ready

:venv_err
echo [ERROR] ไม่สามารถสร้าง .venv ได้
pause
exit /b 1

:venv_ready

REM 4. Open browser
echo [INFO] กำลังเปิด Browser ไปที่ http://localhost:8000 ...
start "" http://localhost:8000

REM 5. Run uvicorn server
echo [INFO] กำลังเริ่มทำงาน Uvicorn Server...
echo   - Sandbox URL:     http://localhost:8000
echo   - Public Test UI:  http://localhost:8000/test
echo.
echo กด Ctrl+C เพื่อหยุดการทำงานของเซิร์ฟเวอร์
echo ========================================================
echo.

".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --port 8000

if errorlevel 1 (
    echo.
    echo [ERROR] เซิร์ฟเวอร์หยุดทำงานเนื่องจากมีข้อผิดพลาด
    pause
)