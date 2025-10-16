@echo off
title Universal SMS Bulk Tool
color 0A
echo.
echo ================================================
echo    Universal SMS Bulk Tool (8+ Providers)
echo ================================================
echo.
echo Supported Providers:
echo - Twilio, ClickSend, Octopush, TextMagic
echo - MessageBird, Nexmo/Vonage, Plivo, Bird.com
echo.
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.7 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo Python found! Checking dependencies...
echo.

REM Check if required files exist
if not exist "main.py" (
    echo ERROR: main.py not found!
    echo Please make sure you're running this from the correct directory.
    echo.
    pause
    exit /b 1
)

if not exist "sms_providers.py" (
    echo ERROR: sms_providers.py not found!
    echo Please make sure you're running this from the correct directory.
    echo.
    pause
    exit /b 1
)

REM Try to install dependencies if requirements.txt exists
if exist "requirements.txt" (
    echo Installing/updating dependencies...
    pip install -r requirements.txt --quiet
    if %errorlevel% neq 0 (
        echo WARNING: Some dependencies might not be installed properly.
        echo You can manually run: pip install -r requirements.txt
        echo.
    ) else (
        echo Dependencies installed successfully!
        echo.
    )
)

echo Starting Universal SMS Bulk Tool...
echo.
echo If the application doesn't start, please check:
echo 1. Python is properly installed
echo 2. All required files are present
echo 3. Dependencies are installed
echo.

REM Start the application
python main.py

REM If we get here, the application has closed
echo.
echo Application closed.
echo.
pause
