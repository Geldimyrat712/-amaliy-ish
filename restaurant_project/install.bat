@echo off
setlocal
cd /d "%~dp0"
title Restoran tizimi - ornatish
echo ============================================================
echo   ZARRIN DASTURXON - Restoran buyurtmalarini boshqarish tizimi
echo   Ornatish (install)
echo ============================================================
echo.

where py >nul 2>nul
if %errorlevel%==0 ( set "PY=py -3" ) else ( set "PY=python" )

%PY% --version
if errorlevel 1 (
    echo [XATO] Python topilmadi. Python 3.12 yoki 3.13 ni https://www.python.org dan ornating
    echo        va ornatishda "Add python.exe to PATH" katagini belgilang.
    goto :fail
)

if not exist "venv\Scripts\python.exe" (
    echo [1/4] Virtual muhit yaratilmoqda...
    %PY% -m venv venv
    if errorlevel 1 goto :fail
) else (
    echo [1/4] Virtual muhit mavjud.
)

call "venv\Scripts\activate.bat"

echo [2/4] Kutubxonalar ornatilmoqda (internet kerak)...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 goto :fail

echo [3/4] Malumotlar bazasi yaratilmoqda...
python manage.py makemigrations accounts menu orders reviews
if errorlevel 1 goto :fail
python manage.py migrate
if errorlevel 1 goto :fail

echo [4/4] Demo malumotlar qoshilmoqda...
python manage.py seed_demo
if errorlevel 1 goto :fail

echo.
echo ============================================================
echo   TAYYOR!  Endi run.bat faylini ishga tushiring.
echo   Admin:  login = admin   parol = admin12345
echo   Mijoz:  login = aziz    parol = demo12345
echo ============================================================
pause
exit /b 0

:fail
echo.
echo [XATO] Ornatish yakunlanmadi. Yuqoridagi xabarni oqing.
pause
exit /b 1
