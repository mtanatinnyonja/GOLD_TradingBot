@echo off
echo ========================================
echo   GOLD Trading Bot - Dashboard Web
echo ========================================
echo.
echo Demarrage du dashboard sur http://127.0.0.1:8050
echo.

cd /d "%~dp0"
python -m core.web_dashboard

pause
