#!/usr/bin/env python3
"""
Script pour obtenir automatiquement le Chat ID Telegram
"""

import requests
import time
import yaml

def wait_for_message_and_get_chat_id(token):
    """Attendre un message et récupérer le chat ID"""

    url = f"https://api.telegram.org/bot{token}/getUpdates"

    print("🤖 En attente d'un message sur @goldmtobot...")
    print("📱 Ouvrez Telegram et envoyez un message au bot")
    print("⏳ Vérification toutes les 3 secondes...")
    print("   (Appuyez Ctrl+C pour annuler)")
    print()

    last_update_id = None

    while True:
        try:
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()

                if data.get('ok') and data.get('result'):
                    # Prendre le dernier message
                    updates = data['result']

                    # Filtrer les nouveaux messages
                    if last_update_id is not None:
                        new_updates = [u for u in updates if u['update_id'] > last_update_id]
                    else:
                        new_updates = updates

                    if new_updates:
                        last_update = new_updates[-1]
                        chat_id = last_update['message']['chat']['id']
                        chat_username = last_update['message']['chat'].get('username', 'N/A')

                        print(f"\n✅ MESSAGE REÇU !")
                        print(f"📱 Chat ID: {chat_id}")
                        print(f"👤 Username: @{chat_username}")
                        print(f"💬 Message: {last_update['message'].get('text', 'N/A')}")

                        return str(chat_id)

                    # Mettre à jour le dernier update_id
                    if updates:
                        last_update_id = max(u['update_id'] for u in updates)

            time.sleep(3)  # Attendre 3 secondes avant la prochaine vérification

        except KeyboardInterrupt:
            print("\n❌ Annulé par l'utilisateur")
            return None
        except Exception as e:
            print(f"❌ Erreur: {e}")
            time.sleep(3)

def update_config_with_chat_id(chat_id):
    """Mettre à jour config.yaml avec le chat ID"""

    try:
        # Charger config
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        # Mettre à jour le chat ID
        config['notifications']['telegram_chat_id'] = chat_id

        # Sauvegarder
        with open('config.yaml', 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

        print(f"✅ config.yaml mis à jour avec Chat ID: {chat_id}")
        return True

    except Exception as e:
        print(f"❌ Erreur mise à jour config: {e}")
        return False

if __name__ == "__main__":
    token = "8506299028:AAFo82cKCgUogC-KokP7IEbekeLYmX1tN2w"

    print("🚀 ASSISTANT CONFIGURATION TELEGRAM")
    print("=" * 40)
    print("Ce script va automatiquement détecter votre message")
    print("et configurer votre Chat ID dans config.yaml")
    print()

    chat_id = wait_for_message_and_get_chat_id(token)

    if chat_id:
        print(f"\n🔧 Configuration automatique...")
        if update_config_with_chat_id(chat_id):
            print("✅ Configuration terminée !")
            print("🧪 Test de la configuration...")
            print()
            # Importer et tester
            import subprocess
            result = subprocess.run(['python', 'test_telegram_final.py'],
                                  capture_output=True, text=True, cwd='.')
            print(result.stdout)
            if result.stderr:
                print("Erreurs:", result.stderr)
        else:
            print("❌ Échec de la mise à jour du config")
    else:
        print("❌ Aucun chat ID obtenu")