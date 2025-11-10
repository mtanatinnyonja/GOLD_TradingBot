# Script PowerShell pour activer l'IA LSTM avancée (TensorFlow)
# À exécuter dans PowerShell (après avoir installé Python 3.11)

Write-Host '==============================='
Write-Host '🔧 Création environnement Python 3.11 pour GOLD_TradingBot'
Write-Host '==============================='

# 1. Vérifier Python 3.11
$pythonVersion = py -3.11 --version 2>$null
if (-not $pythonVersion) {
    Write-Host '❌ Python 3.11 non trouvé. Installez-le depuis https://www.python.org/downloads/release/python-3110/'
    exit 1
}

# 2. Créer l'environnement virtuel
py -3.11 -m venv goldenv

# 3. Activer l'environnement
.\goldenv\Scripts\Activate.ps1

# 4. Mettre à jour pip
python -m pip install --upgrade pip

# 5. Installer TensorFlow et les dépendances du bot
pip install tensorflow
pip install -r requirements.txt

# 6. Activer l'IA LSTM dans la config (manuel)
Write-Host ''
Write-Host '⚙️  Modifiez config.yaml : advanced_ai.enabled: true'
Write-Host 'Exemple :'
Write-Host 'advanced_ai:'
Write-Host '  enabled: true'

Write-Host ''
Write-Host '==============================='
Write-Host '✅ Installation terminée !'
Write-Host 'Pour lancer le bot avec IA LSTM :'
Write-Host '.\goldenv\Scripts\Activate.ps1'
Write-Host 'python gold_bot.py'
Write-Host '==============================='