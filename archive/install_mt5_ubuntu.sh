#!/bin/bash
# Script d'installation automatique MT5 sur Ubuntu
# Usage: sudo ./install_mt5_ubuntu.sh

set -e

echo "🚀 Installation automatique de MT5 sur Ubuntu..."

# Variables
MT5_URL="https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe"
MT5_INSTALLER="mt5setup.exe"
MT5_DIR="$HOME/MT5"

# Fonction de logging
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
}

# Vérification des droits root
if [[ $EUID -eq 0 ]]; then
   log "❌ Ne pas exécuter en root !"
   exit 1
fi

# Étape 1: Mise à jour système
log "📦 Mise à jour du système..."
sudo apt update && sudo apt upgrade -y

# Étape 2: Installation des dépendances de base
log "🔧 Installation des dépendances..."
sudo apt install -y \
    curl \
    wget \
    software-properties-common \
    apt-transport-https \
    ca-certificates \
    gnupg \
    lsb-release

# Étape 3: Installation de Wine
log "🍷 Installation de Wine..."
sudo dpkg --add-architecture i386
sudo apt update
sudo apt install -y wine wine64 wine32 winetricks

# Configuration Wine
log "⚙️ Configuration de Wine..."
winecfg || true  # Ignore les erreurs initiales

# Étape 4: Choix de l'interface graphique
echo ""
echo "🖥️ Choisissez votre interface graphique :"
echo "1) Ubuntu Desktop complet (recommandé pour débutants)"
echo "2) XFCE léger (recommandé pour serveurs)"
echo "3) X11 Forwarding seulement (léger, pour SSH)"
echo ""
read -p "Votre choix (1-3): " gui_choice

case $gui_choice in
    1)
        log "🖥️ Installation Ubuntu Desktop..."
        sudo apt install -y ubuntu-desktop
        ;;
    2)
        log "🖥️ Installation XFCE..."
        sudo apt install -y xfce4 xfce4-goodies
        ;;
    3)
        log "🖥️ Installation X11 Forwarding..."
        sudo apt install -y xauth x11-apps xvfb
        ;;
    *)
        log "❌ Choix invalide, installation XFCE par défaut..."
        sudo apt install -y xfce4 xfce4-goodies
        ;;
esac

# Étape 5: Installation XRDP si interface choisie
if [[ $gui_choice != "3" ]]; then
    log "🔗 Installation XRDP pour accès remote..."
    sudo apt install -y xrdp

    # Configuration XRDP
    sudo systemctl enable xrdp
    sudo systemctl start xrdp

    # Firewall
    sudo ufw allow 3389 || true
fi

# Étape 6: Téléchargement de MT5
log "📥 Téléchargement de MT5..."
mkdir -p "$MT5_DIR"
cd "$MT5_DIR"

if wget -O "$MT5_INSTALLER" "$MT5_URL"; then
    log "✅ MT5 téléchargé avec succès"
else
    log "❌ Échec du téléchargement MT5"
    exit 1
fi

# Étape 7: Installation de MT5 via Wine
log "🔧 Installation de MT5 via Wine..."

# Démarrer Xvfb si X11 forwarding
if [[ $gui_choice == "3" ]]; then
    export DISPLAY=:99
    Xvfb :99 -screen 0 1024x768x24 >/dev/null 2>&1 &
    XVFB_PID=$!
    sleep 3
fi

# Installation silencieuse
if wine "$MT5_INSTALLER" /quiet /norestart; then
    log "✅ MT5 installé avec succès"
else
    log "⚠️ Installation MT5 terminée (vérifiez manuellement)"
fi

# Arrêter Xvfb
if [[ $gui_choice == "3" ]] && [[ -n "$XVFB_PID" ]]; then
    kill $XVFB_PID 2>/dev/null || true
fi

# Étape 8: Configuration des variables d'environnement
log "⚙️ Configuration des variables d'environnement..."

# Ajouter à .bashrc
cat >> ~/.bashrc << 'EOF'

# Configuration MT5 sur Ubuntu
export WINEPREFIX=~/.wine
export WINEARCH=win64
export MT5_PATH=~/.wine/drive_c/Program\ Files/MetaTrader\ 5

# Fonction pour lancer MT5
launch_mt5() {
    if [[ -n "$DISPLAY" ]]; then
        wine "$MT5_PATH/terminal64.exe" &
    else
        echo "❌ DISPLAY non défini. Utilisez X11 forwarding:"
        echo "ssh -X user@vps-ip"
    fi
}
EOF

source ~/.bashrc

# Étape 9: Création des scripts de lancement
log "📝 Création des scripts de lancement..."

# Script de lancement MT5
cat > ~/launch_mt5.sh << 'EOF'
#!/bin/bash
# Script de lancement MT5

export WINEPREFIX=~/.wine
export WINEARCH=win64

# Démarrer Xvfb si nécessaire
if [[ -z "$DISPLAY" ]]; then
    export DISPLAY=:99
    Xvfb :99 -screen 0 1024x768x24 >/dev/null 2>&1 &
    XVFB_PID=$!
    sleep 3
fi

# Lancer MT5
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe

# Nettoyer
if [[ -n "$XVFB_PID" ]]; then
    kill $XVFB_PID 2>/dev/null || true
fi
EOF

chmod +x ~/launch_mt5.sh

# Étape 10: Test de l'installation
log "🧪 Test de l'installation..."

# Test Wine
if wine --version >/dev/null 2>&1; then
    log "✅ Wine fonctionne"
else
    log "❌ Wine ne fonctionne pas"
fi

# Vérifier si MT5 est installé
if [[ -f "~/.wine/drive_c/Program Files/MetaTrader 5/terminal64.exe" ]]; then
    log "✅ MT5 semble installé"
else
    log "⚠️ MT5 peut nécessiter une installation manuelle"
fi

# Étape 11: Instructions finales
log "🎉 Installation terminée !"

echo ""
echo "📋 PROCHAINES ÉTAPES :"
echo ""

if [[ $gui_choice != "3" ]]; then
    echo "1) 🌐 Accès Remote Desktop :"
    echo "   - Utilisez RDP client (Windows) ou Remmina (Linux)"
    echo "   - Connectez-vous à : $HOSTNAME:3389"
    echo "   - Identifiants : $USER / votre_mot_de_passe"
    echo ""
fi

echo "2) 🔧 Configuration MT5 :"
echo "   - Lancez MT5 : ~/launch_mt5.sh"
echo "   - Connectez-vous avec vos credentials broker"
echo "   - Activez AutoTrading dans MT5"
echo ""

echo "3) 🤖 Déploiement du Bot :"
echo "   - Suivez le guide : DEPLOYMENT_GUIDE.md"
echo "   - Ou utilisez : sudo ./install_server.sh"
echo ""

echo "4) 🧪 Test :"
echo "   - Lancez le bot : python gold_bot.py"
echo "   - Vérifiez les logs"
echo ""

echo "📚 Documentation :"
echo "   - MT5_Ubuntu_Install.md - Guide détaillé"
echo "   - docs/Server-Deployment.md - Déploiement complet"
echo ""

echo "❓ Problèmes ? Consultez les logs dans ~/MT5/"
echo ""

# Nettoyage
cd ~
rm -f "$MT5_DIR/$MT5_INSTALLER" 2>/dev/null || true

log "🎯 Installation terminée avec succès !"