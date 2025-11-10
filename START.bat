@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
title GOLD Trading Bot

:menu
cls
echo.
echo ======================================================================
echo   🚀 GOLD TRADING BOT - MENU PRINCIPAL
echo ======================================================================
echo.

echo 🔍 État du système:
python --version >nul 2>&1 && echo ✅ Python OK || echo ❌ Python manquant

python -c "import pandas, numpy, sklearn" 2>nul && echo ✅ Dépendances OK || echo ❌ Dépendances manquantes

python -c "import MetaTrader5" 2>nul && echo ✅ MetaTrader 5 OK || echo ⚠️ MetaTrader 5 manquant

if exist "models\model_advanced_latest.pkl" (
    echo ✅ Modèle Avancé présent
    set "model_status=OK"
) else (
    if exist "models\model_latest.pkl" (
        echo ✅ Modèle Standard présent
        set "model_status=OK"
    ) else (
        echo ❌ Aucun modèle (entraînement requis)
        set "model_status=NO"
    )
)

echo.
echo ======================================================================
echo   ACTIONS DISPONIBLES
echo ======================================================================
echo.
echo   1. 🚀 Démarrer le bot trading
echo   2. 🤖 Entraîner le modèle
echo   3. 📊 Voir les statistiques  
echo   4. 📄 Consulter les logs
echo   5. ❌ Quitter
echo.

if "!model_status!"=="OK" (
    echo   💡 Recommandé: Option 1
) else (
    echo   💡 Obligatoire: Option 2 d'abord
)

echo.
set /p choice="👉 Votre choix (1-5): "

if "%choice%"=="1" goto start_bot
if "%choice%"=="2" goto train
if "%choice%"=="3" goto stats
if "%choice%"=="4" goto logs  
if "%choice%"=="5" goto quit

echo Choix invalide
timeout /t 2 /nobreak >nul
goto menu

:start_bot
cls
echo.
echo ======================================================================
echo   🚀 DÉMARRAGE DU BOT
echo ======================================================================
echo.

if "!model_status!"=="NO" (
    echo ❌ Aucun modèle trouvé
    echo Entraînez d'abord le modèle (option 2)
    pause
    goto menu
)

echo Configuration:
echo • Capital: MICRO (2%% risque)
echo • Symbole: XAUUSD  
echo • Mode: DEMO
echo.
echo Démarrage...

python gold_trading_bot.py

echo.
if errorlevel 1 (
    echo ❌ Erreur - Vérifiez les logs
) else (
    echo ✅ Arrêt normal
)
pause
goto menu

:train
cls
echo.
echo ======================================================================
echo   🤖 ENTRAÎNEMENT
echo ======================================================================
echo.

echo Type d'entraînement:
echo   1. Rapide (5 min)
echo   2. Complet (30 min) 
echo   3. Retour
echo.
set /p train_choice="Choix (1-3): "

if "%train_choice%"=="3" goto menu
if "%train_choice%"=="1" (
    echo Entraînement rapide...
    python train_from_csv.py
) else if "%train_choice%"=="2" (
    echo Entraînement complet...
    python master_training.py
) else (
    echo Choix invalide
    pause
    goto train
)

if errorlevel 1 (
    echo ❌ Échec entraînement
) else (
    echo ✅ Entraînement réussi
    set "model_status=OK"
)
pause
goto menu

:stats
cls
echo.
echo ======================================================================
echo   📊 STATISTIQUES
echo ======================================================================
echo.

echo Modèles:
if exist "models\model_latest.pkl" echo • Standard
if exist "models\model_advanced_latest.pkl" echo • Avancé

echo.
echo Métriques:
dir /b "models\metrics_*.txt" 2>nul

echo.
pause
goto menu

:logs
cls
echo.
echo ======================================================================
echo   📄 LOGS
echo ======================================================================
echo.

if exist "logs\*.log" (
    echo Derniers logs:
    dir /b "logs\*.log"
) else (
    echo Aucun log
)

echo.
pause
goto menu

:quit
cls
echo.
echo Au revoir !
timeout /t 2 /nobreak >nul
exit /b 0