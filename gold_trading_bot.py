"""
Bot de Trading Automatique pour GOLD (XAU/USD) avec détection de NEWS
"""

import yaml
import logging
import time
import os
from datetime import datetime, timedelta
import pandas as pd
from colorlog import ColoredFormatter

from mt5_connector import MT5Connector
from technical_indicators import TechnicalIndicators
from advanced_ml_model import AdvancedTradingMLModel
from news_detector import EconomicNewsDetector


class GoldTradingBot:
    """Bot de trading automatique pour GOLD"""
    
    def __init__(self, config_file='config.yaml'):
        """
        Initialisation du bot
        
        Args:
            config_file: Fichier de configuration
        """
        # Charger la configuration
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # Setup logging first
        self._setup_logging()
        
        # Charger le profil de capital sélectionné
        self._load_capital_profile()
        
        # Modules
        self.mt5 = MT5Connector(self.config['mt5'])
        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])
        
        # Module de détection de news
        if self.config['news']['enabled']:
            self.news_detector = EconomicNewsDetector(self.config['news'])
            logger.info("📰 Détection de news activée")
        else:
            self.news_detector = None
            logger.warning("⚠️ Détection de news désactivée")
        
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
        
        # Dernière news affichée
        self.last_news_check = None
        
        logger.info("🤖 Bot de Trading GOLD initialisé")
    
    def _load_capital_profile(self):
        """Charger le profil de capital et écraser les paramètres de stratégie"""
        profile_name = self.config['trading'].get('capital_profile', 'medium')
        
        if 'capital_profiles' not in self.config:
            logger.warning("⚠️ Aucun profil de capital défini, utilisation des paramètres par défaut")
            return
        
        if profile_name not in self.config['capital_profiles']:
            logger.warning(f"⚠️ Profil '{profile_name}' introuvable, utilisation de 'medium'")
            profile_name = 'medium'
        
        # Charger le profil
        profile = self.config['capital_profiles'][profile_name]
        
        # Écraser les paramètres de stratégie avec le profil
        for key, value in profile.items():
            self.config['strategy'][key] = value
        
        logger.info(f"💼 Profil de capital chargé : {profile_name.upper()}")
        logger.info(f"   Risque par trade : {profile['risk_per_trade_percent']}%")
        logger.info(f"   TP/SL : {profile['take_profit_pips']}/{profile['stop_loss_pips']} pips")
        logger.info(f"   Lots : {profile['min_lots']}-{profile['max_lots']}")
        
        if profile.get('use_fixed_lot', False):
            logger.info(f"   Mode : Taille fixe ({profile['fixed_lot_size']} lot)")
        else:
            logger.info(f"   Mode : Calcul automatique")
    
    def _setup_logging(self):
        """Configurer le logging avec couleurs"""
        global logger
        
        # Créer le dossier logs
        os.makedirs('logs', exist_ok=True)
        
        # Format coloré pour la console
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
        
        # Handler console
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        
        # Handler fichier
        if self.config['logging']['log_to_file']:
            file_handler = logging.FileHandler(
                'logs/gold_trading_bot.log',
                encoding='utf-8'
            )
            file_handler.setFormatter(
                logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            )
        
        # Configuration du logger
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
        
        # Si login = 0, utiliser le compte déjà connecté dans MT5
        if login == 0:
            if self.mt5.connect():
                balance = self.mt5.get_balance()
                if balance is not None:
                    self.start_balance = balance
                    self.current_balance = balance
                    logger.info(f"✅ Connexion établie | Solde : {balance:.2f} USD")
                    return True
        else:
            if self.mt5.connect(login=login, password=password, server=server):
                balance = self.mt5.get_balance()
                if balance is not None:
                    self.start_balance = balance
                    self.current_balance = balance
                    return True
        
        logger.error("❌ Échec de la connexion à MT5")
        return False
    
    def load_or_train_model(self):
        """Charger ou entraîner le modèle ML"""
        logger.info("🤖 Chargement du modèle ML...")
        
        # Essayer de charger un modèle existant
        if self.ml_model.load_model():
            logger.info("✅ Modèle chargé depuis le fichier")
            return True
        
        # Sinon, entraîner un nouveau modèle
        logger.info("🎓 Entraînement d'un nouveau modèle...")
        logger.info("📊 Récupération des données historiques GOLD...")
        
        # Récupérer 6 mois de données H1
        df = self.mt5.get_candles(
            timeframe="H1",
            count=4320  # 6 mois × 30 jours × 24h = 4320 heures
        )
        
        if df is None:
            logger.error("❌ Impossible de récupérer les données")
            return False
        
        # Ajouter les indicateurs
        logger.info("🔧 Calcul des indicateurs techniques...")
        df_with_indicators = self.indicators.add_all_indicators(df)
        
        if df_with_indicators is None:
            logger.error("❌ Erreur lors du calcul des indicateurs")
            return False
        
        # Entraîner le modèle
        accuracy = self.ml_model.train(df_with_indicators)
        
        if accuracy and accuracy > 0.55:
            logger.info(f"✅ Modèle entraîné avec succès : {accuracy:.2%}")
            return True
        else:
            logger.error("❌ Modèle pas assez performant pour trader")
            return False
    
    def check_news_status(self):
        """Vérifier le statut des news et afficher les prochaines"""
        if not self.news_detector:
            return True, None
        
        # Afficher les prochaines news toutes les heures
        now = datetime.now()
        if self.last_news_check is None or (now - self.last_news_check).seconds >= 3600:
            self.news_detector.print_upcoming_news(hours=8)
            self.last_news_check = now
        
        # Vérifier si on doit arrêter de trader
        should_stop, reason, event = self.news_detector.should_stop_trading()
        
        return not should_stop, reason
    
    def can_trade(self):
        """Vérifier si on peut trader"""
        # Vérifier les news
        can_trade_news, news_reason = self.check_news_status()
        if not can_trade_news:
            return False, news_reason
        
        # Vérifier les horaires
        if self.config['trading_hours']['enabled']:
            now = datetime.utcnow()
            start_hour = self.config['trading_hours']['start_hour']
            end_hour = self.config['trading_hours']['end_hour']
            
            if not (start_hour <= now.hour < end_hour):
                return False, "Hors horaires de trading"
            
            if self.config['trading_hours']['avoid_weekends'] and now.weekday() >= 5:
                return False, "Week-end"
        
        # Vérifier le nombre de trades journaliers
        max_daily_trades = self.config['strategy']['max_daily_trades']
        if self.daily_trades >= max_daily_trades:
            return False, f"Limite de {max_daily_trades} trades/jour atteinte"
        
        # Vérifier la perte journalière
        max_daily_loss = self.config['strategy']['max_daily_loss_percent'] / 100
        daily_loss_percent = self.daily_profit / self.start_balance if self.start_balance > 0 else 0
        
        if daily_loss_percent < -max_daily_loss:
            return False, f"Perte journalière limite atteinte : {daily_loss_percent:.2%}"
        
        return True, "OK"
    
    def analyze_market(self):
        """Analyser le marché et décider d'un trade"""
        # Récupérer les dernières bougies
        lookback = self.config['model']['lookback_candles']
        df = self.mt5.get_candles(
            timeframe=self.config['strategy']['timeframe'],
            count=lookback + 100
        )
        
        if df is None or len(df) < lookback:
            logger.warning("⚠️ Pas assez de données")
            return None
        
        # Ajouter les indicateurs
        df_with_indicators = self.indicators.add_all_indicators(df)
        
        if df_with_indicators is None:
            return None
        
        # Obtenir le signal du modèle ML
        should_trade, direction, confidence = self.ml_model.should_trade(df_with_indicators)
        
        if should_trade:
            bid, ask = self.mt5.get_current_price()
            return {
                'direction': direction,
                'confidence': confidence,
                'bid': bid,
                'ask': ask
            }
        
        return None
    
    def calculate_lot_size(self):
        """Calculer la taille du lot"""
        # Si mode taille fixe (pour micro capital)
        if self.config['strategy'].get('use_fixed_lot', False):
            fixed_size = self.config['strategy'].get('fixed_lot_size', 0.01)
            logger.debug(f"Mode taille fixe : {fixed_size} lot")
            return fixed_size
        
        # Sinon calcul automatique selon le risque
        risk_percent = self.config['strategy']['risk_per_trade_percent'] / 100
        risk_amount = self.current_balance * risk_percent
        stop_loss_pips = self.config['strategy']['stop_loss_pips']
        
        lots = self.mt5.calculate_lot_size(risk_amount, stop_loss_pips)
        
        # Appliquer les limites
        lots = min(lots, self.config['strategy']['max_lots'])
        lots = max(lots, self.config['strategy']['min_lots'])
        
        return lots
    
    def open_position(self, signal):
        """Ouvrir une position"""
        try:
            direction = "BUY" if signal['direction'] == "CALL" else "SELL"
            lots = self.calculate_lot_size()
            
            sl_pips = self.config['strategy']['stop_loss_pips']
            tp_pips = self.config['strategy']['take_profit_pips']
            
            logger.info(f"📈 Ouverture position {direction} | Lots: {lots} | Confiance: {signal['confidence']:.2%}")
            
            # Ouvrir la position sur MT5
            ticket = self.mt5.open_position(
                direction=direction,
                lots=lots,
                sl_pips=sl_pips,
                tp_pips=tp_pips,
                comment=f"GoldBot {signal['confidence']:.0%}"
            )
            
            if ticket:
                self.open_positions[ticket] = {
                    'ticket': ticket,
                    'direction': direction,
                    'lots': lots,
                    'entry_time': datetime.now(),
                    'entry_price': signal['bid'] if direction == "SELL" else signal['ask']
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
        
        # Récupérer toutes les positions ouvertes sur MT5
        mt5_positions = self.mt5.get_open_positions()
        mt5_tickets = {pos.ticket for pos in mt5_positions}
        
        # Vérifier les positions fermées
        for ticket in list(self.open_positions.keys()):
            if ticket not in mt5_tickets:
                # Position fermée
                self._handle_closed_position(ticket)
    
    def _handle_closed_position(self, ticket):
        """Gérer une position fermée"""
        if ticket not in self.open_positions:
            return
        
        position = self.open_positions[ticket]
        
        # On ne peut pas récupérer le profit exact ici car position déjà fermée
        # On log simplement la fermeture
        logger.info(f"💼 Position {ticket} fermée")
        
        # Retirer de la liste
        del self.open_positions[ticket]
        
        # Mettre à jour le balance
        new_balance = self.mt5.get_balance()
        if new_balance:
            profit = new_balance - self.current_balance
            self.current_balance = new_balance
            self.daily_profit += profit
            
            if profit > 0:
                self.winning_trades += 1
                logger.info(f"✅ Profit: +{profit:.2f} USD | Nouveau solde: {self.current_balance:.2f} USD")
            else:
                self.losing_trades += 1
                logger.info(f"❌ Perte: {profit:.2f} USD | Nouveau solde: {self.current_balance:.2f} USD")
    
    def run(self):
        """Lancer le bot"""
        logger.info("\n" + "="*70)
        logger.info("🚀 DÉMARRAGE DU BOT DE TRADING GOLD (XAU/USD)")
        logger.info("="*70)
        logger.info(f"Mode: {self.config['trading']['mode'].upper()}")
        logger.info(f"Symbole: {self.config['mt5']['symbol']}")
        logger.info(f"Timeframe: {self.config['strategy']['timeframe']}")
        logger.info(f"News Detection: {'ACTIVÉE' if self.news_detector else 'DÉSACTIVÉE'}")
        logger.info("="*70 + "\n")
        
        # Connexion
        if not self.connect():
            logger.error("❌ Impossible de se connecter à MT5")
            logger.info("💡 Assurez-vous que MetaTrader 5 est installé et ouvert")
            logger.info("💡 Ou configurez login/password dans config.yaml")
            return False
        
        # Afficher les infos du compte
        self.mt5.print_account_info()
        
        # Charger/entraîner le modèle
        if not self.load_or_train_model():
            return False
        
        # Afficher les prochaines news
        if self.news_detector:
            self.news_detector.print_upcoming_news(hours=24)
        
        logger.info("\n✅ Bot prêt à trader GOLD !")
        logger.info("Appuyez sur Ctrl+C pour arrêter\n")
        
        self.is_running = True
        last_analysis_time = None
        last_monitoring_time = None
        
        try:
            while self.is_running:
                # Vérifier si on peut trader
                can_trade, reason = self.can_trade()
                
                if not can_trade:
                    if "news" in reason.lower():
                        logger.warning(f"⏸️  {reason}")
                        time.sleep(60)  # Attendre 1 minute
                    else:
                        logger.info(f"⏸️  Trading en pause : {reason}")
                        time.sleep(300)  # Attendre 5 minutes
                    continue
                
                # Analyser le marché toutes les 5 minutes (pour H1)
                now = datetime.now()
                if last_analysis_time is None or (now - last_analysis_time).seconds >= 300:
                    last_analysis_time = now
                    
                    logger.info("🔍 Analyse du marché GOLD...")
                    
                    signal = self.analyze_market()
                    
                    if signal:
                        # Ouvrir une position si pas trop de positions
                        if len(self.open_positions) < 3:  # Max 3 positions simultanées
                            self.open_position(signal)
                    else:
                        logger.info("   Pas de signal de trading")
                
                # Surveiller les positions toutes les 30 secondes
                if last_monitoring_time is None or (now - last_monitoring_time).seconds >= 30:
                    last_monitoring_time = now
                    if len(self.open_positions) > 0:
                        self.monitor_positions()
                
                # Afficher les stats toutes les 30 minutes
                if now.minute in [0, 30] and now.second < 30:
                    self.print_stats()
                    time.sleep(30)  # Pour éviter de réafficher plusieurs fois
                
                time.sleep(10)  # Boucle toutes les 10 secondes
        
        except KeyboardInterrupt:
            logger.info("\n⏹️  Arrêt du bot demandé...")
        
        finally:
            self.stop()
        
        return True
    
    def stop(self):
        """Arrêter le bot"""
        self.is_running = False
        
        logger.info("\n📊 Fermeture des positions ouvertes...")
        
        # Fermer toutes les positions
        for ticket in list(self.open_positions.keys()):
            try:
                self.mt5.close_position(ticket)
            except:
                pass
        
        # Afficher les stats finales
        self.print_stats(final=True)
        
        # Déconnexion
        if self.mt5:
            self.mt5.disconnect()
        
        logger.info("👋 Bot arrêté proprement\n")
    
    def print_stats(self, final=False):
        """Afficher les statistiques"""
        win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0
        roi = ((self.current_balance - self.start_balance) / self.start_balance * 100) if self.start_balance > 0 else 0
        
        logger.info("\n" + "="*60)
        logger.info("📊 STATISTIQUES" + (" FINALES" if final else "") + " - GOLD TRADING")
        logger.info("="*60)
        logger.info(f"💰 Balance: {self.current_balance:.2f} USD (Départ: {self.start_balance:.2f})")
        logger.info(f"📈 ROI: {roi:+.2f}%")
        logger.info(f"📊 Profit journalier: {self.daily_profit:+.2f} USD")
        logger.info(f"🎯 Trades aujourd'hui: {self.daily_trades}")
        logger.info(f"📈 Total trades: {self.total_trades}")
        logger.info(f"✅ Gagnants: {self.winning_trades}")
        logger.info(f"❌ Perdants: {self.losing_trades}")
        logger.info(f"📊 Taux de réussite: {win_rate:.1f}%")
        logger.info(f"🔓 Positions ouvertes: {len(self.open_positions)}")
        logger.info("="*60 + "\n")


# Point d'entrée principal
if __name__ == "__main__":
    bot = GoldTradingBot()
    bot.run()
