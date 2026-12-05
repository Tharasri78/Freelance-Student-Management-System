@echo off
setlocal EnableDelayedExpansion

title New Premier CNC Student Management - Install and Build

echo ============================================================
echo  NEW PREMIER CNC STUDENT MANAGEMENT SYSTEM
echo  Client Installation and Build Script
echo ============================================================
echo.
echo  This script will:
echo   1. Check Python 3.11+ is installed
echo   2. Check Node.js 18+ is installed
echo   3. Install Python dependencies
echo   4. Install Node.js frontend dependencies
echo   5. Build the React frontend
echo   6. Build the Student Management EXE
echo   7. Build the standalone Receipt EXE
echo   8. Create the final dist folder
echo.
echo ============================================================
echo.

:: ============================================================
:: STEP 0 - Set working directory to script location
:: ============================================================
cd /d "%~dp0"
echo [INFO] Working directory: %CD%
echo.

:: ============================================================
:: STEP 1 - Check Python
:: ============================================================
echo [STEP 1] Checking Python installation...
python --version > nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is NOT found in PATH.
    echo.
    echo  Please install Python 3.11 or later from:
    echo    https://www.python.org/downloads/
    echo.
    echo  IMPORTANT: During installation, tick the checkbox:
    echo    "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version') do set PYVER=%%v
echo [OK] Python found: %PYVER%
echo.

:: ============================================================
:: STEP 2 - Check Node.js
:: ============================================================
echo [STEP 2] Checking Node.js installation...
node --version > nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js is NOT found in PATH.
    echo.
    echo  Please install Node.js 18+ (LTS) from:
    echo    https://nodejs.org/en/download/
    echo.
    pause
    exit /b 1
)

node --version > "%TEMP%\node_ver.txt" 2>&1
set /p NODEVER=<"%TEMP%\node_ver.txt"
del "%TEMP%\node_ver.txt" > nul 2>&1
echo [OK] Node.js found: %NODEVER%

npm --version > nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] npm is NOT found. Please reinstall Node.js.
    pause
    exit /b 1
)
npm --version > "%TEMP%\npm_ver.txt" 2>&1
set /p NPMVER=<"%TEMP%\npm_ver.txt"
del "%TEMP%\npm_ver.txt" > nul 2>&1
echo [OK] npm found: %NPMVER%
echo.

:: ============================================================
:: STEP 3 - Install Python dependencies
:: ============================================================
echo [STEP 3] Installing Python dependencies...
echo  Running: pip install -r requirements.txt
echo.
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Failed to install Python dependencies.
    echo  Please check your internet connection and try again.
    pause
    exit /b 1
)
echo.
echo [OK] Python dependencies installed successfully.
echo.

:: ============================================================
:: STEP 4 - Install Node.js frontend dependencies
:: ============================================================
echo [STEP 4] Installing Node.js frontend dependencies...
echo  Running: npm ci (inside frontend\)
echo.
cd frontend
npm ci
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [WARNING] npm ci failed. Trying npm install instead...
    npm install
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to install frontend Node.js dependencies.
        echo  Please check your internet connection and try again.
        cd ..
        pause
        exit /b 1
    )
)
cd ..
echo.
echo [OK] Node.js dependencies installed successfully.
echo.

:: ============================================================
:: STEP 5 - Build React frontend
:: ============================================================
echo [STEP 5] Building React frontend...
echo  Running: npm run build (inside frontend\)
echo.
cd frontend
npm run build
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] React frontend build failed.
    echo  Check the error messages above for details.
    cd ..
    pause
    exit /b 1
)
cd ..
echo.
echo [OK] React frontend built successfully (frontend\dist\).
echo.

:: ============================================================
:: STEP 6 - Build Student Management EXE
:: ============================================================
echo [STEP 6] Building Student Management EXE (PyInstaller)...
echo  Running: pyinstaller NewPremierCNC_StudentManagement.spec
echo.

:: Clean previous build artifacts to ensure a fresh build
if exist "build\NewPremierCNC_StudentManagement" (
    echo [INFO] Cleaning previous build directory...
    rmdir /s /q "build\NewPremierCNC_StudentManagement"
)
if exist "dist\NewPremierCNC_StudentManagement" (
    echo [INFO] Cleaning previous dist directory...
    rmdir /s /q "dist\NewPremierCNC_StudentManagement"
)

pyinstaller NewPremierCNC_StudentManagement.spec --noconfirm
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Student Management EXE build failed.
    echo  Check the error messages above for details.
    pause
    exit /b 1
)
echo.
echo [OK] Student Management EXE built successfully.
echo.

:: ============================================================
:: STEP 7 - Build standalone Receipt EXE
:: ============================================================
echo [STEP 7] Building standalone Receipt EXE (PyInstaller)...
echo  Running: pyinstaller NewPremierReceipt.spec
echo.

:: Clean previous receipt build artifacts
if exist "build\NewPremierReceipt" (
    echo [INFO] Cleaning previous receipt build directory...
    rmdir /s /q "build\NewPremierReceipt"
)
if exist "dist\NewPremierReceipt" (
    echo [INFO] Cleaning previous receipt dist directory...
    rmdir /s /q "dist\NewPremierReceipt"
)

pyinstaller NewPremierReceipt.spec --noconfirm
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Receipt EXE build failed.
    echo  Check the error messages above for details.
    pause
    exit /b 1
)
echo.
echo [OK] Receipt EXE built successfully.
echo.

:: ============================================================
:: STEP 8 - Copy Receipt EXE into Student Management dist
:: ============================================================
echo [STEP 8] Copying NewPremierReceipt.exe into final dist folder...

if exist "dist\NewPremierReceipt.exe" (
    copy /y "dist\NewPremierReceipt.exe" "dist\NewPremierCNC_StudentManagement\NewPremierReceipt.exe" >nul
    echo [OK] NewPremierReceipt.exe copied to dist\NewPremierCNC_StudentManagement\
) else (
    echo [WARNING] dist\NewPremierReceipt.exe not found - skipping copy.
    echo  The receipt app may need to be run separately.
)
echo.

:: ============================================================
:: DONE
:: ============================================================
echo ============================================================
echo  BUILD COMPLETE!
echo ============================================================
echo.
echo  Your application is ready in:
echo    dist\NewPremierCNC_StudentManagement\
echo.
echo  To run the application, open:
echo    dist\NewPremierCNC_StudentManagement\NewPremierCNC_StudentManagement.exe
echo.
echo  The standalone Receipt App is also available as:
echo    dist\NewPremierCNC_StudentManagement\NewPremierReceipt.exe
echo.
echo ============================================================
echo.
pause
