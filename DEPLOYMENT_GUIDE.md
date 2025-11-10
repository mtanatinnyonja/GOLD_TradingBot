# Guide de Déploiement du Bot GOLD sur Serveur
# ==============================================

## 🚀 Options de Déploiement

### 1. VPS Linux avec Wine (Recommandé)
**Avantages:** Contrôle total, coût faible, MT5 parfaitement fonctionnel
**Coût:** 10-50€/mois
**Complexité:** Moyenne

#### Installation Automatisée Ubuntu:
```bash
# Installation complète MT5 + interface graphique
sudo ./install_mt5_ubuntu.sh

# Test de l'installation
./test_mt5_ubuntu.sh

# Déploiement du bot
sudo ./install_server.sh
```

#### Installation Manuelle:
```bash
# Sur Ubuntu/Debian
sudo apt update
sudo apt install wine wine64 python3 python3-pip python3-venv

# Interface graphique (obligatoire pour MT5)
sudo apt install ubuntu-desktop xrdp  # ou xfce4 pour plus léger

# Créer environnement virtuel
python3 -m venv trading_env
source trading_env/bin/activate

# Installer dépendances
pip install -r requirements.txt
```

#### Configuration MT5:
- Installer MT5 via Wine avec interface graphique
- Configurer le compte de trading
- Tester la connexion

**Guide détaillé :** `MT5_Ubuntu_Install.md`

### 2. Serveur Windows VPS/Dédié
**Avantages:** Compatibilité native MT5
**Coût:** 20-100€/mois
**Complexité:** Faible

#### Installation:
```powershell
# Installation simple sur Windows
pip install -r requirements.txt
# MT5 s'installe nativement
```

### 3. Services Cloud Spécialisés
**Avantages:** Prêt à l'emploi, maintenance faible
**Coût:** 50-200€/mois
**Complexité:** Faible

#### Plateformes recommandées:
- **Vultr/Windows VPS**
- **DigitalOcean/Windows Droplets**
- **AWS EC2 Windows**
- **Azure VM Windows**

### 4. Solutions Hybrides
**Avantages:** Performance optimale
**Coût:** Variable

#### Architecture recommandée:
- Bot sur serveur cloud
- MT5 sur VPS dédié
- Communication via API

## ⚙️ Configuration Requise

### Matériel Minimum:
- CPU: 2 cœurs
- RAM: 4GB
- Stockage: 20GB SSD
- Bande passante: 10Mbps stable

### Logiciel:
- Python 3.8+
- MT5 installé et configuré
- Wine (sur Linux)

## 🔧 Déploiement Automatisé

### Script de déploiement (deploy_server.sh):
```bash
#!/bin/bash
# Installation automatique des dépendances
sudo apt update
sudo apt install -y wine wine64 python3 python3-pip
python3 -m venv trading_env
source trading_env/bin/activate
pip install -r requirements.txt
```

### Monitoring et Maintenance:
- Logs automatiques
- Redémarrage automatique en cas de crash
- Alertes par email/Télégram

## ⚠️ Points Importants

1. **Connexion Internet Stable:** Essentielle pour MT5
2. **Sécurité:** Utiliser VPN, firewall, comptes séparés
3. **Backup:** Sauvegarder modèles et données régulièrement
4. **Timezone:** Configurer sur UTC pour cohérence
5. **Monitoring:** Surveiller performance et erreurs

## 💡 Recommandation

Commencez par un **VPS Windows** chez Vultr ou DigitalOcean (~30€/mois) pour simplicité, puis migrez vers Linux + Wine si vous voulez réduire les coûts.