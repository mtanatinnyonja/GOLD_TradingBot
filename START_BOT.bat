@echo off
chcp 65001 >nul
title GOLD Trading Bot - Demarrage Direct

echo.
echo ======================================================================
echo   GOLD TRADING BOT - DEMARRAGE DIRECT
echo ======================================================================
echo.

REM Verifications rapides
echo Verification du systeme...

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python non installe
    pause
    exit /b 1
)
echo [OK] Python detecte

python -c "import pandas, numpy, sklearn" 2>nul
if errorlevel 1 (
    echo [ERREUR] Dependances manquantes
    pause
    exit /b 1
)
echo [OK] Dependances OK

if exist "models\model_advanced_latest.pkl" (
    echo [OK] Modele Avance present
) else if exist "models\model_latest.pkl" (
    echo [OK] Modele Standard present
) else (
    echo [ERREUR] Aucun modele trouve
    echo Lancez d'abord: python train_from_csv.py
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo   DEMARRAGE DU BOT
echo ======================================================================
echo.

echo Configuration:
echo   - Symbole: XAUUSD (OR)
echo   - Mode: DEMO
echo   - Lots: 0.01 (micro)
echo   - AutoTrading: Active
echo.

echo Instructions:
echo   - Le bot va analyser le marche toutes les 5 minutes
echo   - Appuyez Ctrl+C pour arreter proprement
echo   - Les logs s'affichent en temps reel
echo.

echo Demarrage dans 5 secondes...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo   BOT EN COURS D'EXECUTION...
echo ========================================
echo.

REM Lancer le bot
python -u gold_bot.py

echo.
echo.
echo ========================================
echo   BOT ARRETE
echo ========================================
echo.
pause