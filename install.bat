@echo off
echo Installing Universal SMS Bulk Tool (8+ Providers)...
echo.
echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH.
    echo Please install Python 3.7 or higher from https://python.org
    pause
    exit /b 1
)
echo.
echo Installing required packages...
pip install -r requirements.txt
echo.
echo Installation complete!
echo.
echo You can now run the tool using: python main.py
echo Or double-click run.bat
echo.
pause
