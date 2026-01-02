@echo off
chcp 65001 >nul
echo ========================================
echo   AI Resume Optimizer - Server Starting
echo ========================================
echo.

REM Get local IP address
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do (
    set IP=%%a
    goto :found
)
:found
set IP=%IP:~1%

echo Starting server...
echo.
echo ========================================
echo   Access URLs:
echo ========================================
echo.
echo   Local: http://localhost:5000
echo   Network: http://%IP%:5000
echo.
echo   For PPT use: http://%IP%:5000
echo.
echo ========================================
echo   Press Ctrl+C to stop
echo ========================================
echo.

python app.py

pause

