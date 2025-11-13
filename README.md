# 🤖 GOLD Trading Bot - Intelligence Artificielle

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.2.2%20Autonomous-brightgreen.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Bot de trading automatisé pour XAU (Gold) utilisant de l'IA avancée et un pipeline d'entraînement résilient.

---

## ✨ Nouveautés v2.2.2 - Bot Autonome avec Évolution

- **🧠 Évolution Autonome** : Bot qui apprend et s'améliore automatiquement
- **🤖 Trading Indépendant** : Prend toutes les décisions sans intervention humaine
- **🎯 Phases d'Apprentissage** : Passage naturel Apprentissage → Optimisation → Maîtrise
- **📈 Auto-Optimisation** : Ajustement automatique du risque, confiance, fréquence
- **🛡️ Sécurité Évolutive** : Protection qui s'adapte à l'expérience
- **📱 Rapports Intelligents** : Notifications détaillées sur l'évolution

---

- **📰 APIs de Production** : Intégration Google News et FRED pour données macro-économiques
- **🚨 Alertes Avancées** : Système multi-canaux (Telegram/Email) pour sentiment et indicateurs
- **🎯 Optimisation ML** : Ajustement automatique des seuils de confiance basé sur performance
- **📝 Gestion des Logs** : Réduction verbosité apprentissage continu, modes debug/quiet
- **🔧 Maintenance Améliorée** : Scripts de nettoyage optimisés et rapports détaillés

---

## 🐛 Corrections v2.2.1

- **💰 Corrections Profils Capital** : Fix des méthodes de calcul et validation des profils de capital
- **🧠 Corrections Entraînement LSTM** : Amélioration de la stabilité et correction des scripts d'entraînement IA avancée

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
# Mode AUTONOME avec ÉVOLUTION (Nouveau v2.2.2 - RECOMMANDÉ)
START_AUTONOMOUS_BOT.bat

# Mode standard (recommandé)
START_BOT.bat

# Mode entraînement live (bot + entraînement automatique)
START_LIVE_TRAINING.bat

# OU entraînement séparé
TRAIN_ML.bat
```

> **Remarque** : `goldenv-tf` est fourni pour isoler TensorFlow du venv principal.

---

## 📊 APIs de Production (Nouveau v2.2)

Le bot peut maintenant utiliser des APIs réelles pour l'intelligence de marché :

### Configuration des APIs
```bash
# 1. Obtenir les clés API
# Google News: https://newsapi.org/
# FRED Economic Data: https://fred.stlouisfed.org/docs/api/api_key.html

# 2. Configurer les variables d'environnement
$env:GOOGLE_NEWS_API_KEY = "votre_clé_google_news"
$env:FRED_API_KEY = "votre_clé_fred"

# 3. Mettre à jour config.yaml
market_intelligence:
  use_production_apis: true
  cache_duration_minutes: 30
  fallback_to_simulation: true

apis:
  google_news_api_key: "votre_clé"
  fred_api_key: "votre_clé"
```

### Fonctionnalités APIs
- **Analyse de Sentiment** : Recherche d'actualités sur l'or avec scoring positif/négatif
- **Données Macro** : Indicateurs US (inflation, chômage, taux Fed, etc.)
- **Score Composite** : Combinaison sentiment + macro pour recommandations
- **Cache Intelligent** : Réduction des appels API, fallback simulation

### Test des APIs
```powershell
python tools\setup_production_apis.py --test
```

---

## 🧠 Bot Autonome avec Évolution (Nouveau v2.2.2)

Le bot peut maintenant **s'auto-optimiser** et **évoluer** de manière autonome selon son expérience !

### 🤖 Qu'est-ce que l'Évolution Autonome ?

Le système d'évolution transforme votre bot en un **organisme vivant** qui :
- **Pense par lui-même** : Analyse ses performances et s'adapte
- **Évolue naturellement** : Passe de l'apprentissage agressif à l'expertise
- **S'auto-optimise** : Ajuste automatiquement tous ses paramètres
- **Apprend de ses erreurs** : Devient plus intelligent avec l'expérience

### 🎯 Phases d'Évolution

Le bot évolue à travers 3 phases basées sur son expérience :

| Phase | Trades | Comportement | Objectif |
|-------|--------|--------------|----------|
| **🍼 APPRENTISSAGE** | 0-100 | Trading agressif, exploration active (25%) | Collecter des données d'apprentissage |
| **🔄 OPTIMISATION** | 100-500 | Ajustements progressifs selon performances | Affiner les paramètres |
| **👑 MASTERY** | 500+ | Trading sélectif, paramètres optimaux | Performance maximale |

### 🧬 Paramètres Auto-Évolutifs

Le bot ajuste automatiquement :
- **Risque par trade** : 0.5% - 2.0% selon performances
- **Seuil de confiance ML** : 0.45 - 0.75 selon expérience
- **Fréquence de trading** : Rapide → Sélectif avec l'expertise
- **Limites journalières** : 5-15 trades selon confiance
- **Intervalle réentraînement** : 6-48h selon besoins

### 🚀 Lancement du Bot Autonome

```powershell
# Script dédié (recommandé)
START_AUTONOMOUS_BOT.bat

# OU lancement manuel
goldenv-tf-311\Scripts\activate  # Environnement compatible TensorFlow
python gold_bot.py
```

### 📊 Surveillance de l'Évolution

Le bot vous informe en temps réel :
```
🧬 Évolution Bot: Phase MASTERY | Trades: 756 | Confiance min: 0.72 | Exploration: 2%
🧠 ÉVOLUTION AUTONOME: Risque augmenté 1.2% → 1.5% (performances: 78.5%)
🧠 ÉVOLUTION AUTONOME: Confiance ML augmentée 0.68 → 0.72 (expertise acquise)
```

### 📱 Rapports Telegram Évolués

Les rapports horaires incluent maintenant :
- **Phase d'évolution** actuelle
- **Métriques d'apprentissage** online
- **Ajustements automatiques** effectués
- **Score de performance** global
- **Prévisions d'évolution** prochaines

### ⚙️ Configuration de l'Évolution

```yaml
# config.yaml - Paramètres d'évolution
evolution:
  enabled: true                    # Active l'évolution autonome
  evolution_interval_minutes: 30   # Fréquence d'évolution (30 min)
  save_config_every_trades: 50     # Sauvegarde config tous les 50 trades
  
  # Seuils adaptatifs par phase
  phases:
    learning:
      max_trades: 100
      exploration_chance: 0.25     # 25% chance de trades forcés
      min_confidence: 0.45
      risk_range: [0.5, 1.5]
    optimization:
      max_trades: 500
      exploration_chance: 0.10     # 10% chance
      min_confidence: 0.55
      risk_range: [0.8, 1.8]
    mastery:
      exploration_chance: 0.02     # 2% chance seulement
      min_confidence: 0.65
      risk_range: [1.0, 2.0]
```

### 🔍 Avantages du Bot Autonome

- **🧠 Intelligence Croissante** : Devient plus performant avec l'expérience
- **⚡ Adaptation Marché** : S'ajuste automatiquement aux conditions
- **🚫 Zéro Intervention** : Fonctionne 24/7 sans supervision
- **📈 Amélioration Continue** : Performance qui s'améliore naturellement
- **🛡️ Auto-Protection** : Réduit le risque quand performances faibles

### 📈 Métriques d'Évolution

Suivez l'intelligence croissante de votre bot :
- **Score Performance** : Moyenne précision ML + taux réussite
- **Trades d'Apprentissage** : Nombre total de trades analysés
- **Ajustements Effectués** : Nombre de modifications automatiques
- **Phase Actuelle** : Niveau d'expertise atteint
- **Confiance Adaptative** : Seuil ML actuel

---

## 🔄 Mode Live Training (Nouveau)

Le mode Live Training permet un apprentissage continu avec entraînement automatique périodique.

### Avantages du Live Training
- **🧠 Apprentissage Online** : Très fréquent (chaque trade/prix)
- **🔄 Réentraînement Batch** : Périodique (toutes les 6h)
- **📈 Amélioration Continue** : Modèles qui s'adaptent au marché
- **🛡️ Protection Conflits** : Pas de corruption de fichiers modèles

### Configuration Live Training
```yaml
auto_retraining:
  enabled: true              # Active l'entraînement automatique
  retrain_interval_hours: 6  # Réentraînement toutes les 6h
  retrain_min_trades: 5      # Minimum 5 trades avant réentraînement
  auto_download_data: true   # Téléchargement automatique des données
  download_interval_hours: 4 # Nouvelles données toutes les 4h
```

### Lancement du Mode Live Training
```powershell
# Script dédié pour le mode live training
START_LIVE_TRAINING.bat

# OU configuration manuelle puis lancement normal
# 1. Éditer config.yaml (enabled: true)
# 2. START_BOT.bat
```

### Ce qui se passe en Live Training
1. **Bot Trading** : Trade normalement avec modèles actuels
2. **Apprentissage Online** : Chaque trade/prix améliore le modèle online
3. **Téléchargement Auto** : Nouvelles données MT5 toutes les 4h
4. **Réentraînement Batch** : Nouveaux modèles toutes les 6h (si assez de trades)
5. **Rechargement Auto** : Bot détecte et charge les nouveaux modèles
6. **Protection** : Lock `training.lock` empêche les conflits

### Métriques Live Training
Le bot affiche en temps réel :
```
🧠 Online Learning: 93.2% précision | 1547 trades appris
🔄 Prochain réentraînement: 14:30 | Trades depuis dernier: 23
📊 Nouveau modèle détecté: model_rf_20251113_143000.pkl
```

---

## 🚨 Alertes Avancées (Nouveau v2.2)

Système d'alertes multi-canaux pour surveillance intelligente :

### Configuration des Alertes
```yaml
alerts:
  thresholds:
    sentiment_change_threshold: 0.3    # Changement sentiment >30%
    macro_change_threshold: 0.5        # Changement macro >0.5%
    max_daily_alerts: 10               # Limite journalière
    cooldown_minutes: 30               # Pause entre alertes

  channels:
    telegram:
      enabled: true
      bot_token: "votre_bot_token"
      chat_id: "votre_chat_id"

    email:
      enabled: false
      smtp_server: "smtp.gmail.com"
      smtp_port: 587
      username: "votre@email.com"
      password: "votre_mot_de_passe"
      recipients: ["alerts@domain.com"]
```

### Types d'Alertes
- **🔹 Changement Sentiment** : Variation importante du sentiment marché
- **🔹 Indicateurs Macro** : Changements significatifs (inflation, taux Fed, etc.)
- **🔹 Signaux Trading** : Recommandations fortes avec haute confiance
- **🔹 Erreurs Système** : Problèmes techniques nécessitant attention

### Gestion des Alertes
```python
from core.advanced_alerts import AdvancedAlertSystem

# Acquitter une alerte
alert_system.acknowledge_alert(alert_id)

# Voir les alertes actives
active_alerts = alert_system.get_active_alerts()

# Statistiques des alertes
stats = alert_system.get_alert_stats()
```

---

## 📝 Gestion des Logs (Nouveau v2.2)

### Réduction de la Verboseité

Le système d'apprentissage continu peut générer beaucoup de logs. Pour les réduire :

```yaml
# config.yaml - Mode silencieux
logging:
  level: WARNING  # ERROR, WARNING, INFO, DEBUG
  online_learning_quiet: true  # Réduit les logs d'apprentissage

# OU variables d'environnement
$env:LOG_LEVEL = "WARNING"
$env:ONLINE_LEARNING_QUIET = "true"
```

### Niveaux de Log Recommandés

| Mode | Usage | Verboseité |
|------|-------|------------|
| `DEBUG` | Développement | Très détaillé |
| `INFO` | Production normale | Détails apprentissage |
| `WARNING` | Production silencieuse | ⚠️ Seulement avertissements |
| `ERROR` | Monitoring critique | 🔴 Seulement erreurs |

### Nettoyage des Logs
```powershell
# Script de nettoyage (inclus les logs)
CLEANUP.bat

# Nettoyage manuel des logs anciens
Get-ChildItem logs\*.log | Where-Object LastWriteTime -lt (Get-Date).AddDays(-7) | Remove-Item
```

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

## 🎯 Optimisation ML (Nouveau v2.2)

Outil d'optimisation automatique des seuils de confiance basé sur performance historique :

### Optimisation des Seuils
```powershell
python tools\optimize_confidence_thresholds.py
```

### Ce que fait l'optimisation
- **Analyse Historique** : Évalue performance à différents seuils (0.1 à 0.9)
- **Métriques Clés** : Win rate, profit factor, Sharpe ratio, drawdown max
- **Score Composite** : Pondération intelligente des métriques
- **Application Auto** : Met à jour `config.yaml` avec seuils optimaux

### Métriques d'Optimisation
```python
# Score final = moyenne pondérée :
# - Win Rate: 30%
# - Profit Factor: 25%
# - Sharpe Ratio: 20%
# - Max Drawdown: 15%
# - Total Trades: 10%
```

### Résultats Typiques
```
Seuil optimal trouvé: 0.75
Win Rate: 68.5%
Profit Factor: 1.45
Sharpe Ratio: 1.23
Application automatique dans config.yaml ✅
```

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
| **[AUTONOMOUS_BOT_GUIDE.md](docs/AUTONOMOUS_BOT_GUIDE.md)** | 🆕 Guide du Bot Autonome avec Évolution |
| **[PRODUCTION_APIS_README.md](docs/PRODUCTION_APIS_README.md)** | Guide APIs Google News + FRED |
| **[MAINTENANCE.md](docs/MAINTENANCE.md)** | Nettoyage et maintenance automatique |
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
| **Optimisation ML** | `tools/optimize_confidence_thresholds.py` | 🆕 Ajustement automatique seuils confiance |
| **Setup APIs Production** | `tools/setup_production_apis.py` | 🆕 Configuration Google News + FRED |
| **Configuration Logs** | `tools/configure_logging.py` | 🆕 Gestion verbosité des logs |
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
- **Optimisation Auto** : Ajustement seuils de confiance par performance

### 💰 Gestion du Risque
- **Critère de Kelly** : Dimensionnement optimal des positions
- **Stop Loss Dynamique** : Basé sur ATR (volatilité)
- **Limites Multi-Niveau** : Protection compte et trade
- **Profils de Capital** : Micro, Small, Medium, Large, Scalping

### 📰 Intelligence de Marché (Nouveau v2.2)
- **APIs de Production** : Google News + FRED Economic Data
- **Analyse de Sentiment** : Scoring temps réel des actualités
- **Données Macro** : 13+ indicateurs économiques US
- **Score Composite** : Combinaison sentiment + macro-économique
- **Cache Intelligent** : Performance optimisée avec fallback

### 🚨 Alertes Avancées (Nouveau v2.2)
- **Multi-Canaux** : Telegram + Email simultané
- **Surveillance Continue** : Sentiment, macro, signaux trading
- **Seuils Configurables** : Sensibilité personnalisable
- **Historique Complet** : Tracking et acquittement des alertes
- **Filtrage Intelligent** : Évite les alertes redondantes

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


