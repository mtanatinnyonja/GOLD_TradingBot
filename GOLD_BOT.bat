@echo off
REM =====================================================
REM  GOLD BOT - POINT D'ENTREE UNIQUE
REM  Double-cliquez sur ce fichier pour demarrer le bot
REM =====================================================

setlocal EnableDelayedExpansion
chcp 65001 >nul 2>&1
title GOLD Trading Bot

REM Verification rapide
echo.
echo ========================================
echo   GOLD TRADING BOT
echo ========================================
echo.

REM Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python non installe
    echo.
    echo Installez Python 3.8+ depuis python.org
    pause
    exit /b 1
)

REM Verifier modele
if not exist "models\model_advanced_latest.pkl" (
    if not exist "models\model_latest.pkl" (
        echo [INFO] Aucun modele trouve
        echo.
        echo Voulez-vous entrainer un modele maintenant ?
        echo   1. Oui (5-10 minutes)
        echo   2. Non (quitter)
        echo.
        set /p train_now="Votre choix (1-2): "

        if "!train_now!"=="1" (
            echo.
            echo Entrainement en cours...
            python train_from_csv.py
            if errorlevel 1 (
                echo.
                echo [ERREUR] Entrainement echoue
                pause
                exit /b 1
            )
        ) else (
            echo.
            echo Entrainement annule
            pause
            exit /b 0
        )
    )
)

REM Lancer le bot
echo.
echo [OK] Tout est pret
echo.
echo Lancement du bot dans 2 secondes...
echo (Utilisez Ctrl+C pour arreter)
echo.
timeout /t 2 /nobreak >nul

REM Demarrer le bot
python -u gold_bot.py

REM Gestion de l'arret
echo.
echo.
echo ========================================
echo   Bot arrete
echo ========================================
echo.
pause
