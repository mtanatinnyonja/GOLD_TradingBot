"""
Bot de Trading GOLD Ultra-Avancé
- Deep Learning LSTM + Ensemble ML
- Analyse Multi-Timeframe (M15, H1, H4)
- Intelligence de Marché (Sentiment, Corrélations)
- Gestion de Risque Avancée (Kelly Criterion)
- Détection de News
"""

import yaml
import logging
import time
import os
from datetime import datetime, timedelta
import pandas as pd
from colorlog import ColoredFormatter

# Modules existants
from mt5_connector import MT5Connector
from technical_indicators import TechnicalIndicators
from news_detector import EconomicNewsDetector

# Nouveaux modules avancés
from advanced_ai_model import AdvancedAIModel
from market_intelligence import MarketIntelligence
from advanced_risk_manager import AdvancedRiskManager


class GoldTradingBotAdvanced:
    """Bot de trading GOLD ultra-avancé avec IA et analyse complète"""

    def __init__(self, config_file='config.yaml'):
        """Initialisation du bot avancé"""
        # Charger configuration
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Setup logging
        self._setup_logging()

        # Charger le profil de capital
        self._load_capital_profile()

        # === MODULES CORE ===
        self.mt5 = MT5Connector(self.config['mt5'])
        self.indicators = TechnicalIndicators(self.config['indicators'])

        # === MODULES AVANCÉS ===
        # IA Avancée (LSTM + Ensemble)
        self.ai_model = AdvancedAIModel(self.config['model'])
        logger.info("🧠 Modèle IA Avancé initialisé (LSTM + Ensemble)")

        # Intelligence de Marché
        self.market_intel = MarketIntelligence(self.config)
        logger.info("🌍 Intelligence de Marché initialisée")

        # Gestionnaire de Risque Avancé
        self.risk_manager = AdvancedRiskManager(self.config)
        logger.info("⚖️ Gestionnaire de Risque Avancé initialisé")

        # Détection de News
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

        # Dernière news
        self.last_news_check = None

        logger.info("🚀 Bot de Trading GOLD AVANCÉ initialisé")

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
                'logs/gold_bot_advanced.log',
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
                    self.risk_manager.update_equity(balance)
                    logger.info(f"✅ Connexion établie | Solde : {balance:.2f} USD")
                    return True
        else:
            if self.mt5.connect(login=login, password=password, server=server):
                balance = self.mt5.get_balance()
                if balance is not None:
                    self.start_balance = balance
                    self.current_balance = balance
                    self.risk_manager.update_equity(balance)
                    return True

        logger.error("❌ Échec connexion MT5")
        return False

    def load_or_train_model(self):
        """Charger ou entraîner le modèle IA"""
        logger.info("🤖 Chargement du modèle IA...")

        # Essayer de charger modèle existant
        if self.ai_model.load_model():
            logger.info("✅ Modèle IA chargé depuis fichier")
            return True

        # Sinon, entraîner un nouveau modèle
        logger.info("🎓 Entraînement d'un nouveau modèle IA...")

        # Récupérer données multi-timeframe
        data_dict = {}

        for tf in ['M15', 'H1', 'H4']:
            logger.info(f"📊 Récupération {tf}...")

            # Nombre de bougies selon timeframe
            counts = {'M15': 8640, 'H1': 4320, 'H4': 1080}  # ~6 mois

            df = self.mt5.get_candles(timeframe=tf, count=counts.get(tf, 4320))

            if df is None:
                logger.warning(f"⚠️ Impossible de récupérer {tf}")
                continue

            # Ajouter indicateurs
            df_with_indicators = self.indicators.add_all_indicators(df)

            if df_with_indicators is not None:
                data_dict[tf] = df_with_indicators

        if len(data_dict) == 0:
            logger.error("❌ Aucune donnée disponible")
            return False

        # Entraîner le modèle
        accuracy = self.ai_model.train(data_dict)

        if accuracy and accuracy > 0.50:
            logger.info(f"✅ Modèle IA entraîné : {accuracy:.2%}")
            return True
        else:
            logger.error("❌ Modèle pas assez performant")
            return False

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

        # Vérifier avec le risk manager
        can_trade, reason = self.risk_manager.should_open_new_position(
            self.current_balance,
            len(self.open_positions),
            self.daily_trades,
            self.daily_profit
        )

        return can_trade, reason

    def analyze_market_multi_timeframe(self):
        """Analyser le marché sur plusieurs timeframes"""
        try:
            # Récupérer données pour chaque timeframe
            data_dict = {}

            for tf in ['M15', 'H1', 'H4']:
                df = self.mt5.get_candles(
                    timeframe=tf,
                    count=self.config['model']['lookback_candles'] + 100
                )

                if df is None or len(df) < 100:
                    logger.warning(f"⚠️ Pas assez de données {tf}")
                    continue

                # Ajouter indicateurs
                df_with_indicators = self.indicators.add_all_indicators(df)

                if df_with_indicators is not None:
                    data_dict[tf] = df_with_indicators

            if len(data_dict) == 0:
                return None

            # Obtenir signal du modèle IA
            should_trade, direction, confidence = self.ai_model.should_trade(data_dict)

            if not should_trade:
                return None

            # Détecter le régime de marché
            regime = self.market_intel.detect_market_regime(data_dict.get('H1'))

            # Ajuster le signal avec les corrélations de marché
            signal_value = 1 if direction == "CALL" else -1
            adjusted_signal, adjusted_confidence = self.market_intel.adjust_signal_with_correlations(
                signal_value,
                confidence
            )

            # Si confiance ajustée trop faible, pas de trade
            min_confidence = self.config['model'].get('min_confidence', 0.60)
            if adjusted_confidence < min_confidence:
                logger.info(f"   ⚠️ Confiance après ajustement trop faible ({adjusted_confidence:.2%})")
                return None

            # Obtenir le prix actuel
            bid, ask = self.mt5.get_current_price()

            # Calculer ATR pour TP/SL dynamiques
            atr = data_dict['H1']['atr'].iloc[-1] if 'H1' in data_dict else 2.0

            return {
                'direction': direction,
                'confidence': adjusted_confidence,
                'regime': regime,
                'bid': bid,
                'ask': ask,
                'atr': atr
            }

        except Exception as e:
            logger.error(f"❌ Erreur analyse multi-timeframe : {e}")
            return None

    def open_position(self, signal):
        """Ouvrir une position avec gestion de risque avancée"""
        try:
            direction = "BUY" if signal['direction'] == "CALL" else "SELL"
            entry_price = signal['ask'] if direction == "BUY" else signal['bid']

            # Calculer TP/SL optimaux avec ATR
            tp_price, sl_price, tp_pips, sl_pips = self.risk_manager.calculate_optimal_tp_sl(
                entry_price,
                direction,
                signal['atr'],
                signal['confidence']
            )

            # Calculer position size avec Kelly Criterion
            lot_size = self.risk_manager.calculate_position_size(
                self.current_balance,
                signal['confidence'],
                sl_pips,
                pip_value=1.0,  # 1 USD par pip pour 0.01 lot GOLD
                regime=signal['regime']
            )

            logger.info(f"📈 Ouverture {direction} | Lots: {lot_size} | Confiance: {signal['confidence']:.2%} | Régime: {signal['regime']}")
            logger.info(f"   TP: {tp_pips} pips | SL: {sl_pips} pips | R/R: {tp_pips/sl_pips:.2f}")

            # Ouvrir la position
            ticket = self.mt5.open_position(
                direction=direction,
                lots=lot_size,
                sl_pips=sl_pips,
                tp_pips=tp_pips,
                comment=f"GoldAI {signal['confidence']:.0%}"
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

            # Enregistrer dans le risk manager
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
        """Lancer le bot avancé"""
        logger.info("\n" + "="*70)
        logger.info("🚀 DÉMARRAGE BOT GOLD ULTRA-AVANCÉ")
        logger.info("="*70)
        logger.info(f"Mode           : {self.config['trading']['mode'].upper()}")
        logger.info(f"Symbole        : {self.config['mt5']['symbol']}")
        logger.info(f"Timeframe      : Multi (M15, H1, H4)")
        logger.info(f"IA             : LSTM + Ensemble ML")
        logger.info(f"Risk Sizing    : Kelly Criterion")
        logger.info(f"News Detection : {'ACTIVÉE' if self.news_detector else 'DÉSACTIVÉE'}")
        logger.info("="*70 + "\n")

        # Connexion
        if not self.connect():
            logger.error("❌ Impossible de se connecter à MT5")
            return False

        # Afficher infos compte
        self.mt5.print_account_info()

        # Charger/entraîner modèle
        if not self.load_or_train_model():
            return False

        # Afficher analyse de marché initiale
        self.market_intel.print_market_analysis()

        # Afficher les prochaines news
        if self.news_detector:
            self.news_detector.print_upcoming_news(hours=24)

        logger.info("\n✅ Bot prêt à trader GOLD !")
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

                # Afficher analyse de marché toutes les heures
                if last_market_analysis_time is None or (now - last_market_analysis_time).seconds >= 3600:
                    last_market_analysis_time = now
                    self.market_intel.print_market_analysis()

                # Analyser le marché toutes les 5 minutes
                if last_analysis_time is None or (now - last_analysis_time).seconds >= 300:
                    last_analysis_time = now

                    logger.info("🔍 Analyse Multi-Timeframe GOLD...")

                    signal = self.analyze_market_multi_timeframe()

                    if signal:
                        # Vérifier si on peut ouvrir une position
                        if len(self.open_positions) < 3:
                            self.open_position(signal)
                    else:
                        logger.info("   Pas de signal de trading")

                # Surveiller positions toutes les 30 secondes
                if last_monitoring_time is None or (now - last_monitoring_time).seconds >= 30:
                    last_monitoring_time = now
                    if len(self.open_positions) > 0:
                        self.monitor_positions()

                # Afficher stats toutes les 30 minutes
                if now.minute in [0, 30] and now.second < 30:
                    self.print_stats()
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
        self.risk_manager.print_risk_stats()

        if self.mt5:
            self.mt5.disconnect()

        logger.info("👋 Bot arrêté proprement\n")

    def print_stats(self):
        """Afficher les statistiques"""
        win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0
        roi = ((self.current_balance - self.start_balance) / self.start_balance * 100) if self.start_balance > 0 else 0

        logger.info("\n" + "="*60)
        logger.info("📊 STATISTIQUES TRADING - GOLD BOT ADVANCED")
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
    bot = GoldTradingBotAdvanced()
    bot.run()
