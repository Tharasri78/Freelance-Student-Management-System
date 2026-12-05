@echo off
setlocal
title New Premier Training Centre - Blue A5 Receipt V6
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (set "PY=py") else (
  where python >nul 2>nul
  if %errorlevel%==0 (set "PY=python") else (
    echo Python 3.12 is not installed.
    echo Download: https://www.python.org/downloads/release/python-31210/
    echo Tick "Add python.exe to PATH".
    pause
    exit /b 1
  )
)

echo Installing required packages...
%PY% -m pip install --upgrade pillow reportlab pyinstaller
if errorlevel 1 goto FAIL

echo Building NewPremierReceipt.exe...
%PY% -m PyInstaller --noconfirm --clean --onefile --windowed ^
 --name NewPremierReceipt ^
 --add-data "Receipt Final-Blue.png;." ^
 receipt_app.py
if errorlevel 1 goto FAIL

echo.
echo BUILD SUCCESSFUL
echo EXE: %CD%\dist\NewPremierReceipt.exe
pause
exit /b 0

:FAIL
echo.
echo BUILD FAILED
pause
exit /b 1
