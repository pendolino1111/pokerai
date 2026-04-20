@echo off
REM PokerAI Setup Script for Windows
REM Usage: setup.cmd

setlocal enabledelayedexpansion

color 0A
title PokerAI Setup - Windows Screenshot Server

echo.
echo ========================================
echo PokerAI Setup - Windows Screenshot Server
echo ========================================
echo.

REM Check Python
echo [1/3] Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo Error: Python not found!
    echo Install from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH"
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo [OK] %PYTHON_VER%

REM Create venv
echo.
echo [2/3] Creating Python virtual environment...
if not exist venv_windows (
    python -m venv venv_windows
    echo [OK] venv_windows created
) else (
    echo [OK] venv_windows already exists
)

REM Install dependencies
echo.
echo [3/3] Installing dependencies...
call venv_windows\Scripts\activate.bat
pip install --upgrade pip setuptools wheel >nul 2>&1
pip install -r ..\requirements_windows.txt

echo.
echo ======================================
echo Setup complete!
echo ======================================
echo.
echo To start the screenshot server:
echo.
echo   1. Run this batch again: setup.cmd
echo   2. Then run: start_server.cmd
echo.
pause
