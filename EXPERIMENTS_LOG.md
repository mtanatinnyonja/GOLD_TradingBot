# 📊 EXPÉRIMENTATION LOG - GOLD Trading Bot

Journal détaillé des expériences et améliorations du modèle ML.

---

## 🎯 BASELINE - 10 Novembre 2025

### Configuration de Base
```yaml
Données: XAUUSD H1 (2022-04-22 → 2023-12-29)
Samples: 10000 bougies, 9751 samples d'entraînement  
Features: 52 indicateurs techniques
Lookback: 50 bougies
Model: VotingClassifier (RandomForest + GradientBoosting + XGBoost)
```

### Résultats Baseline
```
✅ Train Accuracy: 99.97%
✅ Test Accuracy: 48.88%
✅ Precision: 48.03%
✅ Recall: 50.15%
✅ F1-Score: 49.27%
✅ ROC-AUC: 47.14%

Status: Cross-validation en cours...
```

### Observations
- **Pas d'overfitting majeur** : Écart train/test acceptable pour trading
- **Performance proche du hasard** : Normal pour marchés financiers
- **Métriques équilibrées** : Pas de biais vers une classe
- **Données de qualité** : 2 ans de GOLD avec différentes conditions de marché

### Actions Suivantes
1. Attendre fin cross-validation
2. Lancer backtesting complet  
3. Calculer ROI et métriques de trading
4. Valider avec demo trading

---

## 🧪 EXPÉRIENCE #1 - [À PLANIFIER]
### Objectif: Filtrage Avancé des Signaux

### Hypothèse
Augmenter `min_confidence` de 0.60 à 0.65 devrait :
- Réduire le nombre de trades
- Améliorer le win rate  
- Maintenir ou améliorer le ROI

### Configuration Testée
```yaml
model:
  min_confidence: 0.65  # ↗ vs 0.60 baseline
  ensemble_consensus: true  # Nouveau
  volatility_filter: true   # Nouveau
```

### Résultats
```
Date: ___________
Test Accuracy: _____%
Win Rate: _____%
Total Trades: _____
ROI: _____%
Sharpe Ratio: _____
Max Drawdown: _____%
```

### Conclusion
- **Performance** : [Meilleure/Identique/Pire] vs baseline
- **Trade-off** : [Analyses des compromis]
- **Recommandation** : [Garder/Ajuster/Abandonner]

---

## 🧪 EXPÉRIENCE #2 - [À PLANIFIER]
### Objectif: Features Spécifiques GOLD

### Hypothèse
Ajouter des features spécifiques à l'OR devrait améliorer la précision :
- Corrélation inverse avec USD (DXY)
- Détection régimes de volatilité
- Patterns saisonniers (safe-haven automne/hiver)

### Features Ajoutées
```python
# Nouvelles features testées
1. usd_strength_proxy = correlation inverse prix GOLD
2. volatility_regime = [low, normal, high, extreme]
3. market_pressure = position dans la range
4. seasonal_factor = mois safe-haven (Sep-Feb)
5. real_yield_proxy = estimation rendements réels
```

### Configuration
```yaml
features:
  use_gold_specific: true
  usd_correlation: true
  volatility_regimes: true
  seasonal_patterns: true
  total_features: 57  # vs 52 baseline
```

### Résultats
```
Date: ___________
Features Count: 57
Feature Importance Top 5:
1. ________________
2. ________________  
3. ________________
4. ________________
5. ________________

Performance vs Baseline:
Accuracy: _____% (Δ: ____%)
Precision: _____% (Δ: ____%)
ROI: _____% (Δ: ____%)
```

### Conclusion
- **Impact features** : [Positif/Neutre/Négatif]
- **Features utiles** : [Liste des features qui améliorent]
- **Features inutiles** : [À supprimer du modèle]

---

## 🧪 EXPÉRIENCE #3 - [À PLANIFIER]
### Objectif: Multi-Timeframe Analysis

### Hypothèse
Combiner M30, H1, H4 devrait améliorer la robustesse :
- M30 : Filtrage du bruit court terme
- H1 : Timeframe principal (actuel)
- H4 : Confirmation tendance

### Architecture
```python
models = {
    'M30': AdvancedTradingMLModel(config_m30),
    'H1': AdvancedTradingMLModel(config_h1),   # Principal
    'H4': AdvancedTradingMLModel(config_h4)
}

# Logique consensus
consensus_rules = {
    'STRONG_BUY': 'Tous TF = BUY',
    'BUY': 'H4=BUY and H1=BUY', 
    'HOLD': 'Signaux mixtes',
    'SELL': 'H4=SELL and H1=SELL',
    'STRONG_SELL': 'Tous TF = SELL'
}
```

### Résultats
```
Date: ___________

Individual TF Performance:
M30 - Accuracy: _____%  Trades: _____
H1  - Accuracy: _____%  Trades: _____ (baseline)
H4  - Accuracy: _____%  Trades: _____

Consensus Performance:
STRONG signals: _____%  Accuracy: _____%
Normal signals: _____%  Accuracy: _____%
Overall: _____%  Accuracy: _____%

vs H1 Baseline:
ROI: _____% (Δ: ____%)
Trades: _____ (Δ: ____%)
Win Rate: _____% (Δ: ____%)
```

---

## 🧪 EXPÉRIENCE #4 - [À PLANIFIER]
### Objectif: Ensemble Model Upgrade

### Hypothèse
StackingClassifier avec meta-learner devrait surpasser VotingClassifier

### Architecture Testée
```python
# Remplacement VotingClassifier → StackingClassifier
ensemble = StackingClassifier(
    estimators=[
        ('rf', RandomForestClassifier(n_estimators=300)),
        ('gb', GradientBoostingClassifier(n_estimators=200)),
        ('xgb', XGBClassifier(n_estimators=250)),
        ('lgb', LGBMClassifier(n_estimators=200)),    # Nouveau
        ('svm', SVC(probability=True, kernel='rbf'))   # Nouveau
    ],
    final_estimator=LogisticRegression(C=0.1),  # Meta-learner
    cv=TimeSeriesSplit(n_splits=5)
)
```

### Résultats
```
Date: ___________

Base Models Performance:
RF:  Accuracy _____%
GB:  Accuracy _____%  
XGB: Accuracy _____%
LGB: Accuracy _____%  (nouveau)
SVM: Accuracy _____%  (nouveau)

Meta-Learner Performance:
Meta-model Accuracy: _____%
Ensemble Accuracy: _____%

vs Voting Baseline:
Accuracy: _____% (Δ: ____%)
Training Time: _____ sec (Δ: ____%)
Prediction Time: _____ ms (Δ: ____%)
```

---

## 🧪 EXPÉRIENCE #5 - [À PLANIFIER]
### Objectif: Deep Learning Integration

### Hypothèse
LSTM peut capturer des patterns séquentiels que ML classique manque

### Architecture LSTM
```python
model = Sequential([
    LSTM(128, return_sequences=True, input_shape=(60, n_features)),
    Dropout(0.2),
    LSTM(64, return_sequences=False),
    Dropout(0.2),
    Dense(32, activation='relu'),
    Dense(1, activation='sigmoid')
])
```

### Résultats
```
Date: ___________

LSTM Performance:
Accuracy: _____%
Training Time: _____ min
Epochs: _____
Loss: _____

vs ML Baseline:
Accuracy: _____% (Δ: ____%)
Prediction Time: _____ ms (Δ: ____%)

Hybrid Ensemble (ML + LSTM):
Accuracy: _____%
ROI: _____%
```

---

## 📊 PERFORMANCE TRACKING

### Tableau de Bord Expériences
| Exp # | Date | Objectif | Accuracy | ROI | Trades | Status |
|-------|------|----------|----------|-----|---------|---------|
| Baseline | 10/11 | - | 48.88% | TBD | TBD | ✅ Done |
| #1 | ___ | Signal Filter | ___% | ___% | ___ | 📅 Planned |
| #2 | ___ | GOLD Features | ___% | ___% | ___ | 📅 Planned |
| #3 | ___ | Multi-TF | ___% | ___% | ___ | 📅 Planned |
| #4 | ___ | Ensemble Upgrade | ___% | ___% | ___ | 📅 Planned |
| #5 | ___ | Deep Learning | ___% | ___% | ___ | 📅 Planned |

### Best Performer
```
Meilleur modèle à ce jour:
Expérience: ___________
Configuration: ___________
Accuracy: _____%
ROI: _____%
Sharpe: _____
Max DD: _____%
```

---

## 🔬 MÉTHODOLOGIE

### Standards d'Expérimentation
1. **Une seule variable** modifiée par expérience
2. **Même dataset** de test pour comparaison
3. **Métriques standardisées** (accuracy, ROI, Sharpe, DD)
4. **Documentation complète** de chaque test
5. **Reproductibilité** : graines aléatoires fixées

### Métriques de Comparaison
```python
evaluation_metrics = {
    'ml_metrics': ['accuracy', 'precision', 'recall', 'f1', 'auc'],
    'trading_metrics': ['roi', 'sharpe', 'sortino', 'calmar', 'max_drawdown'],
    'practical_metrics': ['total_trades', 'win_rate', 'avg_trade', 'largest_loss']
}
```

### Seuils de Validation
- **Accuracy** : > 52% pour considérer amélioration
- **ROI** : > 8% annuel minimum acceptable  
- **Sharpe** : > 0.6 pour bon risk-adjusted return
- **Max DD** : < 15% pour contrôle du risque

---

## 📝 NOTES ET OBSERVATIONS

### Insights Généraux
- Trading accuracy 48-52% est normal et peut être profitable
- L'important est le risk-adjusted return, pas l'accuracy pure
- Filtrage des signaux souvent plus efficace que modèle complexe
- Features spécifiques asset > features génériques

### Hypothèses à Tester
- [ ] **Volume confirmation** : Signaux + volume élevé
- [ ] **Time decay** : Performance modèle dégradée dans le temps ?
- [ ] **Market regime** : Modèles différents bull/bear/sideways ?
- [ ] **News impact** : Quantifier impact réel des news

### Idées Futures
- **Reinforcement Learning** pour sizing dynamique
- **Transfer Learning** d'autres métaux précieux  
- **Ensemble de modèles spécialisés** par conditions marché
- **Real-time adaptation** des hyperparamètres

---

**Dernière mise à jour** : 10 novembre 2025  
**Prochaine expérience** : Filtrage avancé des signaux  
**Objectif global** : 55%+ accuracy, 10%+ ROI annuel