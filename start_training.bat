@echo off
setlocal enabledelayedexpansion

title BOT TRADING GOLD - Pipeline de training

echo.
echo ======================================================================
echo  BOT TRADING GOLD - MENU PRINCIPAL
echo ======================================================================
echo.

REM Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installe ou non accessible
    echo.
    echo Solutions:
    echo    1. Installer Python 3.8+ depuis python.org
    echo    2. Ajouter Python au PATH
    echo    3. Relancer ce script
    echo.
    pause
    exit /b 1
)
echo Python trouve

REM Verifier les dependances
python -c "import pandas; import numpy; import sklearn" >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Dependances manquantes
    echo.
    echo Installation automatique...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Echec installation dependances
        pause
        exit /b 1
    )
    echo Dependances installees
) else (
    echo Dependances OK
)

REM Menu principal
:menu
cls
echo.
echo ======================================================================
echo  BOT TRADING GOLD - MENU PRINCIPAL
echo ======================================================================
echo.
echo  Options disponibles:
echo.
echo  1. Creer des donnees d'exemple (pour test)
echo  2. Entraîner depuis CSV (vos donnees)
echo  3. Pipeline complet (RECOMMANDE)
echo     - Import ^> ML ^> Backtest ^> Optimisation
echo.
echo  4. Lancer le bot trading (DEMO/LIVE)
echo  5. Optimiser les parametres
echo  6. Installer/Mettre a jour dependances
echo.
echo  0. Quitter
echo.
echo ======================================================================
echo.

set /p choice="Choisir une option (0-6): "

if "%choice%"=="1" goto create_sample
if "%choice%"=="2" goto train_csv
if "%choice%"=="3" goto full_pipeline
if "%choice%"=="4" goto run_bot
if "%choice%"=="5" goto optimize
if "%choice%"=="6" goto install_deps
if "%choice%"=="0" goto exit_script

echo ERREUR: Option invalide
timeout /t 2 /nobreak
goto menu

REM Option 1: Creer donnees exemple
:create_sample
cls
echo.
echo ======================================================================
echo  CREATION DE DONNEES D'EXEMPLE
echo ======================================================================
echo.

python master_training.py --create-sample
if errorlevel 1 (
    echo Erreur lors de la creation des donnees
) else (
    echo Donnees creees dans data/sample_gold.csv
    echo.
    echo Prochaines etapes:
    echo    1. Lancer "3" pour le pipeline complet
    echo    2. Ou "2" pour entraîner depuis CSV
)

pause
goto menu

REM Option 2: Entraîner depuis CSV
:train_csv
cls
echo.
echo ======================================================================
echo  ENTRAÎNEMENT DEPUIS CSV
echo ======================================================================
echo.

set /p csv_file="Chemin du fichier CSV (ex: data/gold.csv): "

if not exist "%csv_file%" (
    echo ERREUR: Fichier non trouve: %csv_file%
    pause
    goto menu
)

echo.
echo Entraînement en cours...
echo.

python train_from_csv.py "%csv_file%"
if errorlevel 1 (
    echo ERREUR durant l'entraînement
) else (
    echo Entraînement reussi
    echo.
    echo Modele sauvegarde dans models/
)

pause
goto menu

REM Option 3: Pipeline complet
:full_pipeline
cls
echo.
echo ======================================================================
echo  PIPELINE COMPLET
echo ======================================================================
echo.

REM Verifier/creer donnees exemple
if not exist "data\sample_gold.csv" (
    echo Creation de donnees d'exemple...
    python master_training.py --create-sample
)

set /p csv_file="Chemin du CSV (par defaut: data/sample_gold.csv): "
if "!csv_file!"=="" set csv_file=data/sample_gold.csv

if not exist "!csv_file!" (
    echo ERREUR: Fichier non trouve: !csv_file!
    pause
    goto menu
)

echo.
echo Pipeline complet en cours (2-3 minutes)...
echo     - Import et validation
echo     - Calcul des indicateurs
echo     - Entraînement ML avance
echo     - Backtesting
echo     - Walk-Forward validation
echo     - Optimisation
echo.

python master_training.py --full "!csv_file!"
if errorlevel 1 (
    echo ERREUR durant le pipeline
) else (
    echo.
    echo PIPELINE REUSSI
    echo.
    echo Verifier les resultats:
    echo    - ROI ^> 5%% ? ^> Pret pour trading
    echo    - Win rate acceptable ?
    echo    - Profit factor ^> 1.2 ?
)

pause
goto menu

REM Option 4: Lancer le bot
:run_bot
cls
echo.
echo ======================================================================
echo  LANCEMENT DU BOT TRADING
echo ======================================================================
echo.

REM Verifier le modele
if not exist "models\model_latest.pkl" (
    echo ERREUR: Modele non trouve
    echo.
    echo Veuillez d'abord:
    echo    1. Lancer l'option 3 (Pipeline complet)
    echo    2. Ou l'option 2 (Entraîner depuis CSV)
    echo.
    pause
    goto menu
)

echo ATTENTION:
echo    - Mode DEMO par defaut (pas d'argent reel)
echo    - Appuyez sur Ctrl+C pour arreter
echo.

pause

echo.
echo Lancement du bot...
echo.

python gold_trading_bot.py

goto menu

REM Option 5: Optimiser les parametres
:optimize
cls
echo.
echo ======================================================================
echo  OPTIMISATION DES PARAMETRES
echo ======================================================================
echo.

set /p csv_file="Chemin du CSV (ex: data/gold.csv): "

if not exist "%csv_file%" (
    echo ERREUR: Fichier non trouve: %csv_file%
    pause
    goto menu
)

echo.
echo Selectionner le mode:
echo    1. Optimisation (plus lent, plus precis)
echo    2. Benchmark (plus rapide)
echo.

set /p opt_choice="Choix (1 ou 2): "

if "%opt_choice%"=="1" (
    python optimize_strategy.py "%csv_file%" --optimize
) else if "%opt_choice%"=="2" (
    python optimize_strategy.py "%csv_file%" --benchmark
) else (
    echo ERREUR: Choix invalide
)

pause
goto menu

REM Option 6: Installer dépendances
:install_deps
cls
echo.
echo ======================================================================
echo  INSTALLATION DES DEPENDANCES
echo ======================================================================
echo.

echo Installation en cours...
echo.

pip install -r requirements.txt --upgrade

if errorlevel 1 (
    echo ERREUR lors de l'installation
) else (
    echo Dependances installees/mises a jour
)

pause
goto menu

REM Quitter
:exit_script
echo.
echo Au revoir!
echo.
exit /b 0
