# 🤖 GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Bot de trading automatisé pour XAUUSD utilisant l'Intelligence Artificielle avancée avec apprentissage continu**

---

## ✨ Fonctionnalités Principales

<div align="center">

| 🚀 **IA Ensemble Learning** | ⚡ **Mode Scalping** | 📊 **Dashboard Web** |
|:---------------------------:|:--------------------:|:---------------------:|
| Random Forest + Gradient Boosting + XGBoost + LSTM | Trading haute fréquence M5/M15 (jusqu'à 50 trades/jour) | Interface moderne avec monitoring temps réel |

| 🔄 **Apprentissage Continu** | 💾 **Statistiques Persistantes** | 🌐 **Multi-Brokers** |
|:----------------------------:|:--------------------------------:|:---------------------:|
| Auto-amélioration en temps réel | Métriques sauvegardées automatiquement | Support XM, IC Markets, FTMO, etc. |

| 📰 **Détection News** | 🛡️ **Gestion Risques** | 📱 **Notifications** |
|:---------------------:|:-----------------------:|:--------------------:|
| Arrêt automatique avant événements majeurs | Stop-loss dynamiques et protection | Telegram & interface web |

</div>

---

## 🏆 Performance Attendue

| Mode | Win Rate | ROI Mensuel | Max Drawdown | Recommandé |
|------|----------|-------------|--------------|------------|
| **🕐 Standard H1/H4** | 55-65% | 5-15% | <15% | Débutants |
| **⚡ Scalping M5/M15** | 60-70% | 8-20% | <10% | Confirmés |
| **🤖 IA Avancée** | 65-75% | 8-20% | <12% | Experts |

---

## 🚀 Démarrage Ultra-Rapide

### 📋 Prérequis
- ✅ Python 3.8+
- ✅ MetaTrader 5
- ✅ Windows 10/11

### ⚡ Installation & Lancement (3 étapes)

```bash
# 1. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. LANCER LE BOT (c'est tout !)
START_BOT.bat
```

Note rapide:
- Si vous préférez utiliser un environnement virtuel (recommandé) :

```powershell
python -m venv goldenv
.\goldenv\Scripts\Activate.ps1   # PowerShell
pip install -r requirements.txt
.\START_BOT.bat
```

- Pour lancer uniquement l'entraînement (sans démarrer le bot) :

```powershell
.\TRAIN_ML.bat
```

- Pour tester TensorFlow sans toucher au venv de prod, un venv dédié a été fourni : `goldenv-tf` (optionnel). Un petit utilitaire non-invasif est aussi disponible : `tools/check_tensorflow.py`.
Note: `START_BOT.bat` détecte automatiquement `goldenv-tf` and will use it if TensorFlow is available there — this enables TensorFlow mode without modifying your main `goldenv`.

> **🎯 Le bot s'occupe de tout automatiquement ! Configuration, entraînement IA, et trading.**

---

## 📁 Structure du Projet

```
GOLD_TradingBot/
├── 📄 gold_bot.py              # 🏠 Bot principal
├── ⚙️  config.yaml              # Configuration centralisée
├── 📦 requirements.txt         # Dépendances Python
├── 🚀 START_BOT.bat           # Point d'entrée unique
├── 📚 docs/                    # 📖 Documentation complète
│   ├── 🏠 Home.md             # Index central
│   ├── 📋 Installation-Guide.md
│   ├── ⚡ Quick-Start-Guide.md
│   ├── 🧠 ML-Engine.md
│   └── 🛡️  Risk-Management.md
├── 🧠 core/                    # Modules essentiels
├── 📈 strategies/              # Stratégies avancées
├── 🛠️  tools/                   # Utilitaires & outils
├── 🤖 models/                  # Modèles entraînés
├── 💾 data/                    # Données historiques
└── 📝 logs/                    # Logs du système
```

---

## 📚 Documentation

### 🎯 **[Documentation Complète](docs/Home.md)** - Tous les guides détaillés

#### 📋 Guides Essentiels
- **[📋 Installation Détaillée](docs/Installation-Guide.md)** - Setup complet étape par étape
- **[⚡ Démarrage Rapide](docs/Quick-Start-Guide.md)** - Premiers pas en 5 minutes
- **[🧠 Moteur IA](docs/ML-Engine.md)** - Fonctionnement technique détaillé
- **[🛡️ Gestion Risques](docs/Risk-Management.md)** - Stratégies de protection avancées

#### 🔧 Guides Spécialisés
- **[📊 Dashboard Web](docs/DASHBOARD_GUIDE.md)** - Interface utilisateur complète
- **[📱 Configuration Telegram](docs/TELEGRAM_SETUP.md)** - Notifications temps réel
- **[🌐 Déploiement Serveur](docs/DEPLOYMENT_GUIDE.md)** - Trading 24/7 automatisé
- **[🔄 Apprentissage Online](docs/ONLINE_LEARNING_GUIDE.md)** - IA auto-améliorante

---

## ⚙️ Configuration Rapide

Éditez simplement `config.yaml` :

```yaml
trading:
  mode: "demo"              # "demo" pour tester, "real" pour trading réel
  capital_profile: "micro"  # "micro", "small", "medium", "large", "scalping"

# 💰 Profils de capital :
# • micro: 10-100$    • small: 100-500$    • medium: 500-2000$
# • large: 2000$+     • scalping: tous capitaux (trading haute fréquence)
```

---

## 🛠️ Scripts Utiles

```bash
# 🎯 Entraînement rapide (5-10 min)
python tools/train_from_csv.py

# 🧠 Entraînement complet (30 min)
python tools/master_training.py

# One-click training (Windows)
.\TRAIN_ML.bat

# 📊 Lancement dashboard seul
python core/web_dashboard.py

# 📈 Backtesting avancé
python tools/backtester_advanced.py
```

---

## ⚠️ Sécurité & Avertissement

<div align="center">

### 🚨 **Le trading comporte des risques importants**

</div>

- ✅ **Testez TOUJOURS en mode DEMO d'abord**
- ✅ **Ne risquez que ce que vous pouvez perdre**
- ✅ **Les performances passées ne garantissent pas les résultats futurs**
- ✅ **Utilisez ce bot à vos propres risques**

---

## 💬 Support & Communauté

- 🐛 **[Issues GitHub](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)** - Signaler un bug
- 💬 **[Discussions](https://github.com/mtanatinnyonja/GOLD_TradingBot/discussions)** - Questions & support
- 📧 **Email** : Support via Issues GitHub

---

## 📄 Licence

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Distribué sous licence MIT - Libre d'utilisation et modification**

---

<div align="center">

### ⭐ **Si ce projet vous aide, n'hésitez pas à donner une étoile !**

**Développé avec ❤️ par [@mtanatinnyonja](https://github.com/mtanatinnyonja)**

*Intelligence Artificielle au service du trading algorithmique*

</div>