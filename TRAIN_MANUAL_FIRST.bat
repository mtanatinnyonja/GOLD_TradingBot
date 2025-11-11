@echo off
echo ========================================
echo   ENTRAINEMENT MANUEL INITIAL
echo ========================================
echo.
echo Ce script va entrainer le bot avec vos donnees CSV
echo AVANT d'activer l'apprentissage automatique
echo.
echo Etape 1: Entrainement batch avec CSV
echo Etape 2: Entrainement online prepare
echo Etape 3: Pret pour apprentissage auto
echo.
pause

cd /d "%~dp0"

echo.
echo [1/3] Verification des donnees CSV...
if not exist "data\gold_history_latest.csv" (
    echo ERREUR: Fichier data\gold_history_latest.csv introuvable!
    echo.
    echo Telechargez d'abord les donnees avec:
    echo   python -m tools.download_mt5_data
    echo.
    pause
    exit /b 1
)

echo OK - Fichier CSV trouve
echo.

echo [2/3] Entrainement du modele batch (RF/XGB)...
python -m tools.train_from_csv data\gold_history_latest.csv
if errorlevel 1 (
    echo.
    echo ERREUR lors de l'entrainement!
    pause
    exit /b 1
)

echo.
echo [3/3] Initialisation du modele online...
python -c "from core.online_learning import OnlineLearningModel; import yaml; c = yaml.safe_load(open('config.yaml')); m = OnlineLearningModel(c); print('Modele online initialise')"

echo.
echo ========================================
echo   ENTRAINEMENT TERMINE!
echo ========================================
echo.
echo Modeles crees:
dir /B models\*.pkl 2>nul
echo.
echo Rapport disponible:
if exist "models\models_report.json" (
    echo   models\models_report.json
) else (
    echo   Aucun rapport genere
)
echo.
echo Vous pouvez maintenant:
echo   1. Lancer le bot: python gold_bot.py
echo   2. Ouvrir dashboard: START_DASHBOARD.bat
echo   3. L'apprentissage auto demarre automatiquement!
echo.
pause
