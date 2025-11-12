# 🤖 GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)
# 🤖 GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Bot de trading automatisé pour XAU (Gold) utilisant de l'IA avancée et un pipeline d'entraînement résilient.

---

## ✨ Nouveautés importantes

- **START_BOT.bat** exécute automatiquement `tools/sync_mt5_history.py` pour récupérer et persister l'historique MT5 (canonique) dans `logs/trades_history.json`. Déduplication incluse. Pour désactiver : définissez `SKIP_MT5_SYNC=1`.
- **`goldenv-tf`** : venv séparé pour TensorFlow. `START_BOT.bat` détecte `goldenv-tf` et l'utilisera si TF y est installé (permet d'éviter d'installer TF dans le venv de production).
- **Entraînement chunked** : `TRAIN_ML.bat` et le réentraînement automatique lancent `tools.train_from_csv` avec `--chunks 5` par défaut. Chaque chunk produit des checkpoints dans `models/` et un rapport `models/chunk_train_report_*.json`.
- **Diagnostics améliorés** : synchronisation écrit maintenant des dumps (`logs/mt5_deals_raw_*.json`, `logs/mt5_symbol_list_*.json`, `logs/mt5_selected_symbol.txt`) pour aide au débogage des symboles broker-spécifiques.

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

## 📁 Structure du projet

```
GOLD_TradingBot/
├── 📁 core/                    # Modules principaux
│   ├── mt5_connector.py        # Interface MetaTrader 5
│   ├── technical_indicators.py # 40+ indicateurs techniques
│   ├── advanced_ml_model.py    # Ensemble ML (RF + GB + XGB)
│   ├── advanced_ai_model.py    # IA LSTM (optionnel)
│   └── ...
├── 📁 strategies/              # Stratégies spécialisées
├── 📁 tools/                   # Utilitaires
│   ├── train_from_csv.py       # Pipeline d'entraînement
│   ├── sync_mt5_history.py     # Synchronisation MT5
│   └── check_tensorflow.py     # Vérification TF
├── 📁 data/                    # Données historiques
├── 📁 models/                  # Modèles entraînés
├── 📁 logs/                    # Logs et historique
├── 📁 docs/                    # Documentation complète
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
| **[Quick-Start-Guide.md](docs/Quick-Start-Guide.md)** | Démarrage en 10 minutes |
| **[Installation-Guide.md](docs/Installation-Guide.md)** | Installation complète |
| **[ML-Engine.md](docs/ML-Engine.md)** | Fonctionnement de l'IA |
| **[Risk-Management.md](docs/Risk-Management.md)** | Gestion des risques |
| **[DASHBOARD_GUIDE.md](docs/DASHBOARD_GUIDE.md)** | Interface web |
| **[TELEGRAM_SETUP.md](docs/TELEGRAM_SETUP.md)** | Notifications Telegram |
| **[DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)** | Déploiement serveur |
| **[ONLINE_LEARNING_GUIDE.md](docs/ONLINE_LEARNING_GUIDE.md)** | Apprentissage continu |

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
| **Entraînement** | `tools/train_from_csv.py` | Pipeline ML avec chunking |
| **Vérification TF** | `tools/check_tensorflow.py` | Test TensorFlow non invasif |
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

# 🤖 GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAU-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Bot de trading automatisé pour XAU (Gold) utilisant de l'IA avancée et un pipeline d'entraînement résilient.

---

## ✨ Nouveautés importantes

- START_BOT.bat exécute automatiquement `tools/sync_mt5_history.py` pour récupérer et persister l'historique MT5 (canonique) dans `logs/trades_history.json`. Déduplication incluse. Pour désactiver : définissez `SKIP_MT5_SYNC=1`.
- `goldenv-tf` : venv séparé pour TensorFlow. `START_BOT.bat` détecte `goldenv-tf` et l'utilisera si TF y est installé (permet d'éviter d'installer TF dans le venv de production).
- Entraînement chunked : `TRAIN_ML.bat` et le réentraînement automatique lancent `tools.train_from_csv` avec `--chunks 5` par défaut. Chaque chunk produit des checkpoints dans `models/` et un rapport `models/chunk_train_report_*.json`.
- Diagnostics améliorés : synchronisation écrit maintenant des dumps (`logs/mt5_deals_raw_*.json`, `logs/mt5_symbol_list_*.json`, `logs/mt5_selected_symbol.txt`) pour aide au débogage des symboles broker-spécifiques.

---

## 🚀 Démarrage rapide (Windows)

Prérequis : Python 3.8+, MetaTrader 5 installé et connecté.

1) Cloner le dépôt

```powershell
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot
```

2) (recommandé) créer un environnement virtuel et installer les dépendances

```powershell
python -m venv goldenv
.\goldenv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3) Lancer le bot (point d'entrée unique)

```powershell
START_BOT.bat
```

- Lancer l'entraînement one-click :

```powershell
.\TRAIN_ML.bat
```

- Vérifier TensorFlow (non invasif) :

```powershell
python tools/check_tensorflow.py
```

> Remarque : `goldenv-tf` est fourni pour isoler TensorFlow du venv principal. Le launcher l'utilisera automatiquement si TF est détecté.

---

## 📦 Entraînement (avancé)

- Entraînement simple depuis CSV :

```powershell
python -m tools.train_from_csv data\gold_history_latest.csv
```

- Entraînement chunked (recommandé pour grands fichiers) :

```powershell
python -m tools.train_from_csv data\gold_history_latest.csv --chunks 5
```

- `TRAIN_ML.bat` exécute le mode chunked par défaut (`--chunks 5`). Un rapport est créé sous `models/chunk_train_report_YYYYMMDD_HHMMSS.json`.

---

## 📁 Structure simplifiée

```
GOLD_TradingBot/
├── START_BOT.bat            # point d'entrée Windows
├── TRAIN_ML.bat             # one-click training (chunked)
├── config.yaml              # configuration centrale
├── gold_bot.py              # bot principal
├── tools/                   # utilitaires (sync, training, checks)
├── core/                    # modules principaux (mt5, indicators, models)
├── models/                  # modèles et checkpoints
├── data/                    # données CSV
└── logs/                    # fichiers de logs et dumps diagnostics
```

---

## 📚 Documentation

Consultez `docs/` pour les guides :

- `docs/SYNC_MT5_HISTORY.md` — synchronisation MT5 et automation
- `docs/CHUNK_TRAINING.md` — explication du mode chunked et rapport
- `docs/Quick-Start-Guide.md`, `docs/ML-Engine.md`, etc.

---

## ⚙️ Configuration rapide

Éditez `config.yaml` pour régler le mode et l'IA :

```yaml
advanced_ai:
  enabled: true   # active l'IA LSTM (nécessite TensorFlow)

trading:
  mode: "demo"   # 'demo' ou 'live'
  capital_profile: "medium"
```

---

## 🔧 Outils & maintenance

- `tools/sync_mt5_history.py` : synchronisation MT5 (intégrée au démarrage)
- `tools/train_from_csv.py` : pipeline d'entraînement (supporte --chunks)
- `tools/check_tensorflow.py` : vérification non invasive de TF

Optionnel : ajouter `tools/clean_trades_history.py` pour lister/purger les entrées suspectes (peut être ajouté sur demande).

---

## ⚠️ Avertissement

Le trading comporte des risques. Testez d'abord en `demo` et n'utilisez ce bot en `live` que si vous comprenez les risques.

---

## 🧾 Licence

Distribué sous licence MIT — voir `LICENSE`.

---

Si tu veux que je précise des sections (deploy, force_symbol, pruning), dis‑moi et je l'ajoute puis je push.