"""
Module de trading scalping pour GOLD (XAUUSD)
Stratégie de trading haute fréquence sur timeframes courts
"""

import logging
import pandas as pd
from datetime import datetime, timedelta
from core.technical_indicators import TechnicalIndicators

logger = logging.getLogger(__name__)


class ScalpingStrategy:
    """Stratégie de scalping pour GOLD"""
    
    def __init__(self, config):
        """
        Initialisation de la stratégie scalping
        
        Args:
            config: Configuration du bot
        """
        self.config = config
        self.scalping_config = config['capital_profiles'].get('scalping', {})
        self.indicators = TechnicalIndicators()
        
        # Paramètres scalping
        self.timeframe = "M5"  # Timeframe principal scalping
        self.confirmation_tf = "M15"  # Timeframe confirmation
        self.tp_pips = self.scalping_config.get('take_profit_pips', 15)
        self.sl_pips = self.scalping_config.get('stop_loss_pips', 8)
        self.min_confidence = 0.65  # Plus élevé pour scalping
        
        # Compteurs
        self.trades_today = 0
        self.max_trades = self.scalping_config.get('max_daily_trades', 50)
        
        logger.info(f"🏃 Scalping activé: TP={self.tp_pips} | SL={self.sl_pips} pips")
    
    def analyze_scalping_signal(self, df_m5, df_m15, current_price):
        """
        Analyser un signal de scalping
        
        Args:
            df_m5: DataFrame M5
            df_m15: DataFrame M15 pour confirmation
            current_price: Prix actuel (bid, ask)
            
        Returns:
            dict: Signal de scalping
        """
        if len(df_m5) < 50 or len(df_m15) < 20:
            return {'direction': None, 'confidence': 0, 'reason': 'Pas assez de données'}
        
        # Calcul indicateurs M5
        df_m5_analyzed = self.indicators.calculate_all(df_m5.copy())
        
        # Calcul indicateurs M15 (confirmation)
        df_m15_analyzed = self.indicators.calculate_all(df_m15.copy())
        
        # Dernières valeurs
        last_m5 = df_m5_analyzed.iloc[-1]
        last_m15 = df_m15_analyzed.iloc[-1]
        prev_m5 = df_m5_analyzed.iloc[-2]
        
        # 1. Trend rapide (EMA 8/21 sur M5)
        ema_8_m5 = last_m5['ema_8']
        ema_21_m5 = last_m5['ema_21']
        trend_m5 = "UP" if ema_8_m5 > ema_21_m5 else "DOWN"
        
        # 2. Confirmation trend M15 (EMA 21)
        ema_21_m15 = last_m15['ema_21']
        price_vs_ema_m15 = current_price[0] > ema_21_m15  # Prix au dessus EMA M15
        
        # 3. RSI M5 (zone de survente/surachat)
        rsi_m5 = last_m5['rsi']
        rsi_signal = None
        if rsi_m5 < 30:  # Survente -> signal BUY potentiel
            rsi_signal = "BUY"
        elif rsi_m5 > 70:  # Surachat -> signal SELL potentiel
            rsi_signal = "SELL"
        
        # 4. MACD crossover M5
        macd_m5 = last_m5['macd']
        macd_signal_m5 = last_m5['macd_signal']
        macd_prev = prev_m5['macd']
        macd_signal_prev = prev_m5['macd_signal']
        
        macd_crossover = None
        if macd_prev <= macd_signal_prev and macd_m5 > macd_signal_m5:
            macd_crossover = "BUY"  # Golden cross
        elif macd_prev >= macd_signal_prev and macd_m5 < macd_signal_m5:
            macd_crossover = "SELL"  # Death cross
        
        # 5. Bollinger Bands M5 (rebond)
        bb_upper_m5 = last_m5['bb_upper']
        bb_lower_m5 = last_m5['bb_lower']
        bb_middle_m5 = last_m5['bb_middle']
        
        bb_signal = None
        if current_price[1] <= bb_lower_m5:  # Prix proche bande basse -> BUY
            bb_signal = "BUY"
        elif current_price[0] >= bb_upper_m5:  # Prix proche bande haute -> SELL
            bb_signal = "SELL"
        
        # 6. Volatilité ATR (éviter trades pendant faible volatilité)
        atr_m5 = last_m5['atr']
        atr_threshold = df_m5_analyzed['atr'].rolling(20).mean().iloc[-1] * 0.8
        
        if atr_m5 < atr_threshold:
            return {'direction': None, 'confidence': 0, 'reason': 'Volatilité trop faible'}
        
        # === LOGIQUE DE DÉCISION ===
        buy_signals = []
        sell_signals = []
        
        # Signal 1: RSI + Trend
        if rsi_signal == "BUY" and trend_m5 == "UP" and price_vs_ema_m15:
            buy_signals.append("RSI_TREND")
        elif rsi_signal == "SELL" and trend_m5 == "DOWN" and not price_vs_ema_m15:
            sell_signals.append("RSI_TREND")
        
        # Signal 2: MACD Crossover + Trend
        if macd_crossover == "BUY" and trend_m5 == "UP":
            buy_signals.append("MACD_TREND")
        elif macd_crossover == "SELL" and trend_m5 == "DOWN":
            sell_signals.append("MACD_TREND")
        
        # Signal 3: Bollinger Rebound
        if bb_signal == "BUY" and trend_m5 == "UP":
            buy_signals.append("BB_REBOUND")
        elif bb_signal == "SELL" and trend_m5 == "DOWN":
            sell_signals.append("BB_REBOUND")
        
        # Calcul confiance
        if len(buy_signals) >= 2:
            direction = "BUY"
            confidence = min(0.85, 0.5 + len(buy_signals) * 0.15)
            reason = f"Signaux BUY: {', '.join(buy_signals)}"
        elif len(sell_signals) >= 2:
            direction = "SELL"
            confidence = min(0.85, 0.5 + len(sell_signals) * 0.15)
            reason = f"Signaux SELL: {', '.join(sell_signals)}"
        else:
            direction = None
            confidence = 0
            reason = "Pas assez de signaux convergents"
        
        return {
            'direction': direction,
            'confidence': confidence,
            'reason': reason,
            'tp_pips': self.tp_pips,
            'sl_pips': self.sl_pips,
            'timeframe': 'M5',
            'signals': {
                'trend_m5': trend_m5,
                'rsi': rsi_m5,
                'macd_crossover': macd_crossover,
                'bb_signal': bb_signal,
                'atr': atr_m5,
                'buy_signals': buy_signals,
                'sell_signals': sell_signals
            }
        }
    
    def should_enter_scalping(self, signal):
        """
        Vérifier si on peut entrer en scalping
        
        Args:
            signal: Signal d'analyse
            
        Returns:
            bool: True si on peut trader
        """
        # Limite de trades journaliers
        if self.trades_today >= self.max_trades:
            logger.info(f"🛑 Limite scalping atteinte: {self.trades_today}/{self.max_trades}")
            return False
        
        # Confiance minimum
        if signal['confidence'] < self.min_confidence:
            return False
        
        return True
    
    def increment_trades(self):
        """Incrémenter le compteur de trades"""
        self.trades_today += 1
        logger.info(f"📊 Trades scalping aujourd'hui: {self.trades_today}/{self.max_trades}")
    
    def reset_daily_stats(self):
        """Reset des stats journalières"""
        self.trades_today = 0
        logger.info("🔄 Reset stats scalping quotidiennes")


# Indicateurs spécialisés pour scalping
class ScalpingIndicators:
    """Indicateurs techniques optimisés pour scalping"""
    
    @staticmethod
    def fast_ema(data, period=8):
        """EMA rapide pour scalping"""
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def momentum_oscillator(data, period=10):
        """Oscillateur de momentum"""
        return ((data / data.shift(period)) - 1) * 100
    
    @staticmethod
    def price_velocity(data, period=5):
        """Vélocité du prix (changement rapide)"""
        return data.diff(period) / period
    
    @staticmethod
    def volatility_ratio(high, low, close, period=14):
        """Ratio de volatilité"""
        tr = pd.concat([
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ], axis=1).max(axis=1)
        
        atr = tr.rolling(period).mean()
        return tr / atr


if __name__ == "__main__":
    # Test du module scalping
    logging.basicConfig(level=logging.INFO)
    
    print("🏃 Test module scalping")
    
    # Configuration de test
    config = {
        'capital_profiles': {
            'scalping': {
                'take_profit_pips': 15,
                'stop_loss_pips': 8,
                'max_daily_trades': 50
            }
        }
    }
    
    scalping = ScalpingStrategy(config)
    print(f"✅ Scalping configuré: TP={scalping.tp_pips}, SL={scalping.sl_pips}")