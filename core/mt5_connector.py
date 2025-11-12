"""
Module de connexion MetaTrader 4/5 pour trader le GOLD (XAU/USD)
"""

import MetaTrader5 as mt5
from datetime import datetime, timedelta
import os
import json
import pandas as pd
import numpy as np
import logging
import time

logger = logging.getLogger(__name__)


class MT5Connector:
    """Connecteur pour MetaTrader 5"""
    
    def __init__(self, config):
        """
        Initialisation du connecteur MT5

        Args:
            config: Configuration MT5
        """
        self.config = config
        self.symbol = config.get('symbol', 'XAUUSD')
        self.is_connected = False
        self.account_info = None

        # Liste des variantes de symboles GOLD (pour compatibilité multi-brokers)
        self.gold_symbols = [
            'XAUUSD',     # Standard (IC Markets, FTMO, etc.)
            'XAUUSD.a',   # XM suffix
            'XAUUSD.',    # Certains brokers
            'XAUUSDm',     # Variante Exness / broker avec suffixe 'm'
            'XAUUSDM',    # XM variante (XAUUSD Micro)
            'GOLD',       # Alias commun
            'GOLD.',      # Avec point
            'XAU/USD',    # Format slash
            'XAUUSD#',    # Avec hashtag
        ]
        
    def connect(self, login=None, password=None, server=None):
        """
        Se connecter à MT5
        
        Args:
            login: Numéro de compte
            password: Mot de passe
            server: Serveur du broker
            
        Returns:
            True si connexion réussie
        """
        try:
            # Initialiser MT5
            if not mt5.initialize():
                logger.error(f"❌ Échec initialisation MT5 : {mt5.last_error()}")
                return False
            
            # Si credentials fournis, se connecter
            if login and password and server:
                authorized = mt5.login(login=login, password=password, server=server)
                
                if not authorized:
                    logger.error(f"❌ Échec connexion compte : {mt5.last_error()}")
                    mt5.shutdown()
                    return False
                
                logger.info(f"✅ Connecté au compte #{login} sur {server}")
            else:
                logger.info("✅ MT5 initialisé (utilise le compte déjà connecté)")
            
            # Récupérer les infos du compte
            self.account_info = mt5.account_info()
            
            if self.account_info is None:
                logger.error("❌ Impossible de récupérer les infos du compte")
                return False
            
            logger.info(f"💰 Solde : {self.account_info.balance} {self.account_info.currency}")
            logger.info(f"📊 Levier : 1:{self.account_info.leverage}")

            # Détection intelligente du symbole GOLD (compatibilité multi-brokers)
            detected_symbol = self._detect_gold_symbol()

            if not detected_symbol:
                logger.error(f"❌ Aucun symbole GOLD trouvé sur ce broker")
                logger.info("💡 Symboles testés: " + ", ".join(self.gold_symbols))
                return False

            # Utiliser le symbole détecté
            self.symbol = detected_symbol
            self.is_connected = True
            logger.info(f"✅ Prêt à trader {self.symbol}")

            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur connexion MT5 : {e}")
            return False
    
    def _detect_gold_symbol(self):
        """
        Détecter automatiquement le symbole GOLD disponible sur le broker
        Compatible avec XM, IC Markets, FTMO, etc.

        Returns:
            str: Symbole GOLD détecté, ou None si non trouvé
        """
        try:
            # Option 0: Si force_symbol est défini dans la config MT5, tenter d'utiliser ce symbole en priorité
            force_sym = None
            try:
                force_sym = self.config.get('force_symbol')
            except Exception:
                force_sym = None

            if force_sym:
                try:
                    logger.info(f"🔒 force_symbol configuré: tentative de sélection de '{force_sym}'")
                    if mt5.symbol_select(force_sym, True):
                        sym_info = mt5.symbol_info(force_sym)
                        if sym_info and sym_info.visible:
                            logger.info(f"✅ Symbole forcé trouvé et sélectionné: {force_sym}")
                            # record selection
                            try:
                                self._record_selected_symbol(force_sym)
                            except Exception:
                                pass
                            return force_sym
                        else:
                            logger.warning(f"⚠️ Symbole forcé '{force_sym}' non visible après sélection")
                    else:
                        logger.warning(f"⚠️ Symbole forcé '{force_sym}' non disponible sur le broker")
                except Exception as e:
                    logger.warning(f"⚠️ Erreur lors de l'utilisation de force_symbol '{force_sym}': {e}")

            # Test 1: Essayer le symbole par défaut d'abord
            if mt5.symbol_select(self.symbol, True):
                symbol_info = mt5.symbol_info(self.symbol)
                if symbol_info and symbol_info.visible:
                    logger.info(f"✅ Symbole détecté: {self.symbol} (config par défaut)")
                    try:
                        self._record_selected_symbol(self.symbol)
                    except Exception:
                        pass
                    return self.symbol

            # Test 2: Essayer toutes les variantes connues
            logger.info("🔍 Recherche du symbole GOLD sur ce broker...")

            for variant in self.gold_symbols:
                if mt5.symbol_select(variant, True):
                    symbol_info = mt5.symbol_info(variant)

                    if symbol_info and symbol_info.visible:
                        logger.info(f"✅ Symbole détecté: {variant}")
                        return variant

            # Test 3: Rechercher dans tous les symboles disponibles
            logger.info("🔍 Recherche avancée dans tous les symboles...")
            all_symbols = mt5.symbols_get()

            if all_symbols:
                # Collecter candidats qui contiennent XAU ou GOLD
                candidates = []
                for symbol in all_symbols:
                    symbol_name = symbol.name
                    uname = symbol_name.upper()
                    if ('XAU' in uname or 'GOLD' in uname):
                        logger.debug(f"  -> candidat symbole: {symbol_name}")
                        candidates.append(symbol_name)

                # Prioriser les candidats:
                # 1) exact XAUUSD, 2) commence par XAU, 3) contient XAUUSD, 4) contient GOLD, 5) autres
                def priority(name):
                    u = name.upper()
                    if u == 'XAUUSD':
                        return (0, name)
                    if u.startswith('XAU'):
                        return (1, name)
                    if 'XAUUSD' in u:
                        return (2, name)
                    if 'GOLD' in u:
                        return (3, name)
                    return (4, name)

                candidates_sorted = sorted(set(candidates), key=priority)

                for symbol_name in candidates_sorted:
                    try:
                        if mt5.symbol_select(symbol_name, True):
                            logger.info(f"✅ Symbole GOLD trouvé: {symbol_name}")
                            try:
                                self._record_selected_symbol(symbol_name)
                            except Exception:
                                pass
                            return symbol_name
                    except Exception:
                        continue
                # Aucun candidat trouvé
                logger.warning("⚠️ Aucun symbole GOLD trouvé")
                return None

        except Exception as e:
            logger.error(f"Erreur détection symbole: {e}")
            return None

    def _record_selected_symbol(self, symbol_name: str):
        """Enregistrer localement la sélection du symbole et candidats pour audit."""
        try:
            os.makedirs('logs', exist_ok=True)
            # write selected symbol to a small file
            sel_path = os.path.join('logs', 'mt5_selected_symbol.txt')
            with open(sel_path, 'a', encoding='utf-8') as f:
                f.write(f"{datetime.now().isoformat()} - selected: {symbol_name}\n")

            # also dump available symbols briefly for diagnostics
            try:
                all_sym = mt5.symbols_get() or []
                names = [s.name for s in all_sym]
                dump_path = os.path.join('logs', f"mt5_symbol_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
                with open(dump_path, 'w', encoding='utf-8') as jf:
                    json.dump({'selected': symbol_name, 'symbols': names}, jf, indent=2, ensure_ascii=False)
            except Exception:
                pass
        except Exception as e:
            logger.debug(f"⚠️ Impossible d'enregistrer symbole sélectionné: {e}")

    def disconnect(self):
        """Fermer la connexion MT5"""
        if self.is_connected:
            mt5.shutdown()
            self.is_connected = False
            logger.info("🔌 Déconnexion de MT5")
    
    def get_balance(self):
        """Récupérer le solde du compte"""
        if not self.is_connected:
            return None
        
        account_info = mt5.account_info()
        if account_info:
            return account_info.balance
        return None
    
    def get_equity(self):
        """Récupérer l'equity (solde + profits non réalisés)"""
        if not self.is_connected:
            return None
        
        account_info = mt5.account_info()
        if account_info:
            return account_info.equity
        return None
    
    def get_candles(self, timeframe="H1", count=1000, start_date=None):
        """
        Récupérer les bougies (chandelles)

        Args:
            timeframe: Période (M1, M5, M15, M30, H1, H4, D1)
            count: Nombre de bougies (ignoré si start_date fourni)
            start_date: Date de début (ex: "2024-01-01" ou datetime object)

        Returns:
            DataFrame avec OHLCV
        """
        if not self.is_connected:
            logger.error("Pas de connexion MT5")
            return None

        # Convertir le timeframe
        tf_map = {
            'M1': mt5.TIMEFRAME_M1,
            'M5': mt5.TIMEFRAME_M5,
            'M15': mt5.TIMEFRAME_M15,
            'M30': mt5.TIMEFRAME_M30,
            'H1': mt5.TIMEFRAME_H1,
            'H4': mt5.TIMEFRAME_H4,
            'D1': mt5.TIMEFRAME_D1
        }

        mt5_timeframe = tf_map.get(timeframe, mt5.TIMEFRAME_H1)

        try:
            # Si start_date fourni, récupérer à partir de cette date
            if start_date is not None:
                if isinstance(start_date, str):
                    start_date = datetime.strptime(start_date, "%Y-%m-%d")

                logger.info(f"Recuperation depuis {start_date.strftime('%Y-%m-%d')}")
                rates = mt5.copy_rates_from(self.symbol, mt5_timeframe, start_date, count)
            else:
                # Sinon récupérer les N dernières bougies
                rates = mt5.copy_rates_from_pos(self.symbol, mt5_timeframe, 0, count)

            if rates is None or len(rates) == 0:
                logger.error(f"Pas de donnees pour {self.symbol}")
                return None

            # Convertir en DataFrame
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df.rename(columns={
                'time': 'timestamp',
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'tick_volume': 'volume'
            }, inplace=True)

            logger.info(f"{len(df)} bougies {timeframe} recuperees pour {self.symbol}")
            logger.info(f"   De: {df['timestamp'].min()}")
            logger.info(f"   A : {df['timestamp'].max()}")

            return df

        except Exception as e:
            logger.error(f"Erreur recuperation bougies : {e}")
            return None
    
    def get_current_price(self):
        """
        Récupérer le prix actuel
        
        Returns:
            (bid, ask) ou None
        """
        if not self.is_connected:
            return None
        
        tick = mt5.symbol_info_tick(self.symbol)
        
        if tick is None:
            return None
        
        return tick.bid, tick.ask
    
    def calculate_lot_size(self, risk_amount, stop_loss_pips):
        """
        Calculer la taille du lot en fonction du risque
        
        Args:
            risk_amount: Montant à risquer en USD
            stop_loss_pips: Stop loss en pips
            
        Returns:
            Taille du lot
        """
        # Pour GOLD, 1 pip = 0.01
        # 1 lot standard = 100 oz
        # Valeur pip pour 1 lot = 1 USD pour XAUUSD
        
        pip_value_per_lot = 1.0  # 1 USD par pip pour 1 lot de GOLD
        
        # Calculer le nombre de lots
        lots = risk_amount / (stop_loss_pips * pip_value_per_lot)
        
        # Arrondir à 0.01 lot (micro lot)
        lots = round(lots, 2)
        
        # Minimum 0.01 lot
        lots = max(lots, 0.01)
        
        return lots
    
    def open_position(self, direction, lots, sl_pips=None, tp_pips=None, comment=""):
        """
        Ouvrir une position
        
        Args:
            direction: "BUY" ou "SELL"
            lots: Taille de la position
            sl_pips: Stop loss en pips
            tp_pips: Take profit en pips
            comment: Commentaire
            
        Returns:
            Ticket de l'ordre ou None
        """
        if not self.is_connected:
            logger.error("❌ Pas de connexion MT5")
            return None
        
        # Récupérer le prix actuel
        tick = mt5.symbol_info_tick(self.symbol)
        if tick is None:
            logger.error("❌ Impossible d'obtenir le prix")
            return None
        
        # Déterminer le type d'ordre et le prix
        if direction == "BUY":
            order_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
            sl_price = price - (sl_pips * 0.01) if sl_pips else 0
            tp_price = price + (tp_pips * 0.01) if tp_pips else 0
        else:  # SELL
            order_type = mt5.ORDER_TYPE_SELL
            price = tick.bid
            sl_price = price + (sl_pips * 0.01) if sl_pips else 0
            tp_price = price - (tp_pips * 0.01) if tp_pips else 0
        
        # Préparer la requête
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": lots,
            "type": order_type,
            "price": price,
            "sl": sl_price,
            "tp": tp_price,
            "deviation": 20,
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK,
        }
        
        # Envoyer l'ordre
        try:
            result = mt5.order_send(request)
            
            if result is None:
                logger.error(f"❌ Échec envoi ordre : {mt5.last_error()}")
                return None
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"❌ Ordre rejeté : {result.comment}")
                return None
            
            logger.info(f"✅ Position ouverte : {direction} {lots} lots @ {price}")
            logger.info(f"   SL: {sl_price:.2f} | TP: {tp_price:.2f} | Ticket: {result.order}")
            
            return result.order
            
        except Exception as e:
            logger.error(f"❌ Erreur ouverture position : {e}")
            return None
    
    def close_position(self, ticket):
        """
        Fermer une position
        
        Args:
            ticket: Numéro du ticket
            
        Returns:
            True si fermé avec succès
        """
        if not self.is_connected:
            return False
        
        # Récupérer la position
        position = mt5.positions_get(ticket=ticket)
        
        if position is None or len(position) == 0:
            logger.warning(f"⚠️ Position {ticket} introuvable")
            return False
        
        position = position[0]
        
        # Déterminer le type d'ordre de fermeture
        if position.type == mt5.ORDER_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(self.symbol).bid
        else:
            order_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(self.symbol).ask
        
        # Préparer la requête de fermeture
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": position.volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "deviation": 20,
            "magic": 234000,
            "comment": "Close position",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK,
        }
        
        # Envoyer l'ordre
        try:
            result = mt5.order_send(request)
            
            if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"❌ Échec fermeture position {ticket}")
                return False
            
            profit = position.profit
            logger.info(f"💰 Position {ticket} fermée | Profit: {profit:.2f} USD")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur fermeture position : {e}")
            return False
    
    def get_open_positions(self):
        """
        Récupérer toutes les positions ouvertes
        
        Returns:
            Liste des positions
        """
        if not self.is_connected:
            return []
        
        positions = mt5.positions_get(symbol=self.symbol)
        
        if positions is None:
            return []
        
        return list(positions)

    def get_trade_history_deals(self, since_days=7, start_date=None, end_date=None):
        """
        Récupérer l'historique des deals (transactions) depuis MT5.

        Args:
            since_days: si start_date non fourni, récupérer depuis N jours en arrière
            start_date: datetime début
            end_date: datetime fin (par défaut now)

        Returns:
            Liste de dictionnaires représentant les deals
        """
        if not self.is_connected:
            logger.warning("⚠️ get_trade_history_deals appelé sans connexion MT5")
            return []

        try:
            if end_date is None:
                end_date = datetime.now()

            if start_date is None:
                start_date = end_date - timedelta(days=since_days)

            # récupérer les deals depuis MT5
            deals = mt5.history_deals_get(start_date, end_date)
            if deals is None or len(deals) == 0:
                logger.info("ℹ️ Aucun deal historique MT5 trouvé pour la période demandée")
                return []

            results = []
            for d in deals:
                # Construire un dict simple et lisible
                try:
                    deal = {
                        'deal': getattr(d, 'deal', None),
                        'order': getattr(d, 'order', None),
                        'position_id': getattr(d, 'position_id', None),
                        'time': datetime.fromtimestamp(getattr(d, 'time', 0)).isoformat() if getattr(d, 'time', None) else None,
                        'symbol': getattr(d, 'symbol', None),
                        'volume': float(getattr(d, 'volume', 0)),
                        'price': float(getattr(d, 'price', 0)),
                        'profit': float(getattr(d, 'profit', 0)),
                        'type': getattr(d, 'type', None),
                        'entry': getattr(d, 'entry', None),
                        'comment': getattr(d, 'comment', None)
                    }
                except Exception:
                    # fallback - tenter conversion via _asdict()
                    try:
                        dd = d._asdict()
                        deal = {k: dd.get(k) for k in dd}
                        if 'time' in deal and deal['time']:
                            deal['time'] = datetime.fromtimestamp(deal['time']).isoformat()
                    except Exception:
                        continue

                # normaliser clé id
                deal['mt5_id'] = deal.get('deal') or deal.get('order') or deal.get('position_id')
                results.append(deal)

            logger.info(f"✅ {len(results)} deals historiques récupérés depuis MT5")
            return results

        except Exception as e:
            logger.error(f"❌ Erreur récupération historique deals MT5: {e}")
            return []
    
    def modify_position(self, ticket, sl_price=None, tp_price=None):
        """
        Modifier le SL/TP d'une position
        
        Args:
            ticket: Numéro du ticket
            sl_price: Nouveau stop loss
            tp_price: Nouveau take profit
            
        Returns:
            True si modifié avec succès
        """
        if not self.is_connected:
            return False
        
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": self.symbol,
            "position": ticket,
            "sl": sl_price or 0,
            "tp": tp_price or 0
        }
        
        try:
            result = mt5.order_send(request)
            
            if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"❌ Échec modification position {ticket}")
                return False
            
            logger.info(f"✅ Position {ticket} modifiée | SL: {sl_price} | TP: {tp_price}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur modification position : {e}")
            return False
    
    def get_account_info_dict(self):
        """Récupérer les infos du compte sous forme de dictionnaire"""
        if not self.is_connected:
            return None
        
        account = mt5.account_info()
        
        if account is None:
            return None
        
        return {
            'balance': account.balance,
            'equity': account.equity,
            'margin': account.margin,
            'free_margin': account.margin_free,
            'margin_level': account.margin_level if account.margin > 0 else 0,
            'profit': account.profit,
            'currency': account.currency,
            'leverage': account.leverage,
            'login': account.login,
            'server': account.server
        }
    
    def print_account_info(self):
        """Afficher les infos du compte"""
        info = self.get_account_info_dict()
        
        if info is None:
            logger.error("❌ Impossible de récupérer les infos du compte")
            return
        
        logger.info("\n" + "="*50)
        logger.info("💼 INFORMATIONS DU COMPTE")
        logger.info("="*50)
        logger.info(f"Compte : {info['login']} @ {info['server']}")
        logger.info(f"Solde : {info['balance']:.2f} {info['currency']}")
        logger.info(f"Equity : {info['equity']:.2f} {info['currency']}")
        logger.info(f"Profit : {info['profit']:.2f} {info['currency']}")
        logger.info(f"Marge utilisée : {info['margin']:.2f} {info['currency']}")
        logger.info(f"Marge libre : {info['free_margin']:.2f} {info['currency']}")
        logger.info(f"Niveau de marge : {info['margin_level']:.2f}%")
        logger.info(f"Levier : 1:{info['leverage']}")
        logger.info("="*50 + "\n")
    
    def get_current_market_data(self):
        """
        Récupère les données de marché actuelles pour le symbole

        Returns:
            dict avec les données actuelles (close, volume, etc.)
        """
        try:
            if not self.is_connected:
                logger.warning("⚠️ MT5 non connecté")
                return None

            # Récupérer les ticks actuels
            ticks = mt5.symbol_info_tick(self.symbol)
            if ticks is None:
                logger.warning(f"⚠️ Impossible de récupérer les ticks pour {self.symbol}")
                return None

            # Créer un DataFrame avec les données actuelles
            # Utiliser last si disponible, sinon bid comme approximation
            current_price = ticks.last if ticks.last and ticks.last > 0 else ticks.bid
            if not current_price or current_price <= 0:
                logger.warning(f"⚠️ Prix invalide pour {self.symbol}: last={ticks.last}, bid={ticks.bid}")
                return None

            current_data = {
                'timestamp': datetime.now(),
                'close': current_price,  # Prix actuel
                'bid': ticks.bid,
                'ask': ticks.ask,
                'volume': ticks.volume if hasattr(ticks, 'volume') else 1,
                'spread': (ticks.ask - ticks.bid) * 10000  # Spread en pips
            }

            return current_data

        except Exception as e:
            logger.error(f"❌ Erreur récupération données marché: {e}")
            return None


# Test du module
if __name__ == "__main__":
    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Configuration de test
    test_config = {
        'symbol': 'XAUUSD'
    }
    
    # Créer le connecteur
    mt5_connector = MT5Connector(test_config)
    
    # Se connecter (utilise le compte déjà connecté dans MT5)
    if mt5_connector.connect():
        # Afficher les infos du compte
        mt5_connector.print_account_info()
        
        # Récupérer des bougies
        df = mt5_connector.get_candles(timeframe="H1", count=100)
        
        if df is not None:
            print("\n📊 Dernières bougies GOLD (H1) :")
            print(df.tail())
        
        # Prix actuel
        bid, ask = mt5_connector.get_current_price()
        print(f"\n💰 Prix actuel GOLD :")
        print(f"   Bid: {bid}")
        print(f"   Ask: {ask}")
        
        # Données de marché actuelles
        market_data = mt5_connector.get_current_market_data()
        print(f"\n📈 Données de marché actuelles :")
        print(market_data)
        
        # Déconnexion
        mt5_connector.disconnect()
    else:
        print("❌ Échec de la connexion à MT5")
        print("💡 Assurez-vous que MetaTrader 5 est installé et ouvert")
