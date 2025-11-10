# 🚀 Guide de Démarrage Rapide - 5 Minutes

## ✅ Checklist Pré-Démarrage

- [ ] Python 3.8+ installé
- [ ] MetaTrader 5 installé
- [ ] Compte MT5 démo créé et connecté
- [ ] Dépendances installées

---

## 📦 Installation Express (3 étapes)

### Étape 1 : Installer les dépendances

```bash
pip install -r requirements.txt
```

⏱️ **Temps** : ~2 minutes

### Étape 2 : Configurer votre profil

Ouvrir [config.yaml](config.yaml) et modifier **1 ligne** :

```yaml
trading:
  capital_profile: "micro"  # ← Changez selon votre capital
```

Profils disponibles :
- `micro` : 10-100 USD (débutants)
- `small` : 100-500 USD
- `medium` : 500-2000 USD
- `large` : 2000+ USD

### Étape 3 : Lancer le bot

```bash
# Windows
.\start.bat

# Linux/Mac
python gold_bot_advanced.py
```

---

## 🎮 Menu Principal

```
1. Demarrer le bot trading  ← Commencez par l'option 2 d'abord !
2. Entrainer le modele      ← FAITES ÇA EN PREMIER
3. Voir les statistiques
4. Consulter les logs
5. Quitter
```

### 🎯 Première Utilisation

1. **Option 2** : Entraîner le modèle (5-10 min)
   - Télécharge 6 mois de données GOLD
   - Entraîne l'IA (LSTM + Ensemble)
   - Sauvegarde le modèle

2. **Option 1** : Démarrer le bot
   - Ouvre une nouvelle fenêtre
   - Commence à analyser le marché GOLD
   - Trade automatiquement

3. **Ctrl+C** dans la fenêtre du bot pour arrêter

---

## 📊 Ce que Fait le Bot

### Analyse Multi-Timeframe
```
M15 (15 minutes) → Signaux rapides
H1  (1 heure)    → Timeframe principal
H4  (4 heures)   → Tendance long terme
```

### Intelligence Artificielle
- **LSTM** (Deep Learning) détecte patterns complexes
- **Random Forest** pour stabilité
- **Gradient Boosting** pour précision
- **XGBoost** pour optimisation

### Analyse de Marché
- ✅ **40+ indicateurs techniques** (EMA, RSI, MACD, Bollinger, ATR)
- ✅ **Sentiment de marché** (Dollar, Pétrole, VIX, Bitcoin)
- ✅ **Détection de régime** (Bull, Bear, Sideways, High Volatility)
- ✅ **Calendrier économique** (NFP, FED, etc.)

### Gestion de Risque
- 🛡️ **Kelly Criterion** (position sizing optimal)
- 🛡️ **TP/SL dynamiques** (basés sur ATR)
- 🛡️ **Drawdown protection** (arrêt à 15%)
- 🛡️ **Limites journalières** (trades et pertes)

---

## 💡 Configuration Recommandée Débutants

### Pour Capital 10-50 USD (Profil MICRO)

```yaml
capital_profile: "micro"

# Résultat :
# - Risque : 2% par trade (0.20-1.00 USD)
# - Lot fixe : 0.01 (sécurité maximum)
# - TP : 50 pips (~5 USD gain)
# - SL : 30 pips (~3 USD perte)
# - Max 5 trades/jour
```

**Objectif** : Apprendre sans risquer beaucoup.

---

## 📈 Que Voir Pendant que le Bot Tourne

### Logs en Temps Réel

```
2024-11-10 15:30:00 - INFO - 🔍 Analyse Multi-Timeframe GOLD...
2024-11-10 15:30:05 - INFO - ✅ Signal : CALL (confiance: 72%)
2024-11-10 15:30:05 - INFO -    📈 Sentiment BULLISH aligné - Confiance boostée à 86%
2024-11-10 15:30:10 - INFO - 📈 Ouverture BUY | Lots: 0.01 | Confiance: 86% | Régime: NORMAL
2024-11-10 15:30:10 - INFO -    TP: 150 pips | SL: 75 pips | R/R: 2.00
2024-11-10 15:45:00 - INFO - ✅ Position 12345 fermée | Profit: +15.00 USD | Solde: 10015.00
```

### Statistiques (toutes les 30 min)

```
================================================================
📊 STATISTIQUES TRADING - GOLD BOT ADVANCED
================================================================
💰 Balance        : 10015.00 USD (Départ: 10000.00)
📈 ROI            : +0.15%
📊 Profit Jour    : +15.00 USD
🎯 Trades Jour    : 1
📈 Total Trades   : 1
✅ Gagnants       : 1
❌ Perdants       : 0
📊 Taux Réussite  : 100.0%
🔓 Positions      : 0
================================================================
```

---

## ⚠️ Règles d'Or

### ✅ À FAIRE

1. **Commencer en DÉMO** obligatoirement
2. **Tester 1 mois minimum** avant passage réel
3. **Surveiller les logs** régulièrement
4. **Vérifier MetaTrader 5** reste ouvert
5. **Ajuster le profil** selon vos résultats

### ❌ À ÉVITER

1. **Ne JAMAIS trader en réel** sans tests démo
2. **Ne JAMAIS modifier** config pendant que bot tourne
3. **Ne PAS fermer** MetaTrader 5 quand bot actif
4. **Ne PAS sur-optimiser** (laissez le bot apprendre)
5. **Ne PAS paniquer** si 1-2 pertes (normal !)

---

## 🔧 Problèmes Fréquents

### "Aucun modèle trouvé"

**Solution** : Lancer l'option 2 du menu (Entraîner le modèle)

### "Connexion MT5 échouée"

**Solutions** :
1. Ouvrir MetaTrader 5 manuellement
2. Se connecter à un compte démo
3. Vérifier XAUUSD dans Market Watch
4. Relancer le bot

### "Pas de signal depuis longtemps"

**Causes possibles** :
- Marché calme (normal)
- News économique en cours (protection)
- Confiance trop basse (normal, le bot est prudent)
- Hors horaires de trading (si configuré)

**Solution** : Attendre, c'est normal ! Le bot ne trade que quand conditions optimales.

---

## 📊 Performance Attendue

### Résultats Typiques (Démo 1 Mois)

| Métrique | Débutant (Micro) | Avancé (Small) |
|----------|------------------|----------------|
| Trades/jour | 1-3 | 3-8 |
| Win Rate | 50-60% | 55-65% |
| ROI/mois | 3-8% | 5-15% |
| Max Drawdown | 5-10% | 8-15% |

**Note** : Résultats variables selon marché et configuration.

---

## 🎓 Prochaines Étapes

### Après 1 Semaine
- [ ] Analyser les logs
- [ ] Vérifier win rate
- [ ] Ajuster `min_confidence` si besoin

### Après 1 Mois
- [ ] Calculer ROI total
- [ ] Vérifier max drawdown
- [ ] Décider si passer profil supérieur

### Avant Passage Réel
- [ ] Minimum 3 mois démo rentable
- [ ] Win rate > 55%
- [ ] Drawdown < 15%
- [ ] Comprendre tous les logs

---

## 📚 Ressources Utiles

### Documentation
- [README_ADVANCED.md](README_ADVANCED.md) : Guide complet
- [config.yaml](config.yaml) : Toutes les options

### Support
- Vérifier logs : `logs/gold_bot_advanced.log`
- Vérifier stats : Option 3 du menu

### Apprentissage
- Analyse technique : https://www.babypips.com
- Trading GOLD : https://www.investing.com/commodities/gold
- Machine Learning : Scikit-learn documentation

---

## ✨ Félicitations !

Vous êtes prêt à lancer votre bot de trading GOLD autonome !

**N'oubliez pas** :
- 🎯 Toujours en DÉMO d'abord
- 📊 Analyser les résultats régulièrement
- 🛡️ Respecter les limites de risque
- 🧠 Continuer à apprendre

**Bon trading ! 🚀📈**
