@echo off
chcp 65001 >nul
title GOLD Trading Bot - TRAIN ML

echo.
echo ======================================================================
echo   GOLD TRADING BOT - TRAIN ML (one-click)
echo ======================================================================
echo.

REM Prefer venv python
SET "ROOT_DIR=%~dp0"
SET "VENV_PY=%ROOT_DIR%goldenv\Scripts\python.exe"
IF EXIST "%VENV_PY%" (
    SET "PY_CMD=%VENV_PY%"
) ELSE (
    SET "PY_CMD=python"
)

echo Using python: %PY_CMD%

REM Basic dependency check
"%PY_CMD%" tools\check_deps.py
if %errorlevel% neq 0 (
    echo [ERROR] Dependances manquantes. Lancez START_BOT.bat ou installez requirements.txt
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo   Pipeline de training - options:
echo     1) download_mt5_data.py : telecharger les donnees MT5 (optionnel)
echo     2) train_from_csv.py      : entrainer depuis CSV (rapide)
echo     3) master_training.py --full : pipeline complet (recommandé)
echo ======================================================================
echo.

REM Entrainer via pipeline complet
echo [TRAIN] Lancement du pipeline complet (master_training.py --full)
cd /d "%ROOT_DIR%"
"%PY_CMD%" tools\master_training.py --full data\gold_history_latest.csv

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Training echoue avec le code %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)

echo [OK] Training termine
echo.
pause
@echo off
REM TRAIN_ML.bat - Lance l'entraînement ML avec le CSV data\gold_trading_data_main.csv

SETLOCAL ENABLEDELAYEDEXPANSION

REM Trouver le répertoire du script (racine du repo)
SET ROOT_DIR=%~dp0

REM Utiliser le python du venv s'il existe (évite d'appeler activate)
SET VENV_PY=%ROOT_DIR%goldenv\Scripts\python.exe
IF EXIST "%VENV_PY%" (
    ECHO Using virtualenv python: %VENV_PY%
) ELSE (
    ECHO No virtualenv python found at %VENV_PY%. Using system Python.
    SET VENV_PY=python
    ECHO If you need dependencies, run: pip install -r requirements.txt
)

REM Chemin du CSV à utiliser
SET CSV_PATH=%ROOT_DIR%data\gold_trading_data_main.csv
IF NOT EXIST "%CSV_PATH%" (
    ECHO ERROR: CSV not found: %CSV_PATH%
    PAUSE
    EXIT /B 1
)

REM Préparer le dossier logs
IF NOT EXIST "%ROOT_DIR%logs" (
    MKDIR "%ROOT_DIR%logs"
)

REM Nom de fichier de log (éviter caractères invalides dans la date)
SET LOG_FILE=%ROOT_DIR%logs\train_%RANDOM%.log

ECHO Starting training at %DATE% %TIME% > "%LOG_FILE%"
ECHO Using CSV: %CSV_PATH% >> "%LOG_FILE%"

REM Exécuter le script via PowerShell pour afficher la sortie en direct ET la logger
ECHO Running (live output will appear). Logs saved to: %LOG_FILE%

REM Force UTF-8 console to improve character rendering (emojis/accents)
chcp 65001 >nul

REM Create a temporary PowerShell script to run the training (avoids quoting issues)
REM Run training using venv python and capture output to log file (no temporary PS script)
"%VENV_PY%" -u -m tools.train_from_csv "%CSV_PATH%" --chunks 5 > "%LOG_FILE%" 2>&1
SET RET=%ERRORLEVEL%

IF %RET% NEQ 0 (
    ECHO Training failed with exit code %RET%. See %LOG_FILE%
    ECHO --- Last 200 lines of log ---
    powershell -NoProfile -Command "Get-Content -Path '%LOG_FILE%' -Tail 200 | ForEach-Object { $_ }"
    PAUSE
    EXIT /B %RET%
) ELSE (
    ECHO Training completed successfully. Log: %LOG_FILE%
    ECHO --- Last 200 lines of log ---
    powershell -NoProfile -Command "Get-Content -Path '%LOG_FILE%' -Tail 200 | ForEach-Object { $_ }"
)

ENDLOCAL
PAUSE
