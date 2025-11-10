# 🤖 Gestionnaire de Modèles

## Vue d'ensemble
Le dossier `models/` peut rapidement devenir encombré avec de nombreux fichiers de modèles sauvegardés. Ce gestionnaire vous aide à analyser, organiser et nettoyer vos modèles ML.

## Fichiers présents
- `model_advanced_*.pkl` : Modèles ML entraînés
- `scaler_advanced_*.pkl` : Normaliseurs associés
- `metrics_advanced_*.txt` : Métriques de performance
- `features_advanced.txt` : Liste des features utilisées
- `models_report.json` : Rapport d'analyse (généré automatiquement)

## Utilisation

### Analyse des modèles
```bash
python models_manager.py
```

### Nettoyage automatique (recommandé)
Le script propose plusieurs options :
1. **Nettoyage automatique** : Supprime doublons + modèles <40% accuracy + garde 3 plus récents
2. **Garder N meilleurs** : Conserve seulement les meilleurs modèles
3. **Garder meilleurs + récents** : Mix des deux stratégies
4. **Analyse seulement** : Pas de suppression
5. **Garder dernier** : Supprime tout sauf le plus récent

## État actuel après nettoyage
- ✅ **2 modèles gardés** : 20251110_222823 (46.4% acc) et 20251110_211143 (43.6% acc)
- ✅ **1 doublon supprimé** : Modèle identique éliminé
- ✅ **1 modèle faible supprimé** : 37.4% accuracy éliminé
- ✅ **Liens latest mis à jour** : Pointent vers le meilleur modèle

## Stratégie de nettoyage
- **Doublons** : Modèles avec métriques identiques (garde le plus récent)
- **Sous-performance** : Modèles <40% accuracy sur test
- **Ancienneté** : Garde seulement les 3 plus récents parmi les valides

## Avantages
- 📦 **Espace disque** : Réduction significative de l'occupation
- 🚀 **Performance** : Moins de modèles = chargement plus rapide
- 📊 **Clarté** : Dossier organisé et compréhensible
- 🎯 **Qualité** : Seulement les meilleurs modèles conservés

## Ensemble Learning
Vos modèles sont automatiquement combinés en ensemble pour améliorer la précision des prédictions de trading.