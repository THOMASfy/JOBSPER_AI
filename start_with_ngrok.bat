@echo off
chcp 65001 >nul
echo ========================================
echo   AI Resume Optimizer - Public Access
echo ========================================
echo.
echo Note: ngrok must be installed first
echo Download: https://ngrok.com/download
echo.
echo Starting server and ngrok tunnel...
echo.

REM Start Flask server in background
start /B python app.py

REM Wait for server to start
timeout /t 3 /nobreak >nul

REM Start ngrok
echo ========================================
echo   Creating public URL...
echo ========================================
echo.

ngrok http 5000

REM Stop Flask server
taskkill /F /IM python.exe >nul 2>&1

pause

