# 🌐 Guide d'Utilisation du Dashboard Web

## 🚀 Démarrage Rapide

### Option 1 : Avec le Bot (Automatique)

Le dashboard se lance **automatiquement** quand vous démarrez le bot :

```powershell
START_BOT.bat
```

Le navigateur s'ouvre automatiquement sur **http://127.0.0.1:8050**

---

### Option 2 : Dashboard Seul (Mode Test)

Pour tester le dashboard sans lancer le bot complet :

```powershell
python web_dashboard.py
```

Puis ouvrir : **http://127.0.0.1:8050** dans votre navigateur

---

## 📊 Interface du Dashboard

### 🎯 Statistiques en Temps Réel

En haut de la page, 4 indicateurs principaux :

```
┌─────────────────────────────────────────────────┐
│  💰 Balance    📊 Profit Jour   📈 Win Rate    │
│  $10,025.50    +$25.50          65%            │
│                                                 │
│  🔄 Trades Jour                                │
│  8 / 15 max                                    │
└─────────────────────────────────────────────────┘
```

- **Balance** : Solde actuel du compte
- **Profit Jour** : Profit/perte de la journée (couleur verte/rouge)
- **Win Rate** : Pourcentage trades gagnants
- **Trades Jour** : Nombre de trades aujourd'hui

---

### 📈 Graphique de Performance

Graphique interactif montrant l'évolution de votre balance :

- **Axe X** : Temps (6 dernières heures)
- **Axe Y** : Balance en USD
- **Interaction** : Survolez pour voir les détails

---

### 📊 Positions Ouvertes

Tableau en temps réel de vos positions actives :

| Ticket | Direction | Lots | Prix Entrée | Prix Actuel | TP | SL | Profit |
|--------|-----------|------|-------------|-------------|----|----|--------|
| 123456 | BUY | 0.01 | 2650.50 | 2655.20 | 2680.50 | 2630.50 | **+$0.47** |

**Couleur du profit** :
- 🟢 **Vert** = Profit positif
- 🔴 **Rouge** = Profit négatif

---

### 📜 Historique des Trades

Les 10 derniers trades fermés, affichés sous forme de cards :

```
┌────────────────────────────────────┐
│ ✅ BUY 0.01 lots                  │
│ Prix: 2650.50 → 2680.50           │
│ Profit: +$3.00                    │
│ 2025-11-11 14:30:00               │
└────────────────────────────────────┘
```

**Indicateurs** :
- ✅ = Trade gagnant
- ❌ = Trade perdant
- **Bordure colorée** selon résultat

---

## ⚙️ Configuration

### Activer/Désactiver le Dashboard

Dans **config.yaml** :

```yaml
dashboard:
  enabled: true  # true = activé, false = désactivé
  port: 8050  # Port du serveur (8050 par défaut)
  host: "127.0.0.1"  # Accessible uniquement en local
  auto_open_browser: true  # Ouvrir navigateur automatiquement
```

---

### Changer le Port

Si le port 8050 est déjà utilisé, modifiez dans **config.yaml** :

```yaml
dashboard:
  port: 8051  # Ou 8052, 8053, etc.
```

Puis accédez à : **http://127.0.0.1:8051**

---

## 🔄 Rafraîchissement Automatique

Le dashboard se **met à jour automatiquement** toutes les **5 secondes**.

Vous n'avez pas besoin de rafraîchir la page !

---

## 🚨 Dépannage

### Le dashboard ne s'ouvre pas

**1. Vérifier que le bot tourne**

Le dashboard ne fonctionne que si le bot est lancé :
```powershell
START_BOT.bat
```

**2. Vérifier les dépendances**

```powershell
pip install dash plotly dash-bootstrap-components
```

**3. Tester manuellement**

```powershell
python web_dashboard.py
```

Si erreur, vérifier les logs affichés.

---

### Port déjà utilisé

**Erreur** : `Address already in use`

**Solution** : Changer le port dans config.yaml

```yaml
dashboard:
  port: 8051  # Essayez 8051, 8052, etc.
```

---

### Dashboard vide (pas de données)

**Cause** : Le bot vient de démarrer, pas encore de trades

**Solution** : Attendez que le bot ouvre des positions. Le dashboard affichera les données en temps réel.

---

### Le navigateur ne s'ouvre pas automatiquement

**Solution** : Ouvrir manuellement dans votre navigateur :

```
http://127.0.0.1:8050
```

Ou désactiver l'ouverture auto dans config.yaml :

```yaml
dashboard:
  auto_open_browser: false
```

---

## 🔒 Sécurité

### ⚠️ Dashboard Accessible Uniquement en Local

Par défaut, le dashboard n'est accessible que depuis **votre ordinateur** (`127.0.0.1`).

**Ne pas** modifier `host` pour exposer sur internet sans protection !

---

### 🌐 Accès depuis le Réseau Local (Avancé)

Si vous voulez accéder au dashboard depuis un autre appareil sur votre réseau local :

**config.yaml** :
```yaml
dashboard:
  host: "0.0.0.0"  # Accessible depuis réseau local
```

Puis accédez depuis autre appareil :
```
http://VOTRE_IP_LOCAL:8050
```

**⚠️ Attention** : Protégez votre réseau avec un firewall !

---

## 📱 Accès Mobile

### Sur le Même Réseau WiFi

1. **Activer** l'accès réseau (voir ci-dessus)
2. **Trouver** votre IP locale :
   ```powershell
   ipconfig
   ```
   Cherchez `IPv4 Address` (ex: 192.168.1.100)

3. **Accéder** depuis mobile :
   ```
   http://192.168.1.100:8050
   ```

---

## 💡 Astuces

### Garder le Dashboard Ouvert

Le dashboard fonctionne en continu tant que le bot tourne.

Laissez l'onglet ouvert pour surveiller en temps réel.

---

### Plusieurs Écrans

Ouvrez le dashboard sur un **second écran** pour monitorer pendant que vous travaillez.

---

### Rafraîchissement Manuel

Si besoin, appuyez sur **F5** pour rafraîchir manuellement.

---

## 🎨 Personnalisation (Avancé)

Le fichier **web_dashboard.py** peut être modifié pour :

- Changer les couleurs
- Ajouter d'autres graphiques
- Modifier le layout
- Ajouter des statistiques personnalisées

**Exemple** : Modifier le titre dans `web_dashboard.py` :

```python
html.H1("🤖 MON Bot Trading - Dashboard", ...)
```

---

## 📊 Comparaison Dashboard vs Telegram

| Fonctionnalité | Dashboard Web | Telegram |
|----------------|---------------|----------|
| **Graphiques** | ✅ Oui | ❌ Non |
| **Temps Réel** | ✅ 5 sec | ✅ Instantané |
| **Mobilité** | ⚠️ Réseau local | ✅ Partout |
| **Historique** | ✅ Visuel | ✅ Messages |
| **Positions** | ✅ Tableau | ⚠️ Texte |

**Recommandation** : Utilisez **les deux** pour une expérience optimale !

---

## 🔗 Ressources

- **Dashboard** : http://127.0.0.1:8050
- **Documentation Dash** : https://dash.plotly.com/
- **Plotly Graphiques** : https://plotly.com/python/

---

## ✅ Checklist de Vérification

Avant de signaler un problème :

- [ ] Le bot est-il lancé ? (`START_BOT.bat`)
- [ ] `enabled: true` dans config.yaml ?
- [ ] Dépendances installées ? (`pip install dash plotly`)
- [ ] Port 8050 libre ?
- [ ] Firewall bloque-t-il le port ?
- [ ] URL correcte ? (http://127.0.0.1:8050)

---

**🎉 Profitez de votre Dashboard en Temps Réel !**

*Surveillez vos trades comme un pro* 📈💼
