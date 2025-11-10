"""
Bot de Trading GOLD ULTIMATE - Hybride
Combine TOUS les modules existants + nouvelles améliorations
Réutilise les modèles déjà entraînés !
"""

import yaml
import logging
import time
import os
from datetime import datetime, timedelta
import pandas as pd
from colorlog import ColoredFormatter

# === MODULES EXISTANTS (déjà testés) ===
from mt5_connector import MT5Connector
from technical_indicators import TechnicalIndicators
from advanced_ml_model import AdvancedTradingMLModel  # Votre modèle actuel
from news_detector import EconomicNewsDetector

# === NOUVEAUX MODULES (améliorations) ===
try:
    from advanced_ai_model import AdvancedAIModel  # LSTM + Multi-timeframe
    ADVANCED_AI_AVAILABLE = True
except ImportError:
    ADVANCED_AI_AVAILABLE = False

try:
    from market_intelligence import MarketIntelligence
    MARKET_INTEL_AVAILABLE = True
except ImportError:
    MARKET_INTEL_AVAILABLE = False

try:
    from advanced_risk_manager import AdvancedRiskManager
    ADVANCED_RISK_AVAILABLE = True
except ImportError:
    ADVANCED_RISK_AVAILABLE = False


class GoldTradingBotUltimate:
    """
    Bot de trading GOLD Ultimate
    Combine tous les modules existants + améliorations
    """

    def __init__(self, config_file='config.yaml'):
        """Initialisation du bot ultimate"""
        # Charger configuration
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Setup logging
        self._setup_logging()

        # Charger profil capital
        self._load_capital_profile()

        # === MODULES CORE (existants) ===
        self.mt5 = MT5Connector(self.config['mt5'])
        self.indicators = TechnicalIndicators(self.config['indicators'])

        # Votre modèle ML existant (déjà entraîné !)
        self.ml_model = AdvancedTradingMLModel(self.config['model'])
        logger.info("✅ Modèle ML Existant chargé (Ensemble RF+GB+XGB)")

        # === MODULES OPTIONNELS AVANCÉS ===

        # IA Avancée (LSTM) si disponible
        if ADVANCED_AI_AVAILABLE:
            try:
                self.ai_model = AdvancedAIModel(self.config['model'])
                logger.info("🧠 Modèle IA Avancé activé (LSTM + Multi-timeframe)")
                self.use_advanced_ai = True
            except Exception as e:
                logger.warning(f"⚠️ IA Avancée non disponible : {e}")
                self.ai_model = None
                self.use_advanced_ai = False
        else:
            self.ai_model = None
            self.use_advanced_ai = False

        # Intelligence de Marché
        if MARKET_INTEL_AVAILABLE:
            try:
                self.market_intel = MarketIntelligence(self.config)
                logger.info("🌍 Intelligence de Marché activée")
                self.use_market_intel = True
            except Exception as e:
                logger.warning(f"⚠️ Market Intelligence non disponible : {e}")
                self.market_intel = None
                self.use_market_intel = False
        else:
            self.market_intel = None
            self.use_market_intel = False

        # Risk Manager Avancé
        if ADVANCED_RISK_AVAILABLE:
            try:
                self.risk_manager = AdvancedRiskManager(self.config)
                logger.info("⚖️ Risk Manager Avancé activé (Kelly Criterion)")
                self.use_advanced_risk = True
            except Exception as e:
                logger.warning(f"⚠️ Risk Manager Avancé non disponible : {e}")
                self.risk_manager = None
                self.use_advanced_risk = False
        else:
            self.risk_manager = None
            self.use_advanced_risk = False

        # News Detector
        if self.config['news']['enabled']:
            self.news_detector = EconomicNewsDetector(self.config['news'])
            logger.info("📰 Détection de News activée")
        else:
            self.news_detector = None

        # État du bot
        self.is_running = False
        self.daily_trades = 0
        self.daily_profit = 0
        self.start_balance = 0
        self.current_balance = 0
        self.open_positions = {}

        # Statistiques
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0

        self.last_news_check = None

        logger.info("🚀 Bot de Trading GOLD ULTIMATE initialisé")

    def _load_capital_profile(self):
        """Charger le profil de capital"""
        profile_name = self.config['trading'].get('capital_profile', 'medium')

        if 'capital_profiles' not in self.config:
            logger.warning("⚠️ Aucun profil de capital défini")
            return

        if profile_name not in self.config['capital_profiles']:
            logger.warning(f"⚠️ Profil '{profile_name}' introuvable")
            profile_name = 'medium'

        profile = self.config['capital_profiles'][profile_name]

        # Écraser les paramètres de stratégie
        for key, value in profile.items():
            self.config['strategy'][key] = value

        logger.info(f"💼 Profil de capital : {profile_name.upper()}")
        logger.info(f"   Risque par trade : {profile['risk_per_trade_percent']}%")
        logger.info(f"   TP/SL : {profile['take_profit_pips']}/{profile['stop_loss_pips']} pips")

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
            file_handler = logging.FileHandler(
                'logs/gold_bot_ultimate.log',
                encoding='utf-8'
            )
            file_handler.setFormatter(
                logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            )

        logger = logging.getLogger(__name__)
        logger.setLevel(self.config['logging']['level'])
        logger.addHandler(console_handler)

        if self.config['logging']['log_to_file']:
            logger.addHandler(file_handler)

    def connect(self):
        """Se connecter à MT5"""
        logger.info("🔌 Connexion à MetaTrader 5...")

        login = self.config['mt5'].get('login', 0)
        password = self.config['mt5'].get('password', '')
        server = self.config['mt5'].get('server', '')

        if login == 0:
            if self.mt5.connect():
                balance = self.mt5.get_balance()
                if balance is not None:
                    self.start_balance = balance
                    self.current_balance = balance
                    if self.use_advanced_risk:
                        self.risk_manager.update_equity(balance)
                    logger.info(f"✅ Connexion établie | Solde : {balance:.2f} USD")
                    return True
        else:
            if self.mt5.connect(login=login, password=password, server=server):
                balance = self.mt5.get_balance()
                if balance is not None:
                    self.start_balance = balance
                    self.current_balance = balance
                    if self.use_advanced_risk:
                        self.risk_manager.update_equity(balance)
                    return True

        logger.error("❌ Échec connexion MT5")
        return False

    def load_or_train_model(self):
        """Charger les modèles (existant + avancé si disponible)"""
        logger.info("🤖 Chargement des modèles ML...")

        # 1. Charger votre modèle existant (priorité car déjà entraîné)
        if self.ml_model.load_model():
            logger.info("✅ Modèle ML Existant chargé depuis fichier")
            logger.info("   📦 Utilise model_advanced_latest.pkl ou model_latest.pkl")
        else:
            logger.warning("⚠️ Aucun modèle existant - Entraînement nécessaire")
            logger.info("   💡 Lancez master_training.py ou train_from_csv.py d'abord")
            return False

        # 2. Charger modèle IA avancé si disponible
        if self.use_advanced_ai and self.ai_model is not None:
            if self.ai_model.load_model():
                logger.info("✅ Modèle IA Avancé chargé (LSTM)")
            else:
                logger.info("   ℹ️ Modèle LSTM non trouvé - Utilisation ML classique uniquement")
                self.use_advanced_ai = False

        return True

    def can_trade(self):
        """Vérifier si on peut trader"""
        # Vérifier les news
        if self.news_detector:
            should_stop, reason, _ = self.news_detector.should_stop_trading()
            if should_stop:
                return False, reason

        # Vérifier les horaires
        if self.config['trading_hours']['enabled']:
            now = datetime.utcnow()
            start_hour = self.config['trading_hours']['start_hour']
            end_hour = self.config['trading_hours']['end_hour']

            if not (start_hour <= now.hour < end_hour):
                return False, "Hors horaires de trading"

            if self.config['trading_hours']['avoid_weekends'] and now.weekday() >= 5:
                return False, "Week-end"

        # Vérifier avec risk manager si disponible
        if self.use_advanced_risk:
            can_trade, reason = self.risk_manager.should_open_new_position(
                self.current_balance,
                len(self.open_positions),
                self.daily_trades,
                self.daily_profit
            )
            return can_trade, reason
        else:
            # Vérifications basiques
            max_daily = self.config['strategy']['max_daily_trades']
            if self.daily_trades >= max_daily:
                return False, f"Limite {max_daily} trades/jour atteinte"

            max_loss = self.config['strategy']['max_daily_loss_percent'] / 100
            if self.daily_profit / self.start_balance < -max_loss:
                return False, "Perte journalière limite atteinte"

            return True, "OK"

    def analyze_market(self):
        """
        Analyser le marché
        Mode HYBRIDE : Utilise modèle existant + améliorations si disponibles
        """
        try:
            # Récupérer données
            lookback = self.config['model']['lookback_candles']
            df = self.mt5.get_candles(
                timeframe=self.config['strategy']['timeframe'],
                count=lookback + 100
            )

            if df is None or len(df) < lookback:
                logger.warning("⚠️ Pas assez de données")
                return None

            # Ajouter indicateurs
            df_with_indicators = self.indicators.add_all_indicators(df)

            if df_with_indicators is None:
                return None

            # === PRÉDICTION ML (votre modèle existant) ===
            should_trade_ml, direction_ml, confidence_ml = self.ml_model.should_trade(df_with_indicators)

            if not should_trade_ml:
                return None

            # === AMÉLIORATION 1 : IA Avancée (si disponible) ===
            if self.use_advanced_ai and self.ai_model is not None:
                try:
                    # Récupérer aussi M15 et H4 pour analyse multi-timeframe
                    data_dict = {'H1': df_with_indicators}

                    # Optionnel : ajouter M15 et H4
                    for tf in ['M15', 'H4']:
                        df_tf = self.mt5.get_candles(timeframe=tf, count=lookback + 100)
                        if df_tf is not None:
                            df_tf_ind = self.indicators.add_all_indicators(df_tf)
                            if df_tf_ind is not None:
                                data_dict[tf] = df_tf_ind

                    # Prédiction IA avancée
                    should_trade_ai, direction_ai, confidence_ai = self.ai_model.should_trade(data_dict)

                    # Combiner les deux modèles
                    if should_trade_ai and direction_ml == direction_ai:
                        # Les deux modèles sont d'accord - boost confiance
                        confidence_ml = min(1.0, (confidence_ml + confidence_ai) / 2 * 1.1)
                        logger.info(f"   ✅ ML + IA alignés → Confiance boostée à {confidence_ml:.2%}")
                    elif should_trade_ai and direction_ml != direction_ai:
                        # Désaccord - réduire confiance
                        confidence_ml *= 0.7
                        logger.warning(f"   ⚠️ ML et IA en désaccord → Confiance réduite à {confidence_ml:.2%}")
                except Exception as e:
                    logger.debug(f"IA Avancée erreur (ignorée) : {e}")

            # === AMÉLIORATION 2 : Intelligence de Marché ===
            regime = 'NORMAL'
            if self.use_market_intel and self.market_intel is not None:
                try:
                    # Détecter régime
                    regime = self.market_intel.detect_market_regime(df_with_indicators)

                    # Ajuster signal selon sentiment
                    signal_value = 1 if direction_ml == "CALL" else -1
                    _, confidence_ml = self.market_intel.adjust_signal_with_correlations(
                        signal_value,
                        confidence_ml
                    )
                except Exception as e:
                    logger.debug(f"Market Intel erreur (ignorée) : {e}")

            # Vérifier confiance minimum
            min_confidence = self.config['model'].get('min_confidence', 0.60)
            if confidence_ml < min_confidence:
                logger.info(f"   ℹ️ Confiance trop faible ({confidence_ml:.2%})")
                return None

            # Obtenir prix et ATR
            bid, ask = self.mt5.get_current_price()
            atr = df_with_indicators['atr'].iloc[-1] if 'atr' in df_with_indicators.columns else 2.0

            return {
                'direction': direction_ml,
                'confidence': confidence_ml,
                'regime': regime,
                'bid': bid,
                'ask': ask,
                'atr': atr
            }

        except Exception as e:
            logger.error(f"❌ Erreur analyse marché : {e}")
            return None

    def calculate_position_size(self, signal):
        """Calculer taille de position (avec risk manager si disponible)"""
        if self.use_advanced_risk and self.risk_manager is not None:
            try:
                # Utiliser Kelly Criterion
                sl_pips = self.config['strategy']['stop_loss_pips']
                lot_size = self.risk_manager.calculate_position_size(
                    self.current_balance,
                    signal['confidence'],
                    sl_pips,
                    pip_value=1.0,
                    regime=signal['regime']
                )
                return lot_size
            except Exception as e:
                logger.warning(f"⚠️ Risk Manager erreur : {e} - Calcul basique")

        # Calcul basique (fallback)
        if self.config['strategy'].get('use_fixed_lot', False):
            return self.config['strategy'].get('fixed_lot_size', 0.01)

        risk_percent = self.config['strategy']['risk_per_trade_percent'] / 100
        risk_amount = self.current_balance * risk_percent
        sl_pips = self.config['strategy']['stop_loss_pips']
        lots = risk_amount / (sl_pips * 1.0)

        # Limites
        lots = min(lots, self.config['strategy']['max_lots'])
        lots = max(lots, self.config['strategy']['min_lots'])

        return round(lots, 2)

    def calculate_tp_sl(self, signal, entry_price, direction):
        """Calculer TP/SL (avec risk manager si disponible)"""
        if self.use_advanced_risk and self.risk_manager is not None:
            try:
                tp_price, sl_price, tp_pips, sl_pips = self.risk_manager.calculate_optimal_tp_sl(
                    entry_price,
                    direction,
                    signal['atr'],
                    signal['confidence']
                )
                return tp_price, sl_price, tp_pips, sl_pips
            except Exception as e:
                logger.warning(f"⚠️ TP/SL dynamique erreur : {e} - Calcul basique")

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
        """Ouvrir une position"""
        try:
            direction = "BUY" if signal['direction'] == "CALL" else "SELL"
            entry_price = signal['ask'] if direction == "BUY" else signal['bid']

            # Calculer TP/SL
            tp_price, sl_price, tp_pips, sl_pips = self.calculate_tp_sl(signal, entry_price, direction)

            # Calculer lot size
            lot_size = self.calculate_position_size(signal)

            logger.info(f"📈 Ouverture {direction} | Lots: {lot_size} | Confiance: {signal['confidence']:.2%} | Régime: {signal['regime']}")
            logger.info(f"   TP: {tp_pips} pips | SL: {sl_pips} pips | R/R: {tp_pips/sl_pips:.2f}")

            # Ouvrir la position
            ticket = self.mt5.open_position(
                direction=direction,
                lots=lot_size,
                sl_pips=sl_pips,
                tp_pips=tp_pips,
                comment=f"GoldUltimate {signal['confidence']:.0%}"
            )

            if ticket:
                self.open_positions[ticket] = {
                    'ticket': ticket,
                    'direction': direction,
                    'lots': lot_size,
                    'entry_time': datetime.now(),
                    'entry_price': entry_price,
                    'tp_price': tp_price,
                    'sl_price': sl_price,
                    'confidence': signal['confidence'],
                    'regime': signal['regime']
                }

                self.daily_trades += 1
                self.total_trades += 1

                return ticket

        except Exception as e:
            logger.error(f"❌ Erreur ouverture position : {e}")

        return None

    def monitor_positions(self):
        """Surveiller les positions ouvertes"""
        if len(self.open_positions) == 0:
            return

        mt5_positions = self.mt5.get_open_positions()
        mt5_tickets = {pos.ticket for pos in mt5_positions}

        # Vérifier positions fermées
        for ticket in list(self.open_positions.keys()):
            if ticket not in mt5_tickets:
                self._handle_closed_position(ticket)

    def _handle_closed_position(self, ticket):
        """Gérer une position fermée"""
        if ticket not in self.open_positions:
            return

        position = self.open_positions[ticket]

        # Mettre à jour balance
        new_balance = self.mt5.get_balance()
        if new_balance:
            profit = new_balance - self.current_balance
            self.current_balance = new_balance
            self.daily_profit += profit

            # Enregistrer dans risk manager
            if self.use_advanced_risk and self.risk_manager is not None:
                self.risk_manager.record_trade(
                    position['entry_price'],
                    position.get('exit_price', position['entry_price']),
                    position['direction'],
                    position['lots'],
                    profit
                )
                self.risk_manager.update_equity(new_balance)

            if profit > 0:
                self.winning_trades += 1
                logger.info(f"✅ Position {ticket} fermée | Profit: +{profit:.2f} USD | Solde: {self.current_balance:.2f}")
            else:
                self.losing_trades += 1
                logger.info(f"❌ Position {ticket} fermée | Perte: {profit:.2f} USD | Solde: {self.current_balance:.2f}")

        del self.open_positions[ticket]

    def run(self):
        """Lancer le bot ultimate"""
        logger.info("\n" + "="*70)
        logger.info("🚀 DÉMARRAGE BOT GOLD ULTIMATE")
        logger.info("="*70)
        logger.info(f"Mode           : {self.config['trading']['mode'].upper()}")
        logger.info(f"Symbole        : {self.config['mt5']['symbol']}")
        logger.info(f"Timeframe      : {self.config['strategy']['timeframe']}")
        logger.info(f"ML Existant    : {'ACTIF' if self.ml_model else 'INACTIF'}")
        logger.info(f"IA Avancée     : {'ACTIF' if self.use_advanced_ai else 'INACTIF'}")
        logger.info(f"Market Intel   : {'ACTIF' if self.use_market_intel else 'INACTIF'}")
        logger.info(f"Risk Manager   : {'ACTIF (Kelly)' if self.use_advanced_risk else 'BASIQUE'}")
        logger.info(f"News Detection : {'ACTIVÉE' if self.news_detector else 'DÉSACTIVÉE'}")
        logger.info("="*70 + "\n")

        # Connexion
        if not self.connect():
            logger.error("❌ Impossible de se connecter à MT5")
            return False

        # Afficher infos compte
        self.mt5.print_account_info()

        # Charger modèles
        if not self.load_or_train_model():
            return False

        # Afficher analyse de marché si disponible
        if self.use_market_intel and self.market_intel is not None:
            self.market_intel.print_market_analysis()

        # Afficher news si disponible
        if self.news_detector:
            self.news_detector.print_upcoming_news(hours=24)

        logger.info("\n✅ Bot ULTIMATE prêt à trader GOLD !")
        logger.info("Appuyez sur Ctrl+C pour arrêter\n")

        self.is_running = True
        last_analysis_time = None
        last_monitoring_time = None
        last_market_analysis_time = None

        try:
            while self.is_running:
                # Vérifier si on peut trader
                can_trade, reason = self.can_trade()

                if not can_trade:
                    if "news" in reason.lower() or "drawdown" in reason.lower():
                        logger.warning(f"⏸️  {reason}")
                        time.sleep(60)
                    else:
                        logger.info(f"⏸️  Trading en pause : {reason}")
                        time.sleep(300)
                    continue

                now = datetime.now()

                # Afficher analyse marché toutes les heures
                if self.use_market_intel and (last_market_analysis_time is None or (now - last_market_analysis_time).seconds >= 3600):
                    last_market_analysis_time = now
                    self.market_intel.print_market_analysis()

                # Analyser le marché toutes les 5 minutes
                if last_analysis_time is None or (now - last_analysis_time).seconds >= 300:
                    last_analysis_time = now

                    logger.info("🔍 Analyse GOLD...")

                    signal = self.analyze_market()

                    if signal:
                        # Vérifier positions max
                        if len(self.open_positions) < 3:
                            self.open_position(signal)
                    else:
                        logger.info("   Pas de signal de trading")

                # Surveiller positions
                if last_monitoring_time is None or (now - last_monitoring_time).seconds >= 30:
                    last_monitoring_time = now
                    if len(self.open_positions) > 0:
                        self.monitor_positions()

                # Stats toutes les 30 min
                if now.minute in [0, 30] and now.second < 30:
                    self.print_stats()
                    if self.use_advanced_risk:
                        self.risk_manager.print_risk_stats()
                    time.sleep(30)

                time.sleep(10)

        except KeyboardInterrupt:
            logger.info("\n⏹️  Arrêt du bot demandé...")

        finally:
            self.stop()

        return True

    def stop(self):
        """Arrêter le bot"""
        self.is_running = False

        logger.info("\n📊 Fermeture des positions...")

        # Fermer toutes les positions
        for ticket in list(self.open_positions.keys()):
            try:
                self.mt5.close_position(ticket)
            except:
                pass

        # Stats finales
        self.print_stats()
        if self.use_advanced_risk:
            self.risk_manager.print_risk_stats()

        if self.mt5:
            self.mt5.disconnect()

        logger.info("👋 Bot arrêté proprement\n")

    def print_stats(self):
        """Afficher les statistiques"""
        win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0
        roi = ((self.current_balance - self.start_balance) / self.start_balance * 100) if self.start_balance > 0 else 0

        logger.info("\n" + "="*60)
        logger.info("📊 STATISTIQUES - GOLD BOT ULTIMATE")
        logger.info("="*60)
        logger.info(f"💰 Balance        : {self.current_balance:.2f} USD (Départ: {self.start_balance:.2f})")
        logger.info(f"📈 ROI            : {roi:+.2f}%")
        logger.info(f"📊 Profit Jour    : {self.daily_profit:+.2f} USD")
        logger.info(f"🎯 Trades Jour    : {self.daily_trades}")
        logger.info(f"📈 Total Trades   : {self.total_trades}")
        logger.info(f"✅ Gagnants       : {self.winning_trades}")
        logger.info(f"❌ Perdants       : {self.losing_trades}")
        logger.info(f"📊 Taux Réussite  : {win_rate:.1f}%")
        logger.info(f"🔓 Positions      : {len(self.open_positions)}")
        logger.info("="*60 + "\n")


# Point d'entrée principal
if __name__ == "__main__":
    bot = GoldTradingBotUltimate()
    bot.run()
