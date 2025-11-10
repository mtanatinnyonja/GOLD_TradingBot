# 📊 Gestionnaire de Données

## Vue d'ensemble
Le dossier `data/` contient toutes les données historiques utilisées pour l'entraînement et les tests du bot de trading GOLD. Avec le temps, ce dossier peut devenir très volumineux, c'est pourquoi un système de gestion automatique a été mis en place.

## Structure du dossier

```
data/
├── 📁 archive/          # Fichiers anciens archivés
├── 📄 *.csv            # Fichiers de données actifs
└── 📄 README.md        # Cette documentation
```

## Fichiers de données

### Format des fichiers
- **Nom** : `gold_history_YYYYMMDD_HHMMSS.csv` ou `gold_history_auto_YYYYMMDD_HHMMSS.csv`
- **Contenu** : Données OHLCV (Open, High, Low, Close, Volume) + timestamp
- **Taille typique** : 2-4 MB par fichier (50,000 lignes)

### Types de fichiers
- `gold_history_*.csv` : Données téléchargées manuellement
- `gold_history_auto_*.csv` : Données téléchargées automatiquement par le bot

## Gestion automatique

### Script de gestion
Utilisez `python data_manager.py` pour analyser et nettoyer le dossier data/

### Stratégies de nettoyage

#### 1. Nettoyage automatique (recommandé)
- Garde 5 fichiers les plus récents
- Garde fichiers < 30 jours
- Limite totale : 200 MB
- Supprime automatiquement les fichiers dépassant ces limites

#### 2. Archivage
- Déplace les fichiers > 90 jours dans `data/archive/`
- Préserve les données tout en libérant de l'espace
- Les fichiers archivés peuvent être restaurés si nécessaire

#### 3. Conservation minimale
- Garde seulement 5 fichiers les plus récents
- Utile pour les environnements avec peu d'espace disque

## Statistiques actuelles

### État après nettoyage :
- **Fichiers actifs** : 3 fichiers (~6 MB)
- **Fichiers archivés** : 11 fichiers (~33 MB)
- **Total préservé** : 44 fichiers de données organisés

### Données représentées :
- **Lignes totales** : 572,040 points de données
- **Plage temporelle** : 2017-2025 (8 ans d'historique)
- **Résolution** : Données minute par minute

## Utilisation

### Analyse des données
```bash
python data_manager.py
# Affiche un résumé complet de tous les fichiers
```

### Nettoyage automatique
```bash
python data_manager.py
# Choisir option 1 : Nettoyage automatique
```

### Archivage des anciens fichiers
```bash
python data_manager.py
# Choisir option 3 : Archiver fichiers > 90 jours
```

## Avantages du système

- 📦 **Espace optimisé** : Évite l'accumulation de données inutiles
- 🚀 **Performance** : Moins de fichiers = chargement plus rapide
- 📊 **Traçabilité** : Historique complet préservé dans archive/
- 🔄 **Automatisation** : Nettoyage programmé possible
- 💾 **Sécurité** : Données importantes jamais supprimées définitivement

## Recommandations

1. **Maintenance régulière** : Exécuter le nettoyage tous les mois
2. **Archivage fréquent** : Archiver les fichiers > 90 jours régulièrement
3. **Surveillance** : Vérifier la taille du dossier régulièrement
4. **Sauvegarde** : Sauvegarder le dossier archive/ sur un support externe

## Restauration

Les fichiers archivés peuvent être restaurés en les déplaçant manuellement depuis `data/archive/` vers `data/`.

---

**📅 Dernière mise à jour : Novembre 2025**
**📊 Gestionnaire : Automatique avec `data_manager.py`**