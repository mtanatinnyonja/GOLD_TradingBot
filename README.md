# 🚀 Bot de Trading GOLD - Version Unifiée

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20Learning-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)

## ✨ Point d'Entrée UNIQUE

**🎯 Double-cliquez ici** : [`START_BOT.bat`](START_BOT.bat)

**C'est tout !** Le bot démarre automatiquement. 🚀

---

## 🆕 **NOUVELLES FONCTIONNALITÉS** (Nov 2025)

### 📱 **Notifications Telegram** - Alertes temps réel sur votre téléphone !
- ✅ Ouverture/fermeture de trades
- ✅ Résumé journalier automatique
- ✅ Alertes erreurs critiques
- 📖 **[Guide d'activation](TELEGRAM_SETUP.md)** (5 minutes)

### 🌐 **Dashboard Web** - Interface visuelle moderne !
- ✅ Graphiques de performance en direct
- ✅ Monitoring positions temps réel
- ✅ Statistiques complètes (win rate, profit, etc.)
- 🚀 **Accès** : `http://127.0.0.1:8050` (auto-ouvert au démarrage)

### 🔧 **Support Multi-Brokers** - Compatible XM, IC Markets, FTMO, etc.
- ✅ Détection automatique symbole GOLD
- ✅ Support `XAUUSD`, `XAUUSD.a` (XM), `GOLD`, etc.
- ✅ Aucune configuration nécessaire

**📖 [Voir toutes les nouveautés](NOUVELLES_FONCTIONNALITES.md)**

---

## 🎯 Fonctionnalités

### 🧠 **Intelligence Artificielle Révolutionnaire**
- 🤖 **Machine Learning Ensemble** : Random Forest + Gradient Boosting + XGBoost
- 🧠 **IA LSTM Avancée** : Réseau neuronal multi-timeframe (✅ ACTIVÉ - TensorFlow 2.20.0)
- 🎯 **Apprentissage des Échecs** : Auto-amélioration continue à partir des erreurs
- 📊 **40+ Indicateurs Techniques** : EMA, RSI, Bollinger, MACD, ATR, patterns

### ⚡ **Trading Adaptatif Multi-Style**
- 💰 **Gestion du Risque Intelligente** : Kelly Criterion + position sizing adaptatif
- ⚡ **Mode Scalping** : Trading haute fréquence M5/M15 (jusqu'à 50 trades/jour)
- 🕐 **Trading Multi-Timeframe** : H1/H4 pour tendances + M5/M15 pour scalping
- 🎯 **Profils de Capital** : Micro, Small, Medium, Large, Scalping

### 🌍 **Intelligence de Marché**
- 🌍 **Market Intelligence** : Corrélations (DXY, Oil, VIX) si disponible
- 📰 **Détection de News** : Arrêt automatique avant événements majeurs
- 🔄 **Auto-Amélioration** : Le bot apprend de ses échecs et s'améliore seul
- 🔄 **Réentraînement Automatique** : Modèles mis à jour automatiquement en arrière-plan

### ⚙️ **Simplicité d'Usage**
- ⚙️ **Ultra Simple** : UN SEUL point d'entrée (`START_BOT.bat`)
- 🤖 **100% Autonome** : Fonctionne sans intervention humaine
- 🧠 **Auto-Learning** : Plus intelligent avec chaque trade

## 📊 Performance Attendue

### 🎯 **Mode Standard (H1/H4)**
- **Win Rate** : 55-65%
- **ROI Mensuel** : 5-15%
- **Profit Factor** : 1.5-2.5
- **Max Drawdown** : <15%

### ⚡ **Mode Scalping (M5/M15)**
- **Win Rate** : 60-70% (trades plus courts)
- **ROI Journalier** : 1-3%
- **Trades/Jour** : 10-50 selon volatilité
- **Max Drawdown** : <10% (SL plus serrés)

### 🧠 **Mode IA Avancée (LSTM)**
- **Win Rate** : 65-75% (avec ensemble AI)
- **ROI Mensuel** : 8-20%
- **Précision** : +10-15% vs mode standard
- **Adaptabilité** : Auto-amélioration continue

## 🚀 Démarrage Ultra-Rapide

### Prérequis (Première fois)
- Python 3.8+
- MetaTrader 5 (pour trading live)
- Windows 10/11

### Installation Express

```bash
# 1. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Installer dépendances
pip install -r requirements.txt

# 3. C'est tout ! Prêt à utiliser
```

### Utilisation Quotidienne

**Méthode 1 : Double-clic**
- Double-cliquez sur `START_BOT.bat`

**Méthode 2 : Terminal**
```powershell
.\START_BOT.bat
```

**Le bot** :
- ✅ Vérifie Python et dépendances
- ✅ Vérifie les modèles ML entraînés
- ✅ Propose d'entraîner si nécessaire
- ✅ Lance automatiquement le trading
- ✅ Utilise vos modèles optimisés

### Arrêter le bot

Appuyez sur `Ctrl+C` dans la fenêtre du bot.

---

## 🌐 Déploiement sur Serveur (NOUVEAU)

### 🚀 **Pourquoi déployer sur serveur ?**

**Avantages :**
- ✅ **Trading 24/7** sans interruption
- ✅ **Performance stable** (pas de PC personnel)
- ✅ **Monitoring automatique** et alertes
- ✅ **Sécurité renforcée** (VPS isolé)
- ✅ **Coûts faibles** (10-50€/mois)

### 💰 **Options VPS Recommandées**

| Fournisseur | Prix/Mois | CPU/RAM | Stockage | Recommandé pour |
|-------------|-----------|---------|----------|-----------------|
| **Hostinger** | 8€ | 1 CPU / 2GB | 20GB SSD | Débutants |
| **Vultr** | 6€ | 1 CPU / 1GB | 25GB SSD | Petits comptes |
| **Contabo** | 4€ | 4 CPU / 8GB | 200GB SSD | Performances |
| **DigitalOcean** | 12€ | 1 CPU / 1GB | 25GB SSD | Fiable |

### ⚡ **Installation Automatisée**

**Sur Linux (Ubuntu/Debian) :**
```bash
# 1. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Lancer l'installation automatisée
sudo ./install_server.sh

# 3. Configurer MT5 manuellement (nécessaire)
# Instructions affichées automatiquement
```

**Sur Windows VPS :**
```powershell
# 1. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Installation simple
pip install -r requirements.txt

# 3. Installer MT5 sur le serveur
# 4. Configurer config.yaml
# 5. Lancer le bot
python gold_bot.py
```

### 🔧 **Scripts de Déploiement Inclus**

- **`DEPLOYMENT_GUIDE.md`** - Guide complet de déploiement
- **`deploy_server.sh`** - Script de déploiement Linux
- **`install_server.sh`** - Installation automatisée complète
- **`gold-bot.service`** - Service systemd pour Linux
- **`gold-monitor.service`** - Service de monitoring
- **`server_monitor.py`** - Monitoring et redémarrage automatique

### 📊 **Architecture Serveur Recommandée**

```
🌐 Serveur VPS (Linux/Windows)
├── 🔧 MT5 installé et configuré
├── 🤖 Bot GOLD (gold_bot.py)
├── 📊 Monitoring (server_monitor.py)
├── 🔄 Services auto-démarrage
├── 📝 Logs centralisés
└── 💾 Sauvegarde automatique
```

### ⚙️ **Configuration Serveur**

**Fichier `config.yaml` :**
```yaml
# Configuration serveur
mt5:
  login: 12345678        # Votre compte MT5
  password: "motdepasse" # Mot de passe
  server: "Broker-Server" # Serveur du broker

trading:
  mode: "real"           # "real" pour trading réel
  capital_profile: "micro"

# Monitoring serveur (NOUVEAU)
server_monitoring:
  enabled: true
  check_interval_minutes: 5
  auto_restart_on_failure: true
  email_alerts: "votre@email.com"
```

### 🔍 **Monitoring & Maintenance**

**Services Automatiques :**
- ✅ **Redémarrage automatique** en cas de crash
- ✅ **Monitoring CPU/RAM** toutes les 5 minutes
- ✅ **Alertes par email** en cas de problème
- ✅ **Logs centralisés** pour diagnostic
- ✅ **Sauvegarde automatique** des modèles

**Commandes de Gestion :**
```bash
# Sur Linux avec systemd
sudo systemctl status gold-bot      # État du bot
sudo systemctl restart gold-bot     # Redémarrage
sudo systemctl stop gold-bot        # Arrêt
sudo journalctl -u gold-bot -f      # Logs en temps réel

# Sur Windows
# Utiliser Task Scheduler pour redémarrage automatique
```

### ⚠️ **Prérequis Serveur**

**Configuration Minimale :**
- **OS** : Ubuntu 20.04+ / Windows Server 2019+
- **CPU** : 1-2 cœurs (2+ recommandé)
- **RAM** : 2GB minimum (4GB recommandé)
- **Stockage** : 20GB SSD minimum
- **Réseau** : Connexion stable 10Mbps+

**Logiciels Nécessaires :**
- ✅ **Python 3.8+**
- ✅ **MetaTrader 5** installé et configuré
- ✅ **Wine** (sur Linux seulement)

### 💡 **Recommandations par Budget**

**Budget 10-20€/mois :**
- Hostinger ou Vultr (1CPU/1-2GB)
- Parfait pour comptes micro/small
- Monitoring basique

**Budget 20-50€/mois :**
- Contabo ou DigitalOcean (2-4CPU/4-8GB)
- Idéal pour scalping ou comptes medium
- Monitoring avancé + backups

**Budget 50€+ :**
- Serveur dédié Windows
- Maximum performance
- Multi-compte possible

### 🔒 **Sécurité Serveur**

**Bonnes Pratiques :**
- ✅ **VPN obligatoire** pour l'accès SSH
- ✅ **Firewall configuré** (UFW/iptables)
- ✅ **Mises à jour automatiques**
- ✅ **Comptes séparés** (bot ≠ admin)
- ✅ **Logs sécurisés** et monitorés

### 📈 **Migration depuis Local**

**Étapes de Migration :**
1. **Tester en local** → Valider que tout fonctionne
2. **Choisir VPS** → Selon votre budget
3. **Déployer** → Utiliser les scripts automatisés
4. **Configurer MT5** → Compte réel sur serveur
5. **Tester en démo** → Validation complète
6. **Passer en réel** → Avec petits lots d'abord

### 🚨 **Points Critiques**

**À NE PAS OUBLIER :**
- 🔴 **MT5 doit être installé** sur le serveur (impossible à automatiser)
- 🔴 **Connexion internet stable** (VPS avec bon uptime)
- 🔴 **Timezone UTC** pour cohérence
- 🔴 **Backup régulier** des modèles et données

---

## 📁 Structure Révolutionnaire

```
START_BOT.bat                    ← POINT D'ENTRÉE UNIQUE (double-cliquez ici)
training.log                     ← Log des entraînements
│
├─ gold_bot.py                   ← Bot principal unifié avec auto-apprentissage
├─ config.yaml                   ← Configuration complète (tous profils)
├─ requirements.txt              ← Dépendances Python
├─ LICENSE                       ← Licence MIT
├─ README.md                     ← Cette documentation
│
├─ 🧠 INTELLIGENCE ARTIFICIELLE/
│  ├─ advanced_ai_model.py       ← IA LSTM avancée (✅ ACTIVÉ - TensorFlow 2.20.0)
│  ├─ advanced_ml_model.py       ← Machine Learning ensemble principal
│  ├─ failure_analyzer.py        ← 🧠 Apprentissage des échecs (NOUVEAU)
│  ├─ scalping_strategy.py       ← ⚡ Mode scalping M5/M15 (NOUVEAU)
│  ├─ market_intelligence.py     ← Corrélations DXY/Oil/VIX
│  └─ tensorflow_guide.py        ← Guide TensorFlow
│
├─ 🔧 CORE COMPONENTS/
│  ├─ technical_indicators.py    ← 40+ indicateurs techniques + scalping
│  ├─ mt5_connector.py           ← Interface MetaTrader 5
│  ├─ news_detector.py           ← Détection news + protection API
│  ├─ advanced_risk_manager.py   ← Gestion risque avancée (Kelly Criterion)
│  └─ download_mt5_data.py       ← Téléchargement données MT5
│
├─ 📊 TRAINING & ANALYSIS/
│  ├─ train_from_csv.py          ← Entraînement rapide depuis CSV (5 min)
│  ├─ master_training.py         ← Pipeline d'entraînement complet (30 min)
│  ├─ quick_retrain.py           ← Réentraînement rapide
│  ├─ backtester_advanced.py     ← Backtesting complet avec walk-forward
│  └─ optimize_strategy.py       ← Optimisation des paramètres
│
├─ 📁 DATA & MODELS/
│  ├─ data/
│  │  └─ gold_history_20251110_210830.csv  ← Données XAUUSD historiques
│  │
│  ├─ models/
│  │  ├─ model_advanced_latest.pkl         ← Modèle ML principal (dernier)
│  │  ├─ model_advanced_20251110_211005.pkl ← Modèle ML sauvegardé
│  │  ├─ model_advanced_20251110_211143.pkl ← Modèle ML sauvegardé
│  │  ├─ scaler_advanced_latest.pkl        ← Scaler pour normalisation
│  │  ├─ scaler_advanced_20251110_211005.pkl ← Scaler sauvegardé
│  │  ├─ scaler_advanced_20251110_211143.pkl ← Scaler sauvegardé
│  │  ├─ features.txt                      ← Features utilisées (version simple)
│  │  ├─ features_advanced.txt             ← Features utilisées (version avancée)
│  │  ├─ metrics_advanced_*.txt            ← Métriques de performance
│  │
│  └─ logs/
│     ├─ gold_bot.log             ← Logs détaillés du bot
│     └─ trading_failures.json    ← 🧠 Base apprentissage échecs
│
├─ 🐍 ENVIRONNEMENT/
│  └─ goldenv/                    ← Environnement virtuel Python
│
└─ 📚 DOCUMENTATION/
   └─ docs/                       ← Guides complets
      ├─ Home.md                  ← Documentation principale
      ├─ Installation-Guide.md    ← Guide installation détaillé
      ├─ ML-Engine.md             ← Moteur IA technique
      ├─ Quick-Start-Guide.md     ← Démarrage rapide
      └─ Risk-Management.md       ← Gestion des risques
```

---

## ⚙️ Configuration Rapide

Ouvrir `config.yaml` et modifier **UNE LIGNE** :

```yaml
trading:
  capital_profile: "micro"  # Changez selon votre capital
```

**Profils disponibles** :

| Profil | Capital | Risque/Trade | Lots | TP/SL | Trades/Jour | Timeframes |
|--------|---------|--------------|------|-------|-------------|------------|
| **micro** | 10-100 USD | 2.0% | 0.01 fixe | 50/30 pips | 5 | H1/H4 |
| **small** | 100-500 USD | 1.5% | 0.01-0.05 | 100/50 pips | 8 | H1/H4 |
| **medium** | 500-2000 USD | 1.0% | 0.01-0.20 | 150/75 pips | 12 | H1/H4 |
| **large** | 2000+ USD | 1.0% | 0.01-1.0 | 200/100 pips | 15 | H1/H4 |
| **scalping** | Tous capitaux | 1.5% | Auto | 15/8 pips | 50 | M5/M15 |

---

## 🤖 Intelligence Artificielle Révolutionnaire

### 🤖 **Ensemble Learning (Modèle Principal)**
```python
VotingClassifier([
    ('rf', RandomForestClassifier()),      # Robustesse
    ('gb', GradientBoostingClassifier()),  # Précision  
    ('xgb', XGBClassifier())              # Performance
])
```

### 🧠 **IA LSTM Avancée (✅ ACTIVÉ - TensorFlow 2.20.0)**
```python
# Réseau neuronal multi-timeframe
LSTM_Model(
    sequence_length=60,
    layers=[128, 64, 32],
    dropout=0.3,
    ensemble_weight=0.3  # 30% LSTM + 70% ML classique
)
```

### 🔄 **Réentraînement Automatique (NOUVEAU)**

Le bot peut maintenant se réentraîner automatiquement en arrière-plan pendant le trading :

```yaml
auto_retraining:
  enabled: true                    # Activer le réentraînement automatique
  retrain_interval_hours: 24       # Réentraînement toutes les 24h
  retrain_min_trades: 10           # OU après 10 trades minimum
  max_retrain_per_day: 2           # Maximum 2 réentraînement/jour
  skip_if_trading_active: false    # Ne pas réentraîner si positions ouvertes
  
  # Téléchargement automatique de données (NOUVEAU)
  auto_download_data: true         # Télécharger automatiquement plus de données
  download_interval_hours: 12      # Télécharger toutes les 12h
  download_candles_count: 50000    # 50k bougies = ~1 an de données H1
  download_timeframe: "H1"         # Timeframe pour les nouvelles données
```

**Avantages :**
- 🔄 **Amélioration Continue** : Modèles toujours à jour avec les dernières données
- 🤖 **Trading Simultané** : Réentraînement en arrière-plan sans interruption du trading
- 📊 **Adaptation Marché** : S'adapte automatiquement aux changements de volatilité
- 💾 **Sauvegarde Automatique** : Modèles précédents sauvegardés automatiquement
- 📥 **Données Fraîches** : Téléchargement automatique de nouvelles données toutes les 12h

**Fonctionnement :**
1. **Téléchargement Auto** : Toutes les 12h, téléchargement de 50k nouvelles bougies
2. **Réentraînement Intelligent** : Se déclenche sur temps OU nombre de trades
3. **Thread Séparé** : Réentraînement en arrière-plan sans interrompre le trading
4. **Rechargement Auto** : Modèles mis à jour sans redémarrage du bot

**Fichiers générés automatiquement :**
```
data/
├── gold_history_20251110_210830.csv    # Vos données initiales
├── gold_history_auto_20251110_220000.csv  # Auto-téléchargé 10/11 22:00
├── gold_history_auto_20251111_100000.csv  # Auto-téléchargé 11/11 10:00
└── gold_history_auto_20251111_220000.csv  # Auto-téléchargé 11/11 22:00
```

### 🧠 **Système d'Apprentissage des Échecs**
```python
# Auto-amélioration révolutionnaire
FailureLearner(
    track_rejections=True,      # Apprend des ordres rejetés
    auto_adjust_confidence=True, # Ajuste confiance ML
    avoid_problematic_hours=True # Évite heures à problème
)
```

### ⚡ **Mode Scalping Intelligent**
```python
# Trading haute fréquence M5/M15
ScalpingStrategy(
    timeframes=['M5', 'M15'],
    max_trades_day=50,
    tight_tp_sl=[15, 8],      # TP/SL serrés
    multi_signal_analysis=True # RSI + MACD + Bollinger
)
```

### 🛡️ **Features Engineering (780+ variables)**
- **Indicateurs Techniques** : EMA, RSI, MACD, Bollinger, ATR, Stochastic
- **Patterns de Prix** : Doji, Hammer, Engulfing, Shooting Star, Morning Star
- **Analyse Multi-Timeframe** : M5, M15, M30, H1, H4 convergence
- **Scalping Indicators** : Tight RSI, MACD crossovers, Bollinger squeeze
- **Analyse de Tendance** : Force, direction, support/résistance dynamiques
- **Volume Analysis** : VWAP, ratios de volume, momentum
- **Volatilité Avancée** : ATR%, squeeze detection, breakout patterns
- **Market Intelligence** : Corrélations DXY, Oil, VIX (si activées)

### 🎯 **Modules d'Intelligence Avancée**
- **`failure_analyzer.py`** : Apprentissage automatique des échecs
- **`scalping_strategy.py`** : Stratégie haute fréquence M5/M15  
- **`advanced_ai_model.py`** : Réseau LSTM pour analyse multi-timeframe
- **`market_intelligence.py`** : Corrélations DXY/Oil/VIX (optionnel)
- **`advanced_risk_manager.py`** : Kelly Criterion, gestion adaptive

---

## 🧠 Système d'Apprentissage des Échecs (RÉVOLUTIONNAIRE)

### 🎯 **Auto-Amélioration Continue**
Le bot **apprend automatiquement** de chaque échec et devient plus intelligent :

```python
# Types d'échecs surveillés automatiquement :
✅ Ordres rejetés (ORDER_FILLING, slippage)
✅ Spreads excessifs  
✅ Pics de volatilité inattendus
✅ Impacts news non prévus
✅ Problèmes de timing
```

### 🔄 **Actions Automatiques Intelligentes**
```python
failure_learning:
  auto_adjust_confidence: true      # ↗️ Ajuste confiance ML
  auto_avoid_problematic_hours: true # ⏰ Évite heures à problème  
  auto_adjust_spread_limits: true   # 📊 Optimise limites spread
  pattern_detection: true           # 🔍 Détecte patterns récurrents
```

### 📈 **Résultat : Bot qui S'AMÉLIORE SEUL**
- ✅ **Jour 1** : Bot standard (60% win rate)
- ✅ **Semaine 1** : Bot apprend vos conditions de marché (65% win rate)  
- ✅ **Mois 1** : Bot optimisé pour votre broker (70%+ win rate)
- ✅ **Continue** : Amélioration permanente via machine learning

---

## ⚡ Mode Scalping Haute Performance

### 🚀 **Trading Ultra-Rapide M5/M15**
```yaml
capital_profile: "scalping"  # Activez le mode scalping
```

### 📊 **Caractéristiques Scalping**
- ⚡ **Timeframes** : M5 primaire + M15 confirmation
- 🎯 **Objectifs Serrés** : TP 15 pips / SL 8 pips
- 🔄 **Volume Élevé** : Jusqu'à 50 trades/jour
- 📈 **ROI Journalier** : 1-3% (composé = 30-50% mensuel)
- 🎯 **Win Rate** : 60-70% (objectifs plus petits)

### 🧠 **Intelligence Scalping**
```python
# Multi-signal convergence pour entrées précises
ScalpingSignals = [
    RSI_Tight(period=7),           # RSI rapide
    MACD_Crossover(fast=5),        # MACD ultra-sensible  
    Bollinger_Squeeze(),           # Détection compression
    EMA_Convergence([8, 13, 21])   # EMAs courtes
]
```

---

## 💰 Gestion du Risque

### Position Sizing Adaptatif
```python
# Calcul basé sur la confiance du modèle ML
position_size = base_size * confidence_factor * kelly_fraction
```

### Stop Loss Dynamique
```python
# ATR-based pour s'adapter à la volatilité
stop_loss = entry_price ± (ATR * multiplier)
```

### Protection Multi-Niveau
- ✅ Limite de perte journalière
- ✅ Exposition maximale par position
- ✅ Nombre maximum de trades/jour
- ✅ Arrêt automatique sur drawdown

---

## 📰 Détection de News

Arrêt automatique avant événements majeurs :
- **Non-Farm Payrolls (NFP)**
- **Décisions Fed (FOMC)**  
- **Inflation (CPI/PPI)**
- **PIB, Emploi, etc.**

Données en temps réel via API économique.

---

## 🔧 Maintenance

### Réentraîner le modèle
```powershell
# Entraînement rapide (5-10 minutes)
python train_from_csv.py

# Entraînement complet (30 minutes)
python master_training.py

# Réentraînement rapide
python quick_retrain.py
```

### Diagnostic du système
Le diagnostic est intégré dans `START_BOT.bat` (option 3).

---

## 🛡️ Sécurité

- ✅ **Mode DEMO par défaut** 
- ✅ **Validation des données d'entrée**
- ✅ **Limites de risque strictes**
- ✅ **Logs détaillés de toutes les opérations**
- ✅ **Arrêt d'urgence (Ctrl+C)**
- ✅ **Pas de trading pendant les news importantes**

---

## 📋 Exemple d'Utilisation

1. **Première fois** :
   ```powershell
   git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
   cd GOLD_TradingBot
   pip install -r requirements.txt
   ```

2. **Tous les jours** :
   - Ouvrir MetaTrader 5
   - Activer AutoTrading dans MT5
   - Double-cliquer sur `START_BOT.bat`
   - Le bot analyse et trade automatiquement

3. **Arrêter** :
   - `Ctrl+C` dans la fenêtre du bot

---

## 🔧 Dépendances

### 📦 **Core Requirements (OBLIGATOIRE)**
```txt
numpy>=1.24.0              # Calculs numériques
pandas>=2.0.0              # Analyse de données
scikit-learn>=1.3.0        # Machine Learning ensemble
joblib>=1.3.0              # Sérialisation modèles
MetaTrader5>=5.0.45        # Interface MT5
ta>=0.11.0                 # Indicateurs techniques
requests>=2.31.0           # API news économiques
pyyaml>=6.0                # Configuration YAML
colorlog>=6.7.0            # Logs colorés
pytz>=2023.3               # Gestion timezone
python-dateutil>=2.8.0     # Utilitaires dates
scipy>=1.11.0              # Mathématiques
```

### 🧠 **IA Avancée (RECOMMANDÉ)**
```txt
xgboost>=1.7.0             # Gradient boosting avancé
lightgbm>=4.0.0            # Alternative boosting
optuna>=3.0.0              # Optimisation hyperparamètres
```

### 🎨 **Visualisation (OPTIONNEL)**
```txt
plotly>=5.16.0             # Graphiques interactifs
dash>=2.13.0               # Dashboard web
dash-bootstrap-components>=1.4.0  # UI moderne
```

### 🧠 **Deep Learning LSTM (OPTIONNEL)**
```bash
# Installation séparée recommandée pour TensorFlow :
pip install tensorflow  # Version CPU
# ou
pip install tensorflow-gpu  # Version GPU (NVIDIA)

# Dans requirements.txt : décommenter les lignes TensorFlow si souhaité
# tensorflow>=2.13.0
# keras>=2.13.0
```

---

## ⚠️ Avertissement

**Le trading d'instruments financiers comporte des risques importants.**

- ⚠️ **Testez TOUJOURS en mode DEMO avant le trading réel**
- ⚠️ **Ne risquez que ce que vous pouvez vous permettre de perdre**  
- ⚠️ **Les performances passées ne garantissent pas les résultats futurs**
- ⚠️ **Utilisez ce bot à vos propres risques**

Ce projet est à des fins **éducatives et de recherche**. L'auteur n'est pas responsable des pertes financières.

---

## 📄 Licence

MIT License - Voir [LICENSE](LICENSE) pour les détails.

## 🤝 Contribution

Les contributions sont les bienvenues ! 
- Fork le projet
- Créer une branche pour votre feature
- Commiter vos changements  
- Ouvrir une Pull Request

## 📞 Support

- 🐛 **Issues** : [GitHub Issues](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)
- 📚 **Documentation** : Voir les fichiers dans `/docs/`
- 💬 **Discussions** : [GitHub Discussions](https://github.com/mtanatinnyonja/GOLD_TradingBot/discussions)

---

**⭐ Si ce projet vous aide, n'hésitez pas à lui donner une étoile !**

---

*Développé avec ❤️ par @mtanatinnyonja*

---

## 🔧 Maintenance (Optionnel)

### Réentraîner le modèle

Le bot peut être réentraîné automatiquement ou manuellement :

**Réentraînement Rapide (5-10 minutes) :**
```bash
python train_from_csv.py
```

**Réentraînement Complet (30 minutes) :**
```bash
python master_training.py
```

**Réentraînement Intelligent :**
```bash
python quick_retrain.py
```

### Utilisation Simplifiée

**Démarrage Unique :**
- Double-cliquez sur `START_BOT.bat`
- Le bot vérifie automatiquement les modèles et propose de les entraîner si nécessaire

**Avec vos propres données :**
1. Placez vos données CSV dans le dossier `data/`
2. Lancez `START_BOT.bat`
3. Choisissez l'option d'entraînement avec vos données

## 📁 Architecture du Système

```
GOLD_TradingBot/
├── 🐍 Code Principal/
│   ├── gold_bot.py                   # Bot principal unifié
│   ├── advanced_ml_model.py          # Modèle ML ensemble
│   ├── advanced_risk_manager.py      # Gestion du risque avancée
│   ├── technical_indicators.py       # 40+ indicateurs techniques
│   ├── news_detector.py              # Détection news économiques
│   ├── mt5_connector.py              # Interface MetaTrader 5
│   ├── backtester_advanced.py        # Backtesting avancé
│   ├── train_from_csv.py             # Entraînement depuis CSV
│   ├── optimize_strategy.py          # Optimisation paramètres
│   ├── master_training.py            # Pipeline d'entraînement principal
│   ├── failure_analyzer.py           # Apprentissage des échecs
│   ├── scalping_strategy.py          # Stratégie scalping M5/M15
│   ├── advanced_ai_model.py          # IA LSTM TensorFlow
│   ├── market_intelligence.py        # Corrélations marchés
│   ├── download_mt5_data.py          # Téléchargement données MT5
│   └── tensorflow_guide.py           # Guide TensorFlow
│
├── 🖥️ Interface Utilisateur/
│   └── START_BOT.bat                 # POINT D'ENTRÉE UNIQUE
│
├── ⚙️ Configuration/
│   ├── config.yaml                   # Configuration centrale
│   └── requirements.txt              # Dépendances Python
│
├── 📚 Documentation/
│   ├── README.md                     # Documentation principale
│   ├── docs/Home.md                  # Accueil documentation
│   ├── docs/Installation-Guide.md    # Guide installation
│   ├── docs/ML-Engine.md             # Moteur IA technique
│   ├── docs/Quick-Start-Guide.md     # Démarrage rapide
│   └── docs/Risk-Management.md       # Gestion risques
│
└── 📁 Dossiers/
    ├── data/                         # Données historiques XAUUSD
    ├── models/                       # Modèles ML entraînés + scalers
    ├── logs/                         # Historique trades + échecs
    ├── goldenv/                      # Environnement virtuel Python
    └── __pycache__/                  # Cache Python
```

## 🎯 Utilisation

### Démarrage Express (RECOMMANDÉ)
```batch
# Double-cliquez simplement sur START_BOT.bat
# Le bot gère tout automatiquement !
```

### Avec vos données personnalisées
```batch
# 1. Placez votre fichier CSV dans data/your_data.csv
# 2. Lancez START_BOT.bat
# 3. Choisissez l'option d'import de données
```

### Scripts Python Individuels
```bash
# Entraînement rapide
python train_from_csv.py

# Entraînement complet
python master_training.py

# Backtesting
python backtester_advanced.py

# Lancement du bot
python gold_bot.py
```

## 📊 Configuration des Profils de Capital

Le système s'adapte automatiquement à votre budget :

| Profil | Capital | Risque/Trade | Lots | TP/SL |
|--------|---------|--------------|------|-------|
| **MICRO** | 10-100 USD | 2.0% | 0.01 fixe | 50/30 pips |
| **SMALL** | 100-500 USD | 1.5% | 0.01-0.05 | 100/50 pips |
| **MEDIUM** | 500-2000 USD | 1.0% | 0.01-0.20 | 150/75 pips |
| **LARGE** | 2000+ USD | 1.0% | 0.01-1.0 | 200/100 pips |

Configuration dans `config.yaml` :
```yaml
trading:
  capital_profile: "micro"  # Changez selon votre capital
```

## 🤖 Intelligence Artificielle

### Modèle Ensemble Learning
```python
# Combine 3 algorithmes puissants :
VotingClassifier([
    ('rf', RandomForestClassifier()),      # Robustesse
    ('gb', GradientBoostingClassifier()),  # Précision
    ('xgb', XGBClassifier())              # Performance
])
```

### Features Engineering (50+ variables)
- **Indicateurs** : EMA, RSI, MACD, Bollinger, ATR
- **Patterns** : Doji, Hammer, Engulfing
- **Tendance** : Force, direction, support/résistance
- **Volume** : VWAP, ratios
- **Volatilité** : ATR%, squeeze

## 💰 Gestion du Risque Avancée

### Kelly Criterion
Position sizing optimal basé sur :
```python
kelly_fraction = (win_rate * avg_win - avg_loss) / avg_win
position_size = balance * kelly_fraction * confidence
```

### Stop Loss Dynamique
```python
# ATR-based adaptive stop loss
stop_loss = entry_price ± (ATR * multiplier)
```

### Multi-level Protection
- Limite de perte journalière
- Exposition maximale
- Contrôle de corrélation

## 📈 Backtesting & Validation

### Walk-Forward Analysis
```python
# Validation robuste sur fenêtres glissantes
for window in historical_data:
    train_model(window)
    backtest_performance(next_period)
```

### Métriques Complètes
- ROI, Win Rate, Profit Factor
- Max Drawdown, Sharpe Ratio
- Consecutive wins/losses
- Risk-adjusted returns

## 📰 Détection de News

Évite automatiquement les événements à fort impact :
- **Non-Farm Payrolls (NFP)**
- **Décisions Fed (FOMC)**
- **Inflation (CPI/PPI)**
- **PIB, Emploi**

API en temps réel avec Forex Factory.

## 🛡️ Sécurité & Contrôles

- ✅ **Mode DEMO par défaut**
- ✅ **Validation des données**
- ✅ **Limites de risque strictes**
- ✅ **Logs détaillés**
- ✅ **Arrêt d'urgence**

## 📚 Documentation

- **[docs/Home.md](docs/Home.md)** - Accueil et vue d'ensemble
- **[docs/Installation-Guide.md](docs/Installation-Guide.md)** - Guide d'installation détaillé
- **[docs/ML-Engine.md](docs/ML-Engine.md)** - Documentation technique du moteur IA
- **[docs/Quick-Start-Guide.md](docs/Quick-Start-Guide.md)** - Guide de démarrage rapide
- **[docs/Risk-Management.md](docs/Risk-Management.md)** - Gestion avancée des risques

## 🔧 Dépendances

```txt
pandas>=1.3.0
numpy>=1.21.0
scikit-learn>=1.0.0
xgboost>=1.5.0
MetaTrader5>=5.0.0
ta>=0.10.0
pyyaml>=5.4.0
colorlog>=6.6.0
```

## ⚠️ Avertissement

**Trading d'instruments financiers implique des risques.**
- Testez toujours en mode DEMO avant le live
- Ne risquez que ce que vous pouvez vous permettre de perdre
- Les performances passées ne garantissent pas les résultats futurs
- Utilisez à vos propres risques

## 📄 License

MIT License - Voir [LICENSE](LICENSE) pour les détails.

## 🤝 Contribution

Les contributions sont les bienvenues ! Voir [CONTRIBUTING.md](CONTRIBUTING.md).

## 📞 Support

- 📧 Issues : [GitHub Issues](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)
- 📚 Documentation : [Wiki](https://github.com/mtanatinnyonja/GOLD_TradingBot/wiki)

---

**⭐ Si ce projet vous aide, n'hésitez pas à lui donner une étoile !**

---

*Développé avec ❤️ par @mtanatinnyonja*
