@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title GOLD Trading Bot - IA LSTM Active

echo.
echo ======================================================================
echo   GOLD TRADING BOT - IA LSTM ACTIVEE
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

REM Verification dependances
echo [Verification] Dependances Python...
python -c "import pandas, numpy, sklearn" 2>nul
if errorlevel 1 (
    echo [ATTENTION] Dependances manquantes
    echo Installation automatique...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERREUR] Installation echouee
        pause
        exit /b 1
    )
)
echo [OK] Dependances de base OK

REM Verification TensorFlow
python -c "import tensorflow" 2>nul
if errorlevel 1 (
    echo [ATTENTION] TensorFlow non installe
    echo Installation de TensorFlow...
    pip install tensorflow
) else (
    echo [OK] TensorFlow OK
)

REM Verification MetaTrader5
python -c "import MetaTrader5" 2>nul
if errorlevel 1 (
    echo [ATTENTION] MetaTrader5 non installe
    echo Installation de MetaTrader5...
    pip install MetaTrader5
) else (
    echo [OK] MetaTrader5 OK
)

echo.

REM Verification modeles ML
echo [Verification] Modeles ML...
if exist "models\model_advanced_latest.pkl" (
    echo [OK] Modele Avance present
    set "MODEL_TYPE=Advanced"
    goto START_BOT
) else if exist "models\model_latest.pkl" (
    echo [OK] Modele Standard present
    set "MODEL_TYPE=Standard"
    goto START_BOT
) else (
    echo [ATTENTION] Aucun modele ML trouve
    echo.
    echo Options disponibles:
    echo   [1] Telecharger donnees depuis MT5 puis entrainer
    echo   [2] Entrainer avec donnees existantes (data/sample_gold.csv)
    echo   [3] Continuer sans modele (non recommande)
    echo.
    set /p MODEL_CHOICE="Votre choix (1/2/3): "

    if "!MODEL_CHOICE!"=="1" (
        echo.
        echo ======================================
        echo   TELECHARGEMENT DONNEES MT5
        echo ======================================
        echo.
        echo Telechargement depuis le 01/01/2024...
        python download_mt5_data.py 2024-01-01

        if errorlevel 1 (
            echo [ERREUR] Telechargement echoue
            echo Verifiez que MT5 est ouvert et connecte
            pause
            exit /b 1
        )

        echo.
        echo Recherche du fichier telecharge...
        for /f "delims=" %%f in ('dir /b /o-d data\gold_history_*.csv 2^>nul') do (
            set "DOWNLOADED_FILE=data\%%f"
            goto TRAIN_WITH_FILE
        )

        echo [ERREUR] Fichier non trouve
        pause
        exit /b 1

        :TRAIN_WITH_FILE
        echo Fichier trouve: !DOWNLOADED_FILE!
        echo.
        echo ======================================
        echo   ENTRAINEMENT DU MODELE
        echo ======================================
        echo.
        python train_from_csv.py "!DOWNLOADED_FILE!"

        if errorlevel 1 (
            echo [ERREUR] Entrainement echoue
            pause
            exit /b 1
        )
        set "MODEL_TYPE=Newly trained with MT5 data"

    ) else if "!MODEL_CHOICE!"=="2" (
        echo.
        echo ======================================
        echo   ENTRAINEMENT DU MODELE
        echo ======================================
        echo.

        REM Rechercher le dernier fichier CSV disponible
        for /f "delims=" %%f in ('dir /b /o-d data\*.csv 2^>nul') do (
            set "LATEST_CSV=data\%%f"
            goto FOUND_CSV
        )

        echo [ERREUR] Aucun fichier CSV trouve dans data\
        echo Utilisez l'option [1] pour telecharger des donnees depuis MT5
        pause
        exit /b 1

        :FOUND_CSV
        echo Fichier trouve: !LATEST_CSV!
        echo Entrainement en cours...
        python train_from_csv.py "!LATEST_CSV!"

        if errorlevel 1 (
            echo [ERREUR] Entrainement echoue
            pause
            exit /b 1
        )
        set "MODEL_TYPE=Newly trained with existing data"

    ) else if "!MODEL_CHOICE!"=="3" (
        echo [INFO] Le bot fonctionnera en mode de base (sans ML)
        set "MODEL_TYPE=None (base mode)"

    ) else (
        echo [ERREUR] Choix invalide
        pause
        exit /b 1
    )
)

:START_BOT

REM Verification config
if not exist "config.yaml" (
    echo [ERREUR] config.yaml manquant
    pause
    exit /b 1
)
echo [OK] Configuration presente

echo.
echo ======================================================================
echo   DEMARRAGE DU BOT AVEC IA LSTM
echo ======================================================================
echo.

echo Configuration:
echo   - Symbole: XAUUSD (OR/USD)
echo   - Mode: DEMO (Securise)
echo   - Profil: Micro (0.01 lots)
echo   - IA LSTM: ACTIVE (TensorFlow)
echo   - AutoTrading: Active
if defined MODEL_TYPE echo   - Modele ML: %MODEL_TYPE%
echo.

echo Instructions:
echo   - Le bot analyse le marche toutes les 5 minutes
echo   - IA LSTM activee pour predictions ameliorees
echo   - Appuyez Ctrl+C pour arreter proprement
echo   - Les logs s'affichent en temps reel
echo   - Logs sauvegardes dans: logs\
echo.

echo Demarrage dans 3 secondes...
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   BOT EN COURS D'EXECUTION...
echo ========================================
echo.

REM Lancer le bot
python -u gold_bot.py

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

REM Afficher resume si disponible
if exist "logs\bot_summary.txt" (
    echo Resume de la session:
    type "logs\bot_summary.txt"
    echo.
)

echo Merci d'avoir utilise GOLD Trading Bot!
echo.
pause
