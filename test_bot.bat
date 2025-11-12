@echo off
echo Testing bot startup...
start /B python gold_bot.py
timeout /t 10 /nobreak >nul
taskkill /f /im python.exe >nul 2>&1
echo Test completed