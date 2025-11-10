@echo off
REM =====================================================
REM  GOLD TRADING BOT - POINT D'ENTREE UNIQUE
REM  Double-cliquez sur ce fichier pour demarrer le bot
REM =====================================================

setlocal EnableDelayedExpansion
chcp 65001 >nul 2>&1
title GOLD Trading Bot

:main_menu
cls
echo.
echo ======================================================================
echo   GOLD TRADING BOT - POINT D'ENTREE UNIQUE
echo ======================================================================
echo.

REM Verifications systeme
echo Verification du systeme...
echo.

REM Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python non installe
    echo.
    echo Installez Python 3.8+ depuis python.org
    pause
    exit /b 1
) else (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do echo [OK] Python %%i detecte
)

REM Verifier dependances
python -c "import pandas, numpy, sklearn" 2>nul
if errorlevel 1 (
    echo [ERREUR] Dependances manquantes
    echo.
    echo Installez avec: pip install -r requirements.txt
    echo.
    set /p install_deps="Installer maintenant ? (o/n): "
    if /i "!install_deps!"=="o" (
        echo Installation des dependances...
        pip install -r requirements.txt
        if errorlevel 1 (
            echo Echec installation
            pause
            exit /b 1
        )
    ) else (
        pause
        exit /b 1
    )
) else (
    echo [OK] Dependances Python OK
)

REM Verifier MT5
python -c "import MetaTrader5" 2>nul
if errorlevel 1 (
    echo [INFO] MetaTrader5 non detecte (optionnel pour test)
) else (
    echo [OK] MetaTrader5 disponible
)

REM Verifier modeles
set "model_status=NO"
if exist "models\model_advanced_latest.pkl" (
    echo [OK] Modele Avance present
    set "model_status=ADVANCED"
) else if exist "models\model_latest.pkl" (
    echo [OK] Modele Standard present  
    set "model_status=BASIC"
) else (
    echo [ERREUR] Aucun modele trouve
    set "model_status=NO"
)

echo.
echo ======================================================================
echo   ACTIONS DISPONIBLES
echo ======================================================================
echo.

if "!model_status!"=="NO" (
    echo AUCUN MODELE - ENTRAINEMENT REQUIS
    echo.
    echo   1. Entrainer modele rapide (5-10 min) 
    echo   2. Entrainer modele complet (30 min)
    echo   3. Quitter
    echo.
    echo Recommande: Option 1 pour commencer
    echo.
) else (
    echo PRET A TRADER
    echo.
    echo   1. DEMARRER LE BOT
    echo   2. Re-entrainer modele
    echo   3. Voir statistiques/logs
    echo   4. Test diagnostic
    echo   5. Quitter
    echo.
    echo Recommande: Option 1
    echo.
)

set /p choice="Votre choix: "

if "!model_status!"=="NO" (
    if "!choice!"=="1" goto train_quick
    if "!choice!"=="2" goto train_full  
    if "!choice!"=="3" goto quit
) else (
    if "!choice!"=="1" goto start_bot
    if "!choice!"=="2" goto train_menu
    if "!choice!"=="3" goto stats
    if "!choice!"=="4" goto diagnostic
    if "!choice!"=="5" goto quit
)

echo Choix invalide
timeout /t 2 /nobreak >nul
goto main_menu

:train_menu
cls
echo.
echo ======================================================================
echo   ENTRAINEMENT
echo ======================================================================
echo.
echo   1. Rapide (5-10 min) - train_from_csv.py
echo   2. Complet (30 min) - master_training.py  
echo   3. Retour au menu
echo.
set /p train_choice="Choix: "

if "!train_choice!"=="1" goto train_quick
if "!train_choice!"=="2" goto train_full
if "!train_choice!"=="3" goto main_menu

echo Choix invalide
timeout /t 2 /nobreak >nul
goto train_menu

:train_quick
cls
echo.
echo Entrainement rapide en cours...
echo.
python train_from_csv.py
if errorlevel 1 (
    echo.
    echo Echec entrainement
    pause
) else (
    echo.
    echo Entrainement reussi !
    set "model_status=BASIC"
    timeout /t 3 /nobreak >nul
)
goto main_menu

:train_full
cls  
echo.
echo Entrainement complet en cours...
echo.
python master_training.py
if errorlevel 1 (
    echo.
    echo Echec entrainement
    pause
) else (
    echo.
    echo Entrainement reussi !
    set "model_status=ADVANCED" 
    timeout /t 3 /nobreak >nul
)
goto main_menu

:start_bot
cls
echo.
echo ======================================================================
echo   DEMARRAGE DU BOT GOLD
echo ======================================================================
echo.
echo Configuration:
echo    Point d'entree: gold_bot.py
echo    Modele: !model_status!
echo    Symbole: XAUUSD (Or)
echo    Mode: Selon config.yaml
echo.
echo Instructions:
echo    Le bot va se lancer dans cette fenetre
echo    Appuyez Ctrl+C pour l'arreter proprement
echo    Logs visibles en temps reel
echo.
echo Demarrage dans 3 secondes...
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   BOT EN COURS...
echo ========================================
echo.

python -u gold_bot.py

echo.
echo ========================================
echo   Bot arrete
echo ========================================
echo.
echo Appuyez sur une touche pour revenir au menu...
pause >nul
goto main_menu

:diagnostic
cls
echo.
echo ======================================================================  
echo   TEST DIAGNOSTIC
echo ======================================================================
echo.
echo Test rapide des composants...
echo.

python -c "import sys; print('[OK] Python:', sys.version.split()[0]); import pandas as pd; print('[OK] Pandas:', pd.__version__); import numpy as np; print('[OK] Numpy:', np.__version__); import sklearn; print('[OK] Scikit-learn:', sklearn.__version__)"

python -c "try: import MetaTrader5 as mt5; print('[OK] MetaTrader5 disponible'); except: print('[INFO] MetaTrader5 manquant')"

python -c "import os; print('[OK] Donnees CSV presentes' if os.path.exists('data/gold_2024-01-01_to_2025-11-10.csv') else '[ERREUR] Donnees CSV manquantes')"

python -c "import os; print('[OK] Modele avance present' if os.path.exists('models/model_advanced_latest.pkl') else '[OK] Modele standard present' if os.path.exists('models/model_latest.pkl') else '[ERREUR] Aucun modele')"

echo.
echo Test de preparation des donnees...

python -c "try: import yaml; from technical_indicators import TechnicalIndicators; from advanced_ml_model import AdvancedTradingMLModel; import pandas as pd; cfg = yaml.safe_load(open('config.yaml','r',encoding='utf-8')); df = pd.read_csv('data/gold_2024-01-01_to_2025-11-10.csv'); ind = TechnicalIndicators(cfg['indicators']); d = ind.add_all_indicators(df); print(f'[OK] Indicateurs: {len(d)} lignes, {len(d.columns)} colonnes' if d is not None else '[ERREUR] Echec calcul indicateurs'); ml = AdvancedTradingMLModel(cfg['model']); X, y = ml.prepare_features(d); print(f'[OK] Features ML: {X.shape[0]} echantillons x {X.shape[1]} features' if X is not None else '[ERREUR] Echec preparation features'); except Exception as e: print(f'[ERREUR] {e}')" 2>nul

echo.
echo ======================================================================
pause
goto main_menu

:stats
cls
echo.
echo ======================================================================
echo   STATISTIQUES ET LOGS  
echo ======================================================================
echo.

echo Modeles disponibles:
dir /b models\*.pkl 2>nul | findstr /v "^$" || echo   Aucun modele

echo.
echo Metriques d'entrainement:
dir /b models\metrics_*.txt 2>nul | findstr /v "^$" || echo   Aucune metrique

echo.
echo Logs recents:
if exist "logs\" (
    dir /b logs\*.log 2>nul | findstr /v "^$" || echo   Aucun log
) else (
    echo   Dossier logs non trouve
)

echo.
echo Donnees:
if exist "data\gold_2024-01-01_to_2025-11-10.csv" (
    for %%i in (data\gold_2024-01-01_to_2025-11-10.csv) do echo   [OK] Donnees: %%~zi octets
) else (
    echo   [ERREUR] Donnees CSV manquantes
)

echo.
echo ======================================================================
pause
goto main_menu

:quit
cls
echo.
echo Au revoir ! 
echo.
timeout /t 2 /nobreak >nul
exit /b 0
