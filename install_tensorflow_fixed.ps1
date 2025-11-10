# Script PowerShell pour activer l'IA LSTM avancée (TensorFlow)
# Version simplifiée et robuste

Write-Host "===============================" -ForegroundColor Cyan
Write-Host "🔧 Installation TensorFlow pour GOLD_TradingBot" -ForegroundColor Yellow
Write-Host "===============================" -ForegroundColor Cyan

# Vérifier Python 3.11
Write-Host "1. Vérification Python 3.11..." -ForegroundColor Green
try {
    $version = py -3.11 --version 2>$null
    if ($version) {
        Write-Host "   ✅ Python 3.11 trouvé" -ForegroundColor Green
    } else {
        throw "Python 3.11 non trouvé"
    }
} catch {
    Write-Host "   ❌ Python 3.11 non trouvé. Installez-le depuis python.org" -ForegroundColor Red
    exit 1
}

# Créer environnement virtuel
Write-Host "2. Création environnement virtuel..." -ForegroundColor Green
py -3.11 -m venv goldenv
Write-Host "   ✅ Environnement 'goldenv' créé" -ForegroundColor Green

# Activer et installer
Write-Host "3. Installation TensorFlow (cela peut prendre 5-10 minutes)..." -ForegroundColor Green
& ".\goldenv\Scripts\Activate.ps1"
python -m pip install --upgrade pip
pip install tensorflow
pip install -r requirements.txt
Write-Host "   ✅ TensorFlow et dépendances installés" -ForegroundColor Green

# Instructions finales
Write-Host "`n===============================" -ForegroundColor Cyan
Write-Host "✅ INSTALLATION RÉUSSIE !" -ForegroundColor Green
Write-Host "===============================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Pour activer l'IA LSTM :" -ForegroundColor Yellow
Write-Host "1. Modifiez config.yaml :" -ForegroundColor White
Write-Host "   advanced_ai:" -ForegroundColor White
Write-Host "     enabled: true" -ForegroundColor White
Write-Host ""
Write-Host "2. Lancez le bot :" -ForegroundColor Yellow
Write-Host "   .\goldenv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "   python gold_bot.py" -ForegroundColor White
Write-Host ""
Write-Host "===============================" -ForegroundColor Cyan