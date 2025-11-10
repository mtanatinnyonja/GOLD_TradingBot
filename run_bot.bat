@echo off
REM Script de lancement direct du bot trading

title BOT TRADING GOLD - Demarrage

echo.
echo ======================================================================
echo  BOT TRADING GOLD - DEMARRAGE DIRECT
echo ======================================================================
echo.

REM Verifier le modele
if not exist "models\model_latest.pkl" (
    echo ERREUR: Modele non trouve
    echo.
    echo Veuillez d'abord:
    echo    1. Lancer: start_training.bat
    echo    2. Choisir option 3 (Pipeline complet)
    echo.
    pause
    exit /b 1
)

REM Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas accessible
    pause
    exit /b 1
)

echo Modele trouve
echo Python OK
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

pause

echo.
echo Lancement du bot...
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
