#!/usr/bin/env python3
"""
Test final de la configuration Telegram
"""

import yaml
from telegram_notifier import TelegramNotifier

def test_telegram_setup():
    """Tester la configuration complète Telegram"""

    print("🧪 TEST CONFIGURATION TELEGRAM")
    print("=" * 40)

    # Charger configuration
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    notifications = config.get('notifications', {})

    print(f"✅ Activé: {notifications.get('enabled', False)}")
    print(f"✅ Token configuré: {'Oui' if notifications.get('telegram_bot_token') else 'Non'}")
    print(f"✅ Chat ID configuré: {'Oui' if notifications.get('telegram_chat_id') else 'Non'}")

    # Vérifier que ce n'est pas les valeurs par défaut
    token = notifications.get('telegram_bot_token', '')
    chat_id = notifications.get('telegram_chat_id', '')

    if token == 'VOTRE_TOKEN_ICI' or chat_id == 'VOTRE_CHAT_ID_ICI':
        print("\n❌ ERREUR: Vous devez remplacer VOTRE_TOKEN_ICI et VOTRE_CHAT_ID_ICI")
        print("   par vos vraies valeurs dans config.yaml")
        return False

    # Créer notificateur
    notifier = TelegramNotifier(config)

    if not notifier.enabled:
        print("\n❌ Notifications désactivées ou configuration invalide")
        return False

    print("\n📤 Envoi du message de test...")

    # Test message
    success = notifier.send_alert('success',
        '🎉 <b>Configuration Telegram Réussie !</b>\n\n'
        '✅ Bot de trading configuré\n'
        '✅ Notifications activées\n'
        '✅ Prêt à recevoir les alertes !\n\n'
        f'🤖 Bot: @{notifier.bot_token.split(":")[0]}\n'
        f'📱 Chat ID: {notifier.chat_id}'
    )

    if success:
        print("✅ SUCCÈS ! Message envoyé sur Telegram")
        print("📱 Vérifiez votre téléphone - vous devriez recevoir une notification")
        return True
    else:
        print("❌ ÉCHEC : Impossible d'envoyer le message")
        print("🔍 Vérifiez votre token et chat ID")
        return False

if __name__ == "__main__":
    test_telegram_setup()