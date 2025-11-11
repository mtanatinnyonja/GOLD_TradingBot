# Guide d'Installation MT5 sur Ubuntu avec Interface Graphique
# ====================================================

## 🎯 Objectif
Installer MetaTrader 5 sur Ubuntu avec interface graphique pour le trading automatisé.

## 📋 Prérequis
- Ubuntu 20.04 LTS ou plus récent
- Minimum 4GB RAM, 2GB recommandé
- 20GB espace disque libre
- Connexion internet stable

---

## 🚀 Installation Complète - Méthode 1: Ubuntu Desktop

### Étape 1: Installation d'Ubuntu Desktop
```bash
# Depuis un serveur Ubuntu minimal, installer l'interface
sudo apt update
sudo apt install ubuntu-desktop -y

# Installer un environnement léger (alternative)
sudo apt install xfce4 xfce4-goodies -y
```

### Étape 2: Configuration de l'Accès Graphique
```bash
# Installer XRDP pour accès remote desktop
sudo apt install xrdp -y

# Configurer XRDP
sudo systemctl enable xrdp
sudo systemctl start xrdp

# Ouvrir le port RDP
sudo ufw allow 3389
```

### Étape 3: Installation de Wine
```bash
# Ajouter l'architecture 32-bit
sudo dpkg --add-architecture i386

# Installer Wine
sudo apt install wine wine64 wine32 -y

# Configurer Wine
winecfg
```

### Étape 4: Téléchargement et Installation de MT5
```bash
# Créer dossier pour MT5
mkdir -p ~/MT5
cd ~/MT5

# Télécharger MT5 (depuis le site officiel)
wget https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe

# Installer via Wine
wine mt5setup.exe
```

### Étape 5: Configuration MT5
1. Lancer MT5 via Wine
2. Se connecter avec vos credentials broker
3. Activer AutoTrading
4. Tester la connexion

---

## 🖥️ Méthode 2: X11 Forwarding (SSH Graphique)

### Avantages
- Pas besoin d'installer desktop complet
- Léger et rapide
- Sécurisé via SSH

### Installation
```bash
# Sur le serveur Ubuntu
sudo apt install xauth x11-apps -y

# Sur votre PC local (Windows)
# Installer MobaXterm ou PuTTY avec X11 forwarding

# Connexion SSH avec X11
ssh -X user@vps-ip
# ou
ssh -Y user@vps-ip

# Tester l'affichage graphique
xeyes  # Devrait ouvrir une fenêtre
```

### Installation MT5 via X11
```bash
# Télécharger MT5
wget https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe

# Installer
wine mt5setup.exe

# Lancer MT5
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe
```

---

## 🐳 Méthode 3: Docker avec Interface (Avancé)

### Dockerfile pour MT5
```dockerfile
FROM ubuntu:20.04

# Installation des dépendances
RUN apt update && apt install -y \\
    wine \\
    wine64 \\
    wine32 \\
    x11-apps \\
    xvfb \\
    && rm -rf /var/lib/apt/lists/*

# Configuration Wine
RUN winecfg

# Script de lancement
COPY start_mt5.sh /start_mt5.sh
RUN chmod +x /start_mt5.sh

CMD ["/start_mt5.sh"]
```

### Script de lancement
```bash
#!/bin/bash
# start_mt5.sh

# Démarrer Xvfb (serveur X virtuel)
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99

# Lancer MT5
wine /path/to/mt5/terminal64.exe
```

---

## ⚙️ Configuration Optimisée pour Trading

### Variables d'Environnement
```bash
# Dans ~/.bashrc
export WINEPREFIX=~/.wine
export WINEARCH=win64
export DISPLAY=:0.0

# Pour MT5
export MT5_PATH=~/.wine/drive_c/Program\ Files/MetaTrader\ 5
```

### Optimisations Wine
```bash
# Configuration Wine pour meilleures performances
wine regedit

# Dans regedit:
# HKEY_CURRENT_USER\\Software\\Wine\\DllOverrides
# Ajouter: "riched20"="native,builtin"
```

### Script de Démarrage Automatique
```bash
#!/bin/bash
# start_trading.sh

export DISPLAY=:99
export WINEPREFIX=~/.wine

# Démarrer Xvfb si pas déjà lancé
if ! pgrep -x "Xvfb" > /dev/null; then
    Xvfb :99 -screen 0 1024x768x24 &
    sleep 2
fi

# Lancer MT5
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe &

# Attendre que MT5 se lance
sleep 10

# Lancer le bot Python
cd /path/to/GOLD_TradingBot
python gold_bot.py
```

---

## 🔧 Dépannage

### Problème: MT5 ne se lance pas
```bash
# Vérifier Wine
wine --version

# Tester Wine
wine notepad.exe

# Logs Wine
WINEDEBUG=+all wine mt5setup.exe 2>&1 | tee wine_log.txt
```

### Problème: Interface graphique ne s'affiche pas
```bash
# Tester X11
xclock  # Devrait afficher une horloge

# Vérifier DISPLAY
echo $DISPLAY

# Redémarrer Xvfb
killall Xvfb
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99
```

### Problème: Performances lentes
```bash
# Désactiver effets visuels Wine
wine regedit
# HKEY_CURRENT_USER\\Software\\Wine\\X11 Driver
# "ClientSideWithRender" = "N"
```

---

## 📊 Comparaison des Méthodes

| Méthode | Complexité | Ressources | Stabilité | Recommandé pour |
|---------|------------|------------|-----------|-----------------|
| Ubuntu Desktop | Moyenne | Élevée | Excellente | Usage quotidien |
| X11 Forwarding | Faible | Faible | Bonne | Configuration |
| Docker | Élevée | Moyenne | Moyenne | Développement |

---

## 🎯 Recommandation

**Pour débuter : Utilisez Ubuntu Desktop + XRDP**
- Installation simple
- Interface familière
- Stable pour MT5

**Pour production : X11 Forwarding**
- Léger
- Sécurisé
- Performant

---

## 🚀 Démarrage Rapide

```bash
# 1. Mise à jour système
sudo apt update && sudo apt upgrade -y

# 2. Installation interface minimale
sudo apt install xfce4 xfce4-goodies xrdp -y

# 3. Installation Wine
sudo apt install wine wine64 wine32 -y

# 4. Téléchargement MT5
wget https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe

# 5. Installation
wine mt5setup.exe

# 6. Configuration et test
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe
```

**Ensuite, suivez le guide de déploiement serveur pour automatiser tout !** 🚀