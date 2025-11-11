#!/usr/bin/env python3
"""
Script pour obtenir le Chat ID Telegram
"""

import requests
import time

def get_chat_id(token):
    """Obtenir le chat ID via l'API Telegram"""

    url = f"https://api.telegram.org/bot{token}/getUpdates"

    print("🔍 Recherche de messages récents...")
    print("📱 Envoyez un message à votre bot @goldmtobot puis appuyez sur Entrée...")

    input("Appuyez sur Entrée après avoir envoyé un message au bot...")

    try:
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()

            if data.get('ok') and data.get('result'):
                # Prendre le dernier message
                last_update = data['result'][-1]
                chat_id = last_update['message']['chat']['id']

                print(f"✅ Chat ID trouvé : {chat_id}")
                print(f"📝 Copiez cette valeur dans config.yaml : telegram_chat_id: \"{chat_id}\"")
                return str(chat_id)
            else:
                print("❌ Aucun message trouvé. Assurez-vous d'avoir envoyé un message au bot.")
                return None
        else:
            print(f"❌ Erreur API : {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Erreur : {e}")
        return None

if __name__ == "__main__":
    token = "8506299028:AAFo82cKCgUogC-KokP7IEbekeLYmX1tN2w"
    chat_id = get_chat_id(token)

    if chat_id:
        print(f"\n🎉 Configuration terminée ! Votre Chat ID : {chat_id}")
        print("Mettez à jour config.yaml avec cette valeur.")