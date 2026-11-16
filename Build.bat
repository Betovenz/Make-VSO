@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo ======================================================================
echo   Make VSO - Build Portable Single-File Executable (.exe)
echo ======================================================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] ไม่พบ Python บนระบบนี้ กรุณาติดตั้ง Python 3 แล้วลองใหม่อีกครั้ง
    pause
    exit /b 1
)

python -c "import PyInstaller" >nul 2>nul
if %errorlevel% neq 0 (
    echo [*] กำลังติดตั้ง PyInstaller...
    python -m pip install pyinstaller
    if %errorlevel% neq 0 (
        echo [ERROR] ติดตั้ง PyInstaller ไม่สำเร็จ
        pause
        exit /b 1
    )
)

echo [*] เริ่มกระบวนการสร้าง MakeVSO.exe (Portable Single File)...
echo [*] กรุณารอสักครู่ (ใช้เวลาประมาณ 1-2 นาที)...
echo.

python -m PyInstaller --clean --noconfirm --onefile --console --name "MakeVSO" --add-data "web;web" --collect-all imageio_ffmpeg --collect-all edge_tts --collect-all google.genai --collect-all gtts --hidden-import edge_tts --hidden-import google.genai --hidden-import gtts --exclude-module google.genai.tests server.py

if %errorlevel% neq 0 (
    echo.
    echo ======================================================================
    echo   [X] สร้างไฟล์ไม่สำเร็จ! เกิดข้อผิดพลาดระหว่าง Build
    echo ======================================================================
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo   [OK] สร้าง MakeVSO Portable สำเร็จเรียบร้อย!
echo   [OK] ไฟล์บันทึกไว้ที่: dist\MakeVSO.exe
echo.
echo   คุณสามารถก๊อปปี้ไฟล์ dist\MakeVSO.exe ไปเปิดบนคอมเครื่องอื่นได้ทันที
echo   - เมื่อเปิดไฟล์ โปรแกรมจะรัน Web Server และเปิดบราวเซอร์ให้อัตโนมัติ
echo   - หน้าต่างคอนโซลจะเปิดค้างไว้เพื่อแสดงสถานะการทำงาน
echo   - หากต้องการปิดโปรแกรม ให้กดกากบาท [X] ปิดหน้าต่างคอนโซลได้ทันที
echo ======================================================================
echo.
pause
