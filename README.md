#  GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)

**Bot de trading automatisé pour XAUUSD utilisant l'Intelligence Artificielle avancée**

##  Fonctionnalités Clés

-  **IA Ensemble Learning** : Random Forest + Gradient Boosting + XGBoost + LSTM
-  **Mode Scalping** : Trading haute fréquence M5/M15 (jusqu'à 50 trades/jour)
-  **Apprentissage Continu** : Auto-amélioration en temps réel
-  **Dashboard Web** : Interface moderne avec monitoring temps réel
-  **Statistiques Persistantes** : Métriques sauvegardées automatiquement
-  **Multi-Brokers** : Support XM, IC Markets, FTMO, etc.
-  **Détection News** : Arrêt automatique avant événements majeurs

##  Démarrage Ultra-Rapide

### Prérequis
- Python 3.8+
- MetaTrader 5
- Windows 10/11

### Installation & Lancement

`ash
# 1. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. LANCER LE BOT (c'est tout !)
START_BOT.bat
`

**Le bot s'occupe de tout automatiquement !** 

##  Performance Attendue

| Mode | Win Rate | ROI Mensuel | Max Drawdown |
|------|----------|-------------|--------------|
| **Standard H1/H4** | 55-65% | 5-15% | <15% |
| **Scalping M5/M15** | 60-70% | 8-20% | <10% |
| **IA Avancée** | 65-75% | 8-20% | <12% |

##  Structure du Projet

`
GOLD_TradingBot/
  gold_bot.py              # Bot principal
  config.yaml              # Configuration
  requirements.txt         # Dépendances
  START_BOT.bat           # Point d'entrée unique
  docs/                    # Documentation complète
     Home.md             # Index documentation
     Installation-Guide.md
     Quick-Start-Guide.md
     ML-Engine.md
     Risk-Management.md
  core/                    # Modules essentiels
  strategies/              # Stratégies avancées
  tools/                   # Utilitaires
  models/                  # Modèles entraînés
  data/                    # Données historiques
  logs/                    # Logs du système
`

##  Documentation

 **[Documentation Complète](docs/Home.md)** - Tous les guides détaillés

### Guides Principaux
- **[Installation Détaillée](docs/Installation-Guide.md)** - Setup complet
- **[Démarrage Rapide](docs/Quick-Start-Guide.md)** - Premiers pas
- **[Moteur IA](docs/ML-Engine.md)** - Fonctionnement technique
- **[Gestion Risques](docs/Risk-Management.md)** - Stratégies de protection

### Guides Spécialisés
- **[Dashboard Web](docs/DASHBOARD_GUIDE.md)** - Interface utilisateur
- **[Configuration Telegram](docs/TELEGRAM_SETUP.md)** - Notifications
- **[Déploiement Serveur](docs/DEPLOYMENT_GUIDE.md)** - Trading 24/7
- **[Apprentissage Online](docs/ONLINE_LEARNING_GUIDE.md)** - IA continue

##  Configuration Rapide

Éditez config.yaml :

`yaml
trading:
  mode: "demo"              # "demo" pour tester, "real" pour trading réel
  capital_profile: "micro"  # "micro", "small", "medium", "large", "scalping"

# Profils de capital :
# micro: 10-100$    | small: 100-500$    | medium: 500-2000$
# large: 2000$+     | scalping: tous capitaux (trading haute fréquence)
`

##  Scripts Utiles

`ash
# Entraînement rapide (5-10 min)
python tools/train_from_csv.py

# Entraînement complet (30 min)
python tools/master_training.py

# Lancement dashboard seul
python core/web_dashboard.py

# Backtesting
python tools/backtester_advanced.py
`

##  Sécurité & Avertissement

 **Le trading comporte des risques importants**

-  **Testez TOUJOURS en mode DEMO d'abord**
-  **Ne risquez que ce que vous pouvez perdre**
-  **Les performances passées ne garantissent pas les résultats futurs**
-  **Utilisez ce bot à vos propres risques**

##  Support

-  **[Issues GitHub](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)**
-  **[Discussions](https://github.com/mtanatinnyonja/GOLD_TradingBot/discussions)**
-  **Email** : Support via Issues

##  Licence

MIT License - Voir [LICENSE](LICENSE)

---

** Si ce projet vous aide, n'hésitez pas à donner une étoile !**

*Développé avec  par @mtanatinnyonja*
