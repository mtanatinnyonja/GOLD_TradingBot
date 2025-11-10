# 🚀 GOLD Trading Bot - Version Ultra-Avancée

## 🎯 Présentation

Bot de trading GOLD (XAUUSD) **entièrement autonome** avec intelligence artificielle avancée et analyse technique professionnelle.

### ✨ Nouvelles Fonctionnalités

#### 🧠 Intelligence Artificielle Multi-Couches
- **Deep Learning LSTM** (Long Short-Term Memory) pour détecter les patterns complexes
- **Ensemble Learning** (Random Forest + Gradient Boosting + XGBoost)
- **Analyse Multi-Timeframe** simultanée (M15, H1, H4)
- Confiance calibrée avec ajustements dynamiques

#### 🌍 Intelligence de Marché
- **Analyse de Sentiment** basée sur les corrélations
- **Suivi Multi-Actifs** :
  - Dollar Index (DXY) - Corrélation inverse -80%
  - Pétrole (WTI) - Corrélation positive +45%
  - VIX (Volatilité) - Corrélation positive +35%
  - Bitcoin - Indicateur risk-on/risk-off
- **Détection de Régimes** : BULL, BEAR, SIDEWAYS, HIGH_VOLATILITY

#### ⚖️ Gestion de Risque Professionnelle
- **Kelly Criterion** pour position sizing optimal
- **Risk/Reward Dynamique** basé sur ATR et confiance
- **Drawdown Protection** (arrêt automatique à 15%)
- **TP/SL Adaptatifs** selon la volatilité

#### 📰 Détection de News Économiques
- Arrêt automatique avant/après événements majeurs (NFP, FED, etc.)
- Calendrier économique en temps réel
- Protection contre la volatilité extrême

---

## 📦 Installation

### Prérequis

1. **Python 3.8+** installé
2. **MetaTrader 5** installé et connecté (compte démo recommandé)
3. **Connexion Internet** stable

### Installation des Dépendances

```bash
# Installer toutes les dépendances
pip install -r requirements.txt

# Dépendances principales :
# - MetaTrader5 (connexion broker)
# - pandas, numpy (calculs)
# - scikit-learn (ML classique)
# - tensorflow (Deep Learning LSTM) [OPTIONNEL]
# - xgboost (ML avancé) [OPTIONNEL]
# - ta (indicateurs techniques)
# - pyyaml, colorlog (utilitaires)
```

**Note** : Si TensorFlow ou XGBoost ne sont pas installés, le bot fonctionnera quand même en mode ML classique.

---

## 🎮 Utilisation

### Démarrage Rapide

```bash
# Windows - Double-cliquer sur :
start.bat

# Ou en ligne de commande :
python gold_bot_advanced.py
```

### Menu Principal

```
======================================================================
  GOLD TRADING BOT - MENU PRINCIPAL
======================================================================

Verification du systeme:
[OK] Python detecte
[OK] Dependances installees
[OK] MetaTrader 5 disponible
[OK] Modele Avance present

======================================================================
  ACTIONS DISPONIBLES
======================================================================

  1. Demarrer le bot trading
  2. Entrainer le modele
  3. Voir les statistiques
  4. Consulter les logs
  5. Quitter

  Recommande: Option 1

Votre choix (1-5):
```

---

## ⚙️ Configuration

### Fichier `config.yaml`

#### 1. Profil de Capital

Choisissez selon votre budget :

```yaml
trading:
  # "micro"   : 10-100 USD   (débutants, 0.01 lot fixe)
  # "small"   : 100-500 USD  (petits comptes)
  # "medium"  : 500-2000 USD (comptes moyens)
  # "large"   : 2000+ USD    (comptes importants)
  capital_profile: "micro"  # ← CHANGEZ ICI
```

#### 2. Connexion MetaTrader 5

```yaml
mt5:
  login: 0          # 0 = utiliser compte MT5 déjà connecté
  password: ""      # Vide = utiliser compte connecté
  server: ""        # Vide = serveur par défaut
  symbol: "XAUUSD"  # Symbole GOLD
```

**💡 Astuce** : Laissez `login: 0` pour utiliser le compte déjà connecté dans MT5.

#### 3. Modèle IA

```yaml
model:
  type: "hybrid"           # ensemble, lstm, hybrid
  lookback_candles: 50     # Nombre de bougies historiques
  min_confidence: 0.60     # Confiance minimum (60%)

  # Corrélations multi-actifs
  use_dxy_correlation: true   # Dollar Index
  use_oil_correlation: true   # Pétrole
  use_vix_correlation: true   # Volatilité
```

#### 4. Gestion de Risque

```yaml
# Position sizing (configuré automatiquement selon profil)
# Méthodes disponibles dans code :
# - kelly : Kelly Criterion (optimal mathématiquement)
# - fixed_fractional : Pourcentage fixe du capital
# - optimal_f : Optimal F (avancé)

sizing_method: "kelly"
kelly_fraction: 0.25  # 25% de Kelly (conservateur)
```

---

## 🧠 Architecture du Bot

### Modules Principaux

```
gold_bot_advanced.py        # Bot principal ultra-avancé
├── advanced_ai_model.py    # IA (LSTM + Ensemble)
├── market_intelligence.py  # Analyse de sentiment
├── advanced_risk_manager.py # Gestion de risque
├── mt5_connector.py        # Connexion MetaTrader 5
├── technical_indicators.py # Indicateurs techniques
└── news_detector.py        # Détection de news
```

### Flux de Trading

```
1. Connexion MT5
2. Chargement Modèle IA
3. Analyse Multi-Timeframe (M15, H1, H4)
4. Calcul Indicateurs Techniques (40+ features)
5. Prédiction IA (LSTM + Ensemble)
6. Analyse Sentiment de Marché (DXY, Oil, VIX, BTC)
7. Détection Régime de Marché
8. Vérification News Économiques
9. Calcul Position Size (Kelly Criterion)
10. Calcul TP/SL Dynamiques (ATR-based)
11. Ouverture Position
12. Monitoring en Temps Réel
13. Fermeture Automatique (TP/SL)
```

---

## 📊 Indicateurs Techniques Utilisés

### Moyennes Mobiles
- EMA 20, 50, 200
- Croisements haussiers/baissiers

### Momentum
- RSI 14 (survente/surachat)
- Divergences RSI
- MACD (12, 26, 9)

### Volatilité
- Bollinger Bands (20, 2.5)
- ATR (14) pour TP/SL dynamiques

### Patterns de Bougies
- Doji, Hammer, Shooting Star
- Bullish/Bearish Engulfing
- Tailles de corps et ombres

### Tendance
- Support/Résistance dynamiques
- Force de tendance

---

## 💰 Profils de Capital Détaillés

### Profil MICRO (10-100 USD)
```yaml
micro:
  risk_per_trade_percent: 2.0    # 2% par trade
  max_daily_trades: 5            # Max 5 trades/jour
  max_daily_loss_percent: 10.0   # Arrêt si -10%

  take_profit_pips: 50           # TP = 5 USD pour 0.01 lot
  stop_loss_pips: 30             # SL = 3 USD pour 0.01 lot

  use_fixed_lot: true            # Taille fixe
  fixed_lot_size: 0.01           # 0.01 lot (1 once d'or)
```

**💡 Pour débutants** : Capital très petit, risque limité, apprentissage sûr.

### Profil SMALL (100-500 USD)
```yaml
small:
  risk_per_trade_percent: 1.5
  max_daily_trades: 8

  take_profit_pips: 100
  stop_loss_pips: 50

  use_fixed_lot: false           # Calcul automatique
  min_lots: 0.01
  max_lots: 0.05
```

### Profil MEDIUM (500-2000 USD)
```yaml
medium:
  risk_per_trade_percent: 1.0
  max_daily_trades: 12

  take_profit_pips: 150
  stop_loss_pips: 75

  max_lots: 0.20
```

### Profil LARGE (2000+ USD)
```yaml
large:
  risk_per_trade_percent: 1.0
  max_daily_trades: 15

  take_profit_pips: 200
  stop_loss_pips: 100

  max_lots: 1.0
```

---

## 📈 Stratégies de Trading

### Kelly Criterion (Défaut)
- Calcul mathématique de la taille optimale
- Basé sur win rate et avg win/loss historiques
- Ajusté par la confiance du signal
- Version conservatrice (25% de Kelly)

**Formule** :
```
Kelly % = (WinRate × AvgWin - LossRate × AvgLoss) / AvgWin
Position Size = Kelly % × Confidence × Balance / (SL × PipValue)
```

### TP/SL Dynamiques
- **Base** : Configuration profil
- **Ajustement ATR** : Si volatilité élevée → TP/SL plus larges
- **Ajustement Confiance** : Si confiance élevée → TP plus large, SL plus serré
- **Risk/Reward** : Toujours >= 1.5

---

## 🛡️ Protections de Risque

### 1. Drawdown Protection
- **Arrêt automatique** si drawdown > 15%
- **Réduction position size** si drawdown > 10%

### 2. Limites Journalières
- **Max trades/jour** selon profil (5-15)
- **Max perte/jour** selon profil (5-10%)
- **Arrêt trading** si limites atteintes

### 3. Protection News
- **Arrêt 15 min** avant news haute importance
- **Attente 30 min** après la news
- **Calendrier économique** USD automatique

### 4. Régimes de Marché
- **High Volatility** → Réduction 50% position size
- **Sideways** → Réduction 20% position size
- **Bull/Bear** → Augmentation 10% position size

---

## 📋 Résultats Attendus

### Performances Typiques (Backtest 6 mois)

| Métrique | Valeur Cible |
|----------|--------------|
| Win Rate | 55-65% |
| Profit Factor | 1.5-2.5 |
| ROI Mensuel | 5-15% |
| Max Drawdown | < 15% |
| Sharpe Ratio | > 1.5 |

**⚠️ Avertissement** : Les performances passées ne garantissent pas les résultats futurs. Tradez toujours en DEMO d'abord !

---

## 🔧 Dépannage

### Bot ne démarre pas

```bash
# Vérifier Python
python --version  # Doit être >= 3.8

# Vérifier dépendances
pip install -r requirements.txt

# Vérifier MT5
python -c "import MetaTrader5; print(MetaTrader5.initialize())"
```

### Pas de modèle trouvé

```
Option 2 du menu → Entraîner le modèle

Ou en ligne de commande :
python master_training.py
```

### Erreurs de connexion MT5

1. **Ouvrir MetaTrader 5** manuellement
2. **Se connecter** à un compte démo
3. **Vérifier** que XAUUSD est visible dans Market Watch
4. **Relancer** le bot

---

## 📚 Ressources

### Documentation
- `README_ADVANCED.md` : Ce fichier
- `config.yaml` : Configuration complète commentée
- `logs/` : Logs de trading détaillés

### Code Source
- `gold_bot_advanced.py` : Bot principal
- `advanced_ai_model.py` : IA LSTM + Ensemble
- `market_intelligence.py` : Analyse sentiment
- `advanced_risk_manager.py` : Gestion risque

### Formation
- Analyse technique : https://www.babypips.com/learn/forex
- ML pour trading : Scikit-learn docs
- Deep Learning : TensorFlow Keras docs

---

## ⚠️ Avertissements

1. **TOUJOURS commencer en DEMO** avant de trader en réel
2. **Ne jamais risquer** plus que ce que vous pouvez perdre
3. **Le trading comporte des risques** de perte en capital
4. **Ce bot est éducatif** et ne garantit pas de profits
5. **Surveillez régulièrement** les positions ouvertes
6. **Testez au minimum 1 mois** en démo avant passage réel

---

## 🆘 Support

### Problèmes Courants

**Q : Le bot ouvre trop de positions**
- Réduire `max_daily_trades` dans config.yaml
- Augmenter `min_confidence` (ex: 0.70 au lieu de 0.60)

**Q : Drawdown trop élevé**
- Choisir profil capital plus conservateur (micro au lieu de small)
- Réduire `risk_per_trade_percent`

**Q : Pas de trades depuis longtemps**
- Vérifier `min_confidence` (peut-être trop élevé)
- Vérifier si news detection bloque (logs)
- Vérifier horaires de trading

---

## 🚀 Améliorations Futures

### En Développement
- [ ] Backtesting multi-stratégies
- [ ] Optimisation automatique hyperparamètres
- [ ] Dashboard web temps réel
- [ ] Notifications Telegram
- [ ] Support multi-symboles (GOLD + EURUSD + etc.)
- [ ] API REST pour contrôle à distance

---

## 📄 License

Projet éducatif open-source. Utilisez à vos propres risques.

---

## 🙏 Contributeurs

Développé avec ❤️ pour la communauté trading.

**Bon trading ! 📈**
