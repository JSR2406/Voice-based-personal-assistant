@echo off
:: Standard-user launcher. Never self-elevates or runs PowerShell.
cd /d "%~dp0"
if not exist "venv\Scripts\activate.bat" (
    echo Set up the virtual environment as described in README.md.
    exit /b 1
)
call "venv\Scripts\activate.bat"
python main.py %*
