@echo off
chcp 65001 >nul
echo ========================================
echo   AI Resume Optimizer - Server Starting
echo ========================================
echo.

echo Starting server...
echo.
echo ========================================
echo   Access URL:
echo ========================================
echo.
echo   Local: http://localhost:5000
echo.
echo ========================================
echo   Press Ctrl+C to stop
echo ========================================
echo.

python app.py

pause

