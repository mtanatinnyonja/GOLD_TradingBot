@echo off@echo off

chcp 65001 >nulchcp 65001 >nul

title GOLD Trading Bot - IA LSTM Activetitle GOLD Trading Bot - Demarrage Direct



echo.echo.

echo ======================================================================echo ======================================================================

echo   🤖 GOLD TRADING BOT - IA LSTM ACTIVEEecho   GOLD TRADING BOT - DEMARRAGE DIRECT

echo ======================================================================echo ======================================================================

echo.echo.



REM Verifications rapidesREM Verifications rapides

echo Verification du systeme...echo Verification du systeme...



python --version >nul 2>&1python --version >nul 2>&1

if errorlevel 1 (if errorlevel 1 (

    echo [ERREUR] Python non installe    echo [ERREUR] Python non installe

    pause    pause

    exit /b 1    exit /b 1

))

echo [OK] Python detecteecho [OK] Python detecte



python -c "import pandas, numpy, sklearn" 2>nulpython -c "import pandas, numpy, sklearn" 2>nul

if errorlevel 1 (if errorlevel 1 (

    echo [ERREUR] Dependances manquantes    echo [ERREUR] Dependances manquantes

    pause    pause

    exit /b 1    exit /b 1

))

echo [OK] Dependances OKecho [OK] Dependances OK



if exist "models\model_advanced_latest.pkl" (if exist "models\model_advanced_latest.pkl" (

    echo [OK] Modele Avance present    echo [OK] Modele Avance present

) else if exist "models\model_latest.pkl" () else if exist "models\model_latest.pkl" (

    echo [OK] Modele Standard present    echo [OK] Modele Standard present

) else () else (

    echo [ERREUR] Aucun modele trouve    echo [ERREUR] Aucun modele trouve

    echo Lancez d'abord: python train_from_csv.py    echo Lancez d'abord: python train_from_csv.py

    pause    pause

    exit /b 1    exit /b 1

))



echo.echo.

echo ================================echo ======================================================================

echo 🔧 Activation environnement TensorFlowecho   DEMARRAGE DU BOT

echo ================================echo ======================================================================

echo.

REM Activer l'environnement virtuel

call .\goldenv\Scripts\activate.batecho Configuration:

echo   - Symbole: XAUUSD (OR)

echo.echo   - Mode: DEMO

echo ======================================================================echo   - Lots: 0.01 (micro)

echo   🚀 DEMARRAGE DU BOT AVEC IA LSTMecho   - AutoTrading: Active

echo ======================================================================echo.

echo.

echo Instructions:

echo Configuration:echo   - Le bot va analyser le marche toutes les 5 minutes

echo   - Symbole: XAUUSD (OR)echo   - Appuyez Ctrl+C pour arreter proprement

echo   - Mode: DEMOecho   - Les logs s'affichent en temps reel

echo   - Lots: 0.01 (micro)echo.

echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)

echo   - AutoTrading: Activeecho Demarrage dans 5 secondes...

echo.timeout /t 5 /nobreak >nul



echo Instructions:echo.

echo   - Le bot va analyser le marche toutes les 5 minutesecho ========================================

echo   - IA LSTM activee pour predictions amelioreesecho   BOT EN COURS D'EXECUTION...

echo   - Appuyez Ctrl+C pour arreter proprementecho ========================================

echo   - Les logs s'affichent en temps reelecho.

echo.

REM Lancer le bot

echo Demarrage dans 3 secondes...python -u gold_bot.py

timeout /t 3 /nobreak >nul

echo.

echo.echo.

echo ========================================echo ========================================

echo   🤖 BOT EN COURS D'EXECUTION...echo   BOT ARRETE

echo ========================================echo ========================================

echo.echo.

pause
REM Lancer le bot
python -u gold_bot.py

echo.
echo.
echo ========================================
echo   ✅ BOT ARRETE
echo ========================================
echo.
pause