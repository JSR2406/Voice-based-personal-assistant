@echo off
:: Run as Administrator (required for global keyboard hotkeys)
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting Administrator privileges...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

cd /d "C:\Users\Janmejay Singh\Desktop\CODING\voice automation"
call venv\Scripts\activate.bat
echo.
echo Starting Voice Automation System...
echo.
python main.py
echo.
echo Session ended.
pause
