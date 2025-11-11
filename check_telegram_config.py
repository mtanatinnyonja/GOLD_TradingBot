import yaml

# Charger la configuration
with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

print('=== CONFIGURATION ACTUELLE TELEGRAM ===')
notifications = config.get('notifications', {})
print(f'Activé: {notifications.get("enabled", False)}')
print(f'Token configuré: {"Oui" if notifications.get("telegram_bot_token") else "Non"}')
print(f'Chat ID configuré: {"Oui" if notifications.get("telegram_chat_id") else "Non"}')

if notifications.get('telegram_bot_token') and notifications.get('telegram_chat_id'):
    print('\n✅ Configuration complète - prêt à recevoir les notifications !')
else:
    print('\n⚠️ Configuration incomplète - suivez le guide TELEGRAM_SETUP.md')