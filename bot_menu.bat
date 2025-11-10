@echo off
chcp 65001 >nul
REM Configuration UTF-8 pour eviter les problemes de caracteres

title BOT TRADING GOLD - Menu Principal

:menu
cls
echo.
echo ======================================================================
echo   BOT TRADING GOLD - MENU PRINCIPAL
echo ======================================================================
echo.
echo   1. Demarrer le bot (DEMO)
echo   2. Entrainer le modele
echo   3. Voir les statistiques
echo   4. Tester la configuration
echo   5. Ouvrir les logs
echo   6. Quitter
echo.
echo ======================================================================
echo.
set /p choice="Votre choix (1-6): "

if "%choice%"=="1" goto start_bot
if "%choice%"=="2" goto train_model  
if "%choice%"=="3" goto show_stats
if "%choice%"=="4" goto test_config
if "%choice%"=="5" goto show_logs
if "%choice%"=="6" goto exit
goto menu

:start_bot
cls
echo.
echo ======================================================================
echo   DEMARRAGE DU BOT DE TRADING
echo ======================================================================
echo.

REM Verifications
echo [1/4] Verification du modele...
if not exist "models\model_latest.pkl" (
    echo ERREUR: Modele non trouve
    echo.
    echo Solution: Choisir option 2 pour entrainer le modele
    pause
    goto menu
)
echo OK - Modele trouve

echo [2/4] Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python non accessible
    echo.
    echo Solution: Installer Python ou verifier PATH
    pause
    goto menu
)
echo OK - Python detecte

echo [3/4] Verification des dependances...
python -c "import pandas, numpy, sklearn" 2>nul
if errorlevel 1 (
    echo ERREUR: Dependances manquantes
    echo.
    echo Solution: Executer install_dependencies.bat
    pause
    goto menu
)
echo OK - Dependances installees

echo [4/4] Test MetaTrader 5...
python -c "import MetaTrader5" 2>nul
if errorlevel 1 (
    echo ATTENTION: MetaTrader 5 non installe
    echo Le bot fonctionnera en mode simulation
    timeout /t 3 /nobreak >nul
) else (
    echo OK - MetaTrader 5 detecte
)

echo.
echo Configuration:
echo   - Mode: DEMO
echo   - Symbole: XAUUSD (GOLD)
echo   - Profil: MICRO (0.01 lot, 50/30 pips)
echo   - Model: %date% %time%
echo.
echo Controles:
echo   - Ctrl+C pour arreter
echo   - Logs en temps reel dans logs\
echo.

echo Demarrage dans 3 secondes...
timeout /t 3 /nobreak >nul

echo.
echo ======================================================================
echo   LANCEMENT DU BOT...
echo ======================================================================
echo.

python gold_trading_bot.py

echo.
echo ======================================================================
echo   BOT ARRETE
echo ======================================================================
echo.
if errorlevel 1 (
    echo Status: Erreur detectee
    echo.
    echo Actions:
    echo   1. Verifier les logs (Option 5)
    echo   2. Tester la config (Option 4)
    echo   3. Reessayer
) else (
    echo Status: Arret normal
)
echo.
pause
goto menu

:train_model
cls
echo.
echo ======================================================================
echo   ENTRAINEMENT DU MODELE ML
echo ======================================================================
echo.
echo Options d'entrainement:
echo.
echo   1. Entrainement rapide (5 min)
echo   2. Entrainement complet (30 min)
echo   3. Retour au menu
echo.
set /p train_choice="Votre choix (1-3): "

if "%train_choice%"=="3" goto menu

if "%train_choice%"=="1" (
    echo.
    echo Entrainement rapide en cours...
    python train_from_csv.py
) else if "%train_choice%"=="2" (
    echo.
    echo Entrainement complet en cours...
    python master_training.py
) else (
    echo Choix invalide
    timeout /t 2 /nobreak >nul
    goto train_model
)

echo.
echo ======================================================================
echo   ENTRAINEMENT TERMINE
echo ======================================================================
echo.
if errorlevel 1 (
    echo Status: Erreur pendant l'entrainement
    echo Verifiez les logs pour plus de details
) else (
    echo Status: Entrainement reussi
    echo Le bot est pret a etre utilise
)
echo.
pause
goto menu

:show_stats
cls
echo.
echo ======================================================================
echo   STATISTIQUES ET MODELES
echo ======================================================================
echo.

echo Modeles disponibles:
echo.
if exist "models\model_latest.pkl" (
    echo [OK] model_latest.pkl
    for %%f in ("models\model_latest.pkl") do echo     Taille: %%~zf octets - Modifie: %%~tf
) else (
    echo [--] Aucun modele principal
)
echo.

if exist "models\model_advanced_latest.pkl" (
    echo [OK] model_advanced_latest.pkl  
    for %%f in ("models\model_advanced_latest.pkl") do echo     Taille: %%~zf octets - Modifie: %%~tf
) else (
    echo [--] Aucun modele avance
)
echo.

echo Dernieres metriques:
echo.
if exist "models\metrics_*.txt" (
    for /f %%f in ('dir /b /o-d "models\metrics_*.txt" 2^>nul ^| head -1') do (
        echo Fichier: %%f
        echo.
        type "models\%%f" | head -10
    )
) else (
    echo Aucune metrique disponible
)
echo.

echo Logs recent:
if exist "logs\*.log" (
    for /f %%f in ('dir /b /o-d "logs\*.log" 2^>nul ^| head -1') do (
        echo.
        echo Dernier log: %%f
        type "logs\%%f" | tail -5
    )
) else (
    echo Aucun log disponible
)
echo.
pause
goto menu

:test_config
cls
echo.
echo ======================================================================
echo   TEST DE CONFIGURATION
echo ======================================================================
echo.

echo Test du fichier config.yaml...
if exist "config.yaml" (
    echo [OK] config.yaml existe
    python -c "import yaml; yaml.safe_load(open('config.yaml'))" 2>nul
    if errorlevel 1 (
        echo [ERREUR] Fichier config.yaml invalide
    ) else (
        echo [OK] Fichier config.yaml valide
    )
) else (
    echo [ERREUR] config.yaml manquant
)
echo.

echo Test des donnees...
if exist "data\*.csv" (
    echo [OK] Fichiers de donnees detectes:
    dir /b "data\*.csv"
) else (
    echo [ATTENTION] Aucun fichier de donnees
)
echo.

echo Test des dossiers...
for %%d in (models logs data) do (
    if exist "%%d\" (
        echo [OK] Dossier %%d/
    ) else (
        echo [ERREUR] Dossier %%d/ manquant
        mkdir "%%d" 2>nul
        echo          Cree automatiquement
    )
)
echo.

echo Test Python avance...
python -c "
try:
    import pandas as pd
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    import yaml
    print('[OK] Toutes les dependances principales')
except ImportError as e:
    print(f'[ERREUR] Dependance manquante: {e}')

try:
    import MetaTrader5 as mt5
    print('[OK] MetaTrader 5 disponible')
except ImportError:
    print('[INFO] MetaTrader 5 non installe (mode simulation)')
"

echo.
pause  
goto menu

:show_logs
cls
echo.
echo ======================================================================
echo   VISUALISATION DES LOGS
echo ======================================================================
echo.

if not exist "logs\" (
    echo Aucun dossier de logs trouve
    echo.
    pause
    goto menu
)

echo Fichiers de logs disponibles:
echo.
for %%f in ("logs\*.log") do (
    echo   %%~nxf - %%~tf
)
echo.

echo Affichage du dernier log (20 dernieres lignes):
echo.
echo ----------------------------------------------------------------------
for /f %%f in ('dir /b /o-d "logs\*.log" 2^>nul') do (
    powershell -command "Get-Content 'logs\%%f' | Select-Object -Last 20"
    goto log_shown
)
echo Aucun log disponible
:log_shown
echo ----------------------------------------------------------------------
echo.
pause
goto menu

:exit
cls
echo.
echo ======================================================================
echo   Au revoir !
echo ======================================================================
echo.
echo   Merci d'avoir utilise le Bot Trading GOLD
echo   Repository: https://github.com/mtanatinnyonja/GOLD_TradingBot
echo.
timeout /t 2 /nobreak >nul
exit /b 0