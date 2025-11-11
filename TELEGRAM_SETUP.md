# 📱 Guide d'Activation des Notifications Telegram

Recevez des alertes en temps réel sur votre téléphone à chaque trade !

## 🚀 Configuration Express (5 minutes)

### Étape 1 : Créer un Bot Telegram

1. **Ouvrir Telegram** sur votre téléphone ou PC
2. **Rechercher** `@BotFather` dans la barre de recherche
3. **Démarrer** une conversation avec BotFather
4. **Envoyer** la commande : `/newbot`
5. **Choisir** un nom pour votre bot (ex: "Mon Bot Trading Gold")
6. **Choisir** un username (doit finir par `bot`, ex: `mon_gold_bot`)
7. **Copier** le **token** que BotFather vous donne

**Exemple de token :**
```
123456789:ABCdefGHIjklMNOpqrsTUVwxyz-123456
```

---

### Étape 2 : Obtenir votre Chat ID

#### Méthode 1 : Automatique (Recommandée)

1. **Rechercher** votre bot dans Telegram (le username choisi précédemment)
2. **Démarrer** une conversation avec votre bot
3. **Envoyer** n'importe quel message (ex: "Hello")
4. **Ouvrir** ce lien dans votre navigateur (remplacez `<TOKEN>` par votre token) :
   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```
5. **Chercher** `"chat":{"id":123456789}` dans la réponse
6. **Copier** le numéro qui suit `"id":` (c'est votre chat ID)

**Exemple de réponse :**
```json
{
  "ok": true,
  "result": [
    {
      "update_id": 123456789,
      "message": {
        "message_id": 1,
        "from": {...},
        "chat": {
          "id": 987654321,  ← VOTRE CHAT ID
          "first_name": "Votre Nom",
          "type": "private"
        },
        "date": 1234567890,
        "text": "Hello"
      }
    }
  ]
}
```

#### Méthode 2 : Avec un Bot Helper

1. **Rechercher** `@userinfobot` dans Telegram
2. **Démarrer** une conversation
3. Le bot vous donnera automatiquement votre Chat ID

---

### Étape 3 : Configurer le Bot

Ouvrir le fichier **`config.yaml`** et modifier ces lignes :

```yaml
notifications:
  enabled: true  # ← Mettre true
  telegram_bot_token: "123456789:ABCdefGHIjklMNOpqrsTUVwxyz-123456"  # ← Votre token
  telegram_chat_id: "987654321"  # ← Votre chat ID

  # Types de notifications
  notify_trades_opened: true     # ✅ Alertes ouverture trade
  notify_trades_closed: true     # ✅ Alertes fermeture trade
  notify_daily_summary: true     # ✅ Résumé journalier
  notify_bot_start: true         # ✅ Notification démarrage
  notify_bot_stop: true          # ✅ Notification arrêt
  notify_errors: true            # ✅ Alertes erreurs
```

---

### Étape 4 : Tester la Configuration

1. **Lancer** le bot :
   ```powershell
   START_BOT.bat
   ```

2. **Vérifier** que vous recevez le message de démarrage sur Telegram :
   ```
   🤖 BOT DÉMARRÉ 🤖

   💼 Profil: micro
   💰 Balance: 9999.0 USD
   📊 Symbole: XAUUSD
   ...
   ```

3. **Si ça fonctionne** → ✅ Configuration réussie !
4. **Si erreur** → Vérifier le token et chat ID

---

## 📬 Types de Notifications

### 🟢 Ouverture de Trade
```
🟢 TRADE OUVERT 🟢

📊 Symbole: XAUUSD
📈 Direction: BUY
💰 Lots: 0.01
💵 Prix Entrée: 2650.50

🎯 Take Profit: 2680.50
🛡️ Stop Loss: 2630.50
📊 Ratio R:R: 1.5

🤖 Confiance ML: 67.5%

⏰ Heure: 2025-11-11 14:30:00
```

### ✅ Fermeture de Trade (Gagnant)
```
✅ TRADE FERMÉ ✅

📊 Symbole: XAUUSD
📈 Direction: BUY
💰 Lots: 0.01

💵 Prix Entrée: 2650.50
💵 Prix Sortie: 2680.50

✅ Profit: +3.00 USD
📊 Pips: +30.0

⏰ Durée: 01:45:30
⏰ Heure: 2025-11-11 16:15:30
```

### 📊 Résumé Journalier (23:59)
```
📊 RÉSUMÉ JOURNALIER 📊

📈 Profit Total: +15.50 USD
📈 Win Rate: 65.0%

✅ Trades Gagnants: 7
❌ Trades Perdants: 3
📊 Total Trades: 10

💰 Balance: 10015.50 USD
📊 ROI Jour: 1.55%

⏰ Date: 2025-11-11
```

---

## 🔧 Personnalisation

### Désactiver Certaines Notifications

Dans `config.yaml`, mettre `false` pour les notifications non souhaitées :

```yaml
notifications:
  enabled: true
  telegram_bot_token: "votre_token"
  telegram_chat_id: "votre_chat_id"

  notify_trades_opened: true      # Garder
  notify_trades_closed: true      # Garder
  notify_daily_summary: false     # ← Désactiver résumé quotidien
  notify_bot_start: false         # ← Désactiver notification démarrage
  notify_bot_stop: false          # ← Désactiver notification arrêt
  notify_errors: true             # Garder pour les erreurs importantes
```

---

## 🚨 Dépannage

### Erreur "Impossible de se connecter à Telegram"

**Problème :** Token invalide

**Solution :**
- Vérifier que le token est correct (copier-coller depuis BotFather)
- Vérifier qu'il n'y a pas d'espaces avant/après le token
- Format attendu : `123456789:ABCdefGHI...`

---

### Erreur "Unauthorized" ou "Chat not found"

**Problème :** Chat ID incorrect ou bot non démarré

**Solution :**
1. **Démarrer** une conversation avec le bot dans Telegram
2. **Envoyer** un message au bot
3. **Rafraîchir** le lien `getUpdates` pour obtenir le bon chat ID
4. **Vérifier** que le chat ID ne contient pas de guillemets dans `config.yaml`

---

### Pas de notifications reçues

**Vérifier :**
1. `enabled: true` dans `config.yaml`
2. Token et Chat ID corrects
3. Conversation démarrée avec le bot
4. Bot non bloqué dans Telegram
5. Redémarrer le bot après modification du config

---

## 🔒 Sécurité

### ⚠️ IMPORTANT

**Ne JAMAIS partager votre token Telegram !**

- ✅ Garder le token secret
- ✅ Ne pas commit le `config.yaml` sur GitHub avec le token
- ✅ Utiliser un fichier `.env` pour stocker les secrets (optionnel)

### Recommandations

1. **Créer un bot dédié** pour le trading (ne pas réutiliser un bot existant)
2. **Limiter l'accès** : Seul votre chat ID peut recevoir les notifications
3. **Surveillance** : Si token compromis, créer un nouveau bot via @BotFather

---

## 🎯 Exemple Complet

**config.yaml final :**

```yaml
# ... autres configurations ...

notifications:
  enabled: true
  telegram_bot_token: "123456789:ABCdefGHIjklMNOpqrsTUVwxyz-123456"
  telegram_chat_id: "987654321"

  notify_trades_opened: true
  notify_trades_closed: true
  notify_daily_summary: true
  notify_bot_start: true
  notify_bot_stop: true
  notify_errors: true
```

---

## ✅ Checklist de Configuration

- [ ] Bot créé via @BotFather
- [ ] Token copié
- [ ] Conversation démarrée avec le bot
- [ ] Message envoyé au bot
- [ ] Chat ID récupéré via `getUpdates`
- [ ] `config.yaml` modifié avec token et chat ID
- [ ] `enabled: true` activé
- [ ] Bot redémarré
- [ ] Message de démarrage reçu sur Telegram

---

## 📞 Support

Si vous rencontrez des problèmes :

1. **Vérifier** les logs du bot (`logs/gold_bot.log`)
2. **Tester** manuellement le bot avec curl :
   ```bash
   curl -X POST "https://api.telegram.org/bot<TOKEN>/sendMessage" \
        -d "chat_id=<CHAT_ID>" \
        -d "text=Test depuis curl"
   ```
3. **Consulter** la [documentation Telegram Bot API](https://core.telegram.org/bots/api)

---

**🎉 Félicitations ! Vous recevrez maintenant toutes vos alertes de trading en temps réel sur Telegram !**
