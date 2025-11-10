# 🚀 Bot de Trading GOLD - Version Unifiée

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![ML](https://img.shields.io/badge/ML-Ensemble%20+%20LSTM-green.svg)](https://scikit-learn.org)
[![Trading](https://img.shields.io/badge/Trading-XAUUSD-gold.svg)](https://metatrader5.com)
[![Version](https://img.shields.io/badge/Version-2.0%20Unified-brightgreen.svg)](#)

## ✨ Point d'Entrée UNIQUE

**🎯 Double-cliquez ici** : [`GOLD_BOT.bat`](GOLD_BOT.bat)

**C'est tout !** Le bot démarre automatiquement. 🚀

---

## 🎯 Fonctionnalités

- 🤖 **Machine Learning Avancé** : Vos modèles entraînés (RF + GB + XGBoost)
- 📊 **40+ Indicateurs Techniques** : EMA, RSI, Bollinger, MACD, ATR, patterns
- 💰 **Gestion du Risque** : Kelly Criterion, position sizing dynamique
- 🧠 **IA LSTM** : Multi-timeframe (M15, H1, H4) si disponible
- 🌍 **Market Intelligence** : Sentiment (DXY, Oil, VIX, BTC) si disponible
- 📰 **Détection de News** : Arrêt automatique avant événements majeurs
- ⚙️ **Simple** : UN SEUL point d'entrée (GOLD_BOT.bat)

## 📊 Performance Attendue

- **Win Rate** : 55-65%
- **ROI Mensuel** : 5-15%
- **Profit Factor** : 1.5-2.5
- **Max Drawdown** : <15%

## 🚀 Démarrage Ultra-Rapide

### Prérequis (Première fois)
- Python 3.8+
- MetaTrader 5 (pour trading live)
- Windows 10/11

### Installation

```bash
# 1. Installer dépendances (une seule fois)
pip install -r requirements.txt

# 2. C'est tout ! Passez à l'utilisation
```

### Utilisation (Tous les jours)

```bash
# Double-cliquez sur :
GOLD_BOT.bat
```

**Le bot** :
- ✅ Vérifie Python et vos modèles
- ✅ Propose d'entraîner si aucun modèle
- ✅ Lance automatiquement le trading
- ✅ Utilise vos modèles du 10/11/2024 14:39 ✅

### Arrêter le bot

Appuyez sur `Ctrl+C` dans la fenêtre du bot.

---

## 📁 Structure Ultra-Simple

```
GOLD_BOT.bat           ← POINT D'ENTRÉE UNIQUE (double-cliquez ici)
│
├─ gold_bot.py         ← Bot principal (lancé automatiquement)
├─ config.yaml         ← Configuration
│
├─ models/
│  └─ model_advanced_latest.pkl  ← Vos modèles (utilisés automatiquement)
│
└─ logs/
   └─ gold_bot.log     ← Logs de trading
```

---

## ⚙️ Configuration Rapide

Ouvrir `config.yaml` et modifier **UNE LIGNE** :

```yaml
trading:
  capital_profile: "micro"  # Changez selon votre capital
```

**Profils** :
- `micro` : 10-100 USD (débutants)
- `small` : 100-500 USD
- `medium` : 500-2000 USD
- `large` : 2000+ USD

---

## 🔧 Maintenance (Optionnel)

### Réentraîner le modèle

```bash
maintenance.bat
```

### Installation automatique
```batch
# 1. Cloner le dépôt
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Installation des dépendances
install_dependencies.bat

# 3. Entraîner le modèle
start_training.bat
# Choisir option 3 (Pipeline complet)

# 4. Lancer le bot
run_bot.bat
```

## 📁 Architecture du Système

```
GOLD_TradingBot/
├── 🐍 Code Principal/
│   ├── gold_trading_bot.py           # Bot principal
│   ├── advanced_ml_model.py          # Modèle ML ensemble
│   ├── advanced_risk_management.py   # Gestion du risque
│   ├── technical_indicators.py       # 50+ indicateurs
│   ├── news_detector.py             # Détection news économiques
│   ├── mt5_connector.py             # Interface MetaTrader
│   ├── backtester_advanced.py       # Backtesting avancé
│   ├── train_from_csv.py            # Import données CSV
│   ├── optimize_strategy.py         # Optimisation paramètres
│   └── master_training.py           # Pipeline principal
│
├── 🖥️ Interface Utilisateur/
│   ├── install_dependencies.bat     # Installation automatique
│   ├── start_training.bat          # Menu principal
│   └── run_bot.bat                 # Lancement bot
│
├── ⚙️ Configuration/
│   ├── config.yaml                 # Configuration centrale
│   └── requirements.txt            # Dépendances Python
│
├── 📚 Documentation/
│   ├── GUIDE_COMPLET.md            # Manuel technique
│   ├── LISEZ_MOI.txt              # Guide utilisateur
│   └── EXPORT_DONNEES.txt         # Guide export MT5
│
└── 📁 Dossiers/
    ├── data/                       # Données historiques
    ├── models/                     # Modèles ML entraînés
    └── logs/                       # Historique des trades
```

## 🎯 Utilisation

### Option 1 : Démarrage Express
```batch
start_training.bat
# Choisir option 3 → Pipeline complet
# Utiliser les données d'exemple
```

### Option 2 : Avec vos données
```batch
# 1. Exporter XAUUSD H1 depuis MT5
# 2. Sauvegarder dans data/your_data.csv
# 3. Lancer start_training.bat option 3
# 4. Entrer le chemin de votre fichier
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

- **[GUIDE_COMPLET.md](GUIDE_COMPLET.md)** - Manuel technique détaillé
- **[LISEZ_MOI.txt](LISEZ_MOI.txt)** - Guide utilisateur rapide
- **[EXPORT_DONNEES.txt](EXPORT_DONNEES.txt)** - Export depuis MT5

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
