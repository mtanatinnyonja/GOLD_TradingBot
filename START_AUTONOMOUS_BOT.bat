@echo off
REM Script de démarrage du bot autonome avec évolution
echo ========================================
echo 🤖 BOT DE TRADING GOLD AUTONOME
echo ========================================
echo.

REM Activer l'environnement virtuel compatible TensorFlow
echo 🔧 Activation environnement virtuel...
call goldenv-tf-311\Scripts\activate.bat

REM Vérifier l'environnement
echo 🐍 Python version:
python --version
echo.

REM Lancer le bot
echo 🚀 Démarrage du bot avec évolution autonome...
python gold_bot.py

pause