# 📚 GOLD Trading Bot - Documentation

Bienvenue dans la documentation complète du Bot de Trading GOLD ! Cette documentation fournit des guides détaillés, tutoriels et références techniques.

## 🚀 Démarrage Rapide

### Pour les Débutants
- **[Guide d'Installation](Installation-Guide.md)** - Installation étape par étape
- **[Guide de Démarrage Rapide](Quick-Start-Guide.md)** - Votre première exécution du bot
- **[Configuration de Base](https://github.com/mtanatinnyonja/GOLD_TradingBot#⚙️-configuration-rapide)** - Personnaliser votre bot

### Pour les Utilisateurs Intermédiaires
- **[Moteur IA](ML-Engine.md)** - Comment fonctionne l'intelligence artificielle
- **[Gestion des Risques](Risk-Management.md)** - Optimiser vos paramètres de risque
- **[Configuration Avancée](https://github.com/mtanatinnyonja/GOLD_TradingBot#⚙️-configuration-rapide)** - Profils de capital et réglages

### Pour les Utilisateurs Avancés
- **[Scripts Python](https://github.com/mtanatinnyonja/GOLD_TradingBot#🎯-utilisation)** - Utilisation des modules individuels
- **[Optimisation](https://github.com/mtanatinnyonja/GOLD_TradingBot#🔧-maintenance-optionnel)** - Améliorer les performances
- **[Dépannage](https://github.com/mtanatinnyonja/GOLD_TradingBot#🔍-troubleshooting)** - Résoudre les problèmes courants

### Pour les Administrateurs Système
- **[Guide de Déploiement](../DEPLOYMENT_GUIDE.md)** - Trading 24/7 sur VPS
- **[Guide Serveur Détaillé](Server-Deployment.md)** - Déploiement complet
- **[Monitoring Serveur](../server_monitor.py)** - Surveillance et maintenance
- **[Scripts d'Installation](../install_server.sh)** - Automatisation complète

## 🏗️ Architecture du Système

### Composants Principaux
- **Bot Principal** (`gold_bot.py`) - Cœur du système de trading
- **Modèles ML** (`advanced_ml_model.py`, `advanced_ai_model.py`) - Intelligence artificielle
- **Indicateurs Techniques** (`technical_indicators.py`) - 40+ indicateurs
- **Connecteur MT5** (`mt5_connector.py`) - Interface MetaTrader 5
- **Gestion Risque** (`advanced_risk_manager.py`) - Protection du capital

### Modules Spécialisés
- **Analyse des Échecs** (`failure_analyzer.py`) - Apprentissage continu
- **Scalping** (`scalping_strategy.py`) - Trading haute fréquence
- **Détection News** (`news_detector.py`) - Évitement des événements majeurs
- **Intelligence Marché** (`market_intelligence.py`) - Corrélations marchés

## 📊 Fonctionnalités Clés

### Intelligence Artificielle
- **Ensemble Learning** : Random Forest + Gradient Boosting + XGBoost
- **IA LSTM** : Réseaux de neurones pour analyse temporelle
- **Apprentissage des Échecs** : Amélioration automatique continue
- **780+ Variables** : Features techniques et patterns

### Gestion du Risque
- **Critère de Kelly** : Dimensionnement optimal des positions
- **Stop Loss Dynamique** : Basé sur l'ATR (volatilité)
- **Profils de Capital** : Micro, Small, Medium, Large, Scalping
- **Limites Multi-Niveau** : Protection compte et trade

### Trading Adaptatif
- **Multi-Timeframe** : H1/H4 + M5/M15 pour scalping
- **Mode Scalping** : Jusqu'à 50 trades/jour
- **Filtrage Confiance** : Seulement les meilleurs signaux
- **Adaptation Marché** : Apprentissage des conditions locales

## 📁 Structure des Fichiers

```
GOLD_TradingBot/
├── 🐍 Scripts Python/
│   ├── gold_bot.py                   # Bot principal
│   ├── advanced_ml_model.py          # ML ensemble
│   ├── advanced_ai_model.py          # IA LSTM
│   ├── technical_indicators.py       # Indicateurs
│   ├── mt5_connector.py              # Interface MT5
│   ├── advanced_risk_manager.py      # Gestion risque
│   ├── failure_analyzer.py           # Apprentissage échecs
│   ├── scalping_strategy.py          # Stratégie scalping
│   ├── backtester_advanced.py        # Backtesting
│   ├── train_from_csv.py             # Entraînement rapide
│   ├── master_training.py            # Pipeline complet
│   └── [autres modules...]
│
├── ⚙️ Configuration/
│   ├── config.yaml                   # Paramètres principaux
│   └── requirements.txt              # Dépendances Python
│
├── 📊 Données & Modèles/
│   ├── data/                         # Données historiques
│   ├── models/                       # Modèles entraînés
│   └── logs/                         # Historique trading
│
└── 📚 Documentation/
    ├── Home.md                       # Cette page
    ├── Installation-Guide.md         # Guide installation
    ├── Quick-Start-Guide.md          # Démarrage rapide
    ├── ML-Engine.md                  # Moteur IA
    └── Risk-Management.md            # Gestion risques
```

## 🎯 Utilisation Quotidienne

### Démarrage Simple
1. **Double-cliquez** sur `START_BOT.bat`
2. Le bot vérifie automatiquement les modèles
3. Propose d'entraîner si nécessaire
4. Lance le trading automatiquement

### Scripts Spécialisés
```bash
# Entraînement rapide
python train_from_csv.py

# Entraînement complet
python master_training.py

# Backtesting
python backtester_advanced.py

# Lancement manuel
python gold_bot.py
```

## ⚙️ Configuration Essentielle

Ouvrez `config.yaml` et ajustez :

```yaml
trading:
  mode: "demo"              # TOUJOURS commencer en demo !
  capital_profile: "micro"  # Profil selon votre capital

# Profils disponibles :
# "micro"  = 10-100$   (plus sûr, lots fixes)
# "small"  = 100-500$  (lots 0.01-0.05)
# "medium" = 500-2000$ (lots 0.01-0.20)
# "large"  = 2000$+    (lots 0.01-1.0)
# "scalping" = tous capitaux (trading haute fréquence)
```

## 📊 Performance Attendue

| Mode | Win Rate | ROI Mensuel | Max Drawdown | Trades/Jour |
|------|----------|-------------|--------------|-------------|
| **Standard H1/H4** | 55-65% | 5-15% | <15% | 5-15 |
| **Scalping M5/M15** | 60-70% | 8-20% | <10% | 10-50 |
| **IA Avancée** | 65-75% | 8-20% | <12% | 8-25 |

## 🛡️ Sécurité & Bonnes Pratiques

### Règles d'Or
- ✅ **TOUJOURS tester en DEMO d'abord**
- ✅ **Ne risquer que ce que vous pouvez perdre**
- ✅ **Commencer petit** (profil micro)
- ✅ **Surveiller régulièrement** les performances
- ✅ **Avoir un plan d'arrêt** (daily loss limits)

### Protection Multi-Niveau
- **Limite de Perte Journalière** : Arrêt automatique
- **Exposition Maximale** : Contrôle du risque total
- **Filtrage des Signaux** : Seulement haute confiance
- **Détection News** : Évitement événements majeurs

## 🔧 Dépannage

### Problèmes Courants
- **"Python not found"** → Réinstaller Python avec "Add to PATH"
- **"MT5 connection failed"** → Ouvrir MT5 et se connecter
- **"No trading signals"** → Attendre ou baisser `min_confidence`
- **"Model accuracy low"** → Réentraîner avec plus de données

### Ressources d'Aide
- 📖 **Documentation Complète** : [README.md](../README.md)
- 🐛 **Signaler un Bug** : [GitHub Issues](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)
- ❓ **Questions** : [Discussions](https://github.com/mtanatinnyonja/GOLD_TradingBot/discussions)

## 📈 Amélioration Continue

Le bot apprend automatiquement de ses expériences :
- **Apprentissage des Échecs** : Analyse des trades perdants
- **Adaptation Broker** : Optimisation pour votre courtier
- **Réentraînement** : Mise à jour des modèles avec nouvelles données
- **Auto-Amélioration** : Performance qui s'améliore avec le temps

---

## 🤝 Contribution

Les contributions sont les bienvenues !
- Fork le projet
- Créer une branche pour votre feature
- Commiter vos changements
- Ouvrir une Pull Request

## 📞 Support

- 🐛 **Issues** : [GitHub Issues](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)
- 📚 **Documentation** : Cette section docs/
- 💬 **Discussions** : [GitHub Discussions](https://github.com/mtanatinnyonja/GOLD_TradingBot/discussions)

---

**⭐ Si cette documentation vous aide, n'hésitez pas à donner une étoile au projet !**

---

*Développé avec ❤️ par @mtanatinnyonja*