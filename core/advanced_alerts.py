"""
Système d'alertes avancées pour le trading bot
Surveillance des changements de sentiment, indicateurs macro, et conditions de trading
"""

import logging
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests

logger = logging.getLogger(__name__)


class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertType(Enum):
    SENTIMENT_CHANGE = "sentiment_change"
    MACRO_INDICATOR = "macro_indicator"
    TRADING_SIGNAL = "trading_signal"
    SYSTEM_ERROR = "system_error"
    PERFORMANCE_ALERT = "performance_alert"


@dataclass
class Alert:
    """Classe représentant une alerte"""
    alert_id: str
    alert_type: AlertType
    severity: AlertSeverity
    title: str
    message: str
    symbol: str = "GOLD"
    timestamp: datetime = None
    metadata: Dict = None
    acknowledged: bool = False
    acknowledged_at: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> Dict:
        return {
            'alert_id': self.alert_id,
            'alert_type': self.alert_type.value,
            'severity': self.severity.value,
            'title': self.title,
            'message': self.message,
            'symbol': self.symbol,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata,
            'acknowledged': self.acknowledged,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None
        }


class AlertChannel:
    """Classe de base pour les canaux d'alertes"""

    def send_alert(self, alert: Alert) -> bool:
        """Envoyer une alerte via ce canal"""
        raise NotImplementedError

    def test_connection(self) -> bool:
        """Tester la connexion du canal"""
        raise NotImplementedError


class TelegramAlertChannel(AlertChannel):
    """Canal d'alertes Telegram"""

    def __init__(self, bot_token: str = None, chat_id: str = None):
        self.bot_token = bot_token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = chat_id or os.getenv('TELEGRAM_CHAT_ID')
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    def send_alert(self, alert: Alert) -> bool:
        try:
            if not self.bot_token or not self.chat_id:
                logger.warning("⚠️ Configuration Telegram incomplète")
                return False

            # Formater le message
            emoji_map = {
                AlertSeverity.LOW: "ℹ️",
                AlertSeverity.MEDIUM: "⚠️",
                AlertSeverity.HIGH: "🚨",
                AlertSeverity.CRITICAL: "🔴"
            }

            emoji = emoji_map.get(alert.severity, "📢")

            message = f"{emoji} <b>{alert.title}</b>\n\n"
            message += f"{alert.message}\n\n"
            message += f"🔹 Type: {alert.alert_type.value}\n"
            message += f"🔹 Symbole: {alert.symbol}\n"
            message += f"🔹 Sévérité: {alert.severity.value.upper()}\n"
            message += f"🔹 Timestamp: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"

            if alert.metadata:
                message += f"\n\n📊 Métadonnées:\n"
                for key, value in alert.metadata.items():
                    message += f"• {key}: {value}\n"

            # Envoyer via Telegram API
            url = f"{self.base_url}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': True
            }

            response = requests.post(url, data=data, timeout=10)
            response.raise_for_status()

            logger.info(f"✅ Alerte Telegram envoyée: {alert.alert_id}")
            return True

        except Exception as e:
            logger.error(f"❌ Erreur envoi alerte Telegram: {e}")
            return False

    def test_connection(self) -> bool:
        try:
            url = f"{self.base_url}/getMe"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return response.json().get('ok', False)
        except Exception as e:
            logger.error(f"❌ Test connexion Telegram échoué: {e}")
            return False


class EmailAlertChannel(AlertChannel):
    """Canal d'alertes Email"""

    def __init__(self, smtp_server: str = None, smtp_port: int = 587,
                 username: str = None, password: str = None, recipients: List[str] = None):
        self.smtp_server = smtp_server or os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = smtp_port or int(os.getenv('SMTP_PORT', '587'))
        self.username = username or os.getenv('SMTP_USERNAME')
        self.password = password or os.getenv('SMTP_PASSWORD')
        self.recipients = recipients or os.getenv('ALERT_EMAIL_RECIPIENTS', '').split(',')

    def send_alert(self, alert: Alert) -> bool:
        try:
            if not all([self.username, self.password, self.recipients]):
                logger.warning("⚠️ Configuration email incomplète")
                return False

            # Créer le message
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = ', '.join(self.recipients)
            msg['Subject'] = f"[{alert.severity.value.upper()}] {alert.title}"

            # Corps du message
            body = f"""
GOLD Trading Bot - Alerte {alert.severity.value.upper()}

Titre: {alert.title}
Type: {alert.alert_type.value}
Symbole: {alert.symbol}
Timestamp: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

Message:
{alert.message}

Métadonnées:
{json.dumps(alert.metadata, indent=2, default=str) if alert.metadata else 'Aucune'}
            """

            msg.attach(MIMEText(body, 'plain'))

            # Envoyer l'email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.username, self.password)
            text = msg.as_string()
            server.sendmail(self.username, self.recipients, text)
            server.quit()

            logger.info(f"✅ Alerte email envoyée: {alert.alert_id}")
            return True

        except Exception as e:
            logger.error(f"❌ Erreur envoi alerte email: {e}")
            return False

    def test_connection(self) -> bool:
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.username, self.password)
            server.quit()
            return True
        except Exception as e:
            logger.error(f"❌ Test connexion email échoué: {e}")
            return False


class AdvancedAlertSystem:
    """Système d'alertes avancées avec surveillance intelligente"""

    def __init__(self, config: Dict):
        self.config = config
        self.alerts = []
        self.alert_channels = []
        self.alert_history = []

        # Seuils d'alertes configurables
        self.thresholds = config.get('alerts', {}).get('thresholds', {
            'sentiment_change_threshold': 0.3,
            'macro_change_threshold': 0.5,
            'max_daily_alerts': 10,
            'cooldown_minutes': 30
        })

        # État de surveillance
        self.monitoring_state = {
            'last_sentiment': None,
            'last_sentiment_time': None,
            'last_macro_indicators': {},
            'last_alert_time': None,
            'daily_alert_count': 0,
            'last_reset_date': datetime.now().date()
        }

        # Charger l'historique des alertes
        self._load_alert_history()

        # Initialiser les canaux d'alertes
        self._init_alert_channels()

        logger.info("🚨 Système d'alertes avancées initialisé")

    def _init_alert_channels(self):
        """Initialiser les canaux d'alertes configurés"""
        channels_config = self.config.get('alerts', {}).get('channels', {})

        # Canal Telegram
        if channels_config.get('telegram', {}).get('enabled', False):
            telegram_config = channels_config['telegram']
            telegram_channel = TelegramAlertChannel(
                bot_token=telegram_config.get('bot_token'),
                chat_id=telegram_config.get('chat_id')
            )
            if telegram_channel.test_connection():
                self.alert_channels.append(telegram_channel)
                logger.info("✅ Canal Telegram activé")
            else:
                logger.warning("⚠️ Canal Telegram non fonctionnel")

        # Canal Email
        if channels_config.get('email', {}).get('enabled', False):
            email_config = channels_config['email']
            email_channel = EmailAlertChannel(
                smtp_server=email_config.get('smtp_server'),
                smtp_port=email_config.get('smtp_port', 587),
                username=email_config.get('username'),
                password=email_config.get('password'),
                recipients=email_config.get('recipients', [])
            )
            if email_channel.test_connection():
                self.alert_channels.append(email_channel)
                logger.info("✅ Canal Email activé")
            else:
                logger.warning("⚠️ Canal Email non fonctionnel")

    def check_sentiment_alerts(self, current_sentiment: Dict, symbol: str = "GOLD"):
        """Vérifier les alertes de changement de sentiment"""
        try:
            if not current_sentiment:
                return

            sentiment_value = current_sentiment.get('sentiment')
            confidence = current_sentiment.get('confidence', 0)

            # Vérifier si c'est un changement significatif
            if self.monitoring_state['last_sentiment'] is not None:
                last_sentiment = self.monitoring_state['last_sentiment']
                last_time = self.monitoring_state['last_sentiment_time']

                # Calculer le changement de sentiment
                sentiment_change = self._calculate_sentiment_change(last_sentiment, sentiment_value)

                # Vérifier le seuil et le cooldown
                threshold = self.thresholds['sentiment_change_threshold']
                cooldown_minutes = self.thresholds['cooldown_minutes']

                if (sentiment_change >= threshold and
                    (last_time is None or (datetime.now() - last_time).seconds > cooldown_minutes * 60)):

                    # Créer l'alerte
                    alert = Alert(
                        alert_id=f"sentiment_{symbol}_{int(datetime.now().timestamp())}",
                        alert_type=AlertType.SENTIMENT_CHANGE,
                        severity=AlertSeverity.HIGH if sentiment_change > 0.5 else AlertSeverity.MEDIUM,
                        title=f"Changement de sentiment {symbol}",
                        message=f"Le sentiment pour {symbol} est passé de '{last_sentiment}' à '{sentiment_value}' "
                               f"(changement: {sentiment_change:.1%}, confiance: {confidence:.1%})",
                        symbol=symbol,
                        metadata={
                            'previous_sentiment': last_sentiment,
                            'current_sentiment': sentiment_value,
                            'change_magnitude': sentiment_change,
                            'confidence': confidence,
                            'articles_analyzed': current_sentiment.get('articles_analyzed', 0)
                        }
                    )

                    self._send_alert(alert)

            # Mettre à jour l'état
            self.monitoring_state['last_sentiment'] = sentiment_value
            self.monitoring_state['last_sentiment_time'] = datetime.now()

        except Exception as e:
            logger.error(f"❌ Erreur vérification alertes sentiment: {e}")

    def check_macro_alerts(self, current_indicators: Dict):
        """Vérifier les alertes d'indicateurs macro-économiques"""
        try:
            if not current_indicators:
                return

            indicators = current_indicators.get('indicators', {})

            for indicator_key, indicator_data in indicators.items():
                if not isinstance(indicator_data, dict) or 'value' not in indicator_data:
                    continue

                last_value = self.monitoring_state['last_macro_indicators'].get(indicator_key)

                if last_value is not None and indicator_data.get('value') is not None:
                    current_value = indicator_data['value']
                    change_pct = ((current_value - last_value) / last_value * 100) if last_value != 0 else 0

                    # Vérifier le seuil de changement
                    threshold = self.thresholds['macro_change_threshold']

                    if abs(change_pct) >= threshold:
                        severity = (AlertSeverity.CRITICAL if abs(change_pct) > 2.0
                                  else AlertSeverity.HIGH if abs(change_pct) > 1.0
                                  else AlertSeverity.MEDIUM)

                        alert = Alert(
                            alert_id=f"macro_{indicator_key}_{int(datetime.now().timestamp())}",
                            alert_type=AlertType.MACRO_INDICATOR,
                            severity=severity,
                            title=f"Changement macro: {indicator_data.get('description', indicator_key)}",
                            message=f"{indicator_data.get('description', indicator_key)}: "
                                   f"{last_value:.2f} → {current_value:.2f} "
                                   f"({change_pct:+.1f}%)",
                            symbol="MACRO",
                            metadata={
                                'indicator': indicator_key,
                                'previous_value': last_value,
                                'current_value': current_value,
                                'change_percent': change_pct,
                                'description': indicator_data.get('description', ''),
                                'series_id': indicator_data.get('series_id', '')
                            }
                        )

                        self._send_alert(alert)

                # Mettre à jour la valeur
                self.monitoring_state['last_macro_indicators'][indicator_key] = indicator_data.get('value')

        except Exception as e:
            logger.error(f"❌ Erreur vérification alertes macro: {e}")

    def check_trading_signal_alerts(self, analysis_result: Dict, symbol: str = "GOLD"):
        """Vérifier les alertes de signaux de trading"""
        try:
            if not analysis_result:
                return

            recommendation = analysis_result.get('final_recommendation', 'HOLD')
            confidence = analysis_result.get('confidence_score', 0)

            # Alertes pour signaux forts avec haute confiance
            if (recommendation in ['STRONG_BUY', 'STRONG_SELL'] and confidence > 0.7):
                severity = AlertSeverity.CRITICAL if confidence > 0.8 else AlertSeverity.HIGH

                alert = Alert(
                    alert_id=f"signal_{symbol}_{recommendation.lower()}_{int(datetime.now().timestamp())}",
                    alert_type=AlertType.TRADING_SIGNAL,
                    severity=severity,
                    title=f"Signal de trading fort: {recommendation}",
                    message=f"Recommandation {recommendation} pour {symbol} "
                           f"avec confiance de {confidence:.1%}",
                    symbol=symbol,
                    metadata={
                        'recommendation': recommendation,
                        'confidence': confidence,
                        'analysis_components': list(analysis_result.get('components', {}).keys()),
                        'macro_score': analysis_result.get('scores', {}).get('macro_score', 0),
                        'sentiment_score': analysis_result.get('scores', {}).get('sentiment_score', 0)
                    }
                )

                self._send_alert(alert)

        except Exception as e:
            logger.error(f"❌ Erreur vérification alertes trading: {e}")

    def check_system_alerts(self, error_message: str, component: str = "unknown"):
        """Créer une alerte d'erreur système"""
        alert = Alert(
            alert_id=f"system_{component}_{int(datetime.now().timestamp())}",
            alert_type=AlertType.SYSTEM_ERROR,
            severity=AlertSeverity.CRITICAL,
            title=f"Erreur système: {component}",
            message=f"Erreur détectée dans le composant {component}: {error_message}",
            symbol="SYSTEM",
            metadata={
                'component': component,
                'error_message': error_message
            }
        )

        self._send_alert(alert)

    def _calculate_sentiment_change(self, old_sentiment: str, new_sentiment: str) -> float:
        """Calculer l'ampleur du changement de sentiment"""
        sentiment_values = {
            'bullish': 1.0,
            'neutral': 0.0,
            'bearish': -1.0
        }

        old_value = sentiment_values.get(old_sentiment, 0.0)
        new_value = sentiment_values.get(new_sentiment, 0.0)

        return abs(new_value - old_value)

    def _send_alert(self, alert: Alert):
        """Envoyer une alerte via tous les canaux configurés"""
        try:
            # Vérifier les limites quotidiennes
            today = datetime.now().date()
            if self.monitoring_state['last_reset_date'] != today:
                self.monitoring_state['daily_alert_count'] = 0
                self.monitoring_state['last_reset_date'] = today

            if self.monitoring_state['daily_alert_count'] >= self.thresholds['max_daily_alerts']:
                logger.warning("⚠️ Limite quotidienne d'alertes atteinte")
                return

            # Envoyer via chaque canal
            sent_count = 0
            for channel in self.alert_channels:
                if channel.send_alert(alert):
                    sent_count += 1

            if sent_count > 0:
                self.alerts.append(alert)
                self.alert_history.append(alert)
                self.monitoring_state['daily_alert_count'] += 1
                self.monitoring_state['last_alert_time'] = datetime.now()

                logger.info(f"🚨 Alerte envoyée: {alert.alert_id} ({sent_count} canaux)")
                self._save_alert_history()
            else:
                logger.warning(f"⚠️ Échec envoi alerte: {alert.alert_id}")

        except Exception as e:
            logger.error(f"❌ Erreur envoi alerte: {e}")

    def acknowledge_alert(self, alert_id: str) -> bool:
        """Marquer une alerte comme acquittée"""
        try:
            for alert in self.alerts:
                if alert.alert_id == alert_id:
                    alert.acknowledged = True
                    alert.acknowledged_at = datetime.now()
                    self._save_alert_history()
                    logger.info(f"✅ Alerte acquittée: {alert_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"❌ Erreur acquittement alerte: {e}")
            return False

    def get_active_alerts(self) -> List[Alert]:
        """Récupérer les alertes actives non acquittées"""
        return [alert for alert in self.alerts if not alert.acknowledged]

    def get_alert_history(self, days: int = 7) -> List[Alert]:
        """Récupérer l'historique des alertes"""
        cutoff_date = datetime.now() - timedelta(days=days)
        return [alert for alert in self.alert_history if alert.timestamp >= cutoff_date]

    def _load_alert_history(self):
        """Charger l'historique des alertes depuis le fichier"""
        try:
            history_file = "logs/alert_history.json"
            if os.path.exists(history_file):
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)

                self.alert_history = []
                for alert_data in history_data:
                    alert_data['alert_type'] = AlertType(alert_data['alert_type'])
                    alert_data['severity'] = AlertSeverity(alert_data['severity'])
                    alert_data['timestamp'] = datetime.fromisoformat(alert_data['timestamp'])
                    if alert_data.get('acknowledged_at'):
                        alert_data['acknowledged_at'] = datetime.fromisoformat(alert_data['acknowledged_at'])

                    alert = Alert(**alert_data)
                    self.alert_history.append(alert)

                logger.info(f"📚 {len(self.alert_history)} alertes chargées depuis l'historique")

        except Exception as e:
            logger.error(f"❌ Erreur chargement historique alertes: {e}")

    def _save_alert_history(self):
        """Sauvegarder l'historique des alertes"""
        try:
            os.makedirs("logs", exist_ok=True)
            history_file = "logs/alert_history.json"

            history_data = [alert.to_dict() for alert in self.alert_history[-1000:]]  # Garder les 1000 dernières

            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, indent=2, default=str)

        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde historique alertes: {e}")

    def get_alert_stats(self) -> Dict:
        """Obtenir les statistiques des alertes"""
        try:
            history = self.get_alert_history(days=30)

            stats = {
                'total_alerts': len(history),
                'active_alerts': len(self.get_active_alerts()),
                'alerts_by_type': {},
                'alerts_by_severity': {},
                'daily_average': len(history) / 30
            }

            for alert in history:
                # Par type
                alert_type = alert.alert_type.value
                stats['alerts_by_type'][alert_type] = stats['alerts_by_type'].get(alert_type, 0) + 1

                # Par sévérité
                severity = alert.severity.value
                stats['alerts_by_severity'][severity] = stats['alerts_by_severity'].get(severity, 0) + 1

            return stats

        except Exception as e:
            logger.error(f"❌ Erreur calcul statistiques alertes: {e}")
            return {}


# Test du système d'alertes
if __name__ == "__main__":
    # Configuration de test
    config = {
        'alerts': {
            'thresholds': {
                'sentiment_change_threshold': 0.3,
                'macro_change_threshold': 0.5,
                'max_daily_alerts': 10,
                'cooldown_minutes': 5
            },
            'channels': {
                'telegram': {
                    'enabled': False,  # Désactiver pour le test
                    'bot_token': os.getenv('TELEGRAM_BOT_TOKEN'),
                    'chat_id': os.getenv('TELEGRAM_CHAT_ID')
                },
                'email': {
                    'enabled': False,  # Désactiver pour le test
                    'smtp_server': 'smtp.gmail.com',
                    'smtp_port': 587,
                    'username': os.getenv('SMTP_USERNAME'),
                    'password': os.getenv('SMTP_PASSWORD'),
                    'recipients': ['test@example.com']
                }
            }
        }
    }

    print("🧪 Test du système d'alertes avancées...")

    # Initialiser le système
    alert_system = AdvancedAlertSystem(config)

    # Test alerte sentiment
    print("  📊 Test alerte changement sentiment...")
    sentiment_data = {
        'sentiment': 'bullish',
        'confidence': 0.8,
        'articles_analyzed': 15
    }
    alert_system.check_sentiment_alerts(sentiment_data)

    # Test alerte macro
    print("  📈 Test alerte indicateur macro...")
    macro_data = {
        'indicators': {
            'us_inflation': {
                'value': 3.5,
                'change': 0.3,
                'description': 'US CPI',
                'series_id': 'CPIAUCSL'
            }
        }
    }
    alert_system.check_macro_alerts(macro_data)

    # Test alerte trading
    print("  🎯 Test alerte signal trading...")
    analysis_data = {
        'final_recommendation': 'STRONG_BUY',
        'confidence_score': 0.85,
        'scores': {
            'macro_score': 0.6,
            'sentiment_score': 0.4
        }
    }
    alert_system.check_trading_signal_alerts(analysis_data)

    # Statistiques
    stats = alert_system.get_alert_stats()
    print(f"  📊 Statistiques: {stats}")

    print("✅ Tests terminés!")