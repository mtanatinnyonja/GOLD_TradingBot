@echo off
chcp 65001 >nul
title GOLD Trading Bot - IA LSTM Active

echo.
echo ======================================================================
echo   🤖 GOLD TRADING BOT - IA LSTM ACTIVEE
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
echo ================================
echo 🔧 Activation environnement TensorFlow
echo ================================

REM Activer l'environnement virtuel
call .\goldenv\Scripts\activate.bat

echo.
echo ======================================================================
echo   🚀 DEMARRAGE DU BOT AVEC IA LSTM
echo ======================================================================
echo.

echo Configuration:
echo   - Symbole: XAUUSD (OR)
echo   - Mode: DEMO
echo   - Lots: 0.01 (micro)
echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)
echo   - AutoTrading: Active
echo.

echo Instructions:
echo   - Le bot va analyser le marche toutes les 5 minutes
echo   - IA LSTM activee pour predictions ameliorees
echo   - Appuyez Ctrl+C pour arreter proprement
echo   - Les logs s'affichent en temps reel
echo.

echo Demarrage dans 3 secondes...
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   🤖 BOT EN COURS D'EXECUTION...
echo ========================================
echo.

REM Lancer le bot
python -u gold_bot.py

echo.
echo.
echo ========================================
echo   ✅ BOT ARRETE
echo ========================================
echo.
pause