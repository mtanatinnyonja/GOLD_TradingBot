@echo off
REM Script de nettoyage automatique des fichiers temporaires
REM Nettoie les logs, caches et fichiers temporaires du bot de trading

echo ========================================
echo NETTOYAGE DES FICHIERS TEMPORAIRES
echo ========================================
echo.

REM Aller dans le repertoire du script
cd /d "%~dp0"

echo [1/4] Nettoyage du dossier logs/...
echo.

REM Supprimer les logs d'entraînement
if exist logs\train_*.log (
    echo [SUPPRESSION] Logs d'entraînement...
    del logs\train_*.log /Q
    echo [OK] Logs d'entraînement supprimes
) else (
    echo [INFO] Aucun log d'entraînement trouve
)

REM Supprimer les anciens fichiers MT5 (garder seulement les 5 plus recents)
echo.
echo [SUPPRESSION] Anciens fichiers MT5...
for /f "skip=5 delims=" %%i in ('dir logs\mt5_*.json /b /o:-d 2^>nul') do (
    echo Suppression de logs\%%i
    del logs\%%i /Q
)

REM Supprimer les anciens backups de trades_history
echo.
echo [SUPPRESSION] Anciens backups trades_history...
for /f "skip=3 delims=" %%i in ('dir logs\trades_history.json.bak.* /b /o:-d 2^>nul') do (
    echo Suppression de logs\%%i
    del logs\%%i /Q
)

echo.
echo [2/4] Nettoyage du dossier models/...
echo.

REM Supprimer les anciens caches de features (garder seulement les 3 plus recents)
if exist models\features_cache_*.npz (
    echo [SUPPRESSION] Anciens caches de features...
    for /f "skip=3 delims=" %%i in ('dir models\features_cache_*.npz /b /o:-d 2^>nul') do (
        echo Suppression de models\%%i
        del models\%%i /Q
    )
    echo [OK] Anciens caches nettoyes
) else (
    echo [INFO] Aucun cache de features trouve
)

REM Supprimer les anciennes metriques (garder seulement les 5 plus recentes)
if exist models\metrics_advanced_*.txt (
    echo.
    echo [SUPPRESSION] Anciennes metriques...
    for /f "skip=5 delims=" %%i in ('dir models\metrics_advanced_*.txt /b /o:-d 2^>nul') do (
        echo Suppression de models\%%i
        del models\%%i /Q
    )
    echo [OK] Anciennes metriques nettoyees
) else (
    echo [INFO] Aucune metrique ancienne trouvee
)

echo.
echo [3/4] Nettoyage du dossier data/...
echo.

REM Supprimer les anciens fichiers gold_history (sauf latest)
if exist data\gold_history_*.csv (
    echo [SUPPRESSION] Anciens fichiers gold_history...
    for /f "delims=" %%i in ('dir data\gold_history_*.csv /b') do (
        if not "%%i"=="gold_history_latest.csv" (
            echo Suppression de data\%%i
            del data\%%i /Q
        )
    )
    echo [OK] Anciens fichiers gold_history nettoyes
) else (
    echo [INFO] Aucun ancien fichier gold_history trouve
)

echo.
echo ========================================
echo NETTOYAGE TERMINE AVEC SUCCES !
echo ========================================
echo.
echo Fichiers conserves :
echo   - Modeles principaux (_latest.pkl)
echo   - Scalers principaux (_latest.pkl)
echo   - Logs essentiels (gold_bot.log, trade_stats.log, etc.)
echo   - 5 fichiers MT5 les plus recents
echo   - 3 derniers caches de features
echo   - 5 dernieres metriques
echo   - 3 derniers backups trades_history
echo.
echo [INFO] Pour automatiser : Planifier ce script hebdomadairement
echo    avec le Planificateur de taches Windows
echo.
pause