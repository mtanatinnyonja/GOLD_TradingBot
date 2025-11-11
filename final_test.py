import yaml
from telegram_notifier import TelegramNotifier

# Charger config
with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

print('=== VERIFICATION FINALE ===')
notifications = config.get('notifications', {})
token_preview = notifications.get('telegram_bot_token', '')[:20] + '...'
print(f'Token: {token_preview}')
print(f'Chat ID: {notifications.get("telegram_chat_id")}')
print(f'Activé: {notifications.get("enabled")}')

# Tester le notificateur
notifier = TelegramNotifier(config)
if notifier.enabled:
    print('✅ Notificateur activé')
    success = notifier.send_alert('success', '🎉 Configuration Telegram terminée ! Votre bot est prêt à recevoir les notifications de trading.')
    if success:
        print('✅ Message de test envoyé avec succès !')
        print('📱 Vérifiez votre téléphone - vous devriez recevoir une notification')
    else:
        print('❌ Erreur envoi message')
else:
    print('❌ Notificateur désactivé')