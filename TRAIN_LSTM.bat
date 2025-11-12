@echo off
chcp 65001 >nul
title GOLD Trading Bot - TRAIN LSTM (Background)

echo.
echo ======================================================================
echo   GOLD TRADING BOT - TRAIN LSTM (Background)
echo ======================================================================
echo.

REM Prefer venv python
SET "ROOT_DIR=%~dp0"
SET "VENV_PY=%ROOT_DIR%goldenv-tf\Scripts\python.exe"
IF EXIST "%VENV_PY%" (
    SET "PY_CMD=%VENV_PY%"
) ELSE (
    SET "PY_CMD=python"
)

echo Using python: %PY_CMD%

REM Basic dependency check
"%PY_CMD%" tools\check_deps.py
if %errorlevel% neq 0 (
    echo [ERROR] Dependencies missing. Run START_BOT.bat or install requirements.txt
    pause
    exit /b 1
)

REM Check TensorFlow
"%PY_CMD%" tools\check_tensorflow.py
if %errorlevel% neq 0 (
    echo [ERROR] TensorFlow not available. LSTM training requires TensorFlow.
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo   Starting LSTM Training in Background
echo ======================================================================
echo.

REM Create logs directory if it doesn't exist
if not exist "%ROOT_DIR%logs" mkdir "%ROOT_DIR%logs"

REM Generate unique log filename
SET LOG_FILE=%ROOT_DIR%logs\lstm_train_%DATE:~-4,4%%DATE:~-10,2%%DATE:~-7,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%.log
SET LOG_FILE=%LOG_FILE: =0%

echo Training started at %DATE% %TIME% - Logs: %LOG_FILE%
echo The training will continue in background. You can close this window.
echo Check logs\lstm_train_*.log for progress and completion status.
echo.

REM Start training in background using PowerShell
powershell -NoProfile -Command "Start-Process '%PY_CMD%' -ArgumentList 'tools/train_lstm_simple.py' -WorkingDirectory '%ROOT_DIR%' -WindowStyle Hidden -RedirectStandardOutput '%LOG_FILE%' -RedirectStandardError '%LOG_FILE%.err'"

echo LSTM training launched in background.
echo Check the log file for progress: %LOG_FILE%
echo.

REM Wait a moment to show the log file location
timeout /t 3 /nobreak >nul

echo Press any key to exit (training continues in background)...
pause >nul