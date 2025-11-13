@echo off
chcp 65001 >nul
title GOLD Trading Bot - LIVE TRAINING MODE

echo.
echo ======================================================================
echo   GOLD TRADING BOT - MODE ENTRAÎNEMENT LIVE
echo ======================================================================
echo.
echo Ce mode lance le bot ET l'entraînement périodique en parallèle
echo pour un apprentissage continu et automatique.
echo.
echo Fonctionnalités:
echo   ✓ Apprentissage online (très fréquent)
echo   ✓ Réentraînement batch automatique (périodique)
echo   ✓ Rechargement automatique des modèles
echo   ✓ Protection anti-conflits de fichiers
echo.

REM Setup Python
SET "ROOT_DIR=%~dp0"
SET "VENV_PY=%ROOT_DIR%goldenv\Scripts\python.exe"
IF EXIST "%VENV_PY%" (
    SET "PY_CMD=%VENV_PY%"
) ELSE (
    SET "PY_CMD=python"
)

echo Utilisation de Python: %PY_CMD%

REM Vérifications de base
echo [Verification] Dépendances...
"%PY_CMD%" tools\check_deps.py
if %errorlevel% neq 0 (
    echo [ERREUR] Dépendances manquantes
    pause
    exit /b 1
)

if not exist "config.yaml" (
    echo [ERREUR] config.yaml manquant
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo   CONFIGURATION LIVE TRAINING
echo ======================================================================
echo.

REM Configuration pour entraînement automatique
echo Configuration recommandée pour live training:
echo   - auto_retrain_enabled: true
echo   - retrain_interval_hours: 4-6 heures
echo   - auto_download_enabled: true
echo   - download_interval_hours: 2-4 heures
echo.

echo Démarrage du bot avec entraînement automatique activé...
echo.

REM Lancer le bot (qui gère l'entraînement automatique)
"%PY_CMD%" -u gold_bot.py

echo.
echo Mode Live Training terminé.
echo.
pause