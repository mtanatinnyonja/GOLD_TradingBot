@echo off@echo off@echo off@echo off@echo off@echo off

chcp 65001 >nul

title GOLD Trading Bot - IA LSTM Activechcp 65001 >nul



echo.title GOLD Trading Bot - IA LSTM Activechcp 65001 >nul

echo ======================================================================

echo   🤖 GOLD TRADING BOT - IA LSTM ACTIVEE

echo ======================================================================

echo.echo.title GOLD Trading Bot - IA LSTM Activechcp 65001 >nul



REM Verifications rapidesecho ======================================================================

echo Verification du systeme...

echo   🤖 GOLD TRADING BOT - IA LSTM ACTIVEE

python --version >nul 2>&1

if errorlevel 1 (echo ======================================================================

    echo [ERREUR] Python non installe

    pauseecho.echo.title GOLD Trading Bot - IA LSTM Activechcp 65001 >nulchcp 65001 >nul

    exit /b 1

)

echo [OK] Python detecte

REM Verifications rapidesecho ======================================================================

python -c "import pandas, numpy, sklearn" 2>nul

if errorlevel 1 (echo Verification du systeme...

    echo [ERREUR] Dependances manquantes

    pauseecho   🤖 GOLD TRADING BOT - IA LSTM ACTIVEE

    exit /b 1

)python --version >nul 2>&1

echo [OK] Dependances OK

if errorlevel 1 (echo ======================================================================

if exist "models\model_advanced_latest.pkl" (

    echo [OK] Modele Avance present    echo [ERREUR] Python non installe

) else if exist "models\model_latest.pkl" (

    echo [OK] Modele Standard present    pauseecho.echo.title GOLD Trading Bot - IA LSTM Activetitle GOLD Trading Bot - IA LSTM Active

) else (

    echo [ERREUR] Aucun modele trouve    exit /b 1

    echo Lancez d'abord: python train_from_csv.py

    pause)

    exit /b 1

)echo [OK] Python detecte



echo.REM Verifications rapidesecho ======================================================================

echo ================================

echo 🔧 Activation environnement TensorFlowpython -c "import pandas, numpy, sklearn" 2>nul

echo ================================

if errorlevel 1 (echo Verification du systeme...

REM Activer l'environnement virtuel

call .\goldenv\Scripts\activate.bat    echo [ERREUR] Dependances manquantes



echo.    pauseecho   🤖 GOLD TRADING BOT - IA LSTM ACTIVEE

echo ======================================================================

echo   🚀 DEMARRAGE DU BOT AVEC IA LSTM    exit /b 1

echo ======================================================================

echo.)python --version >nul 2>&1



echo Configuration:echo [OK] Dependances OK

echo   - Symbole: XAUUSD (OR)

echo   - Mode: DEMOif errorlevel 1 (echo ======================================================================

echo   - Lots: 0.01 (micro)

echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)if exist "models\model_advanced_latest.pkl" (

echo   - AutoTrading: Active

echo.    echo [OK] Modele Avance present    echo [ERREUR] Python non installe



echo Instructions:) else if exist "models\model_latest.pkl" (

echo   - Le bot va analyser le marche toutes les 5 minutes

echo   - IA LSTM activee pour predictions ameliorees    echo [OK] Modele Standard present    pauseecho.echo.echo.

echo   - Appuyez Ctrl+C pour arreter proprement

echo   - Les logs s'affichent en temps reel) else (

echo.

    echo [ERREUR] Aucun modele trouve    exit /b 1

echo Demarrage dans 3 secondes...

timeout /t 3 /nobreak >nul    echo Lancez d'abord: python train_from_csv.py



echo.    pause)

echo ========================================

echo   🤖 BOT EN COURS D'EXECUTION...    exit /b 1

echo ========================================

echo.)echo [OK] Python detecte



REM Lancer le bot

python -u gold_bot.py

echo.REM Verifications rapidesecho ======================================================================echo ======================================================================

echo.

echo.echo ================================

echo ========================================

echo   ✅ BOT ARRETEecho 🔧 Activation environnement TensorFlowpython -c "import pandas, numpy, sklearn" 2>nul

echo ========================================

echo.echo ================================

pause
if errorlevel 1 (echo Verification du systeme...

REM Activer l'environnement virtuel

call .\goldenv\Scripts\activate.bat    echo [ERREUR] Dependances manquantes



echo.    pauseecho   🤖 GOLD TRADING BOT - IA LSTM ACTIVEEecho   🤖 GOLD TRADING BOT - IA LSTM ACTIVEE

echo ======================================================================

echo   🚀 DEMARRAGE DU BOT AVEC IA LSTM    exit /b 1

echo ======================================================================

echo.)python --version >nul 2>&1



echo Configuration:echo [OK] Dependances OK

echo   - Symbole: XAUUSD (OR)

echo   - Mode: DEMOif errorlevel 1 (echo ======================================================================echo ======================================================================

echo   - Lots: 0.01 (micro)

echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)if exist "models\model_advanced_latest.pkl" (

echo   - AutoTrading: Active

echo.    echo [OK] Modele Avance present    echo [ERREUR] Python non installe



echo Instructions:) else if exist "models\model_latest.pkl" (

echo   - Le bot va analyser le marche toutes les 5 minutes

echo   - IA LSTM activee pour predictions ameliorees    echo [OK] Modele Standard present    pauseecho.echo.

echo   - Appuyez Ctrl+C pour arreter proprement

echo   - Les logs s'affichent en temps reel) else (

echo.

    echo [ERREUR] Aucun modele trouve    exit /b 1

echo Demarrage dans 3 secondes...

timeout /t 3 /nobreak >nul    echo Lancez d'abord: python train_from_csv.py



echo.    pause)

echo ========================================

echo   🤖 BOT EN COURS D'EXECUTION...    exit /b 1

echo ========================================

echo.)echo [OK] Python detecte



REM Lancer le bot

python -u gold_bot.py

echo.REM Verifications rapidesREM Verifications rapides

echo.

echo.echo ================================

echo ========================================

echo   ✅ BOT ARRETEecho 🔧 Activation environnement TensorFlowpython -c "import pandas, numpy, sklearn" 2>nul

echo ========================================

echo.echo ================================

pause
if errorlevel 1 (echo Verification du systeme...echo Verification du systeme...

REM Activer l'environnement virtuel

call .\goldenv\Scripts\activate.bat    echo [ERREUR] Dependances manquantes



echo.    pause

echo ======================================================================

echo   🚀 DEMARRAGE DU BOT AVEC IA LSTM    exit /b 1

echo ======================================================================

echo.)python --version >nul 2>&1python --version >nul 2>&1



echo Configuration:echo [OK] Dependances OK

echo   - Symbole: XAUUSD (OR)

echo   - Mode: DEMOif errorlevel 1 (if errorlevel 1 (

echo   - Lots: 0.01 (micro)

echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)if exist "models\model_advanced_latest.pkl" (

echo   - AutoTrading: Active

echo.    echo [OK] Modele Avance present    echo [ERREUR] Python non installe    echo [ERREUR] Python non installe



echo Instructions:) else if exist "models\model_latest.pkl" (

echo   - Le bot va analyser le marche toutes les 5 minutes

echo   - IA LSTM activee pour predictions ameliorees    echo [OK] Modele Standard present    pause    pause

echo   - Appuyez Ctrl+C pour arreter proprement

echo   - Les logs s'affichent en temps reel) else (

echo.

    echo [ERREUR] Aucun modele trouve    exit /b 1    exit /b 1

echo Demarrage dans 3 secondes...

timeout /t 3 /nobreak >nul    echo Lancez d'abord: python train_from_csv.py



echo.    pause))

echo ========================================

echo   🤖 BOT EN COURS D'EXECUTION...    exit /b 1

echo ========================================

echo.)echo [OK] Python detecteecho [OK] Python detecte



REM Lancer le bot

python -u gold_bot.py

echo.

echo.

echo.echo ================================

echo ========================================

echo   ✅ BOT ARRETEecho 🔧 Activation environnement TensorFlowpython -c "import pandas, numpy, sklearn" 2>nulpython -c "import pandas, numpy, sklearn" 2>nul

echo ========================================

echo.echo ================================

pause
if errorlevel 1 (if errorlevel 1 (

REM Activer l'environnement virtuel

call .\goldenv\Scripts\activate.bat    echo [ERREUR] Dependances manquantes    echo [ERREUR] Dependances manquantes



echo.    pause    pause

echo ======================================================================

echo   🚀 DEMARRAGE DU BOT AVEC IA LSTM    exit /b 1    exit /b 1

echo ======================================================================

echo.))



echo Configuration:echo [OK] Dependances OKecho [OK] Dependances OK

echo   - Symbole: XAUUSD (OR)

echo   - Mode: DEMO

echo   - Lots: 0.01 (micro)

echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)if exist "models\model_advanced_latest.pkl" (if exist "models\model_advanced_latest.pkl" (

echo   - AutoTrading: Active

echo.    echo [OK] Modele Avance present    echo [OK] Modele Avance present



echo Instructions:) else if exist "models\model_latest.pkl" () else if exist "models\model_latest.pkl" (

echo   - Le bot va analyser le marche toutes les 5 minutes

echo   - IA LSTM activee pour predictions ameliorees    echo [OK] Modele Standard present    echo [OK] Modele Standard present

echo   - Appuyez Ctrl+C pour arreter proprement

echo   - Les logs s'affichent en temps reel) else () else (

echo.

    echo [ERREUR] Aucun modele trouve    echo [ERREUR] Aucun modele trouve

echo Demarrage dans 3 secondes...

timeout /t 3 /nobreak >nul    echo Lancez d'abord: python train_from_csv.py    echo Lancez d'abord: python train_from_csv.py



echo.    pause    pause

echo ========================================

echo   🤖 BOT EN COURS D'EXECUTION...    exit /b 1    exit /b 1

echo ========================================

echo.))



REM Lancer le bot

python -u gold_bot.py

echo.echo.

echo.

echo.echo ================================echo ================================

echo ========================================

echo   ✅ BOT ARRETEecho 🔧 Activation environnement TensorFlowecho 🔧 Activation environnement TensorFlow

echo ========================================

echo.echo ================================echo ================================

pause


REM Activer l'environnement virtuelREM Activer l'environnement virtuel

call .\goldenv\Scripts\activate.batcall .\goldenv\Scripts\activate.bat



echo.echo.

echo ======================================================================echo ======================================================================

echo   🚀 DEMARRAGE DU BOT AVEC IA LSTMecho   🚀 DEMARRAGE DU BOT AVEC IA LSTM

echo ======================================================================echo ======================================================================

echo.echo.



echo Configuration:echo Configuration:

echo   - Symbole: XAUUSD (OR)echo   - Symbole: XAUUSD (OR)

echo   - Mode: DEMOecho   - Mode: DEMO

echo   - Lots: 0.01 (micro)echo   - Lots: 0.01 (micro)

echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)echo   - IA LSTM: ACTIVE (TensorFlow 2.20.0)

echo   - AutoTrading: Activeecho   - AutoTrading: Active

echo.echo.



echo Instructions:echo Instructions:

echo   - Le bot va analyser le marche toutes les 5 minutesecho   - Le bot va analyser le marche toutes les 5 minutes

echo   - IA LSTM activee pour predictions amelioreesecho   - IA LSTM activee pour predictions ameliorees

echo   - Appuyez Ctrl+C pour arreter proprementecho   - Appuyez Ctrl+C pour arreter proprement

echo   - Les logs s'affichent en temps reelecho   - Les logs s'affichent en temps reel

echo.echo.



echo Demarrage dans 3 secondes...echo Demarrage dans 3 secondes...

timeout /t 3 /nobreak >nultimeout /t 3 /nobreak >nul



echo.echo.

echo ========================================echo ========================================

echo   🤖 BOT EN COURS D'EXECUTION...echo   🤖 BOT EN COURS D'EXECUTION...

echo ========================================echo ========================================

echo.echo.



REM Lancer le botREM Lancer le bot

python -u gold_bot.pypython -u gold_bot.py



echo.echo.

echo.echo.

echo ========================================echo ========================================

echo   ✅ BOT ARRETEecho   ✅ BOT ARRETE

echo ========================================echo ========================================

echo.echo.

pausepause