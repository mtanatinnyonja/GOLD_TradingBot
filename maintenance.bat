@echo off
chcp 65001 >nul
title Maintenance GOLD Bot

echo.
echo ======================================================================
echo   🧹 MAINTENANCE - GOLD TRADING BOT
echo ======================================================================
echo.

echo Options de nettoyage:
echo.
echo   1. 🗑️ Nettoyer anciens modèles (garder le latest)
echo   2. 🗑️ Nettoyer anciens logs (garder 5 derniers)
echo   3. 🔄 Nettoyer cache Python
echo   4. 🧹 Nettoyage complet
echo   5. ❌ Annuler
echo.
set /p choice="Choix (1-5): "

if "%choice%"=="1" goto clean_models
if "%choice%"=="2" goto clean_logs  
if "%choice%"=="3" goto clean_cache
if "%choice%"=="4" goto clean_all
if "%choice%"=="5" goto exit
goto exit

:clean_models
echo Nettoyage des anciens modèles...
cd models
for %%f in (model_20*.pkl scaler_20*.pkl metrics_advanced_20*.txt) do (
    if not "%%f"=="model_latest.pkl" if not "%%f"=="model_advanced_latest.pkl" (
        if not "%%f"=="scaler_latest.pkl" if not "%%f"=="scaler_advanced_latest.pkl" (
            echo Suppression: %%f
            del "%%f" 2>nul
        )
    )
)
cd ..
echo ✅ Anciens modèles supprimés
pause
goto exit

:clean_logs
echo Nettoyage des anciens logs...
cd logs 2>nul
for /f "skip=5" %%f in ('dir /b /o-d *.log 2^>nul') do (
    echo Suppression: %%f
    del "%%f"
)
cd ..
echo ✅ Anciens logs supprimés
pause
goto exit

:clean_cache
echo Nettoyage du cache Python...
rmdir /s /q __pycache__ 2>nul
for /d %%d in (*) do (
    rmdir /s /q "%%d\__pycache__" 2>nul
)
echo ✅ Cache Python nettoyé
pause
goto exit

:clean_all
echo Nettoyage complet...
call :clean_models
call :clean_logs
call :clean_cache
echo ✅ Nettoyage complet terminé
pause
goto exit

:exit
exit /b 0