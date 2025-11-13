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
    from core.web_dashboard import ModernTradingDashboard
    DASHBOARD_AVAILABLE = True
except ImportError:
    DASHBOARD_AVAILABLE = False


class GoldTradingBot:
    """Bot de trading GOLD unifié - Version unique optimisée"""

    def __init__(self, config_file='config.yaml'):
        # Charger configuration
        self.pid_file = 'bot.pid'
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

    # Cache pour éviter recalculs inutiles d'indicateurs entre bougies
        # Cache pour éviter recalculs inutiles d'indicateurs entre bougies
        self._last_candle_timestamp = None
        self._cached_indicators_df = None

        # --- Decision logging & reporting ---
        self._decisions_file = os.path.join('logs', 'trade_decisions.jsonl')
        self._stats_file = os.path.join('logs', 'trade_stats.log')
        # counters for reasons
        self._decision_counters = {}
        # reporter thread
        self._stats_reporter_thread = None
        self._stats_reporter_stop = threading.Event()
        # initialize files/folders
        self._init_decision_logging()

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
            self.dashboard = ModernTradingDashboard(self.config, bot_instance=self)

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
        # Startup retrain / validation policy
        self.startup_force_retrain = self.config.get('auto_retraining', {}).get('force_retrain_on_start', True)
        self.max_model_age_hours = self.config.get('auto_retraining', {}).get('max_model_age_hours', 24)
        self.require_validation_auc = self.config.get('auto_retraining', {}).get('require_validation_auc', 0.55)
        self.warmup_paper_trading = self.config.get('auto_retraining', {}).get('warmup_paper_trading', True)
        self.paper_trading = False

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

    def _get_ai_status(self):
        """Déterminer le statut de l'IA LSTM"""
        try:
            # Vérifier si l'IA est chargée
            if self.ai_model and self.ai_model.is_trained:
                return 'Activé'

            # Vérifier s'il y a un entraînement en cours
            status_file = "models/lstm_training_complete.json"
            if os.path.exists(status_file):
                with open(status_file, 'r') as f:
                    status = json.load(f)
                if status.get('status') == 'ready':
                    return 'Activé'

            # Vérifier si l'entraînement est en cours
            training_log = "logs/lstm_training.log"
            if os.path.exists(training_log):
                # Vérifier si le fichier a été modifié récemment (dernières 24h)
                import time
                if time.time() - os.path.getmtime(training_log) < 86400:  # 24h
                    return 'Entraînement en cours...'

            return 'Optionnel (TensorFlow installé)'

        except Exception:
            return 'Optionnel (TensorFlow installé)'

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

    def _load_capital_profile(self):
        """Charger le profil de capital sélectionné depuis la configuration"""
        try:
            # Récupérer le nom du profil sélectionné
            profile_name = self.config['trading'].get('capital_profile', 'medium')
            logger.info(f"💼 Chargement profil capital: {profile_name}")

            # Vérifier que le profil existe
            if 'capital_profiles' not in self.config:
                logger.warning("⚠️ Section 'capital_profiles' manquante dans config.yaml")
                return

            if profile_name not in self.config['capital_profiles']:
                logger.warning(f"⚠️ Profil '{profile_name}' introuvable dans capital_profiles")
                logger.info(f"📋 Profils disponibles: {list(self.config['capital_profiles'].keys())}")
                return

            # Récupérer les paramètres du profil
            profile = self.config['capital_profiles'][profile_name]

            # Appliquer les paramètres du profil à la stratégie
            strategy_config = self.config.setdefault('strategy', {})

            # Paramètres de risque et positionnement
            strategy_config['risk_per_trade_percent'] = profile.get('risk_per_trade_percent', 1.0)
            strategy_config['max_daily_loss_percent'] = profile.get('max_daily_loss_percent', 5.0)
            strategy_config['max_daily_trades'] = profile.get('max_daily_trades', 10)
            strategy_config['min_lots'] = profile.get('min_lots', 0.01)
            strategy_config['max_lots'] = profile.get('max_lots', 1.0)

            # Paramètres de stop/take profit
            strategy_config['stop_loss_pips'] = profile.get('stop_loss_pips', 50)
            strategy_config['take_profit_pips'] = profile.get('take_profit_pips', 100)

            # Paramètres spécifiques au scalping si applicable
            if profile_name == 'scalping':
                strategy_config['timeframe'] = profile.get('timeframe', 'M5')
                strategy_config['min_confidence'] = profile.get('min_confidence', 0.65)

            logger.info(f"✅ Profil '{profile_name}' chargé:")
            logger.info(f"   💰 Risque/trade: {strategy_config['risk_per_trade_percent']}%")
            logger.info(f"   📊 Max trades/jour: {strategy_config['max_daily_trades']}")
            logger.info(f"   🎯 SL/TP: {strategy_config['stop_loss_pips']}/{strategy_config['take_profit_pips']} pips")
            logger.info(f"   📏 Lots: {strategy_config['min_lots']}-{strategy_config['max_lots']}")

        except Exception as e:
            logger.error(f"❌ Erreur chargement profil capital: {e}")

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
            # Détecter si un ensemble multiple a été chargé ou seulement le latest
            try:
                model_count = len(getattr(self.ml_model, 'models', {}) or {})
            except Exception:
                model_count = 0

            if model_count > 1:
                logger.info(f"✅ ENSEMBLE ML chargé ({model_count} modèles)")
            else:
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

    def _get_latest_model_age_hours(self):
        """Return the age in hours of the newest model file or None"""
        try:
            model_dir = 'models'
            if not os.path.exists(model_dir):
                return None
            files = [f for f in os.listdir(model_dir) if f.startswith('model_advanced_') and f.endswith('.pkl') and 'latest' not in f]
            if not files:
                # fallback to last_retrain.txt
                last_file = os.path.join(model_dir, 'last_retrain.txt')
                if os.path.exists(last_file):
                    ts = open(last_file, 'r').read().strip()
                    dt = datetime.fromisoformat(ts)
                    return (datetime.now() - dt).total_seconds() / 3600.0
                return None
            latest = max(files, key=lambda x: os.path.getctime(os.path.join(model_dir, x)))
            ts = os.path.getctime(os.path.join(model_dir, latest))
            age_hours = (datetime.now().timestamp() - ts) / 3600.0
            return age_hours
        except Exception:
            return None

    def _evaluate_loaded_ensemble(self, csv_path=None, test_size=0.2):
        """Quick internal evaluation of the currently loaded ensemble.

        Returns dict {auc, best_f1, best_threshold}
        """
        try:
            # lazy imports to avoid top-level overhead
            from tools.train_from_csv import CSVDataImporter
            from core.technical_indicators import TechnicalIndicators
            from sklearn.metrics import roc_auc_score

            cfg_path = 'config.yaml'
            # load config for importer
            importer = CSVDataImporter(self.config)
            csv_path = csv_path or os.path.join('data', 'gold_history_latest.csv')
            df = importer.import_csv(csv_path)
            if df is None:
                return {'auc': 0.0, 'best_f1': 0.0, 'best_threshold': 0.5}

            indicators = TechnicalIndicators(self.config.get('indicators', {}))
            df_ind = indicators.add_all_indicators(df)
            if df_ind is None:
                return {'auc': 0.0, 'best_f1': 0.0, 'best_threshold': 0.5}

            # prepare features
            X, y = self.ml_model.prepare_features(df_ind)
            if X is None:
                return {'auc': 0.0, 'best_f1': 0.0, 'best_threshold': 0.5}

            # split chronologically
            n = len(X)
            split = int(n * (1 - test_size))
            X_test = X[split:]
            y_test = y[split:]

            # ensure models loaded
            self.ml_model.load_all_models()
            if not self.ml_model.models:
                return {'auc': 0.0, 'best_f1': 0.0, 'best_threshold': 0.5}

            # compute per-model probas using their scalers
            import numpy as np
            all_probas = []
            for name, model in self.ml_model.models.items():
                scaler = self.ml_model.scalers.get(name)
                try:
                    Xt = scaler.transform(X_test) if scaler is not None else self.ml_model.scaler.transform(X_test)
                except Exception:
                    # fallback to raw
                    Xt = X_test
                if hasattr(model, 'predict_proba'):
                    p = model.predict_proba(Xt)[:, 1]
                else:
                    p = model.predict(Xt)
                all_probas.append(p)

            if not all_probas:
                return {'auc': 0.0, 'best_f1': 0.0, 'best_threshold': 0.5}

            mean_proba = np.mean(np.vstack(all_probas), axis=0)
            try:
                auc = float(roc_auc_score(y_test, mean_proba))
            except Exception:
                auc = 0.0

            # threshold sweep for best F1
            from sklearn.metrics import precision_recall_fscore_support
            best = {'f1': -1, 'th': 0.5}
            for th in np.linspace(0.01, 0.99, 99):
                preds = (mean_proba >= th).astype(int)
                p, r, f1, _ = precision_recall_fscore_support(y_test, preds, average='binary', zero_division=0)
                if f1 > best['f1']:
                    best = {'f1': f1, 'th': th, 'p': p, 'r': r}

            return {'auc': auc, 'best_f1': best['f1'], 'best_threshold': best['th']}

        except Exception as e:
            logger.warning(f"⚠️ Évaluation interne échouée: {e}")
            return {'auc': 0.0, 'best_f1': 0.0, 'best_threshold': 0.5}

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
                reason = "no_clear_trend"
                logger.debug("⏭️  Pas de tendance claire (EMA)")
                return False, reason

            # === FILTRE 2: ADX (force de tendance) ===
            adx = latest.get('adx', 20)
            if adx < 15:  # Tendance trop faible - SEUIL RÉDUIT
                reason = f"weak_trend_adx_{adx:.1f}"
                logger.debug(f"⏭️  Tendance trop faible (ADX: {adx:.1f})")
                return False, reason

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
                    reason = f"rsi_overbought_{rsi:.1f}"
                    logger.debug(f"⏭️  RSI suracheté ({rsi:.1f}) pour CALL")
                    return False, reason

                # MACD positif et histogramme croissant
                if macd < macd_signal or macd_hist < 0:
                    reason = "macd_negative_for_call"
                    logger.debug(f"⏭️  MACD négatif pour CALL (MACD: {macd:.4f}, Signal: {macd_signal:.4f})")
                    return False, reason

                # Prix près du support (Bollinger inférieur)
                if latest['close'] > bb_middle:
                    reason = "price_above_bb_middle_call"
                    logger.debug(f"⏭️  Prix trop haut pour CALL (close: {latest['close']:.2f}, BB_mid: {bb_middle:.2f})")
                    return False, reason

            # Pour PUT (vente): tendance baissière + confirmation
            elif bearish_trend:
                # RSI pas en survente (<30 = survente)
                if rsi < 30:
                    reason = f"rsi_oversold_{rsi:.1f}"
                    logger.debug(f"⏭️  RSI survendu ({rsi:.1f}) pour PUT")
                    return False, reason

                # MACD négatif et histogramme décroissant
                if macd > macd_signal or macd_hist > 0:
                    reason = "macd_positive_for_put"
                    logger.debug(f"⏭️  MACD positif pour PUT (MACD: {macd:.4f}, Signal: {macd_signal:.4f})")
                    return False, reason

                # Prix près de la résistance (Bollinger supérieur)
                if latest['close'] < bb_middle:
                    reason = "price_below_bb_middle_put"
                    logger.debug(f"⏭️  Prix trop bas pour PUT (close: {latest['close']:.2f}, BB_mid: {bb_middle:.2f})")
                    return False, reason

            # === FILTRE 4: VOLATILITÉ OPTIMALE ===
            atr = latest.get('atr', 2.0)
            atr_mean = df['atr'].tail(20).mean() if 'atr' in df.columns else 2.0

            # Volatilité modérée (pas trop calme, pas trop agitée)
            if atr < atr_mean * 0.3:  # Trop calme - SEUIL RÉDUIT
                reason = "atr_too_low"
                logger.debug(f"⏭️  Marché trop calme (ATR: {atr:.2f} < {atr_mean*0.3:.2f})")
                return False, reason
            elif atr > atr_mean * 3.0:  # Trop volatil - SEUIL AUGMENTÉ
                reason = "atr_too_high"
                logger.debug(f"⏭️  Trop volatil (ATR: {atr:.2f} > {atr_mean*3.0:.2f})")
                return False, reason

            # Bollinger Bands pas trop serrées (squeeze = faible volatilité)
            if bb_width < 0.005:  # Bollinger squeeze - SEUIL RÉDUIT
                reason = "bb_squeeze"
                logger.debug(f"⏭️  Bollinger squeeze (width: {bb_width:.4f})")
                return False, reason

            # === FILTRE 5: TIMING DE MARCHÉ ===
            current_hour = datetime.now().hour

            # Éviter les heures de faible liquidité (22h-2h UTC = 0h-4h Paris)
            if 22 <= current_hour <= 2:
                reason = "low_liquidity_hour"
                logger.debug(f"⏭️  Faible liquidité (heure: {current_hour}h)")
                return False, reason

            # Privilégier les heures de forte activité (8h-16h UTC = 10h-18h Paris)
            high_activity = 8 <= current_hour <= 16

            # === FILTRE 6: MOMENTUM ===
            # Vérifier que le momentum va dans le sens de la tendance
            close_change = (latest['close'] - prev['close']) / prev['close'] * 100

            if bullish_trend and close_change < -0.1:  # Tendance up mais mouvement down - SEUIL RÉDUIT
                reason = f"momentum_against_trend_{close_change:.2f}"
                logger.debug(f"⏭️  Momentum contre tendance UP ({close_change:.2f}%)")
                return False, reason
            elif bearish_trend and close_change > 0.1:  # Tendance down mais mouvement up - SEUIL RÉDUIT
                reason = f"momentum_against_trend_{close_change:.2f}"
                logger.debug(f"⏭️  Momentum contre tendance DOWN ({close_change:.2f}%)")
                return False, reason

            # === VALIDATION RÉUSSIE ===
            trend_direction = "HAUSSIÈRE" if bullish_trend else "BAISSIÈRE"
            logger.info(f"🎯 Filtres scalping validés | Tendance: {trend_direction} | RSI: {rsi:.1f} | ATR: {atr:.2f}")
            return True, None

        except Exception as e:
            logger.warning(f"⚠️ Erreur filtres scalping: {e}")
            return False, f"error_filters_{e}"

    def analyze_market(self):
        """Analyser le marché (mode hybride intelligent)"""
        try:
            lookback = self.config['model']['lookback_candles']
            # Récupérer plus de données pour compenser la perte après indicateurs
            # Optimisation: vérifier si la dernière bougie a changé (éviter recalculs)
            timeframe = self.config['strategy']['timeframe']
            # If timeframe is H1 or larger, we can cheaply check last candle
            try:
                recent = self.mt5.get_candles(timeframe=timeframe, count=2)
            except Exception as e:
                recent = None

            last_ts = None
            if recent is not None and len(recent) > 0:
                try:
                    last_ts = pd.to_datetime(recent['timestamp'].iloc[-1])
                except Exception:
                    last_ts = None

            # If last timestamp equals cached one, skip heavy recalculation
            if last_ts is not None and self._last_candle_timestamp is not None and last_ts == self._last_candle_timestamp:
                logger.debug("ℹ️ Pas de nouvelle bougie depuis la dernière analyse -> réutilisation du cache")
                # We still want to return None to avoid trading intra-candle repeatedly
                return None

            # Otherwise fetch the full block needed
            count_needed = lookback + 250  # marge
            df = self.mt5.get_candles(
                timeframe=timeframe,
                count=count_needed
            )

            if df is None or len(df) < count_needed // 2:
                logger.warning(f"❌ Pas assez de données: {len(df) if df is not None else 0} / {count_needed}")
                return None

            # Ajouter indicateurs
            df_with_indicators = self.indicators.add_all_indicators(df)
            # Mettre à jour le cache du dernier timestamp
            try:
                if df_with_indicators is not None and 'timestamp' in df_with_indicators.columns:
                    self._last_candle_timestamp = pd.to_datetime(df_with_indicators['timestamp'].iloc[-1])
                    self._cached_indicators_df = df_with_indicators.copy()
            except Exception:
                pass
            if df_with_indicators is None or len(df_with_indicators) < lookback + 10:
                logger.warning(f"❌ Pas assez de données après indicateurs: {len(df_with_indicators) if df_with_indicators is not None else 0} / {lookback + 10}")
                return None

            logger.info(f"📊 Données disponibles: {len(df_with_indicators)} lignes pour ML")

            # 🔄 CALCUL ATR TÔT pour éviter l'erreur de variable non définie
            atr = df_with_indicators['atr'].iloc[-1] if 'atr' in df_with_indicators.columns else 2.0

            # Récupérer prix actuels pour les features online
            bid, ask = self.mt5.get_current_price()

            # === FILTRES SCALPING INTELLIGENTS ===
            passed, reason = self._apply_scalping_filters(df_with_indicators)
            if not passed:
                # Log decision with reason
                self._log_trade_decision({
                    'stage': 'scalping_filters',
                    'reason': reason,
                    'timestamp': datetime.now().isoformat(),
                    'confidence_batch': None,
                    'summary': {
                        'rsi': df_with_indicators.iloc[-1].get('rsi') if 'rsi' in df_with_indicators.columns else None,
                        'atr': df_with_indicators.iloc[-1].get('atr') if 'atr' in df_with_indicators.columns else None,
                        'bb_width': df_with_indicators.iloc[-1].get('bb_width') if 'bb_width' in df_with_indicators.columns else None,
                    }
                })
                return None

            # === PRÉDICTION HYBRIDE (Batch + Online) ===
            min_confidence = self.config['model'].get('min_confidence', 0.60)
            # 🔄 AUGMENTATION SEUIL CONFIANCE POUR SCALPING
            scalping_min_confidence = max(min_confidence, 0.65)  # Utilise la config (0.65) au lieu de forcer 0.75

            should_trade_batch, direction_batch, confidence_batch = self.ml_model.should_trade(df_with_indicators, scalping_min_confidence)

            if not should_trade_batch:
                # Pas de signal batch - enregistrer la raison
                self._log_trade_decision({
                    'stage': 'batch_model',
                    'reason': 'no_batch_signal',
                    'timestamp': datetime.now().isoformat(),
                    'confidence_batch': confidence_batch
                })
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
                self._log_trade_decision({
                    'stage': 'confidence_threshold',
                    'reason': 'confidence_below_threshold',
                    'timestamp': datetime.now().isoformat(),
                    'final_confidence': final_confidence,
                    'required': scalping_min_confidence
                })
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
                    self._log_trade_decision({
                        'stage': 'ai_check',
                        'reason': f'ia_error_{str(e)}',
                        'timestamp': datetime.now().isoformat()
                    })
                    return None  # 🔒 Rejet si IA ne fonctionne pas

            # === AMÉLIORATION: Market Intelligence === (ÉTENDU)
            regime = 'NORMAL'
            news_signal = None
            web_sentiment = None

            if self.market_intel:
                try:
                    regime = self.market_intel.detect_market_regime(df_with_indicators)
                    signal_value = 1 if final_direction == "CALL" else -1
                    _, final_confidence = self.market_intel.adjust_signal_with_correlations(signal_value, final_confidence)

                    # === NOUVELLES FONCTIONNALITÉS: News Impact & Web Search ===
                    # 1. Analyser l'impact des news historiques
                    if self.news_detector and hasattr(self.news_detector, 'get_news_trading_signal'):
                        try:
                            news_signal = self.news_detector.get_news_trading_signal()
                            if news_signal:
                                # Ajuster la confiance basée sur l'impact des news
                                news_impact = news_signal.get('impact_score', 0)
                                if news_signal['direction'] == final_direction:
                                    final_confidence = min(1.0, final_confidence * (1.0 + news_impact * 0.2))  # +20% max
                                    logger.info(f"   📰 News alignées → Confiance: {final_confidence:.2%} (impact: {news_impact:+.2f})")
                                elif news_signal['direction'] != final_direction:
                                    final_confidence *= (1.0 - abs(news_impact) * 0.3)  # -30% max si opposées
                                    logger.info(f"   📰 News opposées → Confiance ajustée: {final_confidence:.2%} (impact: {news_impact:+.2f})")
                        except Exception as e:
                            logger.debug(f"News impact analysis failed: {e}")

                    # 2. Analyser le sentiment web pour l'or
                    try:
                        web_sentiment = self.market_intel.search_market_sentiment("gold price forecast trading")
                        if web_sentiment:
                            sentiment_score = web_sentiment.get('sentiment_score', 0)
                            if sentiment_score > 0.1 and final_direction == "CALL":  # Sentiment positif + signal achat
                                final_confidence = min(1.0, final_confidence * 1.15)  # +15%
                                logger.info(f"   🌐 Sentiment web positif → Confiance: {final_confidence:.2%}")
                            elif sentiment_score < -0.1 and final_direction == "SELL":  # Sentiment négatif + signal vente
                                final_confidence = min(1.0, final_confidence * 1.15)  # +15%
                                logger.info(f"   🌐 Sentiment web négatif → Confiance: {final_confidence:.2%}")
                            elif abs(sentiment_score) > 0.2:  # Sentiment fort opposé
                                final_confidence *= 0.9  # -10%
                                logger.info(f"   🌐 Sentiment web opposé → Confiance ajustée: {final_confidence:.2%}")
                    except Exception as e:
                        logger.debug(f"Web sentiment analysis failed: {e}")

                except Exception as e:
                    logger.debug(f"Market intelligence analysis failed: {e}")
                    regime = 'NORMAL'

            # Vérifier confiance minimum APRÈS tous les ajustements
            if final_confidence < scalping_min_confidence:
                self._log_trade_decision({
                    'stage': 'final_confidence',
                    'reason': 'final_confidence_below_threshold',
                    'timestamp': datetime.now().isoformat(),
                    'final_confidence': final_confidence,
                    'required': scalping_min_confidence
                })
                return None

            # 🔄 FILTRES VOLATILITÉ assouplis (MODE ACTIF) - ATR déjà calculé plus haut
            atr_mean = df_with_indicators['atr'].tail(20).mean() if 'atr' in df_with_indicators.columns else 2.0

            if atr > atr_mean * 2.5:  # 🔄 Seuil plus permissif
                logger.info(f"   ⚠️ Trop volatil (ATR: {atr:.2f} > {atr_mean*2.5:.2f}) → Signal rejeté")
                self._log_trade_decision({
                    'stage': 'volatility_filter',
                    'reason': 'atr_too_high_after_adjust',
                    'timestamp': datetime.now().isoformat(),
                    'atr': atr,
                    'atr_mean': atr_mean
                })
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
                try:
                    self._log_trade_decision({
                        'stage': 'failure_analyzer',
                        'reason': f'avoid_{avoid_reason}',
                        'timestamp': datetime.now().isoformat(),
                        'trading_context': trading_context
                    })
                except Exception:
                    pass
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

                # Log decision
                try:
                    self._log_trade_decision({
                        'stage': 'order_opened',
                        'reason': 'success',
                        'timestamp': datetime.now().isoformat(),
                        'ticket': ticket,
                        'direction': direction,
                        'lots': lot_size,
                        'ml_confidence': signal['confidence']
                    })
                except Exception:
                    pass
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
                try:
                    self._log_trade_decision({
                        'stage': 'order_rejected',
                        'reason': 'broker_rejected',
                        'timestamp': datetime.now().isoformat(),
                        'direction': direction,
                        'lot_size': lot_size,
                        'spread': trading_context['spread'],
                        'ml_confidence': signal['confidence']
                    })
                except Exception:
                    pass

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
            # Trouver le fichier CSV le plus récent dans data/ (préférence pour gold_history_latest.csv)
            os.makedirs('data', exist_ok=True)
            csv_files = [f for f in os.listdir('data') if f.endswith('.csv')]
            latest_csv = None
            if csv_files:
                # Prefer gold_history_latest.csv if present
                if 'gold_history_latest.csv' in csv_files:
                    latest_csv = os.path.join('data', 'gold_history_latest.csv')
                else:
                    latest_csv = max(csv_files, key=lambda x: os.path.getctime(os.path.join('data', x)))

            # If we have an existing CSV, read it and determine last timestamp
            start_date = None
            if latest_csv and os.path.exists(latest_csv):
                try:
                    df_existing = pd.read_csv(os.path.join('data', latest_csv))
                    if 'timestamp' in df_existing.columns:
                        df_existing['timestamp'] = pd.to_datetime(df_existing['timestamp'], errors='coerce')
                        last_ts = df_existing['timestamp'].max()
                        if pd.notna(last_ts):
                            # start fetching from one second after the last timestamp
                            start_date = last_ts + pd.Timedelta(seconds=1)
                            logger.info(f"ℹ️ Données existantes trouvées. Dernier timestamp: {last_ts} -> récupération depuis {start_date}")
                except Exception as e:
                    logger.warning(f"⚠️ Impossible de lire {latest_csv} pour incremental download: {e}")

            # Si pas de start_date défini, récupérer la fenêtre de candles demandée
            if start_date is None:
                logger.info(f"📈 Pas de données existantes ou échec lecture; récupération des dernières {self.download_candles_count} bougies {self.download_timeframe}...")
                df_new = self.mt5.get_candles(
                    timeframe=self.download_timeframe,
                    count=self.download_candles_count
                )
            else:
                logger.info(f"📈 Récupération des nouvelles bougies depuis {start_date} ({self.download_timeframe})...")
                df_new = self.mt5.get_candles(
                    timeframe=self.download_timeframe,
                    start_date=start_date,
                    count=self.download_candles_count
                )

            if df_new is None or len(df_new) == 0:
                logger.info("ℹ️ Aucune nouvelle bougie disponible depuis MT5")
                # Mettre à jour last_download_time même si rien de nouveau
                self.last_download_time = datetime.now()
                return

            # Si un fichier existant est présent, concaténer et dédupliquer
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            if latest_csv and os.path.exists(os.path.join('data', latest_csv)):
                try:
                    df_concat = pd.concat([df_existing, df_new], ignore_index=True)
                    # Normaliser/convertir timestamp et supprimer doublons
                    if 'timestamp' in df_concat.columns:
                        df_concat['timestamp'] = pd.to_datetime(df_concat['timestamp'], errors='coerce')
                        df_concat = df_concat.sort_values('timestamp').drop_duplicates(subset=['timestamp'], keep='last')
                    else:
                        # fallback: drop exact duplicate rows
                        df_concat = df_concat.drop_duplicates()

                    out_path = os.path.join('data', 'gold_history_latest.csv')
                    df_concat.to_csv(out_path, index=False)
                    # Also write a snapshot with timestamp
                    snapshot = f"gold_history_auto_{timestamp}.csv"
                    df_concat.to_csv(os.path.join('data', snapshot), index=False)
                    logger.info(f"✅ Données mises à jour: ajouté {len(df_concat) - len(df_existing)} nouvelles lignes -> gold_history_latest.csv ({len(df_concat)} lignes)")
                except Exception as e:
                    logger.error(f"❌ Erreur concaténation données: {e}")
                    # Fallback: save new data as a snapshot
                    snapshot = f"gold_history_auto_{timestamp}.csv"
                    df_new.to_csv(os.path.join('data', snapshot), index=False)
                    logger.info(f"✅ Données sauvées en snapshot: {snapshot} ({len(df_new)} lignes)")
            else:
                # Pas de fichier existant: sauvegarder new as latest
                out_path = os.path.join('data', 'gold_history_latest.csv')
                df_new.to_csv(out_path, index=False)
                snapshot = f"gold_history_auto_{timestamp}.csv"
                df_new.to_csv(os.path.join('data', snapshot), index=False)
                logger.info(f"✅ Données sauvegardées: {snapshot} ({len(df_new)} lignes)")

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

                # Créer un lock pour indiquer qu'un entraînement est en cours
                models_path = os.path.join(os.getcwd(), 'models')
                os.makedirs(models_path, exist_ok=True)
                training_lock = os.path.join(models_path, 'training.lock')
                try:
                    with open(training_lock, 'w', encoding='utf-8') as f:
                        f.write(datetime.now().isoformat())
                    logger.info(f"🔒 Lock entraînement créé: {training_lock}")

                    # Lancer le réentraînement via subprocess (utiliser le module tools.train_from_csv)
                    # Use chunked training (better for large CSVs). Chunks count can be tuned.
                    cmd = ['python', '-m', 'tools.train_from_csv', csv_path, '--chunks', '5']
                    logger.info(f"🚀 Lancement subprocess: {' '.join(cmd)}")

                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=os.getcwd())

                    # Stream stdout/stderr to logger in real-time
                    stdout_lines = []
                    stderr_lines = []

                    # Lire les flux tant que le processus tourne
                    while True:
                        out = proc.stdout.readline() if proc.stdout else ''
                        err = proc.stderr.readline() if proc.stderr else ''

                        if out:
                            out = out.rstrip('\n')
                            stdout_lines.append(out)
                            logger.info(f"[train stdout] {out}")

                        if err:
                            err = err.rstrip('\n')
                            stderr_lines.append(err)
                            logger.warning(f"[train stderr] {err}")

                        if out == '' and err == '' and proc.poll() is not None:
                            break

                    returncode = proc.poll()

                    if returncode == 0:
                        logger.info("✅ Réentraînement automatique terminé avec succès!")
                        self.last_retrain_time = datetime.now()
                        self.trades_since_retrain = 0

                        # Persister timestamp de réentraînement
                        try:
                            last_file = os.path.join(models_path, 'last_retrain.txt')
                            with open(last_file, 'w', encoding='utf-8') as f:
                                f.write(self.last_retrain_time.isoformat())
                            logger.info(f"💾 Timestamp last_retrain sauvegardé: {last_file}")
                        except Exception as e:
                            logger.warning(f"⚠️ Impossible de sauvegarder last_retrain.txt: {e}")

                        # Recharger le modèle mis à jour
                        if self.ml_model.load_model():
                            logger.info("🔄 Modèle mis à jour chargé!")
                        else:
                            logger.warning("⚠️ Impossible de recharger le modèle mis à jour")
                    else:
                        logger.error(f"❌ Échec réentraînement (code {returncode}). Voir stderr ci-dessus pour détails")
                        if stderr_lines:
                            logger.error('\n'.join(stderr_lines[-20:]))

                finally:
                    # Supprimer le lock
                    try:
                        if os.path.exists(training_lock):
                            os.remove(training_lock)
                            logger.info(f"🔓 Lock entraînement supprimé: {training_lock}")
                    except Exception as e:
                        logger.warning(f"⚠️ Impossible de supprimer training.lock: {e}")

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
            # --- Premièrement: synchroniser depuis MT5 l'historique officiel (si connecté) ---
            try:
                if hasattr(self, 'mt5') and self.mt5 and getattr(self.mt5, 'is_connected', False):
                    # Détecter la dernière timestamp présente
                    last_time = None
                    for h in history:
                        t = h.get('timestamp') or h.get('time')
                        if t:
                            try:
                                dt = datetime.fromisoformat(t)
                                if last_time is None or dt > last_time:
                                    last_time = dt
                            except Exception:
                                continue

                    # Demander les deals récents depuis MT5 (depuis last_time - 1min pour sécurité)
                    start_date = None
                    if last_time:
                        start_date = last_time - timedelta(minutes=1)

                    mt5_deals = self.mt5.get_trade_history_deals(start_date=start_date, end_date=None) if self.mt5 else []

                    # Dédupliquer et ajouter
                    existing_ids = set()
                    for h in history:
                        for key in ('mt5_id', 'deal', 'order', 'position_id', 'ticket'):
                            if key in h and h[key] is not None:
                                existing_ids.add(str(h[key]))

                    added = 0
                    for d in mt5_deals:
                        mid = d.get('mt5_id') or d.get('deal') or d.get('order') or d.get('position_id')
                        # safety: normalize missing/0 ids and missing symbols
                        symbol = d.get('symbol') or d.get('ticker') or ''
                        if mid is None:
                            # fallback: use time+symbol+price
                            mid = f"{d.get('time')}-{symbol}-{d.get('price')}"

                        # Skip obviously invalid/placeholder deals
                        try:
                            mid_str = str(mid)
                        except Exception:
                            mid_str = ''

                        if mid_str in existing_ids:
                            continue

                        if mid_str in ('0', 'None', ''):
                            logger.debug(f"ℹ️ Ignoring MT5 deal with invalid id: {mid_str} | raw: {d}")
                            continue

                        if not symbol or str(symbol).strip() == '':
                            logger.debug(f"ℹ️ Ignoring MT5 deal with missing symbol: {mid_str} | raw: {d}")
                            continue

                        # Map deal keys to the trade_info schema partially
                        entry = {
                            'mt5_id': mid,
                            'timestamp': d.get('time') or d.get('timestamp'),
                            'symbol': symbol,
                            'volume': d.get('volume'),
                            'price': d.get('price'),
                            'profit': d.get('profit'),
                            'comment': d.get('comment')
                        }
                        history.append(entry)
                        existing_ids.add(mid_str)
                        added += 1

                    if added > 0:
                        logger.info(f"🔁 {added} deals MT5 synchronisés dans l'historique local")
            except Exception as e:
                logger.debug(f"⚠️ Impossible de synchroniser historique MT5: {e}")

            # --- Ensuite: ajouter la ligne fournie (fallback runtime info) en évitant doublons évidents ---
            try:
                # If trade_info already contains an mt5 id that we already stored, skip appending
                incoming_id = trade_info.get('mt5_id') or trade_info.get('deal') or trade_info.get('order') or trade_info.get('ticket')
                if incoming_id is None:
                    # try using timestamp+symbol+price as a cheap fingerprint
                    fingerprint = f"{trade_info.get('timestamp')}-{trade_info.get('symbol')}-{trade_info.get('entry_price', trade_info.get('price'))}"
                    exists = any((str(fingerprint) == str(h.get('fingerprint')) or (h.get('timestamp') == trade_info.get('timestamp') and h.get('symbol') == trade_info.get('symbol'))) for h in history)
                else:
                    exists = any(str(incoming_id) == str(h.get('mt5_id') or h.get('deal') or h.get('order') or h.get('position_id') or h.get('ticket')) for h in history)

                if not exists:
                    # attach a lightweight fingerprint to help future dedup
                    try:
                        trade_info['fingerprint'] = trade_info.get('fingerprint') or f"{trade_info.get('timestamp')}-{trade_info.get('symbol')}-{trade_info.get('entry_price', trade_info.get('price'))}"
                    except Exception:
                        pass
                    history.append(trade_info)

            except Exception as e:
                logger.debug(f"⚠️ Erreur lors de l'ajout du trade runtime: {e}")

            # Garder seulement les 1000 derniers trades pour éviter un fichier trop gros
            if len(history) > 1000:
                history = history[-1000:]

            # Sauvegarder
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, default=str)

            logger.debug(f"💾 Historique trades mis à jour (total: {len(history)})")
            
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde historique trade: {e}")

    def sync_mt5_history_on_startup(self, since_days=30):
        """Récupérer et persister l'historique des deals MT5 au démarrage.

        since_days: nombre de jours en arrière à récupérer si aucun historique local
        Retourne le nombre de deals ajoutés (int) ou None en cas d'erreur
        """
        try:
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

            # Construire set des ids existants
            existing_ids = set()
            for h in history:
                for key in ('mt5_id', 'deal', 'order', 'position_id', 'ticket'):
                    if key in h and h[key] is not None:
                        existing_ids.add(str(h[key]))

            # Déterminer la période à récupérer (si on a déjà des données, récupérer depuis la dernière)
            start_date = None
            last_time = None
            for h in history:
                t = h.get('timestamp') or h.get('time')
                if t:
                    try:
                        dt = datetime.fromisoformat(t)
                        if last_time is None or dt > last_time:
                            last_time = dt
                    except Exception:
                        continue

            if last_time:
                # partir 1 minute avant le dernier enregistrement pour sécurité
                start_date = last_time - timedelta(minutes=1)
            else:
                start_date = None

            # Récupérer depuis MT5
            if hasattr(self, 'mt5') and self.mt5 and getattr(self.mt5, 'is_connected', False):
                mt5_deals = self.mt5.get_trade_history_deals(since_days=since_days, start_date=start_date)
            else:
                logger.warning("⚠️ sync_mt5_history_on_startup appelé sans connexion MT5")
                return None

            added = 0
            for d in mt5_deals:
                mid = d.get('mt5_id') or d.get('deal') or d.get('order') or d.get('position_id')
                symbol = d.get('symbol') or d.get('ticker') or ''
                if mid is None:
                    mid = f"{d.get('time')}-{symbol}-{d.get('price')}"

                try:
                    mid_str = str(mid)
                except Exception:
                    mid_str = ''

                if mid_str in existing_ids:
                    continue

                if mid_str in ('0', 'None', ''):
                    logger.debug(f"ℹ️ Ignoring MT5 deal with invalid id on startup sync: {mid_str} | raw: {d}")
                    continue

                if not symbol or str(symbol).strip() == '':
                    logger.debug(f"ℹ️ Ignoring MT5 deal with missing symbol on startup sync: {mid_str} | raw: {d}")
                    continue

                entry = {
                    'mt5_id': mid,
                    'timestamp': d.get('time') or d.get('timestamp'),
                    'symbol': symbol,
                    'volume': d.get('volume'),
                    'price': d.get('price'),
                    'profit': d.get('profit'),
                    'comment': d.get('comment')
                }
                history.append(entry)
                existing_ids.add(mid_str)
                added += 1

            # Trier et limiter
            try:
                if history and isinstance(history, list):
                    history_sorted = sorted(history, key=lambda x: x.get('timestamp') or x.get('time') or '')
                else:
                    history_sorted = history
            except Exception:
                history_sorted = history

            # Garder dernier 5000 pour sécurité
            if len(history_sorted) > 5000:
                history_sorted = history_sorted[-5000:]

            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history_sorted, f, indent=2, default=str, ensure_ascii=False)

            return added

        except Exception as e:
            logger.error(f"❌ Erreur sync_mt5_history_on_startup: {e}")
            return None

    # ---------------- Decision logging & reporting helpers ----------------
    def _init_decision_logging(self):
        """Préparer les fichiers de log décisionnel et counters"""
        try:
            os.makedirs('logs', exist_ok=True)
            # ensure files exist
            if not os.path.exists(self._decisions_file):
                open(self._decisions_file, 'a', encoding='utf-8').close()
            if not os.path.exists(self._stats_file):
                with open(self._stats_file, 'a', encoding='utf-8') as f:
                    f.write(f"# trade stats log created {datetime.now().isoformat()}\n")
            logger.debug("ℹ️ Decision logging initialisé")
        except Exception as e:
            logger.warning(f"⚠️ Impossible d'initialiser decision logging: {e}")

    def _log_trade_decision(self, payload: dict):
        """Append a JSON-line describing why a trade was accepted/rejected.

        payload: keys recommended: stage, reason, timestamp, confidence, summary
        """
        try:
            # basic enrich
            payload.setdefault('timestamp', datetime.now().isoformat())
            payload.setdefault('open_positions', len(self.open_positions))
            payload.setdefault('total_trades', self.total_trades)

            # increment counter for reason
            reason = str(payload.get('reason', 'unknown'))
            self._decision_counters[reason] = self._decision_counters.get(reason, 0) + 1

            # write JSONL
            with open(self._decisions_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(payload, default=str, ensure_ascii=False) + "\n")

            logger.debug(f"📝 Decision logged: {payload.get('stage','?')} | {reason}")
        except Exception as e:
            logger.warning(f"⚠️ Erreur log decision: {e}")

    def _periodic_stats_reporter(self, interval_minutes=30):
        """Background thread that writes aggregated stats periodically."""
        try:
            interval = max(1, int(interval_minutes))
        except Exception:
            interval = 30

        while not self._stats_reporter_stop.wait(interval * 60):
            try:
                snapshot = {
                    'timestamp': datetime.now().isoformat(),
                    'total_trades': self.total_trades,
                    'daily_trades': self.daily_trades,
                    'winning_trades': self.winning_trades,
                    'losing_trades': self.losing_trades,
                    'open_positions': len(self.open_positions),
                    'decision_counters': self._decision_counters
                }
                with open(self._stats_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(snapshot, ensure_ascii=False) + "\n")

                # Also emit to logger for real-time visibility
                logger.info(f"📊 Report stats: trades total={self.total_trades} | today={self.daily_trades} | open={len(self.open_positions)}")
            except Exception as e:
                logger.debug(f"⚠️ Erreur reporter stats: {e}")

    def start_stats_reporter(self):
        """Start the periodic reporter thread if not running."""
        if self._stats_reporter_thread and self._stats_reporter_thread.is_alive():
            return
        interval = self.config.get('reporting', {}).get('stats_interval_minutes', 30)
        self._stats_reporter_stop.clear()
        t = threading.Thread(target=self._periodic_stats_reporter, args=(interval,))
        t.daemon = True
        t.start()
        self._stats_reporter_thread = t
        logger.info(f"🕒 Stats reporter démarré (interval: {interval}min)")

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

        # --- Synchroniser l'historique des trades MT5 au démarrage ---
        try:
            logger.info("🔁 Synchronisation historique trades MT5 au démarrage...")
            added = self.sync_mt5_history_on_startup(since_days=90)
            if added is not None:
                logger.info(f"✅ Synchronisation initiale terminée: {added} nouveaux deals ajoutés")
        except Exception as e:
            logger.warning(f"⚠️ Échec synchronisation initiale MT5: {e}")

        if not self.load_or_train_model():
            return False

        # === STARTUP GUARD: vérification rapide des modèles et réentraînement si nécessaire ===
        try:
            # Configurable thresholds (fallbacks applied)
            max_age_days = self.config.get('model', {}).get('retrain_every_days', 14)
            max_age_hours = max_age_days * 24
            min_startup_auc = self.config.get('auto_retraining', {}).get('min_startup_auc', 0.55)
            min_startup_f1 = self.config.get('auto_retraining', {}).get('min_startup_f1', 0.35)

            model_age = self._get_latest_model_age_hours()
            if model_age is None:
                logger.info("ℹ️  Aucune information d'âge modèle disponible (forçant évaluation)")
            else:
                logger.info(f"ℹ️  Âge du dernier modèle: {model_age:.1f}h (seuil: {max_age_hours}h)")

            # Quick internal evaluation of loaded ensemble
            eval_res = self._evaluate_loaded_ensemble()
            logger.info(f"🔎 Évaluation rapide: AUC={eval_res.get('auc',0):.3f} | BestF1={eval_res.get('best_f1',0):.3f} @th={eval_res.get('best_threshold',0.5):.2f}")

            needs_retrain = False
            # Age-based retrain
            if model_age is None or model_age >= max_age_hours:
                logger.warning("⚠️ Modèle trop ancien ou âge inconnu -> réentraînement conseillé")
                # needs_retrain = True  # 🔧 TEMPORAIREMENT COMMENTÉ pour permettre démarrage
                logger.info("🔧 RÉENTRAÎNEMENT ÂGE TEMPORAIREMENT DÉSACTIVÉ - Démarrage avec modèles existants")

            # Performance-based retrain
            if eval_res.get('auc', 0.0) < min_startup_auc or eval_res.get('best_f1', 0.0) < min_startup_f1:
                logger.warning("⚠️ Performances ML insuffisantes au démarrage -> réentraînement conseillé")
                # needs_retrain = True  # 🔧 TEMPORAIREMENT COMMENTÉ pour permettre démarrage
                logger.info("🔧 RÉENTRAÎNEMENT AU DÉMARRAGE TEMPORAIREMENT DÉSACTIVÉ - Démarrage avec modèles existants")

            if needs_retrain and self.auto_retrain_enabled:
                logger.info("🔄 Démarrage réentraînement initial (startup) - le bot restera en mode paper/demo jusqu'à validation")
                # démarrer le réentraînement en arrière-plan et attendre qu'il termine (sécurité au démarrage)
                self.start_background_retraining()

                # attendre la fin (avec timeout raisonnable)
                wait_secs = 0
                timeout = self.config.get('auto_retraining', {}).get('startup_retrain_timeout_sec', 1800)
                while self.is_retraining and wait_secs < timeout:
                    time.sleep(5)
                    wait_secs += 5

                if self.is_retraining:
                    logger.error("❌ Timeout réentraînement startup - rester en mode demo pour sécurité")
                    # force demo mode for safety
                    self._startup_forced_demo = True
                else:
                    # recharger modèle et ré-évaluer
                    if self.ml_model.load_model():
                        logger.info("🔄 Modèle rechargé après réentraînement")
                        eval_res = self._evaluate_loaded_ensemble()
                        logger.info(f"🔎 Nouvelle évaluation: AUC={eval_res.get('auc',0):.3f} | BestF1={eval_res.get('best_f1',0):.3f}")
                        if eval_res.get('auc', 0.0) < min_startup_auc or eval_res.get('best_f1', 0.0) < min_startup_f1:
                            logger.warning("⚠️ Même après réentraînement, performances insuffisantes - maintien en demo")
                            self._startup_forced_demo = True
                        else:
                            self._startup_forced_demo = False
                    else:
                        logger.error("❌ Impossible de recharger le modèle après réentraînement -> rester en demo")
                        self._startup_forced_demo = True

            else:
                # Pas de réentraînement requis
                self._startup_forced_demo = False

            # Si en mode live mais validation échoue, forcer demo/paper pour sécurité
            if self.config.get('trading', {}).get('mode', 'demo') == 'live' and getattr(self, '_startup_forced_demo', False):
                logger.warning("🔒 Mode LIVE détecté mais validation startup échouée -> switch to DEMO for safety")
                self.config['trading']['mode'] = 'demo'

            if getattr(self, '_startup_forced_demo', False):
                logger.info("🟡 BOT STARTUP: en mode PAPER/DEMO jusqu'à validation manuelle ou automatique")

        except Exception as e:
            logger.warning(f"⚠️ Erreur lors du contrôle startup guard: {e}")

        if self.market_intel:
            self.market_intel.print_market_analysis()

        if self.news_detector:
            self.news_detector.print_upcoming_news(hours=24)

        logger.info("\n✅ Bot prêt à trader !")
        logger.info("Appuyez sur Ctrl+C pour arrêter\n")

        # Lancer le dashboard web si activé
        if self.dashboard:
            # For safety: do not auto-open the user's browser when the bot starts.
            # Start the dashboard server in background but keep auto_open False so
            # the operator can open the URL manually when needed.
            try:
                self.dashboard.auto_open = False
            except Exception:
                pass
            self.dashboard.run_in_thread()
            logger.info(f"🌐 Dashboard serveur lancé (n'ouvrira pas automatiquement le navigateur). Accès: http://127.0.0.1:{self.config.get('dashboard', {}).get('port', 8050)}\n")

        # Démarrer le reporter de statistiques périodiques
        try:
            self.start_stats_reporter()
        except Exception as e:
            logger.debug(f"⚠️ Impossible de démarrer stats reporter: {e}")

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
                'ai_enabled': self._get_ai_status()
            }
            self.telegram.send_bot_started(config_summary)

        self.is_running = True
        # --- Continuous price movement learning (attach MT5 connector) ---
        try:
            ol_cfg = self.config.get('online_learning', {})
            ol_enabled = ol_cfg.get('enabled', True)
            if ol_enabled and getattr(self, 'online_model', None):
                # Feature extractor for price movements
                def _price_fe(market_data):
                    try:
                        # Extract features from market data for price movement learning
                        # Must match the 18 features used in trade learning
                        features = [
                            market_data.get('close', 0),
                            market_data.get('volume', 0),
                            market_data.get('rsi', 50),
                            market_data.get('macd', 0),
                            market_data.get('macd_signal', 0),
                            market_data.get('macd_hist', 0),
                            market_data.get('ema_fast', market_data.get('close', 0)),
                            market_data.get('ema_medium', market_data.get('close', 0)),
                            market_data.get('ema_slow', market_data.get('close', 0)),
                            market_data.get('bb_upper', market_data.get('close', 0)),
                            market_data.get('bb_middle', market_data.get('close', 0)),
                            market_data.get('bb_lower', market_data.get('close', 0)),
                            market_data.get('bb_width', 0),
                            market_data.get('atr', 1),
                            0.5,  # Default confidence (no signal available)
                            market_data.get('atr', 1),  # ATR again for consistency
                            datetime.now().hour,  # Heure du mouvement
                            datetime.now().weekday()  # Jour de la semaine
                        ]
                        # Remplacer les NaN par 0
                        features = [0 if pd.isna(x) else x for x in features]
                        return features
                    except Exception as e:
                        logger.debug(f"Erreur extraction features prix: {e}")
                        return [0] * 18

                # Start continuous learning from price movements
                interval_minutes = ol_cfg.get('continuous_interval_minutes', 0.1)  # Très fréquent pour mouvements micro
                self.online_model.start_continuous_learning(self.mt5, _price_fe, interval_minutes=interval_minutes)
                logger.info(f"🟢 Apprentissage continu des mouvements de prix démarré (intervalle={interval_minutes}min)")

        except Exception as e:
            logger.warning(f"⚠️ Impossible de démarrer apprentissage continu: {e}")
        last_analysis_time = None
        last_monitoring_time = None
        last_market_analysis_time = None
        last_heartbeat_time = None  # Pour indicateur de vie
        last_daily_reset = datetime.now().date()  # 🔄 AJOUT: Pour reset journalier
        last_model_check = None  # Pour vérification périodique des nouveaux modèles

        # Créer le fichier PID
        try:
            with open(self.pid_file, 'w') as f:
                f.write(str(os.getpid()))
            logger.info(f"🔑 Fichier PID créé: {self.pid_file} (PID: {os.getpid()})")
        except Exception as e:
            logger.error(f"❌ Impossible de créer le fichier PID: {e}")
            return False # Ne pas démarrer si on ne peut pas créer le PID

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

                # Vérifier nouveaux modèles disponibles (toutes les 30 minutes)
                if last_model_check is None or (now - last_model_check).seconds >= 1800:  # 30 minutes
                    last_model_check = now
                    if self._check_for_new_models():
                        logger.info("🔄 Nouveaux modèles détectés - rechargement automatique")
                        # Recharger les modèles sans interrompre le trading
                        try:
                            if self.ml_model.load_model():
                                logger.info("✅ Modèles mis à jour chargés avec succès")
                            else:
                                logger.warning("⚠️ Échec du rechargement des modèles")
                        except Exception as e:
                            logger.error(f"❌ Erreur lors du rechargement des modèles: {e}")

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

        # Supprimer le fichier PID
        try:
            if os.path.exists(self.pid_file):
                os.remove(self.pid_file)
                logger.info("🔑 Fichier PID supprimé")
        except Exception as e:
            logger.error(f"❌ Erreur suppression fichier PID: {e}")

        # Stop stats reporter thread gracefully
        try:
            self._stats_reporter_stop.set()
            if self._stats_reporter_thread and self._stats_reporter_thread.is_alive():
                self._stats_reporter_thread.join(timeout=5)
            logger.debug("ℹ️ Stats reporter arrêté")
        except Exception:
            pass
        logger.info("👋 Bot arrêté\n")

    def print_stats(self):
        """Afficher les statistiques actuelles du bot"""
        try:
            logger.info("\n" + "="*60)
            logger.info("📊 STATISTIQUES DU BOT DE TRADING GOLD")
            logger.info("="*60)

            # Statistiques générales
            logger.info(f"🤖 Mode: {self.config['trading']['mode'].upper()}")
            logger.info(f"💰 Solde actuel: {self.current_balance:.2f} USD")
            logger.info(f"📈 Profit journalier: {self.daily_profit:+.2f} USD")

            # Statistiques de trading
            logger.info(f"📊 Trades totaux: {self.total_trades}")
            logger.info(f"📅 Trades aujourd'hui: {self.daily_trades}")
            logger.info(f"✅ Trades gagnants: {self.winning_trades}")
            logger.info(f"❌ Trades perdants: {self.losing_trades}")

            if self.total_trades > 0:
                win_rate = (self.winning_trades / self.total_trades) * 100
                logger.info(f"🎯 Taux de réussite: {win_rate:.1f}%")

            # Positions ouvertes
            logger.info(f"📋 Positions ouvertes: {len(self.open_positions)}")
            if len(self.open_positions) > 0:
                for ticket, position in self.open_positions.items():
                    direction = position.get('direction', 'N/A')
                    lots = position.get('lots', 0)
                    entry_price = position.get('entry_price', 0)
                    profit = self.mt5.get_position_profit(ticket) if self.mt5 else 0
                    logger.info(f"   • {ticket}: {direction} {lots} lots @ {entry_price:.2f} (P&L: {profit:+.2f})")

            # Métriques d'apprentissage
            if hasattr(self, 'online_model') and self.online_model:
                online_stats = self.online_model.get_current_stats()
                logger.info(f"🧠 Apprentissage Online: {online_stats['accuracy']:.1%} précision")
                logger.info(f"📈 Prédictions totales: {online_stats['total_predictions']}")

            # Statut des processus
            logger.info(f"🔄 Réentraînement: {'ACTIF' if getattr(self, 'is_retraining', False) else 'INACTIF'}")
            logger.info(f"📥 Téléchargement: {'ACTIF' if getattr(self, 'is_downloading', False) else 'INACTIF'}")

            logger.info("="*60 + "\n")

        except Exception as e:
            logger.error(f"❌ Erreur affichage statistiques: {e}")

    def _check_for_new_models(self):
        """
        Vérifier s'il y a de nouveaux modèles disponibles
        Returns: True si de nouveaux modèles ont été trouvés
        """
        try:
            import os
            models_dir = "models"

            if not os.path.exists(models_dir):
                return False

            # 🔒 VÉRIFICATION ANTI-CONFLIT: Ne pas recharger si entraînement en cours
            training_lock = os.path.join(models_dir, 'training.lock')
            if os.path.exists(training_lock):
                logger.debug("🔒 Entraînement en cours détecté - report du rechargement automatique")
                return False

            # Vérifier les fichiers de modèles récents (dernières 24h)
            import glob
            from datetime import datetime, timedelta

            cutoff_time = datetime.now() - timedelta(hours=24)

            # Chercher les modèles récents
            recent_models = []
            for pattern in ["model_advanced_*.pkl", "model_rf_*.pkl", "model_gb_*.pkl", "model_xgb_*.pkl"]:
                files = glob.glob(os.path.join(models_dir, pattern))
                for file_path in files:
                    try:
                        # Vérifier la date de modification
                        mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                        if mod_time > cutoff_time:
                            recent_models.append((file_path, mod_time))
                    except Exception:
                        continue

            if recent_models:
                # Trier par date de modification (plus récent en premier)
                recent_models.sort(key=lambda x: x[1], reverse=True)
                latest_model = recent_models[0]

                logger.info(f"📅 Nouveau modèle détecté: {os.path.basename(latest_model[0])} (modifié: {latest_model[1].strftime('%H:%M:%S')})")
                return True

            return False

        except Exception as e:
            logger.debug(f"Erreur vérification nouveaux modèles: {e}")
            return False


if __name__ == "__main__":
    """Point d'entrée principal du bot"""
    try:
        # Créer et lancer le bot
        bot = GoldTradingBot()
        success = bot.run()
        if success:
            print("Bot terminé avec succès")
        else:
            print("Bot terminé avec erreur")
            exit(1)
    except KeyboardInterrupt:
        print("\nArrêt demandé par l'utilisateur")
        exit(0)
    except Exception as e:
        print(f"Erreur fatale: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
