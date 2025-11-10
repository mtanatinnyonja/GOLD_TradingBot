#!/usr/bin/env python3
"""
Script de monitoring du bot sur serveur
Vérifie l'état du bot et redémarre si nécessaire
"""

import subprocess
import time
import logging
from datetime import datetime
import requests
import smtplib
from email.mime.text import MIMEText

# Configuration
BOT_PROCESS_NAME = "gold_bot.py"
CHECK_INTERVAL = 300  # 5 minutes
LOG_FILE = "server_monitor.log"

# Configuration email (optionnel)
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your_email@gmail.com",
    "sender_password": "your_password",
    "receiver_email": "your_phone@gmail.com"  # Pour SMS via email
}

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def send_alert(message):
    """Envoie une alerte par email"""
    try:
        msg = MIMEText(message)
        msg['Subject'] = f"ALERTE Bot GOLD - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = EMAIL_CONFIG['receiver_email']

        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        server.sendmail(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['receiver_email'], msg.as_string())
        server.quit()

        logging.info(f"Alerte envoyée: {message}")
    except Exception as e:
        logging.error(f"Erreur envoi alerte: {e}")

def check_bot_status():
    """Vérifie si le bot est en cours d'exécution"""
    try:
        # Vérifier processus Python
        result = subprocess.run(['pgrep', '-f', BOT_PROCESS_NAME],
                              capture_output=True, text=True)

        if result.returncode == 0:
            logging.info("Bot en cours d'exécution")
            return True
        else:
            logging.warning("Bot non détecté")
            return False
    except Exception as e:
        logging.error(f"Erreur vérification bot: {e}")
        return False

def restart_bot():
    """Redémarre le bot"""
    try:
        logging.info("Tentative de redémarrage du bot...")

        # Tuer processus existants
        subprocess.run(['pkill', '-f', BOT_PROCESS_NAME], capture_output=True)

        # Attendre
        time.sleep(5)

        # Redémarrer
        subprocess.Popen(['python3', BOT_PROCESS_NAME],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL)

        logging.info("Bot redémarré")
        send_alert("Bot GOLD redémarré automatiquement")

    except Exception as e:
        logging.error(f"Erreur redémarrage bot: {e}")
        send_alert(f"ERREUR redémarrage bot: {e}")

def check_system_resources():
    """Vérifie les ressources système"""
    try:
        # CPU
        cpu_result = subprocess.run(['top', '-bn1'], capture_output=True, text=True)
        cpu_line = [line for line in cpu_result.stdout.split('\n') if 'Cpu(s)' in line]
        if cpu_line:
            cpu_usage = cpu_line[0].split(',')[0].split(':')[1].strip()
            logging.info(f"CPU Usage: {cpu_usage}")

        # Mémoire
        mem_result = subprocess.run(['free', '-h'], capture_output=True, text=True)
        logging.info(f"Memory: {mem_result.stdout.split('\n')[1]}")

    except Exception as e:
        logging.error(f"Erreur vérification ressources: {e}")

def main():
    """Boucle principale de monitoring"""
    logging.info("Démarrage du monitoring serveur")

    while True:
        try:
            # Vérifier état du bot
            if not check_bot_status():
                restart_bot()

            # Vérifier ressources système
            check_system_resources()

            # Attendre intervalle
            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            logging.info("Monitoring arrêté par utilisateur")
            break
        except Exception as e:
            logging.error(f"Erreur monitoring: {e}")
            time.sleep(60)  # Attendre 1 min en cas d'erreur

if __name__ == "__main__":
    main()