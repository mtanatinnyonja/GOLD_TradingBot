# 🧹 Scripts de Nettoyage Automatique

Ces scripts permettent de nettoyer automatiquement les fichiers temporaires du bot de trading GOLD.

## 📁 Fichiers créés

- **`CLEANUP.bat`** : Script batch simple pour Windows
- **`CLEANUP.ps1`** : Script PowerShell avancé avec options

## 🗑️ Ce qui est nettoyé

### Logs (`logs/`)
- ❌ Logs d'entraînement (`train_*.log`)
- ❌ Anciens fichiers MT5 (garde les 5 plus récents)
- ❌ Anciens backups `trades_history.json.bak.*` (garde les 3 plus récents)

### Modèles (`models/`)
- ❌ Anciens caches de features (garde les 3 plus récents)
- ❌ Anciennes métriques (garde les 5 plus récentes)

### Données (`data/`)
- ❌ Anciens fichiers `gold_history_*.csv` (sauf `gold_history_latest.csv`)

## ✅ Ce qui est conservé

- ✅ Modèles principaux (`*_latest.pkl`)
- ✅ Scalers principaux (`scaler_*_latest.pkl`)
- ✅ Logs essentiels (`gold_bot.log`, `trade_stats.log`, etc.)
- ✅ Fichiers de configuration
- ✅ Données actuelles (`gold_history_latest.csv`)

## 🚀 Utilisation

### Nettoyage manuel

```bash
# Avec le script batch (simple)
CLEANUP.bat

# Avec PowerShell (avec options)
.\CLEANUP.ps1                    # Mode interactif
.\CLEANUP.ps1 -Force            # Suppression sans confirmation
.\CLEANUP.ps1 -DryRun           # Mode test (simule seulement)
```

### 🔄 Automatisation hebdomadaire

#### Méthode 1: Planificateur de tâches Windows

1. **Ouvrir le Planificateur de tâches** :
   - Rechercher "Planificateur de tâches" dans Windows
   - Ou exécuter `taskschd.msc`

2. **Créer une nouvelle tâche** :
   - Clic droit → "Créer une tâche..."
   - **Nom** : `Nettoyage Bot Trading`
   - **Description** : Nettoyage hebdomadaire des fichiers temporaires

3. **Onglet "Déclencheurs"** :
   - Nouveau → "Hebdomadairement"
   - Commencer le : [Date d'aujourd'hui]
   - Récurrence : 1 semaine
   - Jours : Lundi (ou jour de votre choix)
   - Heure : 02:00 (nuit profonde)

4. **Onglet "Actions"** :
   - Nouveau → "Démarrer un programme"
   - **Programme/script** : `C:\GOLD_TradingBot\CLEANUP.bat`
   - **Démarrer dans** : `C:\GOLD_TradingBot`

5. **Onglet "Conditions"** :
   - Décochez "Ne démarrer la tâche que si l'ordinateur est alimenté en secteur"
   - Cochez "Démarrer seulement si la connexion réseau suivante est disponible : Toutes"

6. **Onglet "Paramètres"** :
   - Cochez "Exécuter la tâche dès que possible après un démarrage planifié manqué"
   - Cochez "Si la tâche échoue, redémarrer toutes les"

#### Méthode 2: Script PowerShell planifié

```powershell
# Créer une tâche planifiée avec PowerShell
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File C:\GOLD_TradingBot\CLEANUP.ps1 -Force" -WorkingDirectory "C:\GOLD_TradingBot"
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Monday -At 2am
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName "Nettoyage Bot Trading" -Action $action -Trigger $trigger -Settings $settings -Description "Nettoyage hebdomadaire des fichiers temporaires du bot de trading"
```

## ⚙️ Personnalisation

### Modifier les seuils de conservation

Dans `CLEANUP.ps1`, modifiez ces variables :

```powershell
# Nombre de fichiers MT5 à conserver
$mt5FilesToKeep = 5

# Nombre de backups trades_history à conserver
$backupFilesToKeep = 3

# Nombre de caches de features à conserver
$featureCachesToKeep = 3

# Nombre de métriques à conserver
$metricsToKeep = 5
```

### Ajouter des dossiers à nettoyer

Ajoutez dans la section correspondante :

```powershell
# Exemple : Nettoyer un dossier personnalisé
$customFiles = Get-ChildItem "mon_dossier/*.tmp" -ErrorAction SilentlyContinue
# ... logique de suppression
```

## 📊 Avantages

- **Espace disque optimisé** : Supprime les fichiers temporaires accumulés
- **Performance améliorée** : Moins de fichiers à scanner lors des opérations
- **Maintenance automatique** : Pas besoin d'intervention manuelle
- **Historique préservé** : Garde les fichiers récents importants

## 🔍 Logs de nettoyage

Les scripts affichent ce qui est supprimé. Pour garder une trace :

```bash
# Rediriger la sortie vers un fichier log
CLEANUP.bat > logs\cleanup_%date:~-4,4%%date:~-10,2%%date:~-7,2%.log 2>&1
```

## ⚠️ Sécurité

- **Sauvegarde recommandée** : Avant le premier nettoyage automatique
- **Test préalable** : Utilisez `-DryRun` pour voir ce qui serait supprimé
- **Vérification** : Vérifiez que les fichiers importants sont bien conservés

---

**💡 Conseil** : Lancez `CLEANUP.bat` manuellement la première fois pour voir ce qui est nettoyé !