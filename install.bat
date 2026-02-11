@echo off
title Discord RAT - Windows Installer
color 0A

echo ==========================================
echo    Discord RAT - Windows Installer
echo ==========================================
echo.

:: Check for Python
echo [*] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Python not found! Please install Python 3.10+ from python.org
    echo [!] Make sure to check "Add Python to PATH" during installation!
    pause
    exit /b 1
)

:: Upgrade pip
echo [*] Upgrading pip...
python -m pip install --upgrade pip

:: Install dependencies
echo [*] Installing dependencies...
pip install discord.py requests aiohttp psutil Pillow pynput
pip install pywin32 pyautogui cryptography
pip install sounddevice scipy opencv-python

:: Done
echo.
echo ==========================================
echo    Installation Complete!
echo ==========================================
echo.
echo Next steps:
echo   1. Edit config.py with your Discord credentials
echo   2. Run: python bot.py
echo.
pause