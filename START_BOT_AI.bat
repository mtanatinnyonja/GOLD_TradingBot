@echo off
REM Script de lancement du GOLD Trading Bot avec IA LSTM
REM ====================================================

echo ================================
echo 🔧 Activation environnement TensorFlow
echo ================================

REM Activer l'environnement virtuel
call .\goldenv\Scripts\activate.bat

echo.
echo ================================
echo 🤖 Démarrage du GOLD Trading Bot
echo ================================
echo.

REM Lancer le bot
python gold_bot.py

echo.
echo ================================
echo ✅ Session terminée
echo ================================
pause