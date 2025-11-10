# 🚀 Guide de Déploiement Serveur - GOLD Trading Bot

## Vue d'Ensemble

Ce guide explique comment déployer le Bot de Trading GOLD sur un serveur VPS pour un trading 24/7 automatisé.

## 🎯 Avantages du Déploiement Serveur

- **Trading Continu** : Fonctionne 24h/24 sans interruption
- **Performance Stable** : Pas de contraintes PC personnel
- **Monitoring Automatique** : Alertes et redémarrage automatique
- **Sécurité Renforcée** : Environnement isolé et contrôlé
- **Coûts Optimisés** : Solutions abordables à partir de 4€/mois

## 💰 Choix du VPS

### Recommandations par Budget

| Budget | Fournisseur | CPU/RAM | Usage Recommandé |
|--------|-------------|---------|------------------|
| **4-8€** | Contabo | 4CPU/8GB | Petits comptes, scalping |
| **6-12€** | Vultr | 1CPU/1GB | Comptes micro, débutants |
| **8-15€** | Hostinger | 1CPU/2GB | Comptes small, intermédiaires |
| **12-25€** | DigitalOcean | 1-2CPU/1-2GB | Comptes medium, fiables |

### Critères de Choix

- **Uptime** : Minimum 99.9%
- **Localisation** : Proche de vos brokers MT5
- **Support** : Bon support technique
- **Backup** : Sauvegarde automatique incluse

## 🖥️ Systèmes d'Exploitation

### Windows VPS (Recommandé pour Débutants)

**Avantages :**
- MT5 natif (pas de Wine)
- Installation simple
- Interface familière

**Installation :**
```powershell
# 1. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 2. Installer Python et dépendances
pip install -r requirements.txt

# 3. Installer MT5 manuellement
# Télécharger depuis https://www.metatrader5.com
# Configurer avec vos credentials broker

# 4. Configurer le bot
notepad config.yaml  # Éditer la configuration

# 5. Lancer le bot
python gold_bot.py
```

### Linux VPS (Avancé)

**Avantages :**
- Plus stable et sécurisé
- Coûts souvent plus bas
- Meilleure gestion des ressources

**Installation Automatisée :**
```bash
# 1. Préparation du serveur
sudo apt update && sudo apt upgrade -y

# 2. Cloner le projet
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot

# 3. Lancer l'installation automatisée
sudo ./install_server.sh

# 4. Suivre les instructions affichées
# (Installation MT5 manuelle requise)
```

## ⚙️ Configuration Serveur

### Fichier config.yaml

```yaml
# Configuration serveur
mt5:
  login: 12345678        # Votre numéro de compte MT5
  password: "motdepasse" # Mot de passe du compte
  server: "Broker-Server" # Serveur de votre broker

trading:
  mode: "demo"           # "demo" pour test, "real" pour trading réel
  capital_profile: "micro" # Profil selon votre capital

# Monitoring serveur (optionnel)
server_monitoring:
  enabled: true
  check_interval_minutes: 5
  auto_restart_on_failure: true
  email_alerts: "votre@email.com"
```

### Variables d'Environnement

```bash
# Pour Linux
export MT5_LOGIN=12345678
export MT5_PASSWORD="motdepasse"
export MT5_SERVER="Broker-Server"
export BOT_MODE="demo"
```

## 🔧 Scripts de Déploiement

### Installation Automatisée (Linux)

Le script `install_server.sh` configure automatiquement :

- **Dépendances système** : Python, Wine, outils système
- **Environnement virtuel** : Isolation des dépendances
- **Services système** : Démarrage automatique avec systemd
- **Monitoring** : Surveillance et redémarrage automatique
- **Sécurité** : Firewall, utilisateurs dédiés
- **Sauvegarde** : Backup automatique des modèles

### Services Systemd

**Bot principal :** `gold-bot.service`
```ini
[Unit]
Description=Bot de Trading GOLD
After=network.target

[Service]
Type=simple
User=trading
WorkingDirectory=/home/trading/GOLD_TradingBot
ExecStart=/home/trading/GOLD_TradingBot/trading_env/bin/python gold_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Monitoring :** `gold-monitor.service`
```ini
[Unit]
Description=Monitoring Bot GOLD
After=gold-bot.service

[Service]
Type=simple
User=trading
WorkingDirectory=/home/trading/GOLD_TradingBot
ExecStart=/home/trading/GOLD_TradingBot/trading_env/bin/python server_monitor.py
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
```

## 📊 Monitoring et Maintenance

### Métriques Surveillées

- **État du bot** : Processus actif/inactif
- **CPU/RAM** : Utilisation des ressources
- **Connexion MT5** : État de la connexion
- **Trades actifs** : Positions ouvertes
- **Erreurs** : Logs d'erreur

### Alertes Automatiques

**Types d'alertes :**
- Bot arrêté inopinément
- Erreur de connexion MT5
- Utilisation CPU/RAM excessive
- Échec de redémarrage automatique

**Configuration email :**
```python
# Dans server_monitor.py
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "alerts@votre-domaine.com",
    "receiver_email": "votre-telephone@votre-operateur.com"
}
```

### Commandes de Gestion

**Linux (systemd) :**
```bash
# État des services
sudo systemctl status gold-bot
sudo systemctl status gold-monitor

# Gestion du bot
sudo systemctl start gold-bot
sudo systemctl stop gold-bot
sudo systemctl restart gold-bot

# Logs en temps réel
sudo journalctl -u gold-bot -f
sudo journalctl -u gold-monitor -f

# Logs des derniers jours
sudo journalctl -u gold-bot --since "2 days ago"
```

**Windows (Task Scheduler) :**
- Créer une tâche pour redémarrage automatique
- Programmer des vérifications périodiques
- Configurer des alertes par email

## 🔒 Sécurité Serveur

### Bonnes Pratiques

**Accès SSH :**
```bash
# Désactiver l'authentification par mot de passe
sudo sed -i 's/#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
sudo systemctl restart sshd

# Utiliser des clés SSH
ssh-keygen -t rsa -b 4096
ssh-copy-id user@vps-ip
```

**Firewall :**
```bash
# UFW (Ubuntu)
sudo ufw allow ssh
sudo ufw allow 22
sudo ufw --force enable

# Vérification
sudo ufw status
```

**Utilisateur dédié :**
```bash
# Créer utilisateur non-root
sudo useradd -m -s /bin/bash trading
sudo usermod -aG sudo trading

# Permissions limitées
sudo chown -R trading:trading /home/trading/GOLD_TradingBot
sudo chmod 700 /home/trading/.ssh
```

### Chiffrement des Données

- **Credentials MT5** : Stockés dans config.yaml (protéger le fichier)
- **Modèles ML** : Sauvegardés automatiquement
- **Logs** : Contiennent des informations sensibles

## 📈 Migration et Tests

### Étapes de Migration

1. **Test Local** : Valider le fonctionnement en local
2. **Choix VPS** : Sélectionner selon budget et besoins
3. **Déploiement** : Utiliser les scripts automatisés
4. **Configuration MT5** : Installer et configurer sur serveur
5. **Test Démo** : Validation complète en mode démo
6. **Passage Prod** : Migration progressive vers trading réel

### Tests de Validation

**Tests Automatisés :**
```bash
# Test de connexion MT5
python -c "import MetaTrader5 as mt5; print('MT5 OK' if mt5.initialize() else 'MT5 ERROR')"

# Test des modèles
python -c "from advanced_ml_model import AdvancedMLModel; m = AdvancedMLModel(); print('Models OK')"

# Test du bot (mode test)
python gold_bot.py --test-only
```

**Points de Contrôle :**
- ✅ Connexion MT5 établie
- ✅ Modèles ML chargés
- ✅ Données historiques accessibles
- ✅ Trading en mode démo fonctionnel
- ✅ Monitoring opérationnel

## 🚨 Dépannage Serveur

### Problèmes Courants

**MT5 ne se connecte pas :**
```bash
# Vérifier les logs
sudo journalctl -u gold-bot -n 50

# Test manuel
python -c "
import MetaTrader5 as mt5
mt5.initialize()
mt5.login(login=12345678, password='password', server='broker')
print('Connected' if mt5.account_info() else 'Failed')
"
```

**Bot crash répété :**
- Vérifier la RAM disponible
- Contrôler les logs d'erreur
- Tester avec un dataset plus petit
- Vérifier la configuration MT5

**Performance lente :**
- Monitorer CPU/RAM avec `htop`
- Optimiser la configuration
- Considérer un VPS plus puissant

### Logs et Diagnostics

**Emplacements des logs :**
```
/var/log/journal/          # Systemd logs (Linux)
/home/trading/GOLD_TradingBot/logs/  # Logs applicatifs
C:\GOLD_TradingBot\logs\   # Windows
```

**Commandes de diagnostic :**
```bash
# Ressources système
htop
df -h
free -h

# Processus bot
ps aux | grep python
pgrep -f gold_bot.py

# Réseau
ping -c 4 8.8.8.8
traceroute broker-server.com
```

## 💾 Sauvegarde et Récupération

### Stratégie de Sauvegarde

**Éléments critiques :**
- Modèles ML entraînés (`models/`)
- Configuration (`config.yaml`)
- Données historiques (`data/`)
- Logs de trading (`logs/`)

**Sauvegarde automatique :**
```bash
# Script de backup (Linux)
#!/bin/bash
BACKUP_DIR="/home/trading/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Backup des éléments critiques
tar -czf $BACKUP_DIR/backup_$DATE.tar.gz \
    -C /home/trading/GOLD_TradingBot \
    models/ \
    config.yaml \
    data/ \
    logs/

# Nettoyer les anciens backups (garder 7 jours)
find $BACKUP_DIR -name "backup_*.tar.gz" -mtime +7 -delete
```

### Plan de Récupération

**Scénario de crash :**
1. Redémarrage automatique (via systemd/Task Scheduler)
2. Vérification des backups
3. Restauration si nécessaire
4. Test de fonctionnement

**Scénario de corruption :**
1. Arrêter le bot
2. Restaurer depuis backup
3. Vérifier l'intégrité
4. Redémarrer

## 📊 Optimisation Performance

### Configuration Recommandée

**Par profil de trading :**

| Profil | CPU | RAM | Stockage | Réseau |
|--------|-----|-----|----------|--------|
| Micro/Small | 1 CPU | 1-2GB | 20GB | 10Mbps |
| Medium | 2 CPU | 4GB | 40GB | 25Mbps |
| Scalping | 4 CPU | 8GB | 80GB | 50Mbps |
| Multi-compte | 8+ CPU | 16GB+ | 200GB+ | 100Mbps+ |

### Optimisations Logicielle

**Configuration Python :**
```bash
# Variables d'environnement pour performance
export PYTHONOPTIMIZE=1
export PYTHONDONTWRITEBYTECODE=1
```

**MT5 Optimisations :**
- Timeout de connexion optimisé
- Gestion des erreurs améliorée
- Cache des données historiques

## 🔄 Mises à Jour et Maintenance

### Mise à Jour du Bot

```bash
# Sur le serveur
cd /home/trading/GOLD_TradingBot
git pull origin main
pip install -r requirements.txt --upgrade

# Redémarrage des services
sudo systemctl restart gold-bot
sudo systemctl restart gold-monitor
```

### Maintenance Préventive

**Tâches hebdomadaires :**
- Vérification des logs
- Test des backups
- Mise à jour sécurité
- Monitoring des performances

**Tâches mensuelles :**
- Réentraînement des modèles
- Optimisation de la configuration
- Nettoyage des anciens logs
- Test de récupération

## 📞 Support et Ressources

### Ressources Disponibles

- **Documentation complète** : [README.md](../README.md)
- **Scripts de déploiement** : `install_server.sh`, `deploy_server.sh`
- **Monitoring** : `server_monitor.py`
- **Services système** : `gold-bot.service`, `gold-monitor.service`

### Support Communauté

- **GitHub Issues** : Signaler les bugs
- **Discussions** : Questions générales
- **Wiki** : Guides avancés

### Services Professionnels

Pour un déploiement personnalisé ou support avancé, contacter l'équipe de développement.

---

*Guide mis à jour le : Novembre 2025*
*Développé avec ❤️ par @mtanatinnyonja*