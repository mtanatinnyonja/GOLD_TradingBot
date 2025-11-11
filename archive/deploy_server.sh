# Script de déploiement pour serveur Linux
#!/bin/bash

# Installation des dépendances système pour MT5
sudo apt update
sudo apt install -y wine wine64 python3 python3-pip python3-venv

# Créer environnement virtuel
python3 -m venv trading_env
source trading_env/bin/activate

# Installer les dépendances Python
pip install -r requirements.txt

# Télécharger et installer MT5 (nécessite Wine)
# Note: MT5 doit être installé manuellement ou via script d'automatisation

echo "Installation terminée. Configurez MT5 et lancez le bot."