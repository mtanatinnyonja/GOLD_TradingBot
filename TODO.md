# 🚀 TODO - Améliorations GOLD Trading Bot

**Statut actuel** : 48.88% accuracy, ROI en validation  
**Dernière mise à jour** : 10 novembre 2025

---

## 🔥 PRIORITÉ HAUTE (Cette semaine)

### ✅ Validation Baseline
- [ ] **Attendre fin cross-validation** en cours
- [ ] **Analyser métriques finales** détaillées  
- [ ] **Lancer backtesting complet** 2022-2023
- [ ] **Calculer ROI, Sharpe, Drawdown** 
- [ ] **Documenter baseline** pour comparaisons

### ⚙️ Optimisation Immédiate
- [ ] **Augmenter min_confidence** : 0.60 → 0.65
- [ ] **Implémenter ensemble consensus** (tous modèles d'accord)
- [ ] **Ajouter volatility filter** (éviter périodes chaotiques)
- [ ] **Grid search hyperparamètres** (lookback, weights)
- [ ] **Créer dashboard monitoring** temps réel

### 🎯 Seuils de Validation
```
✅ ROI Target : > 5% annuel
✅ Sharpe Ratio : > 0.5  
✅ Max Drawdown : < 20%
✅ Win Rate : > 45%
```

---

## 📊 PRIORITÉ MOYENNE (2 semaines)

### 🔧 Features Engineering GOLD
- [ ] **USD correlation** (DXY inverse proxy)
- [ ] **Real yields proxy** (Fed rates - inflation)
- [ ] **Volatility regimes** (low/normal/high/extreme)
- [ ] **Market microstructure** (bid-ask spread proxy)
- [ ] **Seasonal patterns** (automne/hiver safe-haven)

### 📈 Multi-Timeframe
- [ ] **M30 model** (noise filtering)
- [ ] **H4 model** (trend confirmation)  
- [ ] **Consensus logic** multi-TF
- [ ] **Backtesting multi-TF** validation

### 🤖 Ensemble Avancé
- [ ] **Remplacer VotingClassifier** → StackingClassifier
- [ ] **Ajouter LightGBM** au ensemble
- [ ] **Ajouter SVM** avec RBF kernel
- [ ] **Meta-learner** LogisticRegression

---

## 🚀 PRIORITÉ BASSE (1 mois+)

### 🧠 Deep Learning
- [ ] **LSTM model** pour séquences temporelles
- [ ] **Transformer model** avec attention
- [ ] **Hybrid ML/DL** ensemble
- [ ] **Auto-encoder** pour feature extraction

### 📡 Data Alternatives  
- [ ] **Social sentiment** (Twitter, Reddit)
- [ ] **Google Trends** "gold price"
- [ ] **ETF flows** (GLD, IAU)
- [ ] **Central bank purchases** data

### 🔄 Automation
- [ ] **Auto-retraining** hebdomadaire
- [ ] **A/B testing** framework
- [ ] **Parameter optimization** RL agent
- [ ] **Multi-asset** expansion (SILVER, CRUDE)

---

## 📋 CODE SNIPPETS À IMPLÉMENTER

### Filtrage Avancé
```python
# config.yaml
model:
  min_confidence: 0.65
  ensemble_consensus: true
  volatility_filter: true
  
signal_filtering:
  volume_threshold: 1.2
  news_buffer_minutes: 30
  market_hours_strict: true
```

### Features GOLD Spécifiques
```python
def add_gold_features(df):
    # USD correlation inverse
    df['usd_strength_proxy'] = df['close'].rolling(20).corr(1/df['close'])
    
    # Volatility regime
    df['vol_regime'] = pd.cut(df['atr_percent'].rolling(20).mean(), 
                             bins=[0,0.5,1.0,2.0,inf], 
                             labels=['low','normal','high','extreme'])
    
    # Market pressure
    df['market_pressure'] = (df['close']-df['low'])/(df['high']-df['low'])
    
    return df
```

### Ensemble Avancé
```python
from sklearn.ensemble import StackingClassifier

ensemble = StackingClassifier(
    estimators=[
        ('rf', RandomForestClassifier(n_estimators=300)),
        ('gb', GradientBoostingClassifier(n_estimators=200)),
        ('xgb', XGBClassifier(n_estimators=250)),
        ('lgb', LGBMClassifier(n_estimators=200)),
        ('svm', SVC(probability=True, kernel='rbf'))
    ],
    final_estimator=LogisticRegression(C=0.1),
    cv=TimeSeriesSplit(n_splits=5)
)
```

---

## 📊 MÉTRIQUES DE SUCCÈS

### Phase 1 (2 semaines)
```
□ Test Accuracy : > 52% (vs 48.88%)
□ ROI : > 8% annuel  
□ Sharpe : > 0.6
□ Win Rate : > 50%
```

### Phase 2 (1 mois)
```
□ Multi-TF accuracy : > 55%
□ False positives : < 30%
□ Feature importance : Top 20 identifiées
```

### Phase 3 (3 mois)  
```
□ Deep learning : +3% ROI boost
□ Alternative data : Impact quantifié
□ Auto-adaptation : Paramètres dynamiques
```

---

## 💾 BRANCHES GIT

```bash
# Créer branches dédiées
git checkout -b feature/advanced-filtering
git checkout -b feature/multi-timeframe
git checkout -b feature/gold-features  
git checkout -b feature/ensemble-upgrade
git checkout -b feature/deep-learning
```

---

## 📅 PLANNING

### Semaine 1 (11-17 Nov)
- Validation baseline + optimisation immédiate

### Semaine 2 (18-24 Nov)  
- Features GOLD + multi-timeframe

### Semaine 3 (25 Nov - 1 Déc)
- Ensemble avancé + tests

### Semaine 4 (2-8 Déc)
- Deep learning exploration

---

**📌 Rappel** : Sauvegarder ce fichier après chaque amélioration !

**🎯 Objectif** : Passer de 48.88% à 55%+ accuracy avec ROI > 10%