# 🧹 Guide de Maintenance - Nettoyage Automatique

Ce guide explique comment utiliser les scripts de nettoyage automatique pour maintenir votre bot de trading GOLD en parfait état.

## 📋 Vue d'ensemble

Les scripts `CLEANUP.bat` et `CLEANUP.ps1` permettent de nettoyer automatiquement :
- **Logs d'entraînement** anciens
- **Caches de features** obsolètes
- **Métriques** dépassées
- **Fichiers MT5** temporaires
- **Archives** de backups

## 🚀 Utilisation Rapide

### Nettoyage Manuel Simple
```bash
# Double-cliquez sur CLEANUP.bat
# OU depuis terminal :
CLEANUP.bat
```

### Nettoyage Avancé (PowerShell)
```powershell
# Mode interactif (recommandé)
.\CLEANUP.ps1

# Suppression sans confirmation
.\CLEANUP.ps1 -Force

# Mode test (simule seulement)
.\CLEANUP.ps1 -DryRun
```

## 📊 Ce qui est nettoyé

### Logs (`logs/`)
- ❌ **Logs d'entraînement** : `train_*.log` (tous supprimés)
- ❌ **Fichiers MT5 anciens** : Garde les 5 plus récents
- ❌ **Backups trades_history** : Garde les 3 plus récents

### Modèles (`models/`)
- ❌ **Caches de features** : Garde les 3 plus récents
- ❌ **Métriques anciennes** : Garde les 5 plus récentes

### Données (`data/`)
- ❌ **Fichiers gold_history** : Supprime tout sauf `gold_history_latest.csv`

## ✅ Ce qui est préservé

- ✅ **Modèles principaux** : `*_latest.pkl`
- ✅ **Scalers actifs** : `scaler_*_latest.pkl`
- ✅ **Logs essentiels** : `gold_bot.log`, `trade_stats.log`
- ✅ **Données actuelles** : `gold_history_latest.csv`
- ✅ **Configuration** : Tous les fichiers de config

## 🔄 Automatisation Hebdomadaire

### Via Planificateur de tâches Windows

1. **Ouvrir le Planificateur** :
   - Rechercher "Planificateur de tâches"
   - Clic droit → "Créer une tâche..."

2. **Configuration générale** :
   - **Nom** : `Nettoyage Bot Trading`
   - **Description** : Nettoyage hebdomadaire automatique

3. **Déclencheurs** :
   - **Hebdomadairement**
   - **Récurrence** : 1 semaine
   - **Jour** : Lundi (ou votre choix)
   - **Heure** : 02:00 (nuit)

4. **Actions** :
   - **Programme/script** : `C:\GOLD_TradingBot\CLEANUP.bat`
   - **Démarrer dans** : `C:\GOLD_TradingBot`

5. **Conditions** :
   - ✅ Démarrer seulement si réseau disponible
   - ✅ Réveiller l'ordinateur pour exécuter

### Via PowerShell (alternative)

```powershell
# Créer la tâche planifiée automatiquement
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File C:\GOLD_TradingBot\CLEANUP.ps1 -Force" -WorkingDirectory "C:\GOLD_TradingBot"
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Monday -At 2am
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName "Nettoyage Bot Trading" -Action $action -Trigger $trigger -Settings $settings -Description "Nettoyage hebdomadaire des fichiers temporaires du bot de trading"
```

## 📈 Avantages du Nettoyage Régulier

### Performance
- **Démarrage plus rapide** : Moins de fichiers à scanner
- **Entraînement optimisé** : Caches frais et pertinents
- **Espace disque** : Récupération d'espace significative

### Maintenance
- **Stabilité** : Évite l'accumulation de fichiers obsolètes
- **Débogage facilité** : Logs pertinents plus faciles à trouver
- **Sauvegarde simplifiée** : Moins de fichiers à exclure

### Sécurité
- **Confidentialité** : Suppression des données sensibles anciennes
- **Organisation** : Structure de fichiers toujours propre
- **Monitoring** : Métriques actuelles et représentatives

## 📊 Exemple de Nettoyage

**Avant nettoyage :**
```
logs/
├── train_17867.log
├── train_18233.log
├── train_20097.log
├── mt5_deals_raw_20251112_182005.json
├── mt5_deals_raw_20251112_183916.json
├── mt5_deals_raw_20251112_185739.json
└── [15+ fichiers MT5...]

models/
├── features_cache_20251112_154945.npz
├── features_cache_20251112_155144.npz
├── features_cache_20251112_164256.npz
└── [10+ caches...]
```

**Après nettoyage :**
```
logs/
├── gold_bot.log              # ✅ Préservé
├── trade_stats.log           # ✅ Préservé
├── mt5_deals_raw_20251112_185739.json    # ✅ 5 plus récents gardés
└── [seulement 5 fichiers MT5]

models/
├── model_rf_latest.pkl       # ✅ Préservé
├── scaler_rf_latest.pkl      # ✅ Préservé
├── features_cache_20251112_200918.npz   # ✅ 3 plus récents gardés
└── [seulement 3 caches]
```

## ⚙️ Personnalisation

### Modifier les seuils de conservation

Éditez `CLEANUP.ps1` pour ajuster :

```powershell
# Nombre de fichiers à conserver
$mt5FilesToKeep = 5      # Fichiers MT5
$backupFilesToKeep = 3   # Backups trades_history
$featureCachesToKeep = 3 # Caches de features
$metricsToKeep = 5       # Métriques
```

### Ajouter des règles personnalisées

Dans `CLEANUP.ps1`, ajoutez vos propres règles :

```powershell
# Exemple : Nettoyer des fichiers spécifiques
$customFiles = Get-ChildItem "logs/custom_*.log" -ErrorAction SilentlyContinue
foreach ($file in $customFiles) {
    if (Confirm-Delete -FilePath $file.FullName -Description "Fichier personnalisé") {
        Remove-Item $file.FullName -Force
    }
}
```

## 🔍 Dépannage

### Le script ne s'exécute pas
```bash
# Vérifier les permissions
icacls CLEANUP.bat

# Exécuter en tant qu'administrateur
# Clic droit → "Exécuter en tant qu'administrateur"
```

### Erreur PowerShell
```powershell
# Autoriser l'exécution des scripts
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Puis réessayer
.\CLEANUP.ps1
```

### Tâche planifiée ne fonctionne pas
- Vérifier que le chemin est correct
- Tester manuellement d'abord
- Vérifier les logs du Planificateur de tâches

## 📋 Checklist de Maintenance

### Hebdomadaire
- [ ] Exécuter `CLEANUP.bat`
- [ ] Vérifier l'espace disque disponible
- [ ] Contrôler les logs d'erreur

### Mensuel
- [ ] Vérifier les performances du bot
- [ ] Réentraîner les modèles si nécessaire
- [ ] Mettre à jour les dépendances Python

### Trimestriel
- [ ] Audit de sécurité complet
- [ ] Backup complet du projet
- [ ] Test de récupération après sinistre

## 🎯 Recommandations

### Pour les débutants
- **Fréquence** : Nettoyage manuel mensuel
- **Mode** : Utiliser `CLEANUP.bat` (simple)
- **Vérification** : Toujours vérifier avant suppression

### Pour les utilisateurs avancés
- **Fréquence** : Nettoyage automatique hebdomadaire
- **Mode** : `CLEANUP.ps1 -Force` planifié
- **Monitoring** : Logs automatiques activés

### Pour les traders professionnels
- **Fréquence** : Quotidienne + hebdomadaire automatique
- **Sauvegarde** : Backup avant chaque nettoyage
- **Audit** : Vérification systématique des fichiers critiques

---

**💡 Conseil** : Programmez le nettoyage pour qu'il s'exécute automatiquement pendant les heures creuses, quand le bot ne trade pas !

---

*Documentation mise à jour le 12 novembre 2025*