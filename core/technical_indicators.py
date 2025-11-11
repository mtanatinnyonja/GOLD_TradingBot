"""
Module pour calculer les indicateurs techniques
"""

import pandas as pd
import numpy as np
from ta.trend import EMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import VolumeWeightedAveragePrice
import logging

logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """Classe pour calculer tous les indicateurs techniques"""
    
    def __init__(self, config=None):
        """
        Initialisation avec la configuration
        
        Args:
            config: Dictionnaire de configuration des indicateurs (optionnel)
        """
        self.config = config or {}
    
    def add_all_indicators(self, df):
        """
        Ajouter tous les indicateurs au DataFrame
        
        Args:
            df: DataFrame avec colonnes open, high, low, close
            
        Returns:
            DataFrame avec tous les indicateurs
        """
        min_data_len = self.config.get('min_data_length', 30)
        if df is None or len(df) < min_data_len:
            logger.warning(f"⚠️ Pas assez de données pour calculer les indicateurs: {len(df) if df is not None else 0} < {min_data_len}")
            return None
        
        try:
            # Copie pour ne pas modifier l'original
            data = df.copy()
            
            logger.info(f"📊 Calcul indicateurs sur {len(data)} bougies...")
            
            # EMAs (Moyennes Mobiles Exponentielles)
            data = self.add_emas(data)
            
            # RSI (Relative Strength Index)
            data = self.add_rsi(data)
            
            # Bollinger Bands
            data = self.add_bollinger(data)
            
            # MACD
            data = self.add_macd(data)
            
            # ATR (Average True Range)
            data = self.add_atr(data)
            
            # Volume indicators
            if 'volume' in data.columns:
                data = self.add_volume_indicators(data)
            
            # Patterns de prix
            data = self.add_price_patterns(data)
            
            # Tendance
            data = self.add_trend_indicators(data)
            
            # Remplir les NaN avec des valeurs par défaut plutôt que les supprimer
            # Garder plus de données pour le ML
            data = self._fill_nan_values(data)

            # Supprimer seulement les premières lignes où il manque vraiment des données critiques
            # Permettre configuration via config pour ne pas tronquer trop agressivement
            min_valid_rows = max(5, int(self.config.get('min_valid_rows', 5)))
            if len(data) > min_valid_rows:
                data = data.iloc[min_valid_rows:].copy()
            
            logger.info(f"✅ {len(data.columns)} indicateurs calculés sur {len(data)} lignes finales")
            return data
            
        except Exception as e:
            logger.error(f"❌ Erreur calcul indicateurs : {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _fill_nan_values(self, df):
        """Remplir les valeurs NaN de manière intelligente"""
        data = df.copy()
        
        # Remplir les indicateurs avec des valeurs par défaut
        num_cols = data.select_dtypes(include=['number']).columns
        # Forward/backward fill d'abord
        data[num_cols] = data[num_cols].ffill().bfill()

        # Pour les colonnes numériques encore NaN, appliquer des valeurs neutres selon le type
        for col in num_cols:
            if data[col].isna().any():
                if col.startswith('rsi'):
                    data[col] = data[col].fillna(50)  # RSI neutre
                elif col.startswith('bb_'):
                    data[col] = data[col].fillna(0)   # Bollinger neutre
                elif col.startswith('ema'):
                    data[col] = data[col].fillna(data['close'])  # EMA = prix de clôture
                elif col == 'volume':
                    data[col] = data[col].fillna(0)
                else:
                    data[col] = data[col].fillna(0)
        
        return data
    
    def add_emas(self, df):
        """Ajouter les EMAs"""
        close = df['close']
        
        # EMA rapide, moyenne, lente
        df['ema_fast'] = EMAIndicator(
            close, 
            window=self.config['ema_fast']
        ).ema_indicator()
        
        df['ema_medium'] = EMAIndicator(
            close, 
            window=self.config['ema_medium']
        ).ema_indicator()
        
        df['ema_slow'] = EMAIndicator(
            close, 
            window=self.config['ema_slow']
        ).ema_indicator()
        
        # Croisements
        df['ema_cross_bullish'] = (
            (df['ema_fast'] > df['ema_medium']) & 
            (df['ema_fast'].shift(1) <= df['ema_medium'].shift(1))
        ).astype(int)
        
        df['ema_cross_bearish'] = (
            (df['ema_fast'] < df['ema_medium']) & 
            (df['ema_fast'].shift(1) >= df['ema_medium'].shift(1))
        ).astype(int)
        
        return df
    
    def add_rsi(self, df):
        """Ajouter le RSI"""
        rsi = RSIIndicator(
            df['close'], 
            window=self.config['rsi_period']
        )
        df['rsi'] = rsi.rsi()
        
        # Conditions de surachat/survente
        df['rsi_oversold'] = (df['rsi'] < self.config['rsi_oversold']).astype(int)
        df['rsi_overbought'] = (df['rsi'] > self.config['rsi_overbought']).astype(int)
        
        # Divergences RSI
        df['rsi_divergence_bullish'] = self._detect_bullish_divergence(
            df['close'], df['rsi']
        )
        df['rsi_divergence_bearish'] = self._detect_bearish_divergence(
            df['close'], df['rsi']
        )
        
        return df
    
    def add_bollinger(self, df):
        """Ajouter les Bandes de Bollinger"""
        bollinger = BollingerBands(
            df['close'],
            window=self.config['bollinger_period'],
            window_dev=self.config['bollinger_std']
        )
        
        df['bb_upper'] = bollinger.bollinger_hband()
        df['bb_middle'] = bollinger.bollinger_mavg()
        df['bb_lower'] = bollinger.bollinger_lband()
        df['bb_width'] = bollinger.bollinger_wband()
        
        # Position par rapport aux bandes
        df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
        
        # Signaux
        df['bb_squeeze'] = (df['bb_width'] < df['bb_width'].rolling(20).mean() * 0.5).astype(int)
        df['bb_breakout_up'] = (df['close'] > df['bb_upper']).astype(int)
        df['bb_breakout_down'] = (df['close'] < df['bb_lower']).astype(int)
        
        return df
    
    def add_macd(self, df):
        """Ajouter le MACD"""
        macd = MACD(
            df['close'],
            window_fast=self.config['macd_fast'],
            window_slow=self.config['macd_slow'],
            window_sign=self.config['macd_signal']
        )
        
        df['macd'] = macd.macd()
        df['macd_signal'] = macd.macd_signal()
        df['macd_diff'] = macd.macd_diff()
        
        # Croisements MACD
        df['macd_cross_bullish'] = (
            (df['macd'] > df['macd_signal']) & 
            (df['macd'].shift(1) <= df['macd_signal'].shift(1))
        ).astype(int)
        
        df['macd_cross_bearish'] = (
            (df['macd'] < df['macd_signal']) & 
            (df['macd'].shift(1) >= df['macd_signal'].shift(1))
        ).astype(int)
        
        return df
    
    def add_atr(self, df):
        """Ajouter l'ATR (Average True Range)"""
        atr = AverageTrueRange(
            df['high'],
            df['low'],
            df['close'],
            window=self.config['atr_period']
        )
        df['atr'] = atr.average_true_range()
        df['atr_percent'] = (df['atr'] / df['close']) * 100
        
        # Ajouter ADX (Average Directional Index)
        adx = ADXIndicator(
            df['high'],
            df['low'],
            df['close'],
            window=self.config.get('adx_period', 14)
        )
        df['adx'] = adx.adx()
        df['adx_pos'] = adx.adx_pos()
        df['adx_neg'] = adx.adx_neg()
        
        return df
    
    def add_volume_indicators(self, df):
        """Ajouter les indicateurs de volume"""
        if 'volume' not in df.columns:
            return df
        
        # VWAP
        try:
            vwap = VolumeWeightedAveragePrice(
                df['high'],
                df['low'],
                df['close'],
                df['volume']
            )
            df['vwap'] = vwap.volume_weighted_average_price()
        except:
            pass
        
        # Volume moyen
        df['volume_ma'] = df['volume'].rolling(window=20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_ma']
        
        return df
    
    def add_price_patterns(self, df):
        """Détecter les patterns de prix"""
        # Range haute/basse
        df['high_low_range'] = df['high'] - df['low']
        df['close_open_range'] = df['close'] - df['open']
        
        # Body et wick
        df['candle_body'] = abs(df['close'] - df['open'])
        df['upper_wick'] = df['high'] - df[['open', 'close']].max(axis=1)
        df['lower_wick'] = df[['open', 'close']].min(axis=1) - df['low']
        
        # Doji (corps très petit)
        df['is_doji'] = (df['candle_body'] < df['high_low_range'] * 0.1).astype(int)
        
        # Hammer et Shooting Star
        df['is_hammer'] = (
            (df['lower_wick'] > df['candle_body'] * 2) &
            (df['upper_wick'] < df['candle_body'] * 0.5)
        ).astype(int)
        
        df['is_shooting_star'] = (
            (df['upper_wick'] > df['candle_body'] * 2) &
            (df['lower_wick'] < df['candle_body'] * 0.5)
        ).astype(int)
        
        # Engulfing
        df['bullish_engulfing'] = (
            (df['close'] > df['open']) &
            (df['close'].shift(1) < df['open'].shift(1)) &
            (df['open'] < df['close'].shift(1)) &
            (df['close'] > df['open'].shift(1))
        ).astype(int)
        
        df['bearish_engulfing'] = (
            (df['close'] < df['open']) &
            (df['close'].shift(1) > df['open'].shift(1)) &
            (df['open'] > df['close'].shift(1)) &
            (df['close'] < df['open'].shift(1))
        ).astype(int)
        
        return df
    
    def add_trend_indicators(self, df):
        """Ajouter les indicateurs de tendance"""
        # Tendance basée sur EMA
        df['trend'] = 0  # Neutre
        df.loc[
            (df['ema_fast'] > df['ema_medium']) & 
            (df['ema_medium'] > df['ema_slow']), 
            'trend'
        ] = 1  # Haussière
        df.loc[
            (df['ema_fast'] < df['ema_medium']) & 
            (df['ema_medium'] < df['ema_slow']), 
            'trend'
        ] = -1  # Baissière
        
        # Force de la tendance
        df['trend_strength'] = abs(
            (df['ema_fast'] - df['ema_slow']) / df['ema_slow'] * 100
        )
        
        # Support et résistance (simplifiés)
        df['resistance'] = df['high'].rolling(window=20).max()
        df['support'] = df['low'].rolling(window=20).min()
        
        # Distance par rapport au support/résistance
        df['dist_to_resistance'] = (df['resistance'] - df['close']) / df['close'] * 100
        df['dist_to_support'] = (df['close'] - df['support']) / df['close'] * 100
        
        return df
    
    def _detect_bullish_divergence(self, price, indicator, window=5):
        """Détecter divergence haussière"""
        price_low = price.rolling(window).min()
        indicator_low = indicator.rolling(window).min()
        
        divergence = (
            (price == price_low) &
            (price < price.shift(window)) &
            (indicator == indicator_low) &
            (indicator > indicator.shift(window))
        )
        
        return divergence.astype(int)
    
    def _detect_bearish_divergence(self, price, indicator, window=5):
        """Détecter divergence baissière"""
        price_high = price.rolling(window).max()
        indicator_high = indicator.rolling(window).max()
        
        divergence = (
            (price == price_high) &
            (price > price.shift(window)) &
            (indicator == indicator_high) &
            (indicator < indicator.shift(window))
        )
        
        return divergence.astype(int)
    
    def get_signal_strength(self, df):
        """
        Calculer la force du signal de trading
        
        Returns:
            1 = CALL (achat), -1 = PUT (vente), 0 = Neutre
        """
        if df is None or len(df) == 0:
            return 0
        
        last_row = df.iloc[-1]
        signal_score = 0
        
        # EMA (25% du score)
        if last_row['ema_cross_bullish']:
            signal_score += 0.25
        elif last_row['ema_cross_bearish']:
            signal_score -= 0.25
        
        # RSI (20% du score)
        if last_row['rsi_oversold']:
            signal_score += 0.20
        elif last_row['rsi_overbought']:
            signal_score -= 0.20
        
        # Bollinger (15% du score)
        if last_row['bb_breakout_down'] and last_row['bb_position'] < 0.2:
            signal_score += 0.15
        elif last_row['bb_breakout_up'] and last_row['bb_position'] > 0.8:
            signal_score -= 0.15
        
        # MACD (20% du score)
        if last_row['macd_cross_bullish']:
            signal_score += 0.20
        elif last_row['macd_cross_bearish']:
            signal_score -= 0.20
        
        # Tendance (20% du score)
        if last_row['trend'] == 1 and last_row['trend_strength'] > 0.5:
            signal_score += 0.20
        elif last_row['trend'] == -1 and last_row['trend_strength'] > 0.5:
            signal_score -= 0.20
        
        # Retourner le signal
        if signal_score > 0.4:
            return 1  # CALL
        elif signal_score < -0.4:
            return -1  # PUT
        else:
            return 0  # Neutre


    def add_scalping_indicators(self, df):
        """
        Ajouter des indicateurs spécialisés pour scalping
        
        Args:
            df: DataFrame avec OHLCV
            
        Returns:
            DataFrame avec indicateurs scalping
        """
        if len(df) < 20:
            logger.warning("Pas assez de données pour indicateurs scalping")
            return df.copy()
        
        df_scalping = df.copy()
        
        try:
            # EMAs rapides pour scalping
            df_scalping['ema_5'] = df_scalping['close'].ewm(span=5).mean()
            df_scalping['ema_8'] = df_scalping['close'].ewm(span=8).mean()
            df_scalping['ema_13'] = df_scalping['close'].ewm(span=13).mean()
            df_scalping['ema_21'] = df_scalping['close'].ewm(span=21).mean()
            
            # MACD rapide (5, 13, 5)
            macd_fast = MACD(close=df_scalping['close'], window_slow=13, window_fast=5, window_sign=5)
            df_scalping['macd_fast'] = macd_fast.macd()
            df_scalping['macd_fast_signal'] = macd_fast.macd_signal()
            df_scalping['macd_fast_histogram'] = macd_fast.macd_diff()
            
            # RSI rapide (7 périodes)
            rsi_fast = RSIIndicator(close=df_scalping['close'], window=7)
            df_scalping['rsi_fast'] = rsi_fast.rsi()
            
            # Stochastic %K et %D
            df_scalping['stoch_k'] = self._stochastic_k(df_scalping, 14)
            df_scalping['stoch_d'] = df_scalping['stoch_k'].rolling(3).mean()
            
            # Williams %R
            df_scalping['williams_r'] = self._williams_r(df_scalping, 14)
            
            # Price Action (chandelier patterns)
            df_scalping['doji'] = self._is_doji(df_scalping)
            df_scalping['hammer'] = self._is_hammer(df_scalping)
            df_scalping['shooting_star'] = self._is_shooting_star(df_scalping)
            
            # Momentum velocity
            df_scalping['momentum_5'] = df_scalping['close'].pct_change(5) * 100
            df_scalping['momentum_10'] = df_scalping['close'].pct_change(10) * 100
            
            # Support/Resistance dynamique
            df_scalping['support'] = df_scalping['low'].rolling(20).min()
            df_scalping['resistance'] = df_scalping['high'].rolling(20).max()
            
            logger.debug("✅ Indicateurs scalping ajoutés")
            return df_scalping
            
        except Exception as e:
            logger.error(f"❌ Erreur indicateurs scalping : {e}")
            return df.copy()
    
    def _stochastic_k(self, df, period):
        """Calcul Stochastic %K"""
        lowest_low = df['low'].rolling(period).min()
        highest_high = df['high'].rolling(period).max()
        k_percent = 100 * (df['close'] - lowest_low) / (highest_high - lowest_low)
        return k_percent.fillna(50)
    
    def _williams_r(self, df, period):
        """Calcul Williams %R"""
        highest_high = df['high'].rolling(period).max()
        lowest_low = df['low'].rolling(period).min()
        wr = -100 * (highest_high - df['close']) / (highest_high - lowest_low)
        return wr.fillna(-50)
    
    def _is_doji(self, df):
        """Détection chandelier Doji"""
        body_size = abs(df['close'] - df['open'])
        candle_range = df['high'] - df['low']
        doji_threshold = candle_range * 0.1  # Corps < 10% de la range
        return body_size < doji_threshold
    
    def _is_hammer(self, df):
        """Détection chandelier Hammer"""
        body_size = abs(df['close'] - df['open'])
        lower_shadow = np.where(df['close'] > df['open'], df['open'] - df['low'], df['close'] - df['low'])
        upper_shadow = np.where(df['close'] > df['open'], df['high'] - df['close'], df['high'] - df['open'])
        
        # Hammer: corps petit, ombre inférieure longue, ombre supérieure courte
        return (lower_shadow > body_size * 2) & (upper_shadow < body_size * 0.5)
    
    def _is_shooting_star(self, df):
        """Détection chandelier Shooting Star"""
        body_size = abs(df['close'] - df['open'])
        lower_shadow = np.where(df['close'] > df['open'], df['open'] - df['low'], df['close'] - df['low'])
        upper_shadow = np.where(df['close'] > df['open'], df['high'] - df['close'], df['high'] - df['open'])
        
        # Shooting Star: corps petit, ombre supérieure longue, ombre inférieure courte
        return (upper_shadow > body_size * 2) & (lower_shadow < body_size * 0.5)


# Test du module
if __name__ == "__main__":
    import yaml
    
    # Charger config
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Test avec données simulées
    test_data = pd.DataFrame({
        'open': np.random.randn(200) + 100,
        'high': np.random.randn(200) + 102,
        'low': np.random.randn(200) + 98,
        'close': np.random.randn(200) + 100,
    })
    
    indicators = TechnicalIndicators(config['indicators'])
    result = indicators.add_all_indicators(test_data)
    
    if result is not None:
        print("\n✅ Indicateurs calculés :")
        print(result.tail())
        print(f"\n📊 Colonnes : {list(result.columns)}")
