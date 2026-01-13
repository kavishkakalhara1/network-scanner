@echo off
REM ========================================
REM Network Scanner - Build Script
REM Creates standalone executable
REM ========================================

echo.
echo ==========================================
echo  NETWORK SCANNER - BUILD SCRIPT
echo ==========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

REM Check/Install PyInstaller
echo Checking PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Create assets and icon if not exists
if not exist "assets\icon.ico" (
    echo Generating application icon...
    pip install pillow >nul 2>&1
    python assets\create_icon.py
)

REM Clean previous builds
echo Cleaning previous builds...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist

REM Build the executable
echo.
echo Building executable...
echo.
pyinstaller NetworkScanner.spec --clean

REM Check if build was successful
if exist "dist\NetworkScanner.exe" (
    echo.
    echo ==========================================
    echo  BUILD SUCCESSFUL!
    echo ==========================================
    echo.
    echo Executable created at: dist\NetworkScanner.exe
    echo.
    
    REM Create output folder with organized structure
    if not exist "release" mkdir release
    copy "dist\NetworkScanner.exe" "release\" >nul
    copy "README.md" "release\" >nul
    copy "assets\icon.ico" "release\" >nul
    
    echo Release package created in: release\
    echo.
) else (
    echo.
    echo ERROR: Build failed!
    echo Check the error messages above.
    echo.
)

pause
