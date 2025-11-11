#!/usr/bin/env python3
"""
Script de test pour vérifier la connexion dashboard-bot-MT5
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from web_dashboard import TradingDashboard
from gold_bot import GoldTradingBot
import yaml

def test_dashboard_connection():
    """Tester la connexion entre dashboard et bot"""
    print("🔍 Test de connexion Dashboard-Bot-MT5")
    print("=" * 50)

    # Charger config
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # Créer une instance du bot (sans le lancer)
    print("🤖 Création instance bot...")
    bot = GoldTradingBot(config_file='config.yaml')

    # Tester connexion MT5
    print("📡 Test connexion MT5...")
    mt5_connected = bot.connect()

    if mt5_connected:
        print("✅ MT5 connecté avec succès")
        print(f"   Balance: {bot.current_balance:.2f} USD")
    else:
        print("❌ Échec connexion MT5")
        print("   Le dashboard fonctionnera en mode test")

    # Créer dashboard avec instance bot
    print("\n🌐 Création dashboard...")
    dashboard = TradingDashboard(config, bot_instance=bot)

    # Tester récupération données
    print("📊 Test récupération données...")

    if hasattr(bot, 'mt5') and bot.mt5 and bot.mt5.is_connected:
        balance = getattr(bot, 'current_balance', 0)
        if balance > 0:
            print("✅ Données MT5 réelles disponibles")
            print(f"   Balance: {balance:.2f} USD")
            print(f"   Daily Profit: {getattr(bot, 'daily_profit', 0):.2f} USD")
            print(f"   Total Trades: {getattr(bot, 'total_trades', 0)}")
        else:
            print("⚠️ MT5 connecté mais balance à zéro")
            print("   Le dashboard basculera en mode test")
    else:
        print("❌ Pas de connexion MT5")
        print("   Le dashboard fonctionnera en mode test")

    print("\n" + "=" * 50)
    print("📋 Résumé:")
    print(f"   MT5 Connecté: {'Oui' if mt5_connected else 'Non'}")
    print(f"   Données Réelles: {'Oui' if (hasattr(bot, 'mt5') and bot.mt5 and bot.mt5.is_connected and getattr(bot, 'current_balance', 0) > 0) else 'Non (mode test)'}")
    print(f"   Dashboard Activé: {'Oui' if config.get('dashboard', {}).get('enabled', False) else 'Non'}")

    if mt5_connected and hasattr(bot, 'mt5') and bot.mt5:
        bot.mt5.disconnect()

    print("\n💡 Pour avoir des données MT5 réelles:")
    print("   1. Lancez MT5 et connectez-vous à un compte")
    print("   2. Vérifiez la config MT5 dans config.yaml")
    print("   3. Lancez le bot complet: python gold_bot.py")

if __name__ == "__main__":
    test_dashboard_connection()