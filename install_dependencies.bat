@echo off
setlocal enabledelayedexpansion

title BOT TRADING GOLD - Installation

echo.
echo ======================================================================
echo  BOT TRADING GOLD - INSTALLATION
echo ======================================================================
echo.

REM Verifier Python
echo Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installe
    echo.
    echo Solutions:
    echo    1. Telecharger Python 3.8+ depuis python.org
    echo    2. Pendant l'installation, cocher "Add Python to PATH"
    echo    3. Relancer ce script
    echo.
    pause
    exit /b 1
)

echo Python trouve
echo.

REM Verifier pip
echo Verification de pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: pip n'est pas installe
    pause
    exit /b 1
)

echo pip OK
echo.

REM Creer dossiers
echo Creation des dossiers...
if not exist "data" mkdir data
if not exist "models" mkdir models
if not exist "logs" mkdir logs
echo Dossiers crees
echo.

REM Installer dépendances
echo Installation des dependances (cela peut prendre 2-3 minutes)...
echo    - pandas, numpy, scikit-learn
echo    - MetaTrader5
echo    - xgboost, lightgbm
echo    - Indicateurs techniques
echo.

pip install -r requirements.txt
if errorlevel 1 (
    echo ERREUR: Echec installation dependances
    pause
    exit /b 1
)

echo.
echo Dependances installees avec succes
echo.

REM Verifier l'installation
echo Verification finale...
python -c "import pandas; import numpy; import sklearn; import MetaTrader5; print('Verification OK')" >nul 2>&1
if errorlevel 1 (
    echo ATTENTION: Certains modules n'ont pas pu etre verifies
    echo    Vous pouvez continuer, mais il y a peut-etre des problemes
) else (
    echo Toutes les dependances sont installees
)

echo.
echo ======================================================================
echo  INSTALLATION REUSSIE
echo ======================================================================
echo.
echo Prochaines etapes:
echo.
echo    Option 1 (RECOMMANDE): Lancer le pipeline complet
echo       ^> Double-cliquez sur: start_training.bat
echo       ^> Choisir option 3
echo.
echo    Option 2: Lancer le bot directement
echo       ^> Double-cliquez sur: run_bot.bat
echo       ^> (Apres avoir entraîne un modele)
echo.
echo    Option 3: Lire la documentation
echo       ^> Ouvrir: QUICK_START.md
echo       ^> Ou: GUIDE_COMPLET.md
echo.
echo ======================================================================
echo.

pause
