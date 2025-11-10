# 🚀 DÉMARRAGE DU BOT GOLD

## Point d'Entrée UNIQUE

**Double-cliquez sur ce fichier** :

```
GOLD_BOT.bat
```

**C'est tout !** 🎉

---

## Ce Qui Se Passe

1. ✅ Vérifie que Python est installé
2. ✅ Vérifie que vos modèles sont présents
3. ✅ Lance le bot automatiquement

**Vos modèles du 10/11/2024 14:39 sont chargés et utilisés !**

---

## Première Utilisation

### Si Vous N'avez Jamais Lancé le Bot

1. **Installer les dépendances** (une seule fois) :
   ```bash
   pip install -r requirements.txt
   ```

2. **Ouvrir MetaTrader 5** (compte démo)

3. **Double-cliquer** sur `GOLD_BOT.bat`

---

## Utilisation Quotidienne

```
1. Ouvrir MetaTrader 5 (démo)
2. Double-cliquer sur GOLD_BOT.bat
3. Le bot démarre !
```

**Pour arrêter** : Appuyez sur `Ctrl+C` dans la fenêtre du bot

---

## Structure Simple

```
GOLD_BOT.bat           ← POINT D'ENTRÉE UNIQUE (double-cliquez ici)
│
├─ gold_bot.py         ← Bot principal (chargé automatiquement)
│
├─ models/
│  └─ model_advanced_latest.pkl  ← Vos modèles (utilisés automatiquement)
│
└─ config.yaml         ← Configuration (modifiez le profil si besoin)
```

---

## Configuration Rapide

### Changer le Profil de Capital

Ouvrir `config.yaml` et modifier cette ligne :

```yaml
trading:
  capital_profile: "micro"  # micro, small, medium, large
```

**Profils** :
- `micro` : 10-100 USD (débutants, lot fixe 0.01)
- `small` : 100-500 USD
- `medium` : 500-2000 USD
- `large` : 2000+ USD

**Enregistrez et relancez le bot.**

---

## Vérifier Que Ça Marche

Au démarrage, vous devez voir :

```
========================================
  GOLD TRADING BOT
========================================

[OK] Tout est pret

Lancement du bot dans 2 secondes...

🤖 Chargement des modèles ML...
✅ Modèle ML chargé (model_advanced_latest.pkl)
🔌 Connexion à MetaTrader 5...
✅ Connecté | Solde: 10000.00 USD
✅ Bot prêt à trader !
```

---

## En Cas de Problème

### Erreur "Python non installé"

**Solution** : Installer Python 3.8+ depuis [python.org](https://python.org)

### Erreur "Aucun modèle trouvé"

**Solution** : Le bot propose d'entraîner automatiquement (choisir 1)

Ou manuellement :
```bash
python train_from_csv.py
```

### Erreur "Connexion MT5 échouée"

**Solution** :
1. Ouvrir MetaTrader 5
2. Se connecter à un compte démo
3. Vérifier que XAUUSD est dans Market Watch
4. Relancer le bot

---

## Fichiers Principaux

| Fichier | Rôle |
|---------|------|
| **GOLD_BOT.bat** | Point d'entrée UNIQUE ⭐ |
| gold_bot.py | Bot principal (lancé automatiquement) |
| config.yaml | Configuration |
| models/ | Vos modèles entraînés |
| logs/ | Logs de trading |

---

## Documentation Complète

Pour en savoir plus :

- **[QUICK_START.md](QUICK_START.md)** - Guide 5 minutes
- **[README_ADVANCED.md](README_ADVANCED.md)** - Guide technique complet
- **[VERSION_UNIQUE.md](VERSION_UNIQUE.md)** - Explication version unique

---

## Résumé Ultra-Simple

```
1. Double-cliquer sur GOLD_BOT.bat
2. Le bot démarre
3. Ctrl+C pour arrêter
```

**C'est vraiment tout !** 🚀

---

**Version** : 2.0 Unified
**Point d'Entrée** : GOLD_BOT.bat (UN SEUL fichier)
**Vos Modèles** : Utilisés automatiquement ✅

**Bon trading ! 📈🤖**
