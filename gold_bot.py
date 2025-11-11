"""
Bot de Trading GOLD - Version Unique Unifiée
Combine tous les modules existants + améliorations intelligentes
Utilise vos modèles déjà entraînés
"""

import yaml
import logging
import time
import os
from datetime import datetime, timedelta
import pandas as pd
from colorlog import ColoredFormatter
import threading
import subprocess
import json

# Modules core (toujours présents)
from core.mt5_connector import MT5Connector
from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel
from core.news_detector import EconomicNewsDetector
from core.failure_analyzer import TradingFailureAnalyzer
from core.online_learning import OnlineLearningModel, HybridLearningSystem

# Modules avancés (optionnels)
try:
    from core.advanced_ai_model import AdvancedAIModel
    ADVANCED_AI_AVAILABLE = True
except ImportError:
    ADVANCED_AI_AVAILABLE = False

try:
    from strategies.market_intelligence import MarketIntelligence
    MARKET_INTEL_AVAILABLE = True
except ImportError:
    MARKET_INTEL_AVAILABLE = False

try:
    from strategies.advanced_risk_manager import AdvancedRiskManager
    ADVANCED_RISK_AVAILABLE = True
except ImportError:
    ADVANCED_RISK_AVAILABLE = False

try:
    from strategies.scalping_strategy import ScalpingStrategy
    SCALPING_AVAILABLE = True
except ImportError:
    SCALPING_AVAILABLE = False

# Nouveaux modules (Telegram + Dashboard)
try:
    from core.telegram_notifier import TelegramNotifier
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

try:
    from core.web_dashboard import TradingDashboard
    DASHBOARD_AVAILABLE = True
except ImportError:
    DASHBOARD_AVAILABLE = False


class GoldTradingBot:
    """Bot de trading GOLD unifié - Version unique optimisée"""

    def __init__(self, config_file='config.yaml'):
        # Charger configuration
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Setup logging
        self._setup_logging()
        self._load_capital_profile()

        # === MODULES CORE (VOS modules existants) ===
        self.mt5 = MT5Connector(self.config['mt5'])
        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])
        logger.info("✅ Modèle ML chargé (vos entraînements)")

        # News detector
        if self.config['news']['enabled']:
            self.news_detector = EconomicNewsDetector(self.config['news'])
            logger.info("📰 Détection de News activée")
        else:
            self.news_detector = None

        # Failure analyzer (apprentissage des échecs)
        self.failure_analyzer = TradingFailureAnalyzer(self.config)
        logger.info("🔍 Analyseur d'échecs activé")

        # Online Learning Model (apprentissage en temps réel)
        self.online_model = OnlineLearningModel(self.config)
        logger.info("🧠 Apprentissage online activé")

        # Système hybride (batch + online)
        self.hybrid_system = HybridLearningSystem(self.config, self.ml_model, self.online_model)
        logger.info("🔄 Système hybride ML activé")

        # Telegram Notifier (NOUVEAU)
        self.telegram = None
        if TELEGRAM_AVAILABLE and self.config.get('notifications', {}).get('enabled', False):
            self.telegram = TelegramNotifier(self.config)

        # Dashboard Web (NOUVEAU)
        self.dashboard = None
        if DASHBOARD_AVAILABLE and self.config.get('dashboard', {}).get('enabled', False):
            self.dashboard = TradingDashboard(self.config, bot_instance=self)

        # === MODULES AVANCÉS (Améliorations optionnelles) ===
        self.ai_model = None
        self.market_intel = None
        self.scalping_strategy = None
        self.risk_manager = None
        self.use_advanced_features = False

        # Essayer de charger les modules avancés (APRÈS chargement du profil)
        self._load_advanced_modules()

        # État du bot
        self.is_running = False
        self.daily_trades = 0
        self.daily_profit = 0
        self.start_balance = 0
        self.current_balance = 0
        self.open_positions = {}
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.last_news_check = None

        # Système de fréquence progressive pour apprentissage
        self.bot_start_time = datetime.now()
        self.adaptive_frequency_enabled = self.config.get('trading', {}).get('adaptive_frequency', {}).get('enabled', True)
        self.initial_interval = self.config.get('trading', {}).get('adaptive_frequency', {}).get('initial_interval_seconds', 60)
        self.max_interval = self.config.get('trading', {}).get('adaptive_frequency', {}).get('max_interval_seconds', 300)
        self.increase_after_trades = self.config.get('trading', {}).get('adaptive_frequency', {}).get('increase_after_trades', 20)
        self.increase_step = self.config.get('trading', {}).get('adaptive_frequency', {}).get('increase_step_seconds', 60)

        # Réentraînement automatique
        self.auto_retrain_enabled = self.config.get('auto_retraining', {}).get('enabled', False)
        self.retrain_interval_hours = self.config.get('auto_retraining', {}).get('retrain_interval_hours', 24)
        self.retrain_min_trades = self.config.get('auto_retraining', {}).get('retrain_min_trades', 10)
        self.last_retrain_time = None
        self.retrain_thread = None
        self.is_retraining = False
        self.trades_since_retrain = 0
        
        # Téléchargement automatique de données
        self.auto_download_enabled = self.config.get('auto_retraining', {}).get('auto_download_data', True)
        self.download_interval_hours = self.config.get('auto_retraining', {}).get('download_interval_hours', 12)
        self.download_candles_count = self.config.get('auto_retraining', {}).get('download_candles_count', 50000)
        self.download_timeframe = self.config.get('auto_retraining', {}).get('download_timeframe', 'H1')
        self.last_download_time = None
        self.download_thread = None
        self.is_downloading = False

        # Charger statistiques persistantes
        self.load_persistent_stats()

        logger.info("🚀 Bot de Trading GOLD initialisé")

    def _get_adaptive_interval(self):
        """
        Calculer l'intervalle d'analyse adaptatif basé sur le nombre de trades
        Commence rapide (1 trade/min) puis ralentit progressivement
        """
        if not self.adaptive_frequency_enabled:
            return self.max_interval

        # Calculer le palier basé sur le nombre de trades
        trade_tier = self.total_trades // self.increase_after_trades

        # Calculer l'intervalle progressif
        current_interval = self.initial_interval + (trade_tier * self.increase_step)

        # Plafonner à max_interval
        current_interval = min(current_interval, self.max_interval)

        return current_interval

    def _load_advanced_modules(self):
        """Charger modules avancés si disponibles"""
        modules_loaded = []

        # IA Avancée (LSTM)
        if ADVANCED_AI_AVAILABLE:
            try:
                self.ai_model = AdvancedAIModel(self.config['model'])
                modules_loaded.append("IA LSTM")
            except Exception as e:
                logger.debug(f"IA Avancée non disponible: {e}")

        # Intelligence de Marché
        if MARKET_INTEL_AVAILABLE:
            try:
                self.market_intel = MarketIntelligence(self.config)
                modules_loaded.append("Market Intelligence")
            except Exception as e:
                logger.debug(f"Market Intel non disponible: {e}")

        # Risk Manager Avancé
        if ADVANCED_RISK_AVAILABLE:
            try:
                self.risk_manager = AdvancedRiskManager(self.config)
                modules_loaded.append("Kelly Criterion")
            except Exception as e:
                logger.debug(f"Risk Manager non disponible: {e}")

        # Scalping Strategy
        profile_name = self.config['trading'].get('capital_profile', 'medium')
        if SCALPING_AVAILABLE and profile_name == 'scalping':
            try:
                self.scalping_strategy = ScalpingStrategy(self.config)
                modules_loaded.append("Scalping M5/M15")
            except Exception as e:
                logger.debug(f"Scalping non disponible: {e}")
            except Exception as e:
                logger.debug(f"Risk Manager non disponible: {e}")

        if modules_loaded:
            self.use_advanced_features = True
            logger.info(f"⚡ Modules avancés: {', '.join(modules_loaded)}")
        else:
            logger.info("ℹ️  Mode standard (pas de modules avancés)")

    def _load_capital_profile(self):
        """Charger le profil de capital"""
        profile_name = self.config['trading'].get('capital_profile', 'medium')

        if 'capital_profiles' not in self.config:
            return

        if profile_name not in self.config['capital_profiles']:
            profile_name = 'medium'

        profile = self.config['capital_profiles'][profile_name]

        for key, value in profile.items():
            self.config['strategy'][key] = value

        logger.info(f"💼 Profil: {profile_name.upper()} | Risque: {profile['risk_per_trade_percent']}% | TP/SL: {profile['take_profit_pips']}/{profile['stop_loss_pips']} pips")

    def _setup_logging(self):
        """Configurer le logging coloré"""
        global logger

        os.makedirs('logs', exist_ok=True)

        formatter = ColoredFormatter(
            "%(log_color)s%(asctime)s - %(levelname)s - %(message)s",
            datefmt='%Y-%m-%d %H:%M:%S',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        if self.config['logging']['log_to_file']:
            file_handler = logging.FileHandler('logs/gold_bot.log', encoding='utf-8')
            file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))

        logger = logging.getLogger(__name__)
        logger.setLevel(self.config['logging']['level'])
        logger.addHandler(console_handler)

        if self.config['logging']['log_to_file']:
            logger.addHandler(file_handler)

    def load_persistent_stats(self):
        """Charger les statistiques persistantes depuis un fichier JSON"""
        stats_file = 'data/bot_stats.json'
        try:
            if os.path.exists(stats_file):
                with open(stats_file, 'r', encoding='utf-8') as f:
                    stats = json.load(f)

                # Restaurer les statistiques
                self.total_trades = stats.get('total_trades', 0)
                self.winning_trades = stats.get('winning_trades', 0)
                self.losing_trades = stats.get('losing_trades', 0)
                self.trades_since_retrain = stats.get('trades_since_retrain', 0)
                # 🔄 AJOUT: Restaurer statistiques journalières
                self.daily_trades = stats.get('daily_trades', 0)
                self.daily_profit = stats.get('daily_profit', 0.0)

                # Restaurer les timestamps
                if stats.get('last_retrain_time'):
                    self.last_retrain_time = datetime.fromisoformat(stats['last_retrain_time'])
                if stats.get('last_download_time'):
                    self.last_download_time = datetime.fromisoformat(stats['last_download_time'])

                logger.info(f"📊 Statistiques chargées: {self.total_trades} trades total")
            else:
                logger.info("ℹ️ Aucune statistique persistante trouvée (premier lancement)")
        except Exception as e:
            logger.warning(f"⚠️ Erreur chargement stats persistantes: {e}")

    def save_persistent_stats(self):
        """Sauvegarder les statistiques persistantes dans un fichier JSON"""
        stats_file = 'data/bot_stats.json'
        try:
            os.makedirs('data', exist_ok=True)

            stats = {
                'total_trades': self.total_trades,
                'winning_trades': self.winning_trades,
                'losing_trades': self.losing_trades,
                'trades_since_retrain': self.trades_since_retrain,
                # 🔄 AJOUT: Statistiques journalières persistantes
                'daily_trades': self.daily_trades,
                'daily_profit': self.daily_profit,
                'last_retrain_time': self.last_retrain_time.isoformat() if self.last_retrain_time else None,
                'last_download_time': self.last_download_time.isoformat() if self.last_download_time else None,
                'last_save': datetime.now().isoformat()
            }

            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, indent=2, ensure_ascii=False)

            logger.debug("💾 Statistiques sauvegardées")
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde stats: {e}")

    def connect(self):
        """Se connecter à MT5"""
        logger.info("🔌 Connexion à MetaTrader 5...")

        login = self.config['mt5'].get('login', 0)
        password = self.config['mt5'].get('password', '')
        server = self.config['mt5'].get('server', '')

        if login == 0:
            if self.mt5.connect():
                balance = self.mt5.get_balance()
                if balance:
                    self.start_balance = balance
                    self.current_balance = balance
                    if self.risk_manager:
                        self.risk_manager.update_equity(balance)
                    logger.info(f"✅ Connecté | Solde: {balance:.2f} USD")
                    return True
        else:
            if self.mt5.connect(login=login, password=password, server=server):
                balance = self.mt5.get_balance()
                if balance:
                    self.start_balance = balance
                    self.current_balance = balance
                    if self.risk_manager:
                        self.risk_manager.update_equity(balance)
                    return True

        logger.error("❌ Échec connexion MT5")
        return False

    def load_or_train_model(self):
        """Charger les modèles (vos modèles existants en priorité)"""
        logger.info("🤖 Chargement des modèles ML...")

        # Charger votre modèle existant
        if self.ml_model.load_model():
            logger.info("✅ Modèle ML chargé (model_advanced_latest.pkl)")
        else:
            logger.warning("⚠️ Aucun modèle - Lancez master_training.py ou train_from_csv.py")
            return False

        # Charger IA avancée si disponible
        if self.ai_model:
            if self.ai_model.load_model():
                logger.info("✅ IA LSTM chargée")
            else:
                logger.info("ℹ️  IA LSTM non trouvée (ML classique uniquement)")
                self.ai_model = None

        return True

    def can_trade(self):
        """Vérifier si on peut trader"""
        # Vérifier news
        if self.news_detector:
            should_stop, reason, _ = self.news_detector.should_stop_trading()
            if should_stop:
                return False, reason

        # Vérifier horaires
        if self.config['trading_hours']['enabled']:
            now = datetime.utcnow()
            start_hour = self.config['trading_hours']['start_hour']
            end_hour = self.config['trading_hours']['end_hour']

            if not (start_hour <= now.hour < end_hour):
                return False, "Hors horaires"

            if self.config['trading_hours']['avoid_weekends'] and now.weekday() >= 5:
                return False, "Week-end"

        # Vérifier limites avec risk manager si disponible
        if self.risk_manager:
            return self.risk_manager.should_open_new_position(
                self.current_balance,
                len(self.open_positions),
                self.daily_trades,
                self.daily_profit
            )
        else:
            # Vérifications basiques
            if self.daily_trades >= self.config['strategy']['max_daily_trades']:
                return False, "Limite trades/jour"

            max_loss = self.config['strategy']['max_daily_loss_percent'] / 100
            if self.daily_profit / self.start_balance < -max_loss:
                return False, "Perte journalière limite"

            return True, "OK"

    def _apply_scalping_filters(self, df):
        """Appliquer les filtres intelligents de scalping"""
        try:
            latest = df.iloc[-1]
            prev = df.iloc[-2] if len(df) > 1 else latest

            # === FILTRE 1: ANALYSE DE TENDANCE ===
            # EMA cross (21 vs 50)
            ema_fast = latest.get('ema_fast', latest['close'])
            ema_medium = latest.get('ema_medium', latest['close'])
            ema_slow = latest.get('ema_slow', latest['close'])

            # Tendance haussière: EMA21 > EMA50 et EMA50 > EMA200
            bullish_trend = ema_fast > ema_medium > ema_slow
            # Tendance baissière: EMA21 < EMA50 < EMA200
            bearish_trend = ema_fast < ema_medium < ema_slow

            if not (bullish_trend or bearish_trend):
                logger.debug("⏭️  Pas de tendance claire (EMA)")
                return False

            # === FILTRE 2: ADX (force de tendance) ===
            adx = latest.get('adx', 20)
            if adx < 15:  # Tendance trop faible - SEUIL RÉDUIT
                logger.debug(f"⏭️  Tendance trop faible (ADX: {adx:.1f})")
                return False

            # === FILTRE 3: CONVERGENCE D'INDICATEURS ===
            rsi = latest.get('rsi', 50)
            macd = latest.get('macd', 0)
            macd_signal = latest.get('macd_signal', 0)
            macd_hist = latest.get('macd_diff', 0)  # Correction: utiliser macd_diff

            # Bollinger Bands
            bb_upper = latest.get('bb_upper', latest['close'] * 1.02)
            bb_lower = latest.get('bb_lower', latest['close'] * 0.98)
            bb_middle = latest.get('bb_middle', latest['close'])
            bb_width = latest.get('bb_width', 0.04)

            # Pour CALL (achat): tendance haussière + confirmation
            if bullish_trend:
                # RSI pas en surachat (>70 = surachat)
                if rsi > 70:
                    logger.debug(f"⏭️  RSI suracheté ({rsi:.1f}) pour CALL")
                    return False

                # MACD positif et histogramme croissant
                if macd < macd_signal or macd_hist < 0:
                    logger.debug(f"⏭️  MACD négatif pour CALL (MACD: {macd:.4f}, Signal: {macd_signal:.4f})")
                    return False

                # Prix près du support (Bollinger inférieur)
                if latest['close'] > bb_middle:
                    logger.debug(f"⏭️  Prix trop haut pour CALL (close: {latest['close']:.2f}, BB_mid: {bb_middle:.2f})")
                    return False

            # Pour PUT (vente): tendance baissière + confirmation
            elif bearish_trend:
                # RSI pas en survente (<30 = survente)
                if rsi < 30:
                    logger.debug(f"⏭️  RSI survendu ({rsi:.1f}) pour PUT")
                    return False

                # MACD négatif et histogramme décroissant
                if macd > macd_signal or macd_hist > 0:
                    logger.debug(f"⏭️  MACD positif pour PUT (MACD: {macd:.4f}, Signal: {macd_signal:.4f})")
                    return False

                # Prix près de la résistance (Bollinger supérieur)
                if latest['close'] < bb_middle:
                    logger.debug(f"⏭️  Prix trop bas pour PUT (close: {latest['close']:.2f}, BB_mid: {bb_middle:.2f})")
                    return False

            # === FILTRE 4: VOLATILITÉ OPTIMALE ===
            atr = latest.get('atr', 2.0)
            atr_mean = df['atr'].tail(20).mean() if 'atr' in df.columns else 2.0

            # Volatilité modérée (pas trop calme, pas trop agitée)
            if atr < atr_mean * 0.3:  # Trop calme - SEUIL RÉDUIT
                logger.debug(f"⏭️  Marché trop calme (ATR: {atr:.2f} < {atr_mean*0.3:.2f})")
                return False
            elif atr > atr_mean * 3.0:  # Trop volatil - SEUIL AUGMENTÉ
                logger.debug(f"⏭️  Trop volatil (ATR: {atr:.2f} > {atr_mean*3.0:.2f})")
                return False

            # Bollinger Bands pas trop serrées (squeeze = faible volatilité)
            if bb_width < 0.005:  # Bollinger squeeze - SEUIL RÉDUIT
                logger.debug(f"⏭️  Bollinger squeeze (width: {bb_width:.4f})")
                return False

            # === FILTRE 5: TIMING DE MARCHÉ ===
            current_hour = datetime.now().hour

            # Éviter les heures de faible liquidité (22h-2h UTC = 0h-4h Paris)
            if 22 <= current_hour <= 2:
                logger.debug(f"⏭️  Faible liquidité (heure: {current_hour}h)")
                return False

            # Privilégier les heures de forte activité (8h-16h UTC = 10h-18h Paris)
            high_activity = 8 <= current_hour <= 16

            # === FILTRE 6: MOMENTUM ===
            # Vérifier que le momentum va dans le sens de la tendance
            close_change = (latest['close'] - prev['close']) / prev['close'] * 100

            if bullish_trend and close_change < -0.1:  # Tendance up mais mouvement down - SEUIL RÉDUIT
                logger.debug(f"⏭️  Momentum contre tendance UP ({close_change:.2f}%)")
                return False
            elif bearish_trend and close_change > 0.1:  # Tendance down mais mouvement up - SEUIL RÉDUIT
                logger.debug(f"⏭️  Momentum contre tendance DOWN ({close_change:.2f}%)")
                return False

            # === VALIDATION RÉUSSIE ===
            trend_direction = "HAUSSIÈRE" if bullish_trend else "BAISSIÈRE"
            logger.info(f"🎯 Filtres scalping validés | Tendance: {trend_direction} | RSI: {rsi:.1f} | ATR: {atr:.2f}")
            return True

        except Exception as e:
            logger.warning(f"⚠️ Erreur filtres scalping: {e}")
            return False  # En cas d'erreur, rejeter le signal

    def analyze_market(self):
        """Analyser le marché (mode hybride intelligent)"""
        try:
            lookback = self.config['model']['lookback_candles']
            # Récupérer plus de données pour compenser la perte après indicateurs
            count_needed = lookback + 250  # Beaucoup plus de marge
            
            df = self.mt5.get_candles(
                timeframe=self.config['strategy']['timeframe'],
                count=count_needed
            )

            if df is None or len(df) < count_needed // 2:
                logger.warning(f"❌ Pas assez de données: {len(df) if df is not None else 0} / {count_needed}")
                return None

            # Ajouter indicateurs
            df_with_indicators = self.indicators.add_all_indicators(df)
            if df_with_indicators is None or len(df_with_indicators) < lookback + 10:
                logger.warning(f"❌ Pas assez de données après indicateurs: {len(df_with_indicators) if df_with_indicators is not None else 0} / {lookback + 10}")
                return None

            logger.info(f"📊 Données disponibles: {len(df_with_indicators)} lignes pour ML")

            # 🔄 CALCUL ATR TÔT pour éviter l'erreur de variable non définie
            atr = df_with_indicators['atr'].iloc[-1] if 'atr' in df_with_indicators.columns else 2.0

            # Récupérer prix actuels pour les features online
            bid, ask = self.mt5.get_current_price()

            # === FILTRES SCALPING INTELLIGENTS ===
            if not self._apply_scalping_filters(df_with_indicators):
                return None

            # === PRÉDICTION HYBRIDE (Batch + Online) ===
            min_confidence = self.config['model'].get('min_confidence', 0.60)
            # 🔄 AUGMENTATION SEUIL CONFIANCE POUR SCALPING
            scalping_min_confidence = max(min_confidence, 0.75)  # Au moins 75% pour scalping intelligent

            should_trade_batch, direction_batch, confidence_batch = self.ml_model.should_trade(df_with_indicators, scalping_min_confidence)

            if not should_trade_batch:
                # Pas de signal batch - silence complet en arrière-plan
                return None

            # Prédiction online pour complément
            features_for_online = self._extract_features_from_signal({
                'confidence': confidence_batch,
                'atr': atr,  # Maintenant ATR est défini
                'bid': bid,
                'ask': ask
            })

            online_signal = None
            if features_for_online and self.online_model.is_fitted:
                try:
                    online_proba = self.online_model.predict_proba(features_for_online)
                    online_signal = 1 if online_proba[1] > 0.5 else 0  # 1=BUY, 0=SELL
                    online_confidence = abs(online_proba[1] - 0.5) * 2  # Confiance 0-1
                except Exception as e:
                    logger.debug(f"Online prediction failed: {e}")
                    online_signal = None

            # Décision finale : privilégier le batch mais ajuster avec online
            final_direction = direction_batch
            final_confidence = confidence_batch

            # 🔄 S'assurer que final_confidence est un nombre
            if isinstance(final_confidence, str):
                import re
                match = re.search(r'(\d+\.\d+)', final_confidence)
                if match:
                    final_confidence = float(match.group(1))
                else:
                    logger.warning(f"⚠️ Impossible d'extraire confiance de: {final_confidence}")
                    return None
            elif not isinstance(final_confidence, (int, float)):
                final_confidence = float(final_confidence) if final_confidence is not None else 0.5

            if online_signal is not None:
                online_direction = "CALL" if online_signal == 1 else "SELL"

                # Si les deux modèles sont d'accord, booster la confiance
                if direction_batch == online_direction:
                    final_confidence = min(1.0, confidence_batch * 1.2)  # +20% si accord
                    logger.info(f"   🤝 ML + Online alignés → Confiance: {final_confidence:.2%}")
                else:
                    # Désaccord : réduire confiance et garder direction batch (plus stable)
                    final_confidence = confidence_batch * 0.8  # -20% si désaccord
                    logger.info(f"   ⚠️ Désaccord ML/Online → Confiance ajustée: {final_confidence:.2%}")

            should_trade = final_confidence >= scalping_min_confidence
            if not should_trade:
                return None

            # === AMÉLIORATION: IA Avancée ===
            if self.ai_model:
                try:
                    # 🔧 FIX: IA avancée utilise seulement les données H1 (pas multi-timeframe)
                    should_trade_ai, direction_ai, confidence_ai = self.ai_model.should_trade(df_with_indicators)

                    # � COMPROMIS: Accord souhaité mais pas obligatoire
                    if should_trade_ai and final_direction == direction_ai:
                        final_confidence = min(1.0, (final_confidence + confidence_ai) / 2 * 1.1)
                        logger.info(f"   ✅ ML + IA alignés → Confiance: {final_confidence:.2%}")
                    elif should_trade_ai and final_direction != direction_ai:
                        final_confidence *= 0.8  # 🔄 PÉNALITÉ moins sévère
                        logger.info(f"   ⚠️ Désaccord ML/IA → Confiance ajustée: {final_confidence:.2%}")
                    else:
                        final_confidence *= 0.9  # � PÉNALITÉ légère si IA négative
                        logger.info(f"   🤔 IA négative → Confiance ajustée: {final_confidence:.2%}")
                except Exception as e:
                    logger.warning(f"   ⚠️ IA indisponible ({e}) → Signal rejeté (mode fiable)")
                    return None  # 🔒 Rejet si IA ne fonctionne pas

            # === AMÉLIORATION: Market Intelligence ===
            regime = 'NORMAL'
            if self.market_intel:
                try:
                    regime = self.market_intel.detect_market_regime(df_with_indicators)
                    signal_value = 1 if final_direction == "CALL" else -1
                    _, final_confidence = self.market_intel.adjust_signal_with_correlations(signal_value, final_confidence)
                except:
                    pass

            # Vérifier confiance minimum APRÈS tous les ajustements
            if final_confidence < scalping_min_confidence:
                return None

            # 🔄 FILTRES VOLATILITÉ assouplis (MODE ACTIF) - ATR déjà calculé plus haut
            atr_mean = df_with_indicators['atr'].tail(20).mean() if 'atr' in df_with_indicators.columns else 2.0

            if atr > atr_mean * 2.5:  # 🔄 Seuil plus permissif
                logger.info(f"   ⚠️ Trop volatil (ATR: {atr:.2f} > {atr_mean*2.5:.2f}) → Signal rejeté")
                return None
            # Supprimé le filtre "trop calme" pour plus de trades
            # bid, ask = self.mt5.get_current_price()  # 🔄 DÉPLACÉ PLUS HAUT

            return {
                'direction': final_direction,
                'confidence': final_confidence,
                'regime': regime,
                'bid': bid,
                'ask': ask,
                'atr': atr
            }

        except Exception as e:
            logger.error(f"❌ Erreur analyse: {e}")
            return None

    def calculate_position_size(self, signal):
        """Calculer taille de position"""
        if self.risk_manager:
            try:
                sl_pips = self.config['strategy']['stop_loss_pips']
                return self.risk_manager.calculate_position_size(
                    self.current_balance,
                    signal['confidence'],
                    sl_pips,
                    pip_value=1.0,
                    regime=signal['regime']
                )
            except:
                pass

        # Calcul basique
        if self.config['strategy'].get('use_fixed_lot', False):
            return self.config['strategy'].get('fixed_lot_size', 0.01)

        risk_percent = self.config['strategy']['risk_per_trade_percent'] / 100
        risk_amount = self.current_balance * risk_percent
        sl_pips = self.config['strategy']['stop_loss_pips']
        lots = risk_amount / (sl_pips * 1.0)

        lots = min(lots, self.config['strategy']['max_lots'])
        lots = max(lots, self.config['strategy']['min_lots'])

        return round(lots, 2)

    def calculate_tp_sl(self, signal, entry_price, direction):
        """Calculer TP/SL"""
        if self.risk_manager:
            try:
                return self.risk_manager.calculate_optimal_tp_sl(
                    entry_price, direction, signal['atr'], signal['confidence']
                )
            except:
                pass

        # Calcul basique
        tp_pips = self.config['strategy']['take_profit_pips']
        sl_pips = self.config['strategy']['stop_loss_pips']
        pip_size = 0.10

        if direction == "BUY":
            tp_price = entry_price + (tp_pips * pip_size)
            sl_price = entry_price - (sl_pips * pip_size)
        else:
            tp_price = entry_price - (tp_pips * pip_size)
            sl_price = entry_price + (sl_pips * pip_size)

        return tp_price, sl_price, tp_pips, sl_pips

    def open_position(self, signal):
        """Ouvrir une position avec apprentissage des échecs"""
        try:
            # Vérifier les patterns d'échec appris
            current_price = (signal['bid'], signal['ask'])
            trading_context = {
                'volatility': signal.get('atr', 0),
                'spread': signal['ask'] - signal['bid'],
                'ml_confidence': signal['confidence'],
                'time_of_day': datetime.now().hour
            }
            
            should_avoid, avoid_reason = self.failure_analyzer.should_avoid_trading(trading_context)
            if should_avoid:
                logger.warning(f"🚫 Trading évité: {avoid_reason}")
                return None
            
            direction = "BUY" if signal['direction'] == "CALL" else "SELL"
            entry_price = signal['ask'] if direction == "BUY" else signal['bid']

            tp_price, sl_price, tp_pips, sl_pips = self.calculate_tp_sl(signal, entry_price, direction)
            lot_size = self.calculate_position_size(signal)

            logger.info(f"📈 {direction} | Lots: {lot_size} | Conf: {signal['confidence']:.2%} | Régime: {signal['regime']}")
            logger.info(f"   TP: {tp_pips} pips | SL: {sl_pips} pips | R/R: {tp_pips/sl_pips:.2f}")

            ticket = self.mt5.open_position(
                direction=direction,
                lots=lot_size,
                sl_pips=sl_pips,
                tp_pips=tp_pips,
                comment=f"GoldBot {signal['confidence']:.0%}"
            )

            if ticket:
                self.open_positions[ticket] = {
                    'ticket': ticket,
                    'direction': direction,
                    'lots': lot_size,
                    'entry_time': datetime.now(),
                    'entry_price': entry_price,
                    'take_profit': tp_price,
                    'stop_loss': sl_price,
                    'confidence': signal['confidence'],
                    'signal': signal  # Sauvegarder le signal pour analyse future
                }

                self.daily_trades += 1
                self.total_trades += 1
                self.trades_since_retrain += 1

                # Notification Telegram - Trade ouvert
                if self.telegram and self.config.get('notifications', {}).get('notify_trades_opened', True):
                    trade_info = {
                        'symbol': self.config['mt5']['symbol'],
                        'direction': direction,
                        'lots': lot_size,
                        'entry_price': entry_price,
                        'take_profit': tp_price,
                        'stop_loss': sl_price,
                        'risk_reward': tp_pips / sl_pips,
                        'ml_confidence': signal['confidence']
                    }
                    self.telegram.send_trade_opened(trade_info)

                return ticket
            else:
                # APPRENTISSAGE D'ÉCHEC - Ordre rejeté
                failure_data = {
                    'type': 'ORDER_REJECTED',
                    'message': 'Ordre rejeté par le broker',
                    'price': current_price,
                    'spread': trading_context['spread'],
                    'volatility': trading_context.get('volatility', 0),
                    'ml_confidence': signal['confidence'],
                    'direction': direction,
                    'lot_size': lot_size,
                    'tp_pips': tp_pips,
                    'sl_pips': sl_pips,
                    'balance': self.mt5.get_balance(),
                    'trades_today': self.daily_trades,
                    'indicators': signal.get('technical_data', {}),
                    'news': {}  # À compléter avec contexte news si disponible
                }
                
                self.failure_analyzer.log_trading_failure(failure_data)
                logger.error(f"❌ Ordre {direction} rejeté - Apprentissage activé")

        except Exception as e:
            logger.error(f"❌ Erreur ouverture: {e}")

        return None

    def monitor_positions(self):
        """Surveiller les positions"""
        if len(self.open_positions) == 0:
            return

        mt5_positions = self.mt5.get_open_positions()
        mt5_tickets = {pos.ticket for pos in mt5_positions}

        for ticket in list(self.open_positions.keys()):
            if ticket not in mt5_tickets:
                self._handle_closed_position(ticket)

    def _handle_closed_position(self, ticket):
        """Gérer position fermée avec apprentissage online"""
        if ticket not in self.open_positions:
            return

        position = self.open_positions[ticket]

        new_balance = self.mt5.get_balance()
        if new_balance:
            profit = new_balance - self.current_balance
            self.current_balance = new_balance
            self.daily_profit += profit

            if self.risk_manager:
                self.risk_manager.record_trade(
                    position['entry_price'],
                    position.get('exit_price', position['entry_price']),
                    position['direction'],
                    position['lots'],
                    profit
                )
                self.risk_manager.update_equity(new_balance)

            # === APPRENTISSAGE ONLINE ===
            # Apprendre du résultat du trade
            if 'signal' in position and position['signal']:
                signal = position['signal']
                # Extraire les features utilisées pour la prédiction
                features = self._extract_features_from_signal(signal)
                
                if features:
                    # Apprendre du trade (profit positif = bon trade, négatif = mauvais)
                    success = self.online_model.learn_from_trade(features, profit)
                    if success:
                        logger.info(f"🧠 Bot a appris du trade: {'✅' if profit > 0 else '❌'} {profit:+.2f} USD")
                        
                        # Afficher métriques d'apprentissage
                        stats = self.online_model.get_current_stats()
                        logger.info(f"   📊 Précision online: {stats['accuracy']:.2%} | Trades appris: {stats['total_predictions']}")

            if profit > 0:
                self.winning_trades += 1
                logger.info(f"✅ Position {ticket} | Profit: +{profit:.2f} USD | Solde: {self.current_balance:.2f}")
            else:
                self.losing_trades += 1
                logger.info(f"❌ Position {ticket} | Perte: {profit:.2f} USD | Solde: {self.current_balance:.2f}")

            # Notification Telegram - Trade fermé
            if self.telegram and self.config.get('notifications', {}).get('notify_trades_closed', True):
                duration = datetime.now() - position['entry_time']
                exit_price = position['entry_price'] + (profit / position['lots'] / 10)  # Approximation

                trade_info = {
                    'symbol': self.config['mt5']['symbol'],
                    'direction': position.get('direction', 'N/A'),
                    'lots': position.get('lots', 0),
                    'entry_price': position.get('entry_price', 0),
                    'exit_price': exit_price,
                    'profit': profit,
                    'pips': profit / position.get('lots', 0.01) / 10,
                    'duration': str(duration).split('.')[0]  # Format HH:MM:SS
                }
                self.telegram.send_trade_closed(trade_info)

            # Sauvegarder dans l'historique persistant
            trade_info['timestamp'] = datetime.now().isoformat()
            self.save_trade_to_history(trade_info)

        del self.open_positions[ticket]

    def _extract_features_from_signal(self, signal):
        """Extraire les features du signal pour l'apprentissage online"""
        try:
            # Récupérer les données de marché récentes
            lookback = self.config['model']['lookback_candles']
            df = self.mt5.get_candles(
                timeframe=self.config['strategy']['timeframe'],
                count=lookback + 10
            )

            if df is None or len(df) < lookback:
                return None

            # Ajouter les indicateurs
            df_with_indicators = self.indicators.add_all_indicators(df)
            if df_with_indicators is None or len(df_with_indicators) < lookback:
                return None

            # Extraire les features de la dernière ligne (celle utilisée pour la prédiction)
            latest_data = df_with_indicators.iloc[-1]

            # Features principales pour l'apprentissage
            features = [
                latest_data.get('close', 0),
                latest_data.get('volume', 0),
                latest_data.get('rsi', 50),
                latest_data.get('macd', 0),
                latest_data.get('macd_signal', 0),
                latest_data.get('macd_hist', 0),
                latest_data.get('ema_fast', latest_data.get('close', 0)),
                latest_data.get('ema_medium', latest_data.get('close', 0)),
                latest_data.get('ema_slow', latest_data.get('close', 0)),
                latest_data.get('bb_upper', latest_data.get('close', 0)),
                latest_data.get('bb_middle', latest_data.get('close', 0)),
                latest_data.get('bb_lower', latest_data.get('close', 0)),
                latest_data.get('bb_width', 0),
                latest_data.get('atr', 1),
                signal.get('confidence', 0.5),
                signal.get('atr', 1),
                datetime.now().hour,  # Heure du trade
                datetime.now().weekday()  # Jour de la semaine
            ]

            # Remplacer les NaN par 0
            features = [0 if pd.isna(x) else x for x in features]

            return features

        except Exception as e:
            logger.error(f"❌ Erreur extraction features: {e}")
            return None

    def should_download_data(self):
        """Vérifier si on doit télécharger de nouvelles données"""
        if not self.auto_download_enabled:
            return False

        now = datetime.now()

        # Vérifier intervalle de temps
        if self.last_download_time is None:
            return True  # Premier téléchargement

        time_since_last_download = now - self.last_download_time
        return time_since_last_download >= timedelta(hours=self.download_interval_hours)

    def should_retrain(self):
        """Vérifier si on doit réentraîner le modèle"""
        if not self.auto_retrain_enabled:
            return False

        now = datetime.now()

        # Vérifier intervalle de temps
        if self.last_retrain_time is None:
            time_since_last_retrain = timedelta(hours=self.retrain_interval_hours + 1)
        else:
            time_since_last_retrain = now - self.last_retrain_time

        time_check = time_since_last_retrain >= timedelta(hours=self.retrain_interval_hours)

        # Vérifier nombre minimum de trades
        trades_check = self.trades_since_retrain >= self.retrain_min_trades

        return time_check and trades_check

    def start_background_download(self):
        """Lancer le téléchargement de données en arrière-plan"""
        if self.is_downloading:
            return

        logger.info("📥 Démarrage téléchargement automatique de données en arrière-plan...")

        self.is_downloading = True
        self.download_thread = threading.Thread(target=self._background_download_worker)
        self.download_thread.daemon = True
        self.download_thread.start()

    def start_background_retraining(self):
        """Lancer le réentraînement en arrière-plan"""
        if self.is_retraining:
            return

        logger.info("🔄 Démarrage réentraînement automatique en arrière-plan...")

        self.is_retraining = True
        self.retrain_thread = threading.Thread(target=self._background_retrain_worker)
        self.retrain_thread.daemon = True
        self.retrain_thread.start()

    def _background_download_worker(self):
        """Worker thread pour le téléchargement en arrière-plan"""
        try:
            logger.info("📊 Téléchargement automatique de données en cours...")

            # Générer le nom du fichier avec timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"gold_history_auto_{timestamp}.csv"
            filepath = os.path.join('data', filename)

            # Télécharger les données
            logger.info(f"📈 Téléchargement de {self.download_candles_count} bougies {self.download_timeframe}...")

            df = self.mt5.get_candles(
                timeframe=self.download_timeframe,
                count=self.download_candles_count
            )

            if df is None or len(df) == 0:
                logger.warning("❌ Échec téléchargement données MT5")
                return

            # Sauvegarder en CSV
            df.to_csv(filepath, index=False)
            logger.info(f"✅ Données sauvegardées: {filename} ({len(df)} lignes)")

            self.last_download_time = datetime.now()

        except Exception as e:
            logger.error(f"❌ Erreur téléchargement automatique: {e}")
        finally:
            self.is_downloading = False

    def _background_retrain_worker(self):
        """Worker thread pour le réentraînement en arrière-plan"""
        try:
            logger.info("🤖 Réentraînement automatique en cours...")

            # Utiliser le dernier fichier CSV disponible (incluant auto-téléchargés)
            csv_files = [f for f in os.listdir('data') if f.endswith('.csv')]
            if not csv_files:
                logger.warning("❌ Aucun fichier CSV trouvé pour réentraînement")
                return

            # Prendre le fichier le plus récent (date de modification)
            latest_csv = max(csv_files, key=lambda x: os.path.getctime(os.path.join('data', x)))
            csv_path = os.path.join('data', latest_csv)

            # Vérifier si c'est un fichier auto-téléchargé récent
            if latest_csv.startswith('gold_history_auto_'):
                logger.info(f"🎯 Utilisation données fraîches auto-téléchargées: {latest_csv}")
            else:
                logger.info(f"📊 Utilisation du fichier: {latest_csv}")

            # Lancer le réentraînement via subprocess
            result = subprocess.run([
                'python', 'train_from_csv.py', csv_path
            ], capture_output=True, text=True, cwd=os.getcwd())

            if result.returncode == 0:
                logger.info("✅ Réentraînement automatique terminé avec succès!")
                self.last_retrain_time = datetime.now()
                self.trades_since_retrain = 0

                # Recharger le modèle mis à jour
                if self.ml_model.load_model():
                    logger.info("🔄 Modèle mis à jour chargé!")
                else:
                    logger.warning("⚠️ Impossible de recharger le modèle mis à jour")

            else:
                logger.error(f"❌ Échec réentraînement: {result.stderr}")

        except Exception as e:
            logger.error(f"❌ Erreur réentraînement automatique: {e}")
        finally:
            self.is_retraining = False

    def save_trade_to_history(self, trade_info):
        """Sauvegarder un trade dans l'historique persistant"""
        try:
            # Créer le dossier logs s'il n'existe pas
            os.makedirs('logs', exist_ok=True)
            
            history_file = 'logs/trades_history.json'
            
            # Charger l'historique existant
            if os.path.exists(history_file):
                with open(history_file, 'r', encoding='utf-8') as f:
                    try:
                        history = json.load(f)
                    except json.JSONDecodeError:
                        history = []
            else:
                history = []
            
            # Ajouter le nouveau trade
            history.append(trade_info)
            
            # Garder seulement les 1000 derniers trades pour éviter un fichier trop gros
            if len(history) > 1000:
                history = history[-1000:]
            
            # Sauvegarder
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, default=str)
            
            logger.debug(f"💾 Trade sauvegardé dans l'historique: {trade_info.get('direction', 'N/A')} {trade_info.get('profit', 0):+.2f} USD")
            
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde historique trade: {e}")

    def run(self):
        """Lancer le bot avec réentraînement automatique"""
        logger.info("\n" + "="*70)
        logger.info("🚀 BOT DE TRADING GOLD - AVEC RÉENTRAÎNEMENT AUTO")
        logger.info("="*70)
        logger.info(f"Mode       : {self.config['trading']['mode'].upper()}")
        logger.info(f"Symbole    : {self.config['mt5']['symbol']}")
        logger.info(f"Timeframe  : {self.config['strategy']['timeframe']}")
        logger.info(f"ML         : Vos modèles entraînés ✅")
        logger.info(f"Avancé     : {'ACTIF' if self.use_advanced_features else 'Standard'}")
        logger.info(f"Auto-Train : {'ACTIF' if self.auto_retrain_enabled else 'Désactivé'}")
        if self.auto_retrain_enabled:
            logger.info(f"  Intervalle: {self.retrain_interval_hours}h | Min Trades: {self.retrain_min_trades}")
        logger.info(f"Auto-Data  : {'ACTIF' if self.auto_download_enabled else 'Désactivé'}")
        if self.auto_download_enabled:
            logger.info(f"  Intervalle: {self.download_interval_hours}h | Données: {self.download_candles_count} bougies {self.download_timeframe}")
        logger.info("="*70 + "\n")

        if not self.connect():
            logger.error("❌ Connexion MT5 impossible")
            return False

        self.mt5.print_account_info()

        if not self.load_or_train_model():
            return False

        if self.market_intel:
            self.market_intel.print_market_analysis()

        if self.news_detector:
            self.news_detector.print_upcoming_news(hours=24)

        logger.info("\n✅ Bot prêt à trader !")
        logger.info("Appuyez sur Ctrl+C pour arrêter\n")

        # Lancer le dashboard web si activé
        if self.dashboard:
            self.dashboard.run_in_thread()
            logger.info(f"🌐 Dashboard disponible: http://127.0.0.1:{self.config.get('dashboard', {}).get('port', 8050)}\n")

        # Notification Telegram démarrage
        if self.telegram and self.config.get('notifications', {}).get('notify_bot_start', True):
            config_summary = {
                'profile': self.config['trading'].get('capital_profile', 'N/A'),
                'balance': self.current_balance,
                'symbol': self.config['mt5']['symbol'],
                'tp': self.config['strategy'].get('take_profit_pips', 0),
                'sl': self.config['strategy'].get('stop_loss_pips', 0),
                'max_daily_trades': self.config['strategy'].get('max_daily_trades', 0),
                'mode': self.config['trading']['mode'].upper(),
                'ai_enabled': 'Oui' if self.ai_model else 'Non'
            }
            self.telegram.send_bot_started(config_summary)

        self.is_running = True
        last_analysis_time = None
        last_monitoring_time = None
        last_market_analysis_time = None
        last_heartbeat_time = None  # Pour indicateur de vie
        last_daily_reset = datetime.now().date()  # 🔄 AJOUT: Pour reset journalier

        # Afficher l'intervalle initial
        initial_interval = self._get_adaptive_interval()
        last_logged_interval = initial_interval
        if self.adaptive_frequency_enabled:
            logger.info(f"⏱️  Fréquence adaptive activée: Début à {initial_interval}s (1 trade/min), max {self.max_interval}s")

        try:
            while self.is_running:
                can_trade, reason = self.can_trade()

                if not can_trade:
                    if "news" in reason.lower() or "drawdown" in reason.lower():
                        logger.warning(f"⏸️  {reason}")
                        time.sleep(60)
                    else:
                        logger.info(f"⏸️  {reason}")
                        time.sleep(300)
                    continue

                now = datetime.now()

                # 🔄 AJOUT: Reset statistiques journalières à minuit
                if now.date() != last_daily_reset:
                    logger.info(f"🌅 Nouveau jour détecté - Reset statistiques journalières")
                    logger.info(f"   Hier: {self.daily_trades} trades, {self.daily_profit:+.2f} USD")
                    self.daily_trades = 0
                    self.daily_profit = 0.0
                    last_daily_reset = now.date()
                    # Sauvegarder immédiatement après reset
                    self.save_persistent_stats()

                # Analyse marché toutes les heures
                if self.market_intel and (last_market_analysis_time is None or (now - last_market_analysis_time).seconds >= 3600):
                    last_market_analysis_time = now
                    self.market_intel.print_market_analysis()

                # Analyse trading avec intervalle adaptatif (commence à 1 min, augmente progressivement)
                adaptive_interval = self._get_adaptive_interval()

                # Notifier si l'intervalle a changé
                if adaptive_interval != last_logged_interval and self.adaptive_frequency_enabled:
                    logger.info(f"⏱️  Intervalle adapté: {adaptive_interval}s ({self.total_trades} trades effectués)")
                    last_logged_interval = adaptive_interval

                if last_analysis_time is None or (now - last_analysis_time).seconds >= adaptive_interval:
                    last_analysis_time = now

                    signal = self.analyze_market()

                    if signal and len(self.open_positions) < 3:  # 🔄 AUGMENTÉ: Max 3 positions (plus actif)
                        logger.info("🔍 Analyse GOLD...")
                        self.open_position(signal)
                    # Pas de log quand pas de signal - silence en arrière-plan

                # Monitoring positions
                if last_monitoring_time is None or (now - last_monitoring_time).seconds >= 30:
                    last_monitoring_time = now
                    if len(self.open_positions) > 0:
                        self.monitor_positions()

                # Vérifier téléchargement automatique de données
                if self.should_download_data() and not self.is_downloading:
                    logger.info("🎯 Conditions réunies pour téléchargement automatique de données")
                    self.start_background_download()

                # Vérifier réentraînement automatique
                if self.should_retrain() and not self.is_retraining:
                    logger.info("🎯 Conditions réunies pour réentraînement automatique")
                    self.start_background_retraining()

                # Stats toutes les 30 min
                if now.minute in [0, 30] and now.second < 30:
                    self.print_stats()
                    if self.risk_manager:
                        self.risk_manager.print_risk_stats()

                    # Afficher statut réentraînement
                    if self.is_retraining:
                        logger.info("🔄 Réentraînement automatique en cours...")
                    elif self.auto_retrain_enabled:
                        next_retrain = "Jamais" if self.last_retrain_time is None else \
                                     (self.last_retrain_time + timedelta(hours=self.retrain_interval_hours)).strftime('%H:%M')
                        logger.info(f"⏰ Prochain réentraînement: {next_retrain} | Trades depuis dernier: {self.trades_since_retrain}")

                    # Afficher statut téléchargement
                    if self.is_downloading:
                        logger.info("📥 Téléchargement automatique de données en cours...")
                    elif self.auto_download_enabled:
                        next_download = "Jamais" if self.last_download_time is None else \
                                      (self.last_download_time + timedelta(hours=self.download_interval_hours)).strftime('%H:%M')
                        logger.info(f"📊 Prochain téléchargement: {next_download}")

                    # Afficher métriques d'apprentissage online
                    online_stats = self.online_model.get_current_stats()
                    logger.info(f"🧠 Apprentissage Online: {online_stats['accuracy']:.1%} précision | {online_stats['total_predictions']} trades appris")

                    time.sleep(30)

                # Indicateur de vie toutes les 10 min (plus visible)
                if last_heartbeat_time is None or (now - last_heartbeat_time).seconds >= 600:
                    last_heartbeat_time = now
                    # Animation avec plusieurs cœurs
                    heart_frames = [
                        "💓     ", " 💓    ", "  💓   ", "   💓  ", "    💓 ", "     💓",
                        "    💓 ", "   💓  ", "  💓   ", " 💓    ", "💓     "
                    ]
                    frame_index = (now.minute * 6 + now.second // 10) % len(heart_frames)

                    logger.info(f"\n{heart_frames[frame_index]} 🤖 BOT ACTIF 🤖 {heart_frames[frame_index]}")
                    logger.info(f"📊 Positions: {len(self.open_positions)} | 📈 Dernière analyse: {last_analysis_time.strftime('%H:%M') if last_analysis_time else 'Jamais'} | ⏰ Uptime: {(now - datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)).seconds // 60}min")
                    
                    # Métriques d'apprentissage rapide
                    online_stats = self.online_model.get_current_stats()
                    logger.info(f"🧠 Online Learning: {online_stats['accuracy']:.1%} | Trades: {online_stats['total_predictions']}\n")

                time.sleep(10)

        except KeyboardInterrupt:
            logger.info("\n⏹️  Arrêt demandé...")

        finally:
            self.stop()

        return True

    def stop(self):
        """Arrêter le bot"""
        self.is_running = False

        logger.info("\n📊 Fermeture positions...")

        for ticket in list(self.open_positions.keys()):
            try:
                self.mt5.close_position(ticket)
            except:
                pass

        self.print_stats()
        if self.risk_manager:
            self.risk_manager.print_risk_stats()

        # Sauvegarder statistiques persistantes
        self.save_persistent_stats()

        if self.mt5:
            self.mt5.disconnect()

        logger.info("👋 Bot arrêté\n")

    def print_stats(self):
        """Afficher statistiques"""
        win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0
        roi = ((self.current_balance - self.start_balance) / self.start_balance * 100) if self.start_balance > 0 else 0

        logger.info("\n" + "="*60)
        logger.info("📊 STATISTIQUES GOLD BOT")
        logger.info("="*60)
        logger.info(f"💰 Balance     : {self.current_balance:.2f} USD (Départ: {self.start_balance:.2f})")
        logger.info(f"📈 ROI         : {roi:+.2f}%")
        logger.info(f"📊 Profit Jour : {self.daily_profit:+.2f} USD")
        logger.info(f"🎯 Trades Jour : {self.daily_trades}")
        logger.info(f"📈 Total       : {self.total_trades}")
        logger.info(f"✅ Gagnants    : {self.winning_trades}")
        logger.info(f"❌ Perdants    : {self.losing_trades}")
        logger.info(f"📊 Win Rate    : {win_rate:.1f}%")
        logger.info(f"🔓 Ouvertes    : {len(self.open_positions)}")
        logger.info("="*60 + "\n")


if __name__ == "__main__":
    bot = GoldTradingBot()
    bot.run()
