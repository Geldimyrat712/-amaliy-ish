@echo off
setlocal
cd /d "%~dp0"
title Restoran tizimi - server

if not exist "venv\Scripts\python.exe" (
    echo Virtual muhit topilmadi. Avval install.bat ni ishga tushirilmoqda...
    call install.bat
)
if not exist "db.sqlite3" (
    echo Malumotlar bazasi topilmadi. install.bat ni ishga tushiring.
    pause
    exit /b 1
)

call "venv\Scripts\activate.bat"
echo Server ishga tushmoqda: http://127.0.0.1:8000/
echo Toxtatish uchun: CTRL + C
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000
pause
