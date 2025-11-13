"""
Backtester avancé avec Walk-Forward validation et análise de rentabilité
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

from core.advanced_ml_model import AdvancedTradingMLModel

logger = logging.getLogger(__name__)


class AdvancedBacktester:
    """Backtester avancé pour validation de la stratégie"""

    def __init__(self, config, ml_model, indicators):
        self.config = config
        self.ml_model = ml_model
        self.indicators = indicators

        # Paramètres
        self.starting_balance = config.get('starting_balance', 10000)
        self.risk_per_trade = config.get('risk_per_trade_percent', 2.0) / 100
        self.base_stop_loss_pips = config.get('stop_loss_pips', 30)
        self.base_take_profit_pips = config.get('take_profit_pips', 60)
        self.stop_loss_pips = self.base_stop_loss_pips  # Valeur actuelle (sera ajustée dynamiquement)
        self.take_profit_pips = self.base_take_profit_pips  # Valeur actuelle (sera ajustée dynamiquement)

        # Utiliser la config du modèle pour min_confidence
        self.min_confidence = self.ml_model.config.get('min_confidence', 0.65)
        
        # Pour le backtesting, utiliser un seuil plus bas pour permettre l'évaluation
        # même avec des modèles moins performants
        self.backtest_min_confidence = self.config.get('backtest_min_confidence', 0.5)

        # Paramètres d'ajustement dynamique STP
        self.dynamic_stp_enabled = config.get('dynamic_stp_enabled', True)
        self.atr_period = config.get('atr_period', 14)
        self.atr_multiplier_sl = config.get('atr_multiplier_sl', 1.5)
        self.atr_multiplier_tp = config.get('atr_multiplier_tp', 3.0)

    def backtest_strategy(self, df):
        """
        Backtester la stratégie sur les données historiques

        Args:
            df: DataFrame avec indicateurs

        Returns:
            Résultats du backtest
        """
        logger.info("\n" + "="*70)
        logger.info("📈 BACKTESTING AVANCÉ")
        logger.info("="*70 + "\n")

        if df is None or len(df) < 200:
            logger.error("❌ Pas assez de données pour backtester")
            return None

        # Préparer les features
        X, _ = self.ml_model.prepare_features(df)

        if X is None or len(X) == 0:
            return None

        # Fit et scale les features
        from sklearn.preprocessing import StandardScaler
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        predictions = self.ml_model.model.predict(X_scaled)
        probas = self.ml_model.model.predict_proba(X_scaled)

        # Initialiser
        balance = self.starting_balance
        position = None
        self.trades = []

        # Lookback pour aligner avec X
        lookback = self.config.get('lookback_candles', 50)
        df_trading = df.iloc[lookback + 3:].reset_index(drop=True)

        logger.info(f"📊 Données: {len(df_trading)} bougies")
        logger.info(f"💰 Capital initial: {self.starting_balance} USD")
        logger.info(f"⚠️  Risque par trade: {self.risk_per_trade:.1%}\n")

        # Parcourir les bougies
        for i in range(len(predictions)):
            if i >= len(df_trading):
                break

            current_bar = df_trading.iloc[i]
            prediction = predictions[i]
            proba = probas[i]
            confidence = max(proba) - min(proba)

            # Signaux
            min_confidence = self.backtest_min_confidence

            # Traiter position existante
            if position is not None:
                self._handle_open_position(
                    position, current_bar, balance, i
                )

                # Vérifier fermeture
                if position['status'] == 'closed':
                    balance = position['balance_after']
                    self.trades.append(position)
                    position = None

            # Chercher nouvelles positions
            if position is None and confidence >= min_confidence:
                # Calculer STP dynamiques si activé
                if self.dynamic_stp_enabled:
                    self.stop_loss_pips, self.take_profit_pips = self._calculate_dynamic_stops(df_trading, i)

                # Déterminer la direction
                direction = 1 if prediction == 1 else 0
                direction_name = "BUY" if direction == 1 else "SELL"

                # Calculer la taille
                lot_size = self._calculate_position_size(
                    balance, self.stop_loss_pips
                )

                # Créer position
                position = {
                    'entry_index': i,
                    'entry_price': current_bar['close'],
                    'direction': direction_name,
                    'lot_size': lot_size,
                    'confidence': confidence,
                    'balance_before': balance,
                    'status': 'open',
                    'bars_held': 0,
                    'stop_loss_pips': self.stop_loss_pips,
                    'take_profit_pips': self.take_profit_pips
                }

                # Calculer TP/SL
                if direction == 1:  # BUY
                    position['stop_loss'] = current_bar['close'] - (self.stop_loss_pips * 0.01)
                    position['take_profit'] = current_bar['close'] + (self.take_profit_pips * 0.01)
                else:  # SELL
                    position['stop_loss'] = current_bar['close'] + (self.stop_loss_pips * 0.01)
                    position['take_profit'] = current_bar['close'] - (self.take_profit_pips * 0.01)

        # Résultats
        return self._calculate_metrics(balance)

    def _handle_open_position(self, position, current_bar, balance, index):
        """Gérer une position ouverte"""
        position['bars_held'] += 1

        # Vérifier TP/SL
        if position['direction'] == 'BUY':
            hit_sl = current_bar['low'] <= position['stop_loss']
            hit_tp = current_bar['high'] >= position['take_profit']

            if hit_tp:
                profit = (position['take_profit'] - position['entry_price']) * position['lot_size']
                position['balance_after'] = position['balance_before'] + profit
                position['exit_price'] = position['take_profit']
                position['reason'] = 'TP'
                position['status'] = 'closed'
                position['profit'] = profit

            elif hit_sl:
                loss = (position['stop_loss'] - position['entry_price']) * position['lot_size']
                position['balance_after'] = position['balance_before'] + loss
                position['exit_price'] = position['stop_loss']
                position['reason'] = 'SL'
                position['status'] = 'closed'
                position['profit'] = loss

        else:  # SELL
            hit_sl = current_bar['high'] >= position['stop_loss']
            hit_tp = current_bar['low'] <= position['take_profit']

            if hit_tp:
                profit = (position['entry_price'] - position['take_profit']) * position['lot_size']
                position['balance_after'] = position['balance_before'] + profit
                position['exit_price'] = position['take_profit']
                position['reason'] = 'TP'
                position['status'] = 'closed'
                position['profit'] = profit

            elif hit_sl:
                loss = (position['entry_price'] - position['stop_loss']) * position['lot_size']
                position['balance_after'] = position['balance_before'] + loss
                position['exit_price'] = position['stop_loss']
                position['reason'] = 'SL'
                position['status'] = 'closed'
                position['profit'] = loss

    def _calculate_position_size(self, balance, stop_loss_pips):
        """Calculer la taille de position selon le risque"""
        risk_amount = balance * self.risk_per_trade
        pip_value = 1.0  # Pour GOLD

        lot_size = risk_amount / (stop_loss_pips * pip_value)
        lot_size = min(lot_size, 1.0)  # Max 1 lot
        lot_size = max(lot_size, 0.01)  # Min 0.01

        return round(lot_size, 3)

    def _calculate_dynamic_stops(self, df, current_index):
        """Calculer les stops dynamiques basés sur ATR"""
        if not self.dynamic_stp_enabled or 'atr' not in df.columns:
            return self.stop_loss_pips, self.take_profit_pips

        # Calculer ATR moyen récent
        lookback = min(self.atr_period * 2, current_index)
        if lookback < self.atr_period:
            return self.stop_loss_pips, self.take_profit_pips

        recent_atr = df['atr'].iloc[current_index - lookback:current_index].mean()

        # Convertir ATR en pips (ATR est déjà en prix, convertir en pips)
        atr_pips = recent_atr * 100  # Pour XAUUSD, 1 pip = 0.01 USD

        # Calculer SL et TP dynamiques
        dynamic_sl = max(self.base_stop_loss_pips, atr_pips * self.atr_multiplier_sl)
        dynamic_tp = max(self.base_take_profit_pips, atr_pips * self.atr_multiplier_tp)

        # Limiter les valeurs extrêmes
        dynamic_sl = min(dynamic_sl, self.base_stop_loss_pips * 3)  # Max 3x la valeur de base
        dynamic_tp = min(dynamic_tp, self.base_take_profit_pips * 3)  # Max 3x la valeur de base

        return dynamic_sl, dynamic_tp

    def _calculate_metrics(self, final_balance):
        """Calculer les métriques de performance"""
        if len(self.trades) == 0:
            logger.warning("⚠️ Aucun trade executé")
            return None

        trades_df = pd.DataFrame(self.trades)

        # Métriques basiques
        total_trades = len(trades_df)
        winning_trades = len(trades_df[trades_df['profit'] > 0])
        losing_trades = len(trades_df[trades_df['profit'] < 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0

        # Profit/Loss
        total_profit = trades_df['profit'].sum()
        gross_profit = trades_df[trades_df['profit'] > 0]['profit'].sum()
        gross_loss = abs(trades_df[trades_df['profit'] < 0]['profit'].sum())

        # Ratio
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        roi = (total_profit / self.starting_balance) * 100

        # Avg per trade
        avg_trade = total_profit / total_trades if total_trades > 0 else 0
        avg_win = trades_df[trades_df['profit'] > 0]['profit'].mean() if winning_trades > 0 else 0
        avg_loss = abs(trades_df[trades_df['profit'] < 0]['profit'].mean()) if losing_trades > 0 else 0

        # Séquence
        consecutive_wins = self._get_consecutive(trades_df, True)
        consecutive_losses = self._get_consecutive(trades_df, False)

        # Résultats
        results = {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_profit': total_profit,
            'roi': roi,
            'profit_factor': profit_factor,
            'average_trade': avg_trade,
            'average_win': avg_win,
            'average_loss': avg_loss,
            'max_consecutive_wins': consecutive_wins,
            'max_consecutive_losses': consecutive_losses,
            'final_balance': final_balance,
            'gross_profit': gross_profit,
            'gross_loss': gross_loss
        }

        # Afficher
        self._print_results(results)

        return results

    def _get_consecutive(self, df, is_win):
        """Obtenir le nombre maximal de wins/losses consécutifs"""
        if is_win:
            sequence = (df['profit'] > 0).astype(int)
        else:
            sequence = (df['profit'] <= 0).astype(int)

        max_consecutive = 0
        current = 0

        for val in sequence:
            if val:
                current += 1
                max_consecutive = max(max_consecutive, current)
            else:
                current = 0

        return max_consecutive

    def _print_results(self, results):
        """Afficher les résultats"""
        logger.info("📊 RÉSULTATS DU BACKTEST")
        logger.info("="*70)
        logger.info(f"💰 Capital initial: {self.starting_balance:.2f} USD")
        logger.info(f"💵 Capital final: {results['final_balance']:.2f} USD")
        logger.info(f"📈 Profit total: +{results['total_profit']:.2f} USD")
        logger.info(f"📊 ROI: {results['roi']:+.2f}%")
        logger.info("")
        logger.info(f"🎯 Total trades: {results['total_trades']}")
        logger.info(f"✅ Gagnants: {results['winning_trades']} ({results['win_rate']:.1%})")
        logger.info(f"❌ Perdants: {results['losing_trades']} ({1-results['win_rate']:.1%})")
        logger.info("")
        logger.info(f"💎 Profit brut: +{results['gross_profit']:.2f} USD")
        logger.info(f"💔 Perte brute: -{results['gross_loss']:.2f} USD")
        logger.info(f"📈 Profit factor: {results['profit_factor']:.2f}")
        logger.info("")
        logger.info(f"💰 Avg par trade: {results['average_trade']:+.2f} USD")
        logger.info(f"✅ Avg win: {results['average_win']:.2f} USD")
        logger.info(f"❌ Avg loss: {results['average_loss']:.2f} USD")
        logger.info("")
        logger.info(f"📈 Max wins consécutifs: {results['max_consecutive_wins']}")
        logger.info(f"📉 Max losses consécutifs: {results['max_consecutive_losses']}")
        logger.info("="*70 + "\n")


class WalkForwardValidator:
    """Validation Walk-Forward pour robustesse"""

    def __init__(self, config, ml_model, indicators):
        self.config = config
        self.backtester = AdvancedBacktester(config, ml_model, indicators)
        self.window_size = config.get('walk_forward_window', 500)
        self.step = config.get('walk_forward_step', 100)

    def validate(self, df):
        """
        Effectuer une validation walk-forward avec réentraînement

        Args:
            df: DataFrame complet avec indicateurs

        Returns:
            Résultats consolidés
        """
        logger.info("\n" + "="*70)
        logger.info("🔄 VALIDATION WALK-FORWARD AVANCÉE")
        logger.info("="*70 + "\n")

        results = []
        start = 0

        while start + self.window_size < len(df):
            # Fenêtre d'entraînement
            train_end = start + self.window_size
            test_end = min(start + self.window_size + self.step, len(df))

            train_df = df.iloc[start:train_end]
            test_df = df.iloc[train_end:test_end]

            logger.info(f"📊 Fenêtre {len(results)+1}: Train[{start}:{train_end}] Test[{train_end}:{test_end}]")

            # Réentraîner le modèle sur la fenêtre d'entraînement
            temp_model = AdvancedTradingMLModel(self.backtester.ml_model.config.copy())
            temp_model.train(train_df)

            # Créer backtester avec le modèle réentraîné
            temp_backtester = AdvancedBacktester(self.config, temp_model, self.backtester.indicators)

            # Backtester sur la fenêtre de test
            result = temp_backtester.backtest_strategy(test_df)

            if result:
                results.append(result)

            start += self.step

        # Consolider les résultats
        if results:
            return self._consolidate_results(results)

        return None

    def _consolidate_results(self, results):
        """Consolider les résultats de toutes les fenêtres"""
        consolidated = {
            'num_windows': len(results),
            'avg_win_rate': np.mean([r['win_rate'] for r in results]),
            'avg_roi': np.mean([r['roi'] for r in results]),
            'avg_profit_factor': np.mean([r['profit_factor'] for r in results]),
            'std_roi': np.std([r['roi'] for r in results]),
            'min_roi': np.min([r['roi'] for r in results]),
            'max_roi': np.max([r['roi'] for r in results]),
            'total_trades': sum(r['total_trades'] for r in results),
            'avg_trades_per_window': np.mean([r['total_trades'] for r in results])
        }

        logger.info("\n📊 RÉSULTATS CONSOLIDÉS (Walk-Forward)")
        logger.info("="*70)
        logger.info(f"Fenêtres analysées: {consolidated['num_windows']}")
        logger.info(f"Win rate moyen: {consolidated['avg_win_rate']:.1%}")
        logger.info(f"ROI moyen: {consolidated['avg_roi']:+.2f}%")
        logger.info(f"Profit factor moyen: {consolidated['avg_profit_factor']:.2f}")
        logger.info(f"ROI std dev: {consolidated['std_roi']:.2f}%")
        logger.info(f"ROI range: [{consolidated['min_roi']:.2f}% - {consolidated['max_roi']:.2f}%]")
        logger.info(f"Total trades: {consolidated['total_trades']}")
        logger.info(f"Avg trades/fenêtre: {consolidated['avg_trades_per_window']:.0f}")
        logger.info("="*70 + "\n")

        return consolidated
