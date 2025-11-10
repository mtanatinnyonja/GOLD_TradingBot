@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
title GOLD Trading Bot

:menu
cls
echo.
echo ======================================================================
echo   GOLD TRADING BOT - MENU PRINCIPAL
echo ======================================================================
echo.

echo Verification du systeme:
python --version >nul 2>&1 && echo [OK] Python detecte || echo [ERREUR] Python manquant
python -c "import pandas, numpy, sklearn" 2>nul && echo [OK] Dependances installees || echo [ERREUR] Dependances manquantes
python -c "import MetaTrader5" 2>nul && echo [OK] MetaTrader 5 disponible || echo [INFO] MetaTrader 5 manquant

if exist "models\model_advanced_latest.pkl" (
    echo [OK] Modele Avance present
    set "model_status=OK"
) else (
    if exist "models\model_latest.pkl" (
        echo [OK] Modele Standard present
        set "model_status=OK"
    ) else (
        echo [ERREUR] Aucun modele - Entrainement requis
        set "model_status=NO"
    )
)

echo.
echo ======================================================================
echo   ACTIONS DISPONIBLES
echo ======================================================================
echo.
echo   1. Demarrer le bot trading
echo   2. Entrainer le modele
echo   3. Voir les statistiques
echo   4. Consulter les logs
echo   5. Quitter
echo.

if "!model_status!"=="OK" (
    echo   Recommande: Option 1
) else (
    echo   Obligatoire: Option 2 d'abord
)

echo.
set /p choice="Votre choix (1-5): "

if "!choice!"=="1" goto start_bot
if "!choice!"=="2" goto train
if "!choice!"=="3" goto stats
if "!choice!"=="4" goto logs
if "!choice!"=="5" goto quit

echo Choix invalide
timeout /t 2 /nobreak >nul
goto menu

:start_bot
cls
echo.
echo ======================================================================
echo   DEMARRAGE DU BOT
echo ======================================================================
echo.

if "!model_status!"=="NO" (
    echo Aucun modele trouve
    echo Entrainez d'abord le modele (option 2)
    pause
    goto menu
)

echo Configuration:
echo    • Bot UNIQUE unifie (ML + IA si dispo)
echo    • Utilise vos modeles entraines
echo    • Capital: Selon profil config.yaml
echo    • Symbole: XAUUSD
echo    • Mode: DEMO
echo.
echo Modules:
echo    • ML Existant (vos modeles)
echo    • IA Avancee (si disponible)
echo    • Market Intelligence (si disponible)
echo    • Risk Manager Avance (si disponible)
echo.
echo IMPORTANT:
echo    • Le bot va demarrer dans une nouvelle fenetre
echo    • Utilisez Ctrl+C pour arreter le bot
echo.
echo Lancement dans 3 secondes...
timeout /t 3 /nobreak >nul

cls
echo.
echo ======================================================================
echo   BOT EN COURS D'EXECUTION...
echo ======================================================================
echo.

start "GOLD Trading Bot" python -u gold_bot.py

echo Bot lance dans une fenetre separee
echo.
echo Pour arreter le bot:
echo    1. Aller dans la fenetre "GOLD Trading Bot"
echo    2. Appuyer Ctrl+C
echo.
echo Pour voir les logs en temps reel:
echo    Regarder la fenetre "GOLD Trading Bot"
echo.
echo Appuyez sur une touche pour revenir au menu...
pause >nul
goto menu

:train
cls
echo.
echo ======================================================================
echo   ENTRAINEMENT
echo ======================================================================
echo.

echo Type d'entrainement:
echo   1. Rapide (5 min)
echo   2. Complet (30 min)
echo   3. Retour
echo.
set /p train_choice="Choix (1-3): "

if "!train_choice!"=="3" goto menu

if "!train_choice!"=="1" (
    echo Entrainement rapide...
    python train_from_csv.py
) else if "!train_choice!"=="2" (
    echo Entrainement complet...
    python master_training.py
) else (
    echo Choix invalide
    pause
    goto train
)

if errorlevel 1 (
    echo Echec entrainement
) else (
    echo Entrainement reussi
    set "model_status=OK"
)

pause
goto menu

:stats
cls
echo.
echo ======================================================================
echo   STATISTIQUES
echo ======================================================================
echo.

echo Modeles:
if exist "models\model_latest.pkl" echo • Standard
if exist "models\model_advanced_latest.pkl" echo • Avance

echo.
echo Metriques:
dir /b "models\metrics_*.txt" 2>nul

echo.
pause
goto menu

:logs
cls
echo.
echo ======================================================================
echo   LOGS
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
