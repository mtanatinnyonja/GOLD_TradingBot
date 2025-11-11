"""
Gestionnaire de Risque Avancé
- Position sizing dynamique (Kelly Criterion, Fixed Fractional)
- Risk/Reward optimal
- Drawdown protection
- Correlation-aware position sizing
"""

import numpy as np
import pandas as pd
import logging
from datetime import datetime, timedelta
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class AdvancedRiskManager:
    """Gestionnaire de risque avancé avec stratégies multiples"""

    def __init__(self, config):
        self.config = config
        self.strategy_config = config.get('strategy', {})

        # Historique des trades
        self.trade_history = []
        self.equity_curve = []

        # Métriques de performance
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_profit = 0
        self.total_loss = 0

        # Drawdown
        self.peak_equity = 0
        self.current_drawdown = 0
        self.max_drawdown = 0

        # Position sizing
        self.sizing_method = config.get('sizing_method', 'kelly')  # kelly, fixed_fractional, optimal_f
        self.kelly_fraction = config.get('kelly_fraction', 0.25)  # Utiliser 25% de Kelly (plus conservateur)

    def calculate_position_size(
        self,
        account_balance: float,
        confidence: float,
        stop_loss_pips: int,
        pip_value: float = 1.0,
        regime: str = 'NORMAL'
    ) -> float:
        """
        Calculer la taille optimale de position

        Args:
            account_balance: Balance du compte
            confidence: Confiance du signal (0-1)
            stop_loss_pips: Stop loss en pips
            pip_value: Valeur d'un pip (1 USD pour 0.01 lot GOLD)
            regime: Régime de marché (NORMAL, HIGH_VOLATILITY, etc.)

        Returns:
            Taille de position en lots
        """
        try:
            # Ajuster selon le régime de marché
            risk_multiplier = self._get_risk_multiplier(regime)

            # Calculer selon la méthode choisie
            if self.sizing_method == 'kelly':
                lot_size = self._kelly_position_size(
                    account_balance,
                    confidence,
                    stop_loss_pips,
                    pip_value
                )
            elif self.sizing_method == 'optimal_f':
                lot_size = self._optimal_f_position_size(
                    account_balance,
                    stop_loss_pips,
                    pip_value
                )
            else:  # fixed_fractional (par défaut)
                lot_size = self._fixed_fractional_position_size(
                    account_balance,
                    stop_loss_pips,
                    pip_value
                )

            # Appliquer le multiplicateur de régime
            lot_size *= risk_multiplier

            # Appliquer les limites
            min_lots = self.strategy_config.get('min_lots', 0.01)
            max_lots = self.strategy_config.get('max_lots', 1.0)
            lot_size = max(min_lots, min(max_lots, lot_size))

            # Arrondir à 2 décimales
            lot_size = round(lot_size, 2)

            logger.debug(f"   Position size calculée : {lot_size} lots (méthode: {self.sizing_method}, régime: {regime})")

            return lot_size

        except Exception as e:
            logger.error(f"❌ Erreur calcul position size : {e}")
            return self.strategy_config.get('min_lots', 0.01)

    def _kelly_position_size(
        self,
        balance: float,
        confidence: float,
        stop_loss_pips: int,
        pip_value: float
    ) -> float:
        """
        Calculer position size avec Kelly Criterion

        Kelly % = (Win% * AvgWin - Loss% * AvgLoss) / AvgWin

        Ajusté par la confiance du signal
        """
        # Calculer win rate et avg win/loss depuis l'historique
        if self.total_trades >= 10:
            win_rate = self.winning_trades / self.total_trades
            avg_win = abs(self.total_profit / self.winning_trades) if self.winning_trades > 0 else 1
            avg_loss = abs(self.total_loss / self.losing_trades) if self.losing_trades > 0 else 1
        else:
            # Valeurs par défaut si pas assez d'historique
            win_rate = 0.55
            avg_win = 1.5
            avg_loss = 1.0

        # Kelly Criterion
        kelly_percent = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_win

        # Ajuster par la confiance
        kelly_percent *= confidence

        # Appliquer fraction de Kelly (plus conservateur)
        kelly_percent *= self.kelly_fraction

        # Limiter entre 0.5% et 3%
        kelly_percent = max(0.005, min(0.03, kelly_percent))

        # Calculer le montant à risquer
        risk_amount = balance * kelly_percent

        # Calculer la taille de position
        lot_size = risk_amount / (stop_loss_pips * pip_value)

        return lot_size

    def _fixed_fractional_position_size(
        self,
        balance: float,
        stop_loss_pips: int,
        pip_value: float
    ) -> float:
        """Position sizing avec pourcentage fixe du capital"""
        risk_percent = self.strategy_config.get('risk_per_trade_percent', 1.0) / 100
        risk_amount = balance * risk_percent
        lot_size = risk_amount / (stop_loss_pips * pip_value)
        return lot_size

    def _optimal_f_position_size(
        self,
        balance: float,
        stop_loss_pips: int,
        pip_value: float
    ) -> float:
        """
        Position sizing avec Optimal F
        (nécessite historique de trades)
        """
        if len(self.trade_history) < 20:
            # Pas assez d'historique, utiliser fixed fractional
            return self._fixed_fractional_position_size(balance, stop_loss_pips, pip_value)

        # Calculer Optimal F depuis l'historique
        # Simplifié ici, implémentation complète nécessite plus de calculs
        returns = [trade['profit'] for trade in self.trade_history[-20:]]
        biggest_loss = abs(min(returns))

        if biggest_loss == 0:
            optimal_f = 0.01
        else:
            optimal_f = 1 / biggest_loss * balance * 0.5  # Conservateur

        risk_amount = balance * min(0.02, optimal_f)
        lot_size = risk_amount / (stop_loss_pips * pip_value)

        return lot_size

    def _get_risk_multiplier(self, regime: str) -> float:
        """
        Ajuster le risque selon le régime de marché

        Args:
            regime: NORMAL, HIGH_VOLATILITY, BULL, BEAR, SIDEWAYS

        Returns:
            Multiplicateur de risque
        """
        multipliers = {
            'NORMAL': 1.0,
            'HIGH_VOLATILITY': 0.5,  # Réduire risque de 50% en haute volatilité
            'BULL': 1.1,  # Légèrement plus agressif en tendance claire
            'BEAR': 1.1,
            'SIDEWAYS': 0.8  # Plus prudent en range
        }

        return multipliers.get(regime, 1.0)

    def calculate_optimal_tp_sl(
        self,
        entry_price: float,
        direction: str,
        atr: float,
        confidence: float
    ) -> Tuple[float, float, int, int]:
        """
        Calculer TP et SL optimaux selon ATR et confiance

        Args:
            entry_price: Prix d'entrée
            direction: BUY ou SELL
            atr: Average True Range
            confidence: Confiance du signal

        Returns:
            (tp_price, sl_price, tp_pips, sl_pips)
        """
        try:
            # Base TP/SL depuis config
            base_tp_pips = self.strategy_config.get('take_profit_pips', 150)
            base_sl_pips = self.strategy_config.get('stop_loss_pips', 75)

            # Ajuster selon ATR (volatilité)
            atr_multiplier = 1.0
            if atr > 0:
                # Si ATR élevé, élargir TP/SL
                # Si ATR faible, réduire TP/SL
                normal_atr = 2.0  # ATR "normal" pour GOLD
                atr_multiplier = atr / normal_atr
                atr_multiplier = max(0.5, min(2.0, atr_multiplier))

            # Ajuster selon confiance
            # Plus de confiance = TP plus large, SL plus serré
            confidence_factor = 0.8 + (confidence * 0.4)  # Entre 0.8 et 1.2

            tp_pips = int(base_tp_pips * atr_multiplier * confidence_factor)
            sl_pips = int(base_sl_pips * atr_multiplier * (2 - confidence_factor))

            # S'assurer que Risk/Reward >= 1.5
            min_rr_ratio = 1.5
            if tp_pips / sl_pips < min_rr_ratio:
                tp_pips = int(sl_pips * min_rr_ratio)

            # Calculer prix
            pip_size = 0.10  # Pour GOLD

            if direction == "BUY":
                tp_price = entry_price + (tp_pips * pip_size)
                sl_price = entry_price - (sl_pips * pip_size)
            else:  # SELL
                tp_price = entry_price - (tp_pips * pip_size)
                sl_price = entry_price + (sl_pips * pip_size)

            logger.info(f"   TP/SL optimisés : TP={tp_pips} pips, SL={sl_pips} pips, R/R={tp_pips/sl_pips:.2f}")

            return tp_price, sl_price, tp_pips, sl_pips

        except Exception as e:
            logger.error(f"❌ Erreur calcul TP/SL : {e}")
            # Valeurs par défaut
            base_tp = 150
            base_sl = 75
            pip_size = 0.10
            if direction == "BUY":
                return entry_price + base_tp * pip_size, entry_price - base_sl * pip_size, base_tp, base_sl
            else:
                return entry_price - base_tp * pip_size, entry_price + base_sl * pip_size, base_tp, base_sl

    def should_open_new_position(
        self,
        balance: float,
        open_positions_count: int,
        daily_trades: int,
        daily_profit: float
    ) -> Tuple[bool, str]:
        """
        Vérifier si on peut ouvrir une nouvelle position

        Returns:
            (can_trade, reason)
        """
        # Vérifier drawdown
        if self.current_drawdown > 0.15:  # Plus de 15% de drawdown
            return False, f"Drawdown trop élevé ({self.current_drawdown:.1%})"

        # Vérifier nombre de positions ouvertes
        max_positions = self.strategy_config.get('max_concurrent_positions', 3)
        if open_positions_count >= max_positions:
            return False, f"Nombre max de positions atteint ({max_positions})"

        # Vérifier trades journaliers
        max_daily = self.strategy_config.get('max_daily_trades', 15)
        if daily_trades >= max_daily:
            return False, f"Limite trades journaliers atteinte ({max_daily})"

        # Vérifier perte journalière
        max_daily_loss_pct = self.strategy_config.get('max_daily_loss_percent', 5.0) / 100
        if daily_profit / balance < -max_daily_loss_pct:
            return False, f"Perte journalière limite atteinte ({daily_profit:.2f})"

        # Tout est OK
        return True, "OK"

    def record_trade(
        self,
        entry_price: float,
        exit_price: float,
        direction: str,
        lot_size: float,
        profit: float
    ):
        """Enregistrer un trade dans l'historique"""
        trade = {
            'timestamp': datetime.now(),
            'entry_price': entry_price,
            'exit_price': exit_price,
            'direction': direction,
            'lot_size': lot_size,
            'profit': profit,
            'is_win': profit > 0
        }

        self.trade_history.append(trade)

        # Mettre à jour les statistiques
        self.total_trades += 1
        if profit > 0:
            self.winning_trades += 1
            self.total_profit += profit
        else:
            self.losing_trades += 1
            self.total_loss += profit

    def update_equity(self, current_equity: float):
        """Mettre à jour l'equity et calculer drawdown"""
        self.equity_curve.append({
            'timestamp': datetime.now(),
            'equity': current_equity
        })

        # Mettre à jour peak equity
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity

        # Calculer drawdown
        if self.peak_equity > 0:
            self.current_drawdown = (self.peak_equity - current_equity) / self.peak_equity

            # Mettre à jour max drawdown
            if self.current_drawdown > self.max_drawdown:
                self.max_drawdown = self.current_drawdown

    def get_performance_metrics(self) -> Dict:
        """Obtenir les métriques de performance"""
        if self.total_trades == 0:
            return {
                'total_trades': 0,
                'win_rate': 0,
                'profit_factor': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'max_drawdown': 0,
                'current_drawdown': 0
            }

        win_rate = self.winning_trades / self.total_trades
        avg_win = abs(self.total_profit / self.winning_trades) if self.winning_trades > 0 else 0
        avg_loss = abs(self.total_loss / self.losing_trades) if self.losing_trades > 0 else 0
        profit_factor = abs(self.total_profit / self.total_loss) if self.total_loss != 0 else 0

        return {
            'total_trades': self.total_trades,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'max_drawdown': self.max_drawdown,
            'current_drawdown': self.current_drawdown
        }

    def print_risk_stats(self):
        """Afficher les statistiques de risque"""
        metrics = self.get_performance_metrics()

        logger.info("\n" + "="*60)
        logger.info("⚖️ STATISTIQUES DE RISQUE")
        logger.info("="*60)
        logger.info(f"Méthode Position Sizing : {self.sizing_method.upper()}")
        logger.info(f"Total Trades           : {metrics['total_trades']}")
        logger.info(f"Win Rate               : {metrics['win_rate']:.1%}")
        logger.info(f"Profit Factor          : {metrics['profit_factor']:.2f}")
        logger.info(f"Avg Win                : {metrics['avg_win']:.2f}")
        logger.info(f"Avg Loss               : {metrics['avg_loss']:.2f}")
        logger.info(f"Max Drawdown           : {metrics['max_drawdown']:.1%}")
        logger.info(f"Current Drawdown       : {metrics['current_drawdown']:.1%}")
        logger.info("="*60 + "\n")


# Test du module
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    config = {
        'sizing_method': 'kelly',
        'kelly_fraction': 0.25,
        'strategy': {
            'risk_per_trade_percent': 1.0,
            'min_lots': 0.01,
            'max_lots': 1.0,
            'take_profit_pips': 150,
            'stop_loss_pips': 75,
            'max_concurrent_positions': 3,
            'max_daily_trades': 15,
            'max_daily_loss_percent': 5.0
        }
    }

    risk_mgr = AdvancedRiskManager(config)

    # Test position sizing
    balance = 10000
    confidence = 0.75
    stop_loss_pips = 75
    lot_size = risk_mgr.calculate_position_size(balance, confidence, stop_loss_pips, regime='NORMAL')
    print(f"Position size: {lot_size} lots")

    # Test TP/SL
    entry_price = 2000.00
    atr = 2.5
    tp, sl, tp_pips, sl_pips = risk_mgr.calculate_optimal_tp_sl(entry_price, "BUY", atr, confidence)
    print(f"TP: {tp:.2f} ({tp_pips} pips), SL: {sl:.2f} ({sl_pips} pips)")

    # Simuler quelques trades
    risk_mgr.record_trade(2000, 2015, "BUY", 0.1, 150)
    risk_mgr.record_trade(2010, 2005, "SELL", 0.1, -50)
    risk_mgr.record_trade(2005, 2020, "BUY", 0.1, 150)

    risk_mgr.update_equity(10250)

    # Afficher stats
    risk_mgr.print_risk_stats()
