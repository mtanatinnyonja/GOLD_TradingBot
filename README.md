# 🤖 GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.1%20Pro-brightgreen.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Bot de trading automatisé pour XAU (Gold) utilisant de l'IA avancée et un pipeline d'entraînement résilient.

---

## ✨ Nouveautés v2.1

- **🧹 Scripts de nettoyage automatique** : `CLEANUP.bat` et `CLEANUP.ps1` pour maintenance hebdomadaire
- **📊 Téléchargement optimisé** : Sauvegarde directe vers `gold_history_latest.csv` (plus d'archives)
- **🔧 Support multi-brokers** : XAUUSDM pour XM, auto-détection des symboles
- **📈 Entraînement propre** : Nettoyage automatique des anciens modèles et caches
- **⚡ Performance améliorée** : Moins de fichiers temporaires, démarrage plus rapide

---

## 🚀 Démarrage rapide (Windows)

Prérequis : Python 3.8+, MetaTrader 5 installé et connecté.

### 1️⃣ Installation
```powershell
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# Créer environnement virtuel (recommandé)
python -m venv goldenv
.\goldenv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2️⃣ Configuration rapide
Éditez `config.yaml` :
```yaml
trading:
  mode: "demo"              # 'demo' ou 'live'
  capital_profile: "micro"  # 'micro', 'small', 'medium', 'large', 'scalping'
```

### 3️⃣ Lancement du bot
```powershell
# Point d'entrée unique
START_BOT.bat

# OU entraînement séparé
TRAIN_ML.bat
```

> **Remarque** : `goldenv-tf` est fourni pour isoler TensorFlow du venv principal.

---

## 📦 Entraînement ML

### Entraînement simple
```powershell
python -m tools.train_from_csv data\gold_history_latest.csv
```

### Entraînement chunked (recommandé)
```powershell
python -m tools.train_from_csv data\gold_history_latest.csv --chunks 5
```
> `TRAIN_ML.bat` exécute le mode chunked par défaut avec rapport `models/chunk_train_report_*.json`.

---

## 🧹 Maintenance & Nettoyage

### Nettoyage manuel
```powershell
# Script batch simple (recommandé)
CLEANUP.bat

# Script PowerShell avancé
.\CLEANUP.ps1                 # Interactif
.\CLEANUP.ps1 -Force         # Sans confirmation
.\CLEANUP.ps1 -DryRun        # Mode test
```

### Nettoyage automatique hebdomadaire
Configurez le Planificateur de tâches Windows :
1. Rechercher "Planificateur de tâches"
2. Créer tâche → "Hebdomadairement" → Lundi 02h00
3. Action : `C:\GOLD_TradingBot\CLEANUP.bat`
4. Démarrer dans : `C:\GOLD_TradingBot`

> **Nettoyé automatiquement** : Logs anciens, caches, métriques, fichiers temporaires MT5

---

## 📁 Structure du projet

```
GOLD_TradingBot/
├── 📁 core/                    # Modules principaux
│   ├── mt5_connector.py        # Interface MetaTrader 5 (multi-brokers)
│   ├── technical_indicators.py # 40+ indicateurs techniques
│   ├── advanced_ml_model.py    # Ensemble ML (RF + GB + XGB)
│   ├── advanced_ai_model.py    # IA LSTM (optionnel)
│   └── ...
├── 📁 strategies/              # Stratégies spécialisées
├── 📁 tools/                   # Utilitaires
│   ├── train_from_csv.py       # Pipeline d'entraînement
│   ├── download_mt5_data.py    # Téléchargement données MT5
│   ├── sync_mt5_history.py     # Synchronisation MT5
│   └── check_tensorflow.py     # Vérification TF
├── 📁 data/                    # Données historiques
│   └── gold_history_latest.csv # Données principales
├── 📁 models/                  # Modèles entraînés
├── 📁 logs/                    # Logs et historique
├── 📁 docs/                    # Documentation complète
├── CLEANUP.bat                 # 🆕 Nettoyage automatique
├── config.yaml                 # Configuration centrale
├── gold_bot.py                 # Bot principal
├── START_BOT.bat               # Launcher Windows
└── requirements.txt            # Dépendances
```

---

## 📚 Documentation

Consultez `docs/` pour les guides détaillés :

| Guide | Description |
|-------|-------------|
| **[Home.md](docs/Home.md)** | Index complet de la documentation |
| **[MAINTENANCE.md](docs/MAINTENANCE.md)** | 🆕 Nettoyage et maintenance automatique |
| **[Quick-Start-Guide.md](docs/Quick-Start-Guide.md)** | Démarrage en 10 minutes |
| **[Installation-Guide.md](docs/Installation-Guide.md)** | Installation complète |
| **[ML-Engine.md](docs/ML-Engine.md)** | Fonctionnement de l'IA |
| **[Risk-Management.md](docs/Risk-Management.md)** | Gestion des risques |
| **[DASHBOARD_GUIDE.md](docs/DASHBOARD_GUIDE.md)** | Interface web |
| **[TELEGRAM_SETUP.md](docs/TELEGRAM_SETUP.md)** | Notifications Telegram |
| **[DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)** | Déploiement serveur |
| **[ONLINE_LEARNING_GUIDE.md](docs/ONLINE_LEARNING_GUIDE.md)** | Apprentissage continu |
| **[CLEANUP_README.md](docs/CLEANUP_README.md)** | Scripts de nettoyage détaillés |

---

## ⚙️ Configuration avancée

### Profils de capital
```yaml
# Micro (10-100$) - Plus sûr pour débutants
capital_profiles:
  micro:
    risk_per_trade_percent: 2.0
    max_daily_trades: 15
    use_fixed_lot: true
    fixed_lot_size: 0.01

# Scalping (tous capitaux) - Trading haute fréquence
  scalping:
    risk_per_trade_percent: 1.5
    max_daily_trades: 50
    stop_loss_pips: 8
    take_profit_pips: 15
```

### IA avancée
```yaml
advanced_ai:
  enabled: true           # Active LSTM (nécessite TensorFlow)
  lstm_layers: [128, 64, 32]
  epochs: 100
  validation_split: 0.2

model:
  lookback_candles: 20    # Fenêtre temporelle
  min_confidence: 0.60    # Seuil de confiance
```

---

## 🔧 Outils et maintenance

| Outil | Commande | Description |
|-------|----------|-------------|
| **Synchronisation MT5** | `tools/sync_mt5_history.py` | Historique trades (auto au démarrage) |
| **Téléchargement données** | `tools/download_mt5_data.py` | Données MT5 avec auto-détection symbole |
| **Entraînement** | `tools/train_from_csv.py` | Pipeline ML avec chunking |
| **Vérification TF** | `tools/check_tensorflow.py` | Test TensorFlow non invasif |
| **Nettoyage** | `CLEANUP.bat` | 🆕 Maintenance automatique |
| **Nettoyage historique** | `tools/clean_trades_history.py` | Purge entrées suspectes |

---

## 📊 Fonctionnalités clés

### 🤖 Intelligence Artificielle
- **Ensemble Learning** : Random Forest + Gradient Boosting + XGBoost
- **IA LSTM** : Réseaux de neurones pour analyse temporelle
- **780+ Variables** : Features techniques et patterns
- **Apprentissage des Échecs** : Amélioration automatique continue

### 💰 Gestion du Risque
- **Critère de Kelly** : Dimensionnement optimal des positions
- **Stop Loss Dynamique** : Basé sur ATR (volatilité)
- **Limites Multi-Niveau** : Protection compte et trade
- **Profils de Capital** : Micro, Small, Medium, Large, Scalping

### 📈 Trading Adaptatif
- **Multi-Timeframe** : H1/H4 + M5/M15 pour scalping
- **Filtrage Confiance** : Seulement les meilleurs signaux
- **Adaptation Marché** : Apprentissage des conditions locales
- **Statistiques Persistantes** : Métriques journalières sauvegardées

---

## ⚠️ Avertissement important

Le trading comporte des risques substantiels de perte et peut ne pas convenir à tous les investisseurs.

**Règles d'or :**
- ✅ **TOUJOURS tester en DEMO d'abord**
- ✅ **Ne risquer que ce que vous pouvez perdre**
- ✅ **Commencer petit** (profil micro)
- ✅ **Surveiller régulièrement** les performances

---

## 🧾 Licence

Distribué sous licence MIT — voir `LICENSE` pour plus de détails.

---

## 🤝 Contribution

Les contributions sont les bienvenues ! Forkez le projet, créez une branche pour votre feature, puis ouvrez une Pull Request.

---

*Développé avec ❤️ par [@mtanatinnyonja](https://github.com/mtanatinnyonja)*


