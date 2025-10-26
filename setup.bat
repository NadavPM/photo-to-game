@echo off
REM Photo to Game - Windows Setup Script
REM This script automates the installation process

echo ============================================================
echo Photo to Playable Game - Setup Script
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.9+ from https://python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [OK] Python detected
python --version
echo.

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] pip is not installed!
    echo.
    echo Please reinstall Python with pip included
    echo.
    pause
    exit /b 1
)

echo [OK] pip detected
pip --version
echo.

REM Install dependencies
echo ============================================================
echo Installing Python dependencies...
echo ============================================================
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install dependencies!
    echo.
    echo Try running: pip install --user -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Installation complete!
echo ============================================================
echo.

REM Check if .env has API keys configured
findstr /C:"your_gemini_api_key_here" .env >nul 2>&1
if not errorlevel 1 (
    echo [WARNING] API keys not configured!
    echo.
    echo Please edit the .env file and add your API keys:
    echo   1. Open .env in Notepad
    echo   2. Replace "your_gemini_api_key_here" with your actual Gemini API key
    echo   3. Replace "your_hyper3d_api_key_here" with your actual Hyper3D key
    echo   4. Save and close
    echo.
    echo Get API keys from:
    echo   - Gemini: https://aistudio.google.com/app/apikey
    echo   - Hyper3D: https://hyper3d.ai/
    echo.
    set /p EDIT_ENV="Would you like to edit .env now? (y/n): "
    if /i "%EDIT_ENV%"=="y" (
        notepad .env
    )
)

echo.
echo ============================================================
echo Ready to run!
echo ============================================================
echo.
echo To start the server, run:
echo   python app.py
echo.
echo Then open your browser to:
echo   http://localhost:5000
echo.
pause
