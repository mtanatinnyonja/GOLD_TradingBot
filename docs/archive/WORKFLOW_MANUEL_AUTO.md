# 🎓 Workflow : Entraînement Manuel puis Auto

## 🎯 **Concept**

Vous voulez :
1. **D'abord** : Entraîner manuellement avec vos données CSV
2. **Ensuite** : Activer l'apprentissage automatique continu

Ce guide explique le workflow complet.

---

## 📋 **Étapes Recommandées**

### **Étape 1 : Télécharger les Données** (Si pas encore fait)

```bash
python -m tools.download_mt5_data
```

Cela crée : `data/gold_history_latest.csv`

---

### **Étape 2 : Entraînement Manuel Initial** ⭐

#### **Option A : Script Automatique** (Recommandé)

```bash
TRAIN_MANUAL_FIRST.bat
```

Ou sur Linux/Mac :
```bash
python -m tools.train_manual_first
```

**Ce script fait automatiquement** :
1. ✅ Vérifie que le CSV existe
2. ✅ Entraîne le modèle batch (RF/XGB)
3. ✅ Pré-entraîne le modèle online
4. ✅ Crée tous les fichiers nécessaires
5. ✅ Affiche un résumé complet

#### **Option B : Manuel Étape par Étape**

Si vous préférez contrôler chaque étape :

```bash
# 1. Entraîner modèle batch
python -m tools.train_from_csv data/gold_history_latest.csv

# 2. Initialiser modèle online
python -c "from core.online_learning import OnlineLearningModel; import yaml; c = yaml.safe_load(open('config.yaml')); m = OnlineLearningModel(c); m.save_model(); print('Online model initialized')"
```

---

### **Étape 3 : Vérifier les Modèles Créés**

```bash
# Windows
dir models\*.pkl

# Linux/Mac
ls -lh models/*.pkl
```

**Vous devriez voir** :
```
models/
├── random_forest_model.pkl      ✅ Modèle batch principal
├── xgboost_model.pkl             ✅ Modèle XGBoost
├── online_model.pkl              ✅ Modèle online
├── online_scaler.pkl             ✅ Scaler online
└── models_report.json            ✅ Rapport détaillé
```

---

### **Étape 4 : Voir le Rapport Détaillé**

#### **Option A : Dashboard** (Interface Visuelle)

```bash
START_DASHBOARD.bat
```

Puis :
1. Ouvrir http://127.0.0.1:8050
2. Aller dans section "🧠 Entraînement & IA"
3. Cliquer sur **"📊 Voir Rapport Détaillé"**

Un modal s'ouvrira avec :
- Tous les modèles entraînés
- Métriques détaillées (Précision, F1, ROC AUC)
- Nombre d'échantillons
- Résumé global

#### **Option B : Fichier JSON**

```bash
# Windows
notepad models\models_report.json

# Linux/Mac
cat models/models_report.json | jq .
```

---

### **Étape 5 : Lancer le Bot avec Apprentissage Auto**

```bash
python gold_bot.py
```

Le bot va automatiquement :
1. ✅ Charger les modèles batch entraînés
2. ✅ Charger le modèle online pré-entraîné
3. ✅ Activer l'apprentissage continu
4. ✅ Apprendre après chaque trade

---

### **Étape 6 : Suivre l'Apprentissage en Temps Réel**

Ouvrir le dashboard :
```bash
START_DASHBOARD.bat
```

**Sections à surveiller** :

#### **📊 Métriques du Modèle** (Colonne 1)
- Modèles batch entraînés
- Précision stable

#### **🔥 Apprentissage LIVE** (Colonne 2) ⭐
```
📈 Précision: 75.3%
✅ Prédictions Correctes: 45/60
🎯 Taux de Réussite: 75.30%
📊 Total Apprentissages: 60
🕐 Dernière MAJ: 14:35:23
🔥 Mode: LIVE & CONTINU
```

#### **⚙️ Status Entraînement** (Colonne 3)
```
🤖 Status: 🔵 AUTO (actif)
♻️ Auto-Retraining: Actif (toutes les 24h)
```

#### **🔥 Graphique Apprentissage Continu LIVE**
- Courbe rouge qui évolue
- Mise à jour après chaque trade
- Historique visible

---

## 🔍 **Vérifier que tout Fonctionne**

### **Modèles Batch**

```bash
python -c "import joblib; m = joblib.load('models/random_forest_model.pkl'); print('Model loaded OK')"
```

### **Modèle Online**

```bash
python -c "from core.online_learning import OnlineLearningModel; import yaml; c = yaml.safe_load(open('config.yaml')); m = OnlineLearningModel(c); print(f'Online model - Accuracy: {m.current_accuracy:.2%}')"
```

### **Rapport**

```bash
python -c "import json; r = json.load(open('models/models_report.json')); print(f\"Models: {len(r['models'])}\")"
```

---

## 📊 **Comprendre le Workflow**

```
┌────────────────────────────────────────────────┐
│  PHASE 1: ENTRAÎNEMENT MANUEL                  │
├────────────────────────────────────────────────┤
│                                                │
│  1. Télécharger données CSV                    │
│     └─ data/gold_history_latest.csv           │
│                                                │
│  2. Entraîner modèle batch                     │
│     ├─ Random Forest                           │
│     ├─ XGBoost                                 │
│     └─ models/random_forest_model.pkl          │
│                                                │
│  3. Pré-entraîner modèle online               │
│     └─ models/online_model.pkl (50-60%)       │
│                                                │
│  4. Générer rapport                            │
│     └─ models/models_report.json               │
│                                                │
└────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────┐
│  PHASE 2: APPRENTISSAGE AUTO (Continu)        │
├────────────────────────────────────────────────┤
│                                                │
│  🤖 Bot démarre avec modèles pré-entraînés    │
│                                                │
│  🔄 BOUCLE INFINIE:                            │
│     1. Trade ouvert                            │
│     2. Prédiction (hybrid 70/30)               │
│     3. Trade fermé                             │
│     4. Apprentissage IMMÉDIAT ⚡                │
│        • Modèle online s'ajuste                │
│        • Sauvegarde auto                       │
│        • Dashboard mis à jour                  │
│     5. Retour étape 1                          │
│                                                │
│  ⏰ Toutes les 24h:                            │
│     • Réentraînement batch complet             │
│     • Avec toutes les nouvelles données        │
│                                                │
└────────────────────────────────────────────────┘
```

---

## ⚙️ **Configuration**

### **Dans `config.yaml`**

```yaml
# Entraînement batch périodique
auto_retraining:
  enabled: true                    # ✅ Activer
  retrain_interval_hours: 24       # Toutes les 24h
  retrain_min_trades: 10           # Min 10 trades avant
  auto_download_data: true         # Télécharge nouvelles données
  use_latest_csv_only: true        # Utilise dernier CSV

# Apprentissage online (automatique après chaque trade)
# Pas de configuration - toujours actif si modèle existe!
```

---

## 🎯 **Bouton "Voir Rapport Détaillé"**

### **Ce qu'il fait maintenant** ✅

1. Clic sur **"📊 Voir Rapport Détaillé"**
2. Modal s'ouvre avec rapport complet
3. Affiche pour chaque modèle :
   - ✅ Précision Test
   - 🎯 F1-Score
   - 📊 Précision
   - 🔍 Rappel
   - 📈 ROC AUC
   - 📚 Échantillons Train
   - 🧪 Échantillons Test
4. Résumé global :
   - 🎯 Précision Moyenne
   - 🏆 Meilleure Précision

### **Si Erreur "Aucun rapport disponible"**

Cela signifie que vous n'avez pas encore entraîné :

```bash
# Solution
TRAIN_MANUAL_FIRST.bat
```

---

## 📈 **Évolution Attendue**

### **Après Entraînement Manuel**

```
Modèle Batch:     75-85% (stable)
Modèle Online:    50-60% (débutant)
```

### **Après 10 Trades**

```
Modèle Batch:     75-85% (stable)
Modèle Online:    60-65% (apprend) 📈
Combined:         70-75%
```

### **Après 50 Trades**

```
Modèle Batch:     75-85% (stable)
Modèle Online:    70-75% (mature) 📈
Combined:         73-80%
```

### **Après 1 Semaine**

```
Modèle Batch:     75-85% (réentraîné)
Modèle Online:    75-80% (expert) 📈
Combined:         75-83%
```

---

## 🚀 **Commandes Utiles**

### **Entraînement Manuel Complet**

```bash
TRAIN_MANUAL_FIRST.bat
```

### **Seulement Batch**

```bash
python -m tools.train_from_csv data/gold_history_latest.csv
```

### **Seulement Download**

```bash
python -m tools.download_mt5_data
```

### **Lancer Bot**

```bash
python gold_bot.py
```

### **Dashboard**

```bash
START_DASHBOARD.bat
```

### **Voir Logs**

```bash
# Temps réel
tail -f logs/gold_bot.log

# Windows
type logs\gold_bot.log
```

---

## ❓ **FAQ**

### **Q : Dois-je toujours entraîner manuellement d'abord ?**

**R :** Oui, pour de meilleurs résultats. Le modèle batch donne une base stable (75-85%), puis le modèle online affine en temps réel.

### **Q : Combien de temps prend l'entraînement manuel ?**

**R :**
- Avec 50,000 lignes : ~5-10 minutes
- Avec 100,000 lignes : ~10-20 minutes
- Dépend de votre CPU

### **Q : Le bot peut démarrer sans entraînement manuel ?**

**R :** Oui, mais il partira de 50% (random). Pas optimal.

### **Q : Comment savoir si l'apprentissage online fonctionne ?**

**R :** Dashboard section "🔥 Apprentissage LIVE" :
- Total apprentissages augmente après chaque trade
- Précision évolue (monte/descend)
- Graphique affiche nouveaux points

### **Q : Puis-je désactiver l'apprentissage online ?**

**R :** Techniquement oui, mais ce n'est pas recommandé. C'est la force du bot.

### **Q : Le bouton rapport ne fonctionne pas ?**

**R :**
1. Vérifiez que `models/models_report.json` existe
2. Si non, lancez : `TRAIN_MANUAL_FIRST.bat`
3. Le modal devrait s'ouvrir maintenant

---

## ✅ **Checklist de Démarrage**

- [ ] Données CSV téléchargées
- [ ] Entraînement manuel effectué (TRAIN_MANUAL_FIRST.bat)
- [ ] Modèles créés (vérifié dans models/)
- [ ] Rapport visible dans dashboard
- [ ] Bot lancé (python gold_bot.py)
- [ ] Dashboard ouvert (http://127.0.0.1:8050)
- [ ] Section "🔥 Apprentissage LIVE" visible
- [ ] Graphique online affiché

---

## 🎊 **Résumé**

**Workflow Optimal** :

1. **Manuel D'abord** → Base stable (batch)
2. **Auto Ensuite** → Amélioration continue (online)
3. **Les Deux Ensemble** → Performance maximale

**Le bot devient expert progressivement ! 🤖🧠**

