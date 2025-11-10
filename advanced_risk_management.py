"""
Gestion du risque avancée pour maximize profits et minimize losses
Position sizing, Stop-Loss dynamique, Risk/Reward, Volatilité
"""

import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)


class AdvancedRiskManager:
    """Gestion avancée du risque et du money management"""

    def __init__(self, config):
        self.config = config
        self.account_balance = 0
        self.open_positions = {}
        self.daily_loss_limit = 0
        self.daily_profit = 0
        self.daily_loss = 0

    def set_account_info(self, balance, equity, free_margin):
        """Mettre à jour les infos du compte"""
        self.account_balance = balance
        self.equity = equity
        self.free_margin = free_margin

    def calculate_optimal_position_size(self, current_price, stop_loss_pips, confidence=0.5):
        """
        Calculer la taille optimale de position selon Kelly Criterion

        Args:
            current_price: Prix actuel
            stop_loss_pips: Stop loss en pips
            confidence: Confiance du signal (0-1)

        Returns:
            Taille de position optimale
        """
        try:
            # Paramètres
            risk_per_trade = self.config.get('risk_per_trade_percent', 2.0) / 100
            win_rate = self.config.get('historical_win_rate', 0.52)  # À calibrer
            avg_win = self.config.get('historical_avg_win', 2.0)
            avg_loss = self.config.get('historical_avg_loss', 1.5)

            # Kelly Criterion : f = (bp - q) / b
            # Où : p = win_rate, q = 1-p, b = avg_win/avg_loss
            b = avg_win / avg_loss
            p = win_rate
            q = 1 - p

            if b <= 0:
                return self._calculate_fixed_position_size(current_price, stop_loss_pips)

            kelly_fraction = (b * p - q) / b

            # Utiliser une fraction de Kelly (ex 0.25) pour être plus conservateur
            kelly_fraction = max(0, min(kelly_fraction * 0.25, 0.05))  # Max 5% du compte

            # Convertir en taille de position
            risk_amount = self.account_balance * risk_per_trade
            lot_size = self._convert_risk_to_lots(risk_amount, stop_loss_pips)

            # Amplifier selon la confiance du signal
            if confidence > 0.7:
                lot_size *= 1.5
            elif confidence < 0.6:
                lot_size *= 0.75

            # Appliquer les limites
            lot_size = self._apply_position_limits(lot_size)

            logger.info(f"📊 Kelly Fraction: {kelly_fraction:.2%} | Lot: {lot_size:.3f}")

            return lot_size

        except Exception as e:
            logger.warning(f"⚠️ Erreur Kelly : {e}")
            return self._calculate_fixed_position_size(current_price, stop_loss_pips)

    def _calculate_fixed_position_size(self, current_price, stop_loss_pips):
        """Taille fixe basique"""
        risk_percent = self.config.get('risk_per_trade_percent', 2.0) / 100
        risk_amount = self.account_balance * risk_percent

        return self._convert_risk_to_lots(risk_amount, stop_loss_pips)

    def _convert_risk_to_lots(self, risk_amount, stop_loss_pips):
        """Convertir risque en taille de lot"""
        # Pour GOLD : 1 pip = 0.01, 1 lot = 100 oz, 1 USD par pip
        pip_value_per_lot = 1.0

        if stop_loss_pips <= 0:
            stop_loss_pips = self.config.get('stop_loss_pips', 30)

        lots = risk_amount / (stop_loss_pips * pip_value_per_lot)
        lots = round(lots, 3)

        return lots

    def _apply_position_limits(self, lot_size):
        """Appliquer les limites de position"""
        min_lot = self.config.get('min_lots', 0.01)
        max_lot = self.config.get('max_lots', 1.0)

        lot_size = max(lot_size, min_lot)
        lot_size = min(lot_size, max_lot)

        return lot_size

    def calculate_dynamic_stop_loss(self, entry_price, atr_value, direction):
        """
        Calculer un stop-loss dynamique basé sur ATR

        Args:
            entry_price: Prix d'entrée
            atr_value: Valeur ATR
            direction: BUY ou SELL

        Returns:
            Prix du stop loss
        """
        try:
            if atr_value is None or atr_value <= 0:
                # Utiliser SL fixe
                sl_pips = self.config.get('stop_loss_pips', 30)
                if direction == 'BUY':
                    return entry_price - (sl_pips * 0.01)
                else:
                    return entry_price + (sl_pips * 0.01)

            # ATR multiplier (généralement 1.5 à 2.0)
            atr_multiplier = self.config.get('atr_multiplier', 2.0)
            stop_loss_offset = atr_value * atr_multiplier

            if direction == 'BUY':
                stop_loss = entry_price - stop_loss_offset
            else:
                stop_loss = entry_price + stop_loss_offset

            logger.info(f"   SL dynamique (ATR={atr_value:.2f}): {stop_loss:.2f}")

            return stop_loss

        except Exception as e:
            logger.warning(f"⚠️ Erreur calcul SL : {e}")
            return None

    def calculate_dynamic_take_profit(self, entry_price, stop_loss, direction):
        """
        Calculer un take profit avec Risk/Reward ratio

        Args:
            entry_price: Prix d'entrée
            stop_loss: Prix du stop loss
            direction: BUY ou SELL

        Returns:
            Prix du take profit
        """
        try:
            # Risk/Reward ratio (ex: 1:2 ou 1:3)
            risk_reward_ratio = self.config.get('risk_reward_ratio', 2.0)

            if direction == 'BUY':
                risk = entry_price - stop_loss
                take_profit = entry_price + (risk * risk_reward_ratio)
            else:
                risk = stop_loss - entry_price
                take_profit = entry_price - (risk * risk_reward_ratio)

            logger.info(f"   TP (Ratio 1:{risk_reward_ratio:.1f}): {take_profit:.2f}")

            return take_profit

        except Exception as e:
            logger.warning(f"⚠️ Erreur calcul TP : {e}")
            return None

    def can_open_position(self, lot_size, required_margin):
        """Vérifier si on peut ouvrir une position"""
        # Vérifier la marge disponible
        if required_margin > self.free_margin:
            logger.warning(f"⚠️ Marge insuffisante : {required_margin:.2f} > {self.free_margin:.2f}")
            return False

        # Vérifier l'exposition totale
        max_exposure = self.account_balance * self.config.get('max_total_exposure', 0.3)
        current_exposure = sum(p['lot_size'] for p in self.open_positions.values())

        if (current_exposure + lot_size) > max_exposure / 100:
            logger.warning(f"⚠️ Exposition maximale atteinte")
            return False

        return True

    def can_add_to_position(self, ticket, additional_lots):
        """Vérifier si on peut ajouter à une position"""
        if ticket not in self.open_positions:
            return False

        position = self.open_positions[ticket]

        # Limiter le pyramiding
        max_add = position['lot_size'] * 0.5  # Max 50% du lot initial
        if additional_lots > max_add:
            logger.warning(f"⚠️ Pyramiding limité")
            return False

        return True

    def should_close_position(self, ticket, current_price):
        """Vérifier si une position doit être fermée"""
        if ticket not in self.open_positions:
            return False, None

        position = self.open_positions[ticket]

        # Vérifier le break-even
        if position['direction'] == 'BUY':
            unrealized_profit = (current_price - position['entry_price']) * position['lot_size']
        else:
            unrealized_profit = (position['entry_price'] - current_price) * position['lot_size']

        # Fermer si perte trop importante
        max_position_loss = self.account_balance * self.config.get('max_position_loss_percent', 5.0) / 100

        if unrealized_profit < -max_position_loss:
            logger.warning(f"⚠️ Perte position {ticket} trop importante : {unrealized_profit:.2f}")
            return True, "Perte limite"

        return False, None

    def calculate_expected_value(self, win_rate, avg_win, avg_loss):
        """Calculer l'espérance mathématique du trade"""
        ev = (win_rate * avg_win) - ((1 - win_rate) * avg_loss)
        return ev

    def get_risk_metrics(self):
        """Récupérer les métriques de risque"""
        return {
            'account_balance': self.account_balance,
            'equity': self.equity,
            'free_margin': self.free_margin,
            'daily_profit': self.daily_profit,
            'daily_loss': self.daily_loss,
            'open_positions': len(self.open_positions),
            'total_exposure': sum(p.get('lot_size', 0) for p in self.open_positions.values())
        }


class VolatilityAnalyzer:
    """Analyser la volatilité du marché"""

    def __init__(self, config):
        self.config = config
        self.volatility_period = config.get('volatility_period', 20)

    def calculate_volatility(self, df):
        """Calculer la volatilité historique"""
        if df is None or len(df) < self.volatility_period:
            return None

        # Rendements logarithmiques
        log_returns = np.log(df['close'] / df['close'].shift(1))

        # Volatilité (écart-type annualisé)
        volatility = log_returns.std() * np.sqrt(252)

        return volatility

    def get_volatility_level(self, volatility):
        """Classer le niveau de volatilité"""
        if volatility is None:
            return "NORMAL"

        # Seuils à calibrer selon le marché
        if volatility < 0.08:
            return "LOW"
        elif volatility < 0.15:
            return "NORMAL"
        elif volatility < 0.25:
            return "HIGH"
        else:
            return "VERY_HIGH"

    def adjust_position_size_for_volatility(self, base_lot_size, volatility):
        """Ajuster la taille de position selon la volatilité"""
        level = self.get_volatility_level(volatility)

        if level == "LOW":
            return base_lot_size * 1.2
        elif level == "NORMAL":
            return base_lot_size
        elif level == "HIGH":
            return base_lot_size * 0.75
        else:  # VERY_HIGH
            return base_lot_size * 0.5
