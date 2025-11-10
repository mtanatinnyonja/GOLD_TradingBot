@echo off@echo off

setlocal EnableDelayedExpansionsetlocal EnableDelayedExpansion

chcp 65001 >nulchcp 65001 >nul

title GOLD Trading Bottitle GOLD Trading Bot



:menu:menu

clscls

echo.echo.

echo ======================================================================echo ======================================================================

echo   GOLD TRADING BOT - POINT D'ENTREE UNIQUEecho   🚀 GOLD TRADING BOT - MENU PRINCIPAL

echo ======================================================================echo ======================================================================

echo.echo.



echo Verification du systeme:echo 🔍 État du système:

python --version >nul 2>&1 && echo [OK] Python detecte || echo [ERREUR] Python manquantpython --version >nul 2>&1 && echo ✅ Python OK || echo ❌ Python manquant



python -c "import pandas, numpy, sklearn" 2>nul && echo [OK] Dependances installees || echo [ERREUR] Dependances manquantespython -c "import pandas, numpy, sklearn" 2>nul && echo ✅ Dépendances OK || echo ❌ Dépendances manquantes



python -c "import MetaTrader5" 2>nul && echo [OK] MetaTrader 5 disponible || echo [INFO] MetaTrader 5 manquant (mode simulation)python -c "import MetaTrader5" 2>nul && echo ✅ MetaTrader 5 OK || echo ⚠️ MetaTrader 5 manquant



if exist "models\model_advanced_latest.pkl" (if exist "models\model_advanced_latest.pkl" (

    echo [OK] Modele Avance present    echo ✅ Modèle Avancé présent

    set "model_status=OK"    set "model_status=OK"

) else () else (

    if exist "models\model_latest.pkl" (    if exist "models\model_latest.pkl" (

        echo [OK] Modele Standard present        echo ✅ Modèle Standard présent

        set "model_status=OK"        set "model_status=OK"

    ) else (    ) else (

        echo [ERREUR] Aucun modele - Entrainement requis        echo ❌ Aucun modèle (entraînement requis)

        set "model_status=NO"        set "model_status=NO"

    )    )

))



echo.echo.

echo ======================================================================echo ======================================================================

echo   ACTIONS DISPONIBLESecho   ACTIONS DISPONIBLES

echo ======================================================================echo ======================================================================

echo.echo.

echo   1. Demarrer le bot tradingecho   1. 🚀 Démarrer le bot trading

echo   2. Entrainer le modele MLecho   2. 🤖 Entraîner le modèle

echo   3. Voir les statistiquesecho   3. 📊 Voir les statistiques  

echo   4. Consulter les logsecho   4. 📄 Consulter les logs

echo   5. Maintenance systemeecho   5. ❌ Quitter

echo   6. Quitterecho.

echo.

if "!model_status!"=="OK" (

if "!model_status!"=="OK" (    echo   💡 Recommandé: Option 1

    echo   Recommande: Option 1 (Demarrer le bot)) else (

) else (    echo   💡 Obligatoire: Option 2 d'abord

    echo   Obligatoire: Option 2 (Entrainer d'abord))

)

echo.

echo.set /p choice="👉 Votre choix (1-5): "

set /p choice="Votre choix (1-6): "

if "!choice!"=="1" goto start_bot

if "!choice!"=="1" goto start_botif "!choice!"=="2" goto train

if "!choice!"=="2" goto train_modelif "!choice!"=="3" goto stats

if "!choice!"=="3" goto show_statsif "!choice!"=="4" goto logs  

if "!choice!"=="4" goto show_logsif "!choice!"=="5" goto quit

if "!choice!"=="5" goto maintenance

if "!choice!"=="6" goto quitecho Choix invalide

timeout /t 2 /nobreak >nul

echo Choix invalide (1-6)goto menu

timeout /t 2 /nobreak

goto menu:start_bot

cls

:start_botecho.

clsecho ======================================================================

echo.echo   🚀 DÉMARRAGE DU BOT

echo ======================================================================echo ======================================================================

echo   DEMARRAGE DU BOT TRADINGecho.

echo ======================================================================

echo.if "!model_status!"=="NO" (

    echo ❌ Aucun modèle trouvé

if "!model_status!"=="NO" (    echo Entraînez d'abord le modèle (option 2)

    echo ERREUR: Aucun modele trouve    pause

    echo.    goto menu

    echo Solution: Utilisez l'option 2 pour entrainer un modele)

    echo.

    pauseecho 📋 Configuration:

    goto menuecho    • Capital: MICRO (2%% risque)

)echo    • Symbole: XAUUSD  

echo    • Mode: DEMO

echo Configuration:echo.

echo   Capital: MICRO (2%% risque, 0.01 lot)echo � IMPORTANT:

echo   Symbole: XAUUSD (OR)echo    • Le bot va démarrer dans une nouvelle fenêtre

echo   Mode: DEMOecho    • Vous verrez les logs de trading en temps réel

echo   Timeframe: H1echo    • Utilisez Ctrl+C pour arrêter le bot

echo.echo.

echo IMPORTANT:echo 🚀 Lancement du bot dans 3 secondes...

echo   - Le bot va afficher ses logs en temps reeltimeout /t 3 /nobreak

echo   - Utilisez Ctrl+C pour arreter le bot

echo   - Balance de demo: 10000 USDcls

echo.echo.

echo ======================================================================

echo Demarrage dans 3 secondes...echo   📈 BOT EN COURS D'EXÉCUTION...

timeout /t 3 /nobreakecho ======================================================================

echo.

echo.

echo ======================================================================start "GOLD Trading Bot" python -u gold_trading_bot.py

echo   BOT EN COURS D'EXECUTION...

echo ======================================================================echo ✅ Bot lancé dans une fenêtre séparée

echo.echo.

echo 💡 Pour arrêter le bot:

python -u gold_trading_bot.pyecho    1. Aller dans la fenêtre "GOLD Trading Bot"

echo    2. Appuyer Ctrl+C

echo.echo.

echo ======================================================================echo 📊 Pour voir les logs en temps réel:

if errorlevel 1 (echo    Regarder la fenêtre "GOLD Trading Bot"

    echo Statut: Bot arrete avec erreurecho.

    echo Conseil: Verifiez les logs (option 4)echo Appuyez sur une touche pour revenir au menu...

) else (pause

    echo Statut: Bot arrete normalementgoto menu

)

echo.:train

pausecls

goto menuecho.

echo ======================================================================

:train_modelecho   🤖 ENTRAÎNEMENT

clsecho ======================================================================

echo.echo.

echo ======================================================================

echo   ENTRAINEMENT DU MODELE MLecho Type d'entraînement:

echo ======================================================================echo   1. Rapide (5 min)

echo.echo   2. Complet (30 min) 

echo   3. Retour

echo Types d'entrainement:echo.

echo.set /p train_choice="Choix (1-3): "

echo   1. Rapide (5-10 minutes)

echo      - Modele standardif "!train_choice!"=="3" goto menu

echo      - Donnees recentesif "!train_choice!"=="1" (

echo.    echo Entraînement rapide...

echo   2. Complet (20-30 minutes)    python train_from_csv.py

echo      - Modele ensemble avance) else if "!train_choice!"=="2" (

echo      - Toutes les donnees    echo Entraînement complet...

echo      - Optimisation complete    python master_training.py

echo.) else (

echo   3. Retour au menu    echo Choix invalide

echo.    pause

set /p train_choice="Votre choix (1-3): "    goto train

)

if "!train_choice!"=="3" goto menu

if errorlevel 1 (

if "!train_choice!"=="1" (    echo ❌ Échec entraînement

    echo.) else (

    echo Entrainement rapide en cours...    echo ✅ Entraînement réussi

    echo ======================================================================    set "model_status=OK"

    python train_from_csv.py)

) else if "!train_choice!"=="2" (pause

    echo.goto menu

    echo Entrainement complet en cours...

    echo ======================================================================:stats

    python master_training.pycls

) else (echo.

    echo Choix invalideecho ======================================================================

    timeout /t 2 /nobreakecho   📊 STATISTIQUES

    goto train_modelecho ======================================================================

)echo.



echo.echo Modèles:

echo ======================================================================if exist "models\model_latest.pkl" echo • Standard

if errorlevel 1 (if exist "models\model_advanced_latest.pkl" echo • Avancé

    echo Statut: Entrainement echoue

    echo Conseil: Verifiez les donnees et dependancesecho.

) else (echo Métriques:

    echo Statut: Entrainement reussi !dir /b "models\metrics_*.txt" 2>nul

    echo Info: Le bot est maintenant pret a trader

    set "model_status=OK"echo.

)pause

echo.goto menu

pause

goto menu:logs

cls

:show_statsecho.

clsecho ======================================================================

echo.echo   📄 LOGS

echo ======================================================================echo ======================================================================

echo   STATISTIQUES ET METRIQUESecho.

echo ======================================================================

echo.if exist "logs\*.log" (

    echo Derniers logs:

echo Modeles disponibles:    dir /b "logs\*.log"

if exist "models\model_latest.pkl" () else (

    for %%f in ("models\model_latest.pkl") do echo   - Standard: %%~zf octets (%%~tf)    echo Aucun log

))

if exist "models\model_advanced_latest.pkl" (

    for %%f in ("models\model_advanced_latest.pkl") do echo   - Avance: %%~zf octets (%%~tf)echo.

)pause

goto menu

echo.

echo Dernieres metriques::quit

if exist "models\metrics_advanced_*.txt" (cls

    echo   Fichier le plus recent:echo.

    for /f %%f in ('dir /b /o-d "models\metrics_advanced_*.txt" 2^>nul') do (echo Au revoir !

        echo   %%ftimeout /t 2 /nobreak >nul

        echo   ----------------------------------------exit /b 0
        type "models\%%f"
        goto stats_done
    )
    :stats_done
) else (
    echo   Aucune metrique disponible
)

echo.
pause
goto menu

:show_logs
cls
echo.
echo ======================================================================
echo   CONSULTATION DES LOGS
echo ======================================================================
echo.

if exist "logs\*.log" (
    echo Fichiers de logs disponibles:
    for %%f in ("logs\*.log") do echo   - %%~nxf
    
    echo.
    echo Extraits du dernier log (20 lignes):
    echo ======================================================================
    for /f %%f in ('dir /b /o-d "logs\*.log" 2^>nul') do (
        powershell -command "Get-Content 'logs\%%f' | Select-Object -Last 20"
        goto logs_done
    )
    :logs_done
    echo ======================================================================
) else (
    echo Aucun fichier de log trouve
)

echo.
pause
goto menu

:maintenance
cls
echo.
echo ======================================================================
echo   MAINTENANCE SYSTEME
echo ======================================================================
echo.

echo Actions de maintenance:
echo.
echo   1. Nettoyer anciens modeles
echo   2. Nettoyer anciens logs
echo   3. Diagnostics complets
echo   4. Retour au menu
echo.
set /p maint_choice="Votre choix (1-4): "

if "!maint_choice!"=="4" goto menu
if "!maint_choice!"=="1" (
    echo Nettoyage des anciens modeles...
    cd models
    for %%f in (model_20*.pkl scaler_20*.pkl metrics_*20*.txt) do (
        if not "%%f"=="model_latest.pkl" if not "%%f"=="model_advanced_latest.pkl" (
            if not "%%f"=="scaler_latest.pkl" if not "%%f"=="scaler_advanced_latest.pkl" (
                echo Suppression: %%f
                del "%%f" 2>nul
            )
        )
    )
    cd ..
    echo Termine
) else if "!maint_choice!"=="2" (
    echo Nettoyage des anciens logs...
    cd logs 2>nul
    for /f "skip=5" %%f in ('dir /b /o-d *.log 2^>nul') do (
        echo Suppression: %%f
        del "%%f"
    )
    cd ..
    echo Termine
) else if "!maint_choice!"=="3" (
    echo.
    echo Test des modules Python:
    python -c "
modules = ['pandas', 'numpy', 'sklearn', 'yaml', 'MetaTrader5']
for mod in modules:
    try:
        __import__(mod)
        print(f'[OK] {mod}')
    except:
        print(f'[ERREUR] {mod}')
"
    echo.
    echo Test MetaTrader 5:
    python -c "
try:
    import MetaTrader5 as mt5
    if mt5.initialize():
        account = mt5.account_info()
        if account:
            print(f'[OK] Connecte - Compte: {account.login}, Balance: {account.balance}')
        mt5.shutdown()
    else:
        print('[INFO] MT5 disponible mais pas connecte')
except:
    print('[INFO] MT5 non disponible - Mode simulation OK')
"
) else (
    echo Choix invalide
    timeout /t 2 /nobreak
    goto maintenance
)

echo.
pause
goto menu

:quit
cls
echo.
echo ======================================================================
echo   FERMETURE
echo ======================================================================
echo.
echo Merci d'avoir utilise le GOLD Trading Bot !
echo.
echo GitHub: https://github.com/mtanatinnyonja/GOLD_TradingBot
echo.
echo Pour redemarrer: Double-cliquez sur START.bat
echo.
timeout /t 3 /nobreak
exit /b 0