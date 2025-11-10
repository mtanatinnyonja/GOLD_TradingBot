#!/bin/bash
# Script d'installation complète du Bot GOLD sur serveur Linux
# Usage: sudo ./install_server.sh

set -e

echo "🚀 Installation du Bot de Trading GOLD sur serveur..."

# Variables
USER_NAME="trading"
PROJECT_DIR="/home/$USER_NAME/GOLD_TradingBot"
VENV_DIR="$PROJECT_DIR/trading_env"

# Créer utilisateur dédié
echo "👤 Création utilisateur trading..."
if ! id "$USER_NAME" &>/dev/null; then
    sudo useradd -m -s /bin/bash $USER_NAME
    sudo usermod -aG sudo $USER_NAME
fi

# Installation des dépendances système
echo "📦 Installation dépendances système..."
sudo apt update
sudo apt install -y \
    wine \
    wine64 \
    python3 \
    python3-pip \
    python3-venv \
    htop \
    curl \
    wget \
    git \
    ufw \
    fail2ban

# Configuration firewall
echo "🔥 Configuration firewall..."
sudo ufw allow ssh
sudo ufw allow 22
sudo ufw --force enable

# Créer répertoire projet
echo "📁 Configuration répertoire projet..."
sudo mkdir -p $PROJECT_DIR
sudo chown -R $USER_NAME:$USER_NAME $PROJECT_DIR

# Copier les fichiers du projet
echo "📋 Copie des fichiers projet..."
# Note: Remplacer par votre méthode de copie (git clone, scp, etc.)
# git clone https://github.com/your-repo/GOLD_TradingBot.git $PROJECT_DIR
# ou
# scp -r ./ $USER_NAME@server:$PROJECT_DIR

# Installation Python et dépendances
echo "🐍 Installation environnement Python..."
sudo -u $USER_NAME bash << EOF
cd $PROJECT_DIR
python3 -m venv $VENV_DIR
source $VENV_DIR/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
EOF

# Configuration MT5 (manuel requis)
echo "⚠️  ATTENTION: Installation MT5 requise manuellement"
echo "1. Connectez-vous en SSH avec affichage: ssh -X $USER_NAME@server"
echo "2. Lancez: wine mt5setup.exe"
echo "3. Configurez votre compte de trading"

# Installation des services systemd
echo "⚙️  Installation services système..."
sudo cp $PROJECT_DIR/gold-bot.service /etc/systemd/system/
sudo cp $PROJECT_DIR/gold-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable gold-bot
sudo systemctl enable gold-monitor

# Configuration logrotate
echo "📝 Configuration rotation logs..."
sudo tee /etc/logrotate.d/gold-bot << EOF
$PROJECT_DIR/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 $USER_NAME $USER_NAME
}
EOF

# Script de sauvegarde automatique
echo "💾 Configuration sauvegarde automatique..."
sudo tee /etc/cron.daily/backup-gold-bot << EOF
#!/bin/bash
BACKUP_DIR="/home/$USER_NAME/backups"
DATE=\$(date +%Y%m%d_%H%M%S)
mkdir -p \$BACKUP_DIR
tar -czf \$BACKUP_DIR/gold_bot_\$DATE.tar.gz -C $PROJECT_DIR .
find \$BACKUP_DIR -name "gold_bot_*.tar.gz" -mtime +7 -delete
EOF
sudo chmod +x /etc/cron.daily/backup-gold-bot

echo "✅ Installation terminée!"
echo ""
echo "📋 Prochaines étapes:"
echo "1. Installer MT5 manuellement (voir instructions ci-dessus)"
echo "2. Configurer config.yaml avec vos credentials MT5"
echo "3. Tester: sudo systemctl start gold-bot"
echo "4. Vérifier: sudo systemctl status gold-bot"
echo ""
echo "🔧 Commandes utiles:"
echo "- Logs bot: sudo journalctl -u gold-bot -f"
echo "- Logs monitoring: sudo journalctl -u gold-monitor -f"
echo "- Redémarrer bot: sudo systemctl restart gold-bot"
echo "- Stopper bot: sudo systemctl stop gold-bot"