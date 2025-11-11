"""
Module de Notifications Telegram pour le Trading Bot
Envoie des alertes en temps réel sur vos trades
"""

import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Gestionnaire de notifications Telegram"""

    def __init__(self, config):
        """
        Initialiser le notificateur Telegram

        Args:
            config: Configuration complète du bot
        """
        self.enabled = config.get('notifications', {}).get('enabled', False)
        self.bot_token = config.get('notifications', {}).get('telegram_bot_token', '')
        self.chat_id = config.get('notifications', {}).get('telegram_chat_id', '')

        # Vérifier configuration
        if self.enabled:
            if not self.bot_token or not self.chat_id:
                logger.warning("⚠️ Telegram activé mais token/chat_id manquant")
                self.enabled = False
            else:
                # Test de connexion
                if self._test_connection():
                    logger.info("✅ Notifications Telegram activées")
                else:
                    logger.warning("⚠️ Impossible de se connecter à Telegram")
                    self.enabled = False
        else:
            logger.info("ℹ️  Notifications Telegram désactivées")

    def _test_connection(self):
        """Tester la connexion Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/getMe"
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                bot_info = response.json()
                if bot_info.get('ok'):
                    logger.info(f"🤖 Bot Telegram: @{bot_info['result']['username']}")
                    return True

            return False
        except Exception as e:
            logger.error(f"Erreur test Telegram: {e}")
            return False

    def _send_message(self, message, parse_mode='HTML'):
        """
        Envoyer un message Telegram

        Args:
            message: Texte du message
            parse_mode: Format du message (HTML ou Markdown)
        """
        if not self.enabled:
            return False

        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': parse_mode,
                'disable_web_page_preview': True
            }

            response = requests.post(url, data=data, timeout=10)

            if response.status_code == 200:
                return True
            else:
                logger.error(f"Erreur Telegram: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Erreur envoi Telegram: {e}")
            return False

    def send_trade_opened(self, trade_info):
        """
        Notifier ouverture de trade

        Args:
            trade_info: Dictionnaire avec infos du trade
        """
        try:
            direction_emoji = "🟢" if trade_info['direction'] == 'BUY' else "🔴"

            message = f"""
{direction_emoji} <b>TRADE OUVERT</b> {direction_emoji}

📊 <b>Symbole:</b> {trade_info.get('symbol', 'XAUUSD')}
📈 <b>Direction:</b> {trade_info['direction']}
💰 <b>Lots:</b> {trade_info['lots']}
💵 <b>Prix Entrée:</b> {trade_info['entry_price']:.2f}

🎯 <b>Take Profit:</b> {trade_info['take_profit']:.2f}
🛡️ <b>Stop Loss:</b> {trade_info['stop_loss']:.2f}
📊 <b>Ratio R:R:</b> {trade_info.get('risk_reward', 'N/A')}

🤖 <b>Confiance ML:</b> {trade_info.get('ml_confidence', 0)*100:.1f}%

⏰ <b>Heure:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

            return self._send_message(message)

        except Exception as e:
            logger.error(f"Erreur notification trade ouvert: {e}")
            return False

    def send_trade_closed(self, trade_info):
        """
        Notifier fermeture de trade

        Args:
            trade_info: Dictionnaire avec infos du trade
        """
        try:
            profit = trade_info.get('profit', 0)
            profit_emoji = "✅" if profit > 0 else "❌"
            profit_sign = "+" if profit > 0 else ""

            message = f"""
{profit_emoji} <b>TRADE FERMÉ</b> {profit_emoji}

📊 <b>Symbole:</b> {trade_info.get('symbol', 'XAUUSD')}
📈 <b>Direction:</b> {trade_info.get('direction', 'N/A')}
💰 <b>Lots:</b> {trade_info.get('lots', 'N/A')}

💵 <b>Prix Entrée:</b> {trade_info.get('entry_price', 0):.2f}
💵 <b>Prix Sortie:</b> {trade_info.get('exit_price', 0):.2f}

{profit_emoji} <b>Profit:</b> {profit_sign}{profit:.2f} USD
📊 <b>Pips:</b> {profit_sign}{trade_info.get('pips', 0):.1f}

⏰ <b>Durée:</b> {trade_info.get('duration', 'N/A')}
⏰ <b>Heure:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

            return self._send_message(message)

        except Exception as e:
            logger.error(f"Erreur notification trade fermé: {e}")
            return False

    def send_daily_summary(self, summary):
        """
        Envoyer résumé journalier

        Args:
            summary: Dictionnaire avec statistiques du jour
        """
        try:
            total_profit = summary.get('total_profit', 0)
            win_rate = summary.get('win_rate', 0)

            profit_emoji = "📈" if total_profit > 0 else "📉"
            profit_sign = "+" if total_profit > 0 else ""

            message = f"""
📊 <b>RÉSUMÉ JOURNALIER</b> 📊

{profit_emoji} <b>Profit Total:</b> {profit_sign}{total_profit:.2f} USD
📈 <b>Win Rate:</b> {win_rate:.1f}%

✅ <b>Trades Gagnants:</b> {summary.get('winning_trades', 0)}
❌ <b>Trades Perdants:</b> {summary.get('losing_trades', 0)}
📊 <b>Total Trades:</b> {summary.get('total_trades', 0)}

💰 <b>Balance:</b> {summary.get('balance', 0):.2f} USD
📊 <b>ROI Jour:</b> {summary.get('daily_roi', 0):.2f}%

⏰ <b>Date:</b> {datetime.now().strftime('%Y-%m-%d')}
"""

            return self._send_message(message)

        except Exception as e:
            logger.error(f"Erreur notification résumé: {e}")
            return False

    def send_alert(self, alert_type, message):
        """
        Envoyer une alerte générale

        Args:
            alert_type: Type d'alerte (info, warning, error)
            message: Message de l'alerte
        """
        try:
            emoji_map = {
                'info': 'ℹ️',
                'warning': '⚠️',
                'error': '🚨',
                'success': '✅'
            }

            emoji = emoji_map.get(alert_type, 'ℹ️')

            alert_message = f"""
{emoji} <b>ALERTE</b> {emoji}

{message}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

            return self._send_message(alert_message)

        except Exception as e:
            logger.error(f"Erreur notification alerte: {e}")
            return False

    def send_bot_started(self, config_summary):
        """
        Notifier démarrage du bot

        Args:
            config_summary: Résumé de la configuration
        """
        try:
            message = f"""
🤖 <b>BOT DÉMARRÉ</b> 🤖

💼 <b>Profil:</b> {config_summary.get('profile', 'N/A')}
💰 <b>Balance:</b> {config_summary.get('balance', 0):.2f} USD
📊 <b>Symbole:</b> {config_summary.get('symbol', 'XAUUSD')}

🎯 <b>TP/SL:</b> {config_summary.get('tp', 0)}/{config_summary.get('sl', 0)} pips
📈 <b>Max Trades/Jour:</b> {config_summary.get('max_daily_trades', 0)}

🤖 <b>Mode:</b> {config_summary.get('mode', 'DEMO')}
⚡ <b>IA LSTM:</b> {config_summary.get('ai_enabled', 'Non')}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

            return self._send_message(message)

        except Exception as e:
            logger.error(f"Erreur notification démarrage: {e}")
            return False

    def send_bot_stopped(self, session_summary):
        """
        Notifier arrêt du bot

        Args:
            session_summary: Résumé de la session
        """
        try:
            total_profit = session_summary.get('total_profit', 0)
            profit_emoji = "📈" if total_profit > 0 else "📉"
            profit_sign = "+" if total_profit > 0 else ""

            message = f"""
🛑 <b>BOT ARRÊTÉ</b> 🛑

⏱️ <b>Durée Session:</b> {session_summary.get('duration', 'N/A')}

{profit_emoji} <b>Profit Session:</b> {profit_sign}{total_profit:.2f} USD
📊 <b>Total Trades:</b> {session_summary.get('total_trades', 0)}
📈 <b>Win Rate:</b> {session_summary.get('win_rate', 0):.1f}%

💰 <b>Balance Finale:</b> {session_summary.get('final_balance', 0):.2f} USD

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

            return self._send_message(message)

        except Exception as e:
            logger.error(f"Erreur notification arrêt: {e}")
            return False
