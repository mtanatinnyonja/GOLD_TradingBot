# 📁 Structure du Projet GOLD Trading Bot

## 🗂️ Organisation des Fichiers

```
GOLD_TradingBot/
│
├── 📄 gold_bot.py              # Bot principal
├── 📄 config.yaml              # Configuration
├── 📄 requirements.txt         # Dépendances Python
├── 📄 START_BOT.bat           # Lancer le bot
├── 📄 START_DASHBOARD.bat     # Lancer le dashboard seul
│
├── 📂 core/                    # Modules essentiels
│   ├── mt5_connector.py       # Connexion MetaTrader 5
│   ├── technical_indicators.py # Indicateurs techniques
│   ├── advanced_ml_model.py   # Modèle ML principal
│   ├── advanced_ai_model.py   # IA LSTM avancée
│   ├── news_detector.py       # Détection news économiques
│   ├── failure_analyzer.py    # Analyse des échecs
│   ├── telegram_notifier.py   # Notifications Telegram
│   └── web_dashboard.py       # Dashboard web interactif
│
├── 📂 strategies/              # Stratégies avancées
│   ├── market_intelligence.py # Intelligence de marché
│   ├── advanced_risk_manager.py # Gestion des risques
│   └── scalping_strategy.py  # Stratégie de scalping
│
├── 📂 tools/                   # Outils et utilitaires
│   ├── train_from_csv.py     # Entraînement des modèles
│   ├── download_mt5_data.py  # Téléchargement données MT5
│   ├── backtester_advanced.py # Backtesting
│   ├── models_manager.py     # Gestion des modèles
│   ├── optimize_strategy.py  # Optimisation
│   ├── quick_retrain.py      # Réentraînement rapide
│   └── master_training.py    # Entraînement master
│
├── 📂 tests/                   # Tests et scripts de vérification
│   ├── test_dashboard_mt5.py
│   ├── test_modal_behavior.py
│   ├── test_telegram.py
│   └── ...
│
├── 📂 archive/                 # Fichiers obsolètes archivés
│   ├── server_monitor.py
│   └── ...
│
├── 📂 models/                  # Modèles ML entraînés
├── 📂 data/                    # Données historiques
├── 📂 logs/                    # Logs du bot
└── 📂 docs/                    # Documentation

```

## 🚀 Utilisation

### Démarrer le Bot Principal
```bash
python gold_bot.py
```
ou
```bash
START_BOT.bat
```

### Démarrer le Dashboard Web Seul
```bash
python -m core.web_dashboard
```
ou
```bash
START_DASHBOARD.bat
```

### Entraîner un Modèle
```bash
python -m tools.train_from_csv data/gold_history_latest.csv
```

### Télécharger des Données MT5
```bash
python -m tools.download_mt5_data
```

### Lancer un Backtest
```bash
python -m tools.backtester_advanced
```

## 📦 Imports

Avec la nouvelle structure, utilisez les imports suivants :

```python
# Modules core
from core.mt5_connector import MT5Connector
from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel
from core.telegram_notifier import TelegramNotifier
from core.web_dashboard import TradingDashboard

# Stratégies
from strategies.market_intelligence import MarketIntelligence
from strategies.advanced_risk_manager import AdvancedRiskManager
from strategies.scalping_strategy import ScalpingStrategy

# Outils
from tools.train_from_csv import train_model
from tools.backtester_advanced import AdvancedBacktester
```

## ✨ Nouveautés

### ✅ Dashboard Web Fonctionnel
- Interface moderne en temps réel
- Graphiques de performance
- Contrôle du bot (démarrer/arrêter)
- Configuration en ligne
- Section entraînement IA
- Port par défaut : 8050

### ✅ Notifications Telegram
- Alertes en temps réel
- Notifications de trades
- Résumé quotidien
- Alertes d'erreurs

## 🧹 Fichiers Nettoyés

Les fichiers obsolètes ont été déplacés dans `archive/` :
- Scripts serveur (server_monitor.py, install_server.sh)
- Guides d'installation serveur
- Scripts de test obsolètes

Les tests ont été organisés dans `tests/` pour ne plus encombrer la racine.

## 📝 Configuration

Toute la configuration se fait dans [config.yaml](config.yaml) :
- Connexion MT5
- Stratégies de trading
- Notifications Telegram
- Dashboard web
- Auto-retraining
- Gestion des news

## 🛠️ Maintenance

### Ajouter un nouveau module core
1. Créer le fichier dans `core/`
2. Ajouter l'import dans `core/__init__.py`
3. Importer depuis `core.nom_module`

### Ajouter une nouvelle stratégie
1. Créer le fichier dans `strategies/`
2. Ajouter l'import dans `strategies/__init__.py`
3. Importer depuis `strategies.nom_strategie`
