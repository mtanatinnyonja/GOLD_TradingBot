# Synchronisation de l'historique MT5

Ce document explique comment fonctionne la synchronisation MT5 et comment l'automatiser.

## But

- Récupérer l'historique des deals depuis MetaTrader 5 et le persister localement dans `logs/trades_history.json`.
- Déduplication par `mt5_id` (ou empreinte time+symbol+price) pour éviter les doublons.
- Fournir un outil CLI autonome et l'intégrer au démarrage du bot.

## Outils

- CLI ajouté: `tools/sync_mt5_history.py`
- Script de démarrage: `START_BOT.bat` exécute automatiquement le CLI au lancement (sauf si variable d'environnement `SKIP_MT5_SYNC` définie).

## Commandes utiles

Exécution manuelle (venv recommandé):

```powershell
# depuis le répertoire du projet
.\goldenv\Scripts\python.exe tools\sync_mt5_history.py --days 180 --verbose
```

Exécution sans le venv (si Python global configuré):

```powershell
python tools\sync_mt5_history.py --days 180 --verbose
```

## Intégration au démarrage

`START_BOT.bat` lance la synchronisation au démarrage automatiquement. Pour l'empêcher (par exemple pour debug), définissez la variable d'environnement `SKIP_MT5_SYNC`:

```powershell
# Powershell: temporairement
$env:SKIP_MT5_SYNC = '1'
.\START_BOT.bat
```

## Planification (Scheduled Task) — exemple PowerShell

Vous pouvez exécuter la synchronisation périodiquement via une tâche planifiée Windows. Exemple pour exécuter tous les jours à 03:00 (modifiez `User` et `Password` selon votre contexte) :

```powershell
$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -Command \"& 'C:\GOLD_TradingBot\goldenv\Scripts\python.exe' 'C:\GOLD_TradingBot\tools\sync_mt5_history.py' --days 180 --verbose\""
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName 'GoldBot_Sync_MT5' -Description 'Synchronise MT5 deals vers logs/trades_history.json' -User 'SYSTEM'
```

Remarque: adaptez le chemin vers `python.exe` si votre environnement virtuel est ailleurs.

## Dépannage

- Si la synchronisation retourne une erreur de connexion, assurez-vous que MetaTrader 5 est ouvert et connecté au bon compte.
- Ouvrez Market Watch dans MT5 et faites "Show All" pour rendre visibles tous les symboles.
- Si le fichier `logs/trades_history.json` est corrompu, renommez-le pour en recréer un propre.

## Diagnostics et fichiers générés

- Le CLI de synchronisation écrit désormais des dumps pour faciliter l'audit :
	- `logs/mt5_deals_raw_YYYYMMDD_HHMMSS.json` — dump brut des deals récupérés à chaque exécution (timestamped).
	- `logs/mt5_symbol_list_YYYYMMDD_HHMMSS.json` — liste des symboles disponibles au moment de la sélection.
	- `logs/mt5_selected_symbol.txt` — historique append-only du symbole effectivement sélectionné par le connecteur.

Ces fichiers aident à diagnostiquer des cas où le broker expose des symboles inattendus (ex: `XAUAUDm` vs `XAUUSD`).

--
Si vous voulez automatiser la suppression ancienne des dumps, je peux ajouter une option `--prune` au CLI ou un script de maintenance.

## Suivi

Les logs console et `logs/gold_bot.log` contiendront des messages sur l'opération de synchronisation.

---

Si vous voulez, je peux créer automatiquement la tâche planifiée depuis un script Powershell dédié, ou ajouter une option pour forcer `force_symbol` depuis la CLI.
