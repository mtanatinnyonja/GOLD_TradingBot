@echo off
REM Script de lancement direct du bot trading

title BOT TRADING GOLD - Demarrage

echo.
echo ======================================================================
echo  BOT TRADING GOLD - DEMARRAGE DIRECT
echo ======================================================================
echo.

REM Verifier le modele
echo Verification du modele...
if exist "models\model_latest.pkl" (
    echo ✅ Modele trouve: models\model_latest.pkl
) else (
    echo ❌ ERREUR: Modele non trouve
    echo.
    echo Veuillez d'abord:
    echo    1. Lancer: start_training.bat
    echo    2. Choisir option 3 (Pipeline complet)
    echo.
    pause
    exit /b 1
)

REM Verifier Python
echo Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERREUR: Python n'est pas accessible
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Python OK
)

REM Verifier les dependances critiques
echo Verification des dependances...
python -c "import pandas, numpy, sklearn, MetaTrader5; print('✅ Dependances OK')"
if errorlevel 1 (
    echo ❌ ERREUR: Dependances manquantes
    echo.
    echo Installez les dependances:
    echo    install_dependencies.bat
    echo.
    pause
    exit /b 1
)

echo.

REM Afficher les infos
echo INFORMATION:
echo    - Mode: DEMO ou LIVE (selon config.yaml)
echo    - Symbole: XAUUSD
echo    - Timeframe: H1 (par defaut)
echo.

echo CONTROLE:
echo    - Appuyez sur Ctrl+C pour arreter
echo    - Verifiez les logs: logs/gold_trading_bot.log
echo.

echo Lancement du bot dans 3 secondes...
timeout /t 3 /nobreak >nul

echo.
echo 🚀 Demarrage du bot...
echo.

python gold_trading_bot.py

REM En cas d'erreur
if errorlevel 1 (
    echo.
    echo ERREUR: Le bot s'est arrete
    echo.
    echo Depannage:
    echo    - Verifier: logs/gold_trading_bot.log
    echo    - Verifier: config.yaml
    echo    - Verifier: MetaTrader 5 ouvert (si LIVE)
    echo.
)

pause
