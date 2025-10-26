@echo off
REM Photo to Game - Quick Start Script
REM This script starts the Flask server

echo ============================================================
echo Photo to Playable Game - Starting Server
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please run setup.bat first
    echo.
    pause
    exit /b 1
)

REM Check if .env has API keys
findstr /C:"your_gemini_api_key_here" .env >nul 2>&1
if not errorlevel 1 (
    echo [WARNING] API keys might not be configured!
    echo.
    echo Make sure you've added your API keys to .env file
    echo.
    set /p CONTINUE="Continue anyway? (y/n): "
    if /i not "%CONTINUE%"=="y" (
        echo.
        echo Opening .env file for editing...
        notepad .env
        echo.
        echo Please restart this script after saving your API keys
        pause
        exit /b 0
    )
)

echo Starting Flask server...
echo.
echo The server will run on: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
echo ============================================================
echo.

REM Start the Flask app
python app.py

pause
