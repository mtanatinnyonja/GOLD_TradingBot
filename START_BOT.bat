@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title GOLD Trading Bot - Fréquence Adaptive

echo.
echo ======================================================================
echo   GOLD TRADING BOT - FREQUENCE ADAPTIVE ACTIVEE
echo ======================================================================
echo.

REM Verification Python
echo [Verification] Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python non installe
    echo.
    echo Installez Python depuis: https://www.python.org/
    pause
    exit /b 1
)
echo [OK] Python detecte

REM Setup: prefer venv python if present
SET "ROOT_DIR=%~dp0"
SET "VENV_PY=%ROOT_DIR%goldenv\Scripts\python.exe"
IF EXIST "%VENV_PY%" (
    SET "PY_CMD=%VENV_PY%"
) ELSE (
    SET "PY_CMD=python"
)

REM Prefer goldenv-tf if it exists and provides TensorFlow (so TF mode is available)
SET "VENV_TF_PY=%ROOT_DIR%goldenv-tf\Scripts\python.exe"
IF EXIST "%VENV_TF_PY%" (
    echo [INFO] Virtualenv with TF candidate found: %VENV_TF_PY%
    "%VENV_TF_PY%" -c "import tensorflow" >nul 2>&1
    if %errorlevel% EQU 0 (
        echo [INFO] TensorFlow disponible dans goldenv-tf -> utilisation de ce Python
        SET "PY_CMD=%VENV_TF_PY%"
    ) else (
        echo [INFO] goldenv-tf present mais TensorFlow non disponible dedans
    )
)

REM Verification dependances
echo [Verification] Dependances Python... (using %PY_CMD%)
"%PY_CMD%" tools\check_deps.py
if %errorlevel% neq 0 goto install_deps
goto deps_ok

:install_deps
echo [ATTENTION] Dependances manquantes
echo Installation automatique via %PY_CMD% -m pip (avec mirror)...
"%PY_CMD%" -m pip install -r requirements.txt --index-url https://pypi.tuna.tsinghua.edu.cn/simple
if %errorlevel% neq 0 (
    echo [ERREUR] Installation echouee
    echo.
    echo Solutions:
    echo   - Verifiez votre connexion internet
    echo   - Utilisez un VPN si necessaire
    echo   - Installez manuellement: "%PY_CMD%" -m pip install -r requirements.txt
    pause
    exit /b 1
)

:deps_ok
echo [OK] Dependances de base OK

REM Verification MetaTrader5
"%PY_CMD%" tools\check_mt5.py
if %errorlevel% neq 0 (
    echo [ATTENTION] MetaTrader5 non installe
    echo Installation de MetaTrader5...
    "%PY_CMD%" -m pip install MetaTrader5 --index-url https://pypi.tuna.tsinghua.edu.cn/simple
) else (
    echo [OK] MetaTrader5 OK
)

echo.

REM Verification modeles ML
echo [Verification] Modeles ML...
set "MODEL_FOUND=0"
if exist "models\model_advanced_latest.pkl" (
    echo [OK] Modele Avance trouve
    set "MODEL_TYPE=Advanced"
    set "MODEL_FOUND=1"
) else if exist "models\model_latest.pkl" (
    echo [OK] Modele Standard trouve
    set "MODEL_TYPE=Standard"
    set "MODEL_FOUND=1"
)

if "%MODEL_FOUND%"=="0" (
    echo [ATTENTION] Aucun modele ML trouve
    echo.
    echo Pour entrainer un modele, utilisez:
    echo   1. python tools\download_mt5_data.py  ^(telecharger donnees^)
    echo   2. python tools\train_from_csv.py data\gold_history_latest.csv
    echo.
    echo OU utilisez le pipeline complet:
    echo   python tools\master_training.py --full data\gold_history_latest.csv
    echo.
    set /p CONTINUE="Continuer sans modele? (o/n): "
    if /i not "!CONTINUE!"=="o" (
        echo.
        echo Bot annule. Entrainez d'abord un modele.
        pause
        exit /b 1
    )
    set "MODEL_TYPE=None (base mode)"
)

REM Verification config
if not exist "config.yaml" (
    echo [ERREUR] config.yaml manquant
    pause
    exit /b 1
)
echo [OK] Configuration presente

echo.
echo ======================================================================
echo   DEMARRAGE DU BOT
echo ======================================================================
echo.

echo Configuration:
echo   - Symbole: XAUUSD (OR/USD)
echo   - Mode: DEMO (Securise)
echo   - Profil: %CONFIG_PROFILE% (depuis config.yaml)
if defined MODEL_TYPE echo   - Modele ML: %MODEL_TYPE%
echo   - Frequence Adaptive: ACTIVEE
echo     * Debut: 1 trade/minute (apprentissage intensif)
echo     * Progression: +1min tous les 20 trades
echo     * Maximum: 5 minutes (mode stable)
echo.

echo Instructions:
echo   - Le bot analyse le marche avec frequence adaptive
echo   - Apprentissage intensif au debut, ralentit progressivement
echo   - Appuyez Ctrl+C pour arreter proprement
echo   - Les logs s'affichent en temps reel
echo   - Dashboard disponible: http://127.0.0.1:8050
echo.

echo Demarrage dans 3 secondes...
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   BOT EN COURS D'EXECUTION...
echo ========================================
echo.

REM Lancer le bot
REM --- Synchronisation initiale de l'historique MT5 (CLI tools/sync_mt5_history.py) ---
IF DEFINED SKIP_MT5_SYNC GOTO skip_mt5_sync

echo [SYNC] Synchronisation historique MT5 (tools\sync_mt5_history.py)...
"%PY_CMD%" tools\sync_mt5_history.py --days 180 --verbose
IF %ERRORLEVEL% NEQ 0 (
    echo [WARNING] La synchronisation MT5 a echoue avec le code %ERRORLEVEL%. On continue quand meme.
) ELSE (
    echo [OK] Synchronisation MT5 terminee
)

GOTO after_mt5_sync

:skip_mt5_sync
echo [INFO] SKIP_MT5_SYNC defini -> saut de la synchronisation MT5

:after_mt5_sync

REM Lancer le bot principal
"%PY_CMD%" -u gold_bot.py

REM Capture code de sortie
set "EXIT_CODE=%ERRORLEVEL%"

echo.
echo ========================================
if %EXIT_CODE% EQU 0 (
    echo   BOT ARRETE NORMALEMENT
) else (
    echo   BOT ARRETE AVEC ERREUR (Code: %EXIT_CODE%)
)
echo ========================================
echo.

echo Merci d'avoir utilise GOLD Trading Bot!
echo.
pause
