@echo off
REM Start PokerAI Screenshot Server on Windows

color 0A
title PokerAI Screenshot Server

echo.
echo =====================================
echo PokerAI Screenshot Server
echo =====================================
echo.
echo Starting screenshot server on http://localhost:9000
echo.

call venv_windows\Scripts\activate.bat
python screenshot_server.py

pause
