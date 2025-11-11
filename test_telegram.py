#!/usr/bin/env python3
"""
Script de test des notifications Telegram
"""

import yaml
from telegram_notifier import TelegramNotifier

def test_telegram_notifications():
    """Tester les notifications Telegram"""

    # Charger configuration
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # Créer notificateur
    notifier = TelegramNotifier(config)

    if not notifier.enabled:
        print("❌ Notifications Telegram désactivées ou mal configurées")
        return

    print("🧪 Test des notifications Telegram...")

    # Test message simple
    success = notifier.send_alert('success', '🧪 <b>Test de configuration Telegram</b>\n\n✅ Si vous recevez ce message, la configuration fonctionne !')

    if success:
        print("✅ Test réussi ! Vérifiez votre Telegram.")
    else:
        print("❌ Échec du test. Vérifiez token et chat ID.")

if __name__ == "__main__":
    test_telegram_notifications()