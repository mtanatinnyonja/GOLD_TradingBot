"""
Système d'Intelligence de Marché
- Analyse de sentiment
- Corrélations multi-actifs (DXY, Oil, VIX, Bitcoin)
- Détection de régimes de marché
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
import requests
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class MarketIntelligence:
    """Système d'intelligence de marché avancé"""

    def __init__(self, config):
        self.config = config
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes

        # Corrélations historiques GOLD vs autres actifs
        self.correlations = {
            'DXY': -0.80,  # Dollar Index (inverse forte)
            'OIL': 0.45,   # Pétrole (positive modérée)
            'VIX': 0.35,   # Volatilité (positive modérée)
            'BTC': 0.20,   # Bitcoin (faible)
            'SPX': -0.30   # S&P500 (inverse faible)
        }

        self.regime = 'NORMAL'  # BULL, BEAR, NORMAL, HIGH_VOLATILITY

    def get_market_sentiment(self) -> Dict:
        """
        Analyser le sentiment global du marché

        Returns:
            Dict avec score de sentiment et raisons
        """
        try:
            sentiment_score = 0
            reasons = []

            # 1. Analyse VIX (Volatilité)
            vix_signal = self._analyze_vix()
            if vix_signal:
                sentiment_score += vix_signal['score']
                reasons.append(vix_signal['reason'])

            # 2. Analyse Dollar Index (DXY)
            dxy_signal = self._analyze_dxy()
            if dxy_signal:
                sentiment_score += dxy_signal['score']
                reasons.append(dxy_signal['reason'])

            # 3. Analyse Pétrole
            oil_signal = self._analyze_oil()
            if oil_signal:
                sentiment_score += oil_signal['score']
                reasons.append(oil_signal['reason'])

            # 4. Analyse Bitcoin (indicateur de risk-on/risk-off)
            btc_signal = self._analyze_bitcoin()
            if btc_signal:
                sentiment_score += btc_signal['score']
                reasons.append(btc_signal['reason'])

            # Normaliser le score (-100 à +100)
            sentiment_score = max(-100, min(100, sentiment_score))

            # Interpréter le sentiment
            if sentiment_score > 30:
                sentiment = "BULLISH_GOLD"
            elif sentiment_score < -30:
                sentiment = "BEARISH_GOLD"
            else:
                sentiment = "NEUTRAL"

            return {
                'score': sentiment_score,
                'sentiment': sentiment,
                'reasons': reasons,
                'regime': self.regime
            }

        except Exception as e:
            logger.error(f"❌ Erreur analyse sentiment : {e}")
            return {
                'score': 0,
                'sentiment': 'NEUTRAL',
                'reasons': ['Erreur analyse'],
                'regime': 'NORMAL'
            }

    def _analyze_vix(self) -> Optional[Dict]:
        """Analyser le VIX (indice de volatilité)"""
        try:
            # Récupérer VIX (si disponible via API ou MT5)
            # Pour l'instant, simulation basique
            vix_value = self._get_cached_value('VIX', lambda: self._fetch_vix())

            if vix_value is None:
                return None

            # Interpréter VIX
            if vix_value > 30:
                # Haute volatilité = peur = bon pour GOLD
                return {
                    'score': 25,
                    'reason': f"VIX élevé ({vix_value:.1f}) - Recherche de valeurs refuges"
                }
            elif vix_value < 15:
                # Faible volatilité = calme = mauvais pour GOLD
                return {
                    'score': -15,
                    'reason': f"VIX faible ({vix_value:.1f}) - Marché calme"
                }
            else:
                return {
                    'score': 5,
                    'reason': f"VIX modéré ({vix_value:.1f})"
                }

        except:
            return None

    def _analyze_dxy(self) -> Optional[Dict]:
        """Analyser le Dollar Index (DXY)"""
        try:
            # DXY trend (hausse/baisse)
            dxy_trend = self._get_cached_value('DXY_TREND', lambda: self._fetch_dxy_trend())

            if dxy_trend is None:
                return None

            # Corrélation inverse avec GOLD
            if dxy_trend > 0.5:
                return {
                    'score': -30,
                    'reason': f"Dollar fort (DXY +{dxy_trend:.1f}%) - Pression baissière GOLD"
                }
            elif dxy_trend < -0.5:
                return {
                    'score': 30,
                    'reason': f"Dollar faible (DXY {dxy_trend:.1f}%) - Support haussier GOLD"
                }
            else:
                return {
                    'score': 0,
                    'reason': "Dollar stable"
                }

        except:
            return None

    def _analyze_oil(self) -> Optional[Dict]:
        """Analyser le prix du pétrole"""
        try:
            oil_trend = self._get_cached_value('OIL_TREND', lambda: self._fetch_oil_trend())

            if oil_trend is None:
                return None

            # Corrélation positive avec GOLD
            if oil_trend > 2:
                return {
                    'score': 20,
                    'reason': f"Pétrole en hausse (+{oil_trend:.1f}%) - Inflation probable"
                }
            elif oil_trend < -2:
                return {
                    'score': -15,
                    'reason': f"Pétrole en baisse ({oil_trend:.1f}%) - Déflation"
                }
            else:
                return {
                    'score': 0,
                    'reason': "Pétrole stable"
                }

        except:
            return None

    def _analyze_bitcoin(self) -> Optional[Dict]:
        """Analyser Bitcoin (indicateur risk-on/risk-off)"""
        try:
            btc_trend = self._get_cached_value('BTC_TREND', lambda: self._fetch_btc_trend())

            if btc_trend is None:
                return None

            # Bitcoin = risk-on (hausse) ou risk-off (baisse)
            if btc_trend > 5:
                return {
                    'score': -10,
                    'reason': f"Bitcoin fort (+{btc_trend:.1f}%) - Appétit pour le risque"
                }
            elif btc_trend < -5:
                return {
                    'score': 15,
                    'reason': f"Bitcoin faible ({btc_trend:.1f}%) - Aversion au risque"
                }
            else:
                return {
                    'score': 0,
                    'reason': "Bitcoin neutre"
                }

        except:
            return None

    def _get_cached_value(self, key, fetch_func):
        """Récupérer valeur avec cache"""
        now = datetime.now()

        if key in self.cache:
            value, timestamp = self.cache[key]
            if (now - timestamp).seconds < self.cache_ttl:
                return value

        # Récupérer nouvelle valeur
        try:
            value = fetch_func()
            self.cache[key] = (value, now)
            return value
        except:
            return None

    def _fetch_vix(self):
        """Récupérer VIX (simulé pour l'instant)"""
        # TODO: Intégrer API réelle (Yahoo Finance, Alpha Vantage, etc.)
        # Pour l'instant, simulation aléatoire
        return np.random.uniform(15, 25)

    def _fetch_dxy_trend(self):
        """Récupérer tendance DXY (simulé)"""
        # TODO: Calculer vraie tendance depuis MT5 ou API
        return np.random.uniform(-1, 1)

    def _fetch_oil_trend(self):
        """Récupérer tendance pétrole (simulé)"""
        # TODO: Intégrer vraie donnée
        return np.random.uniform(-2, 2)

    def _fetch_btc_trend(self):
        """Récupérer tendance Bitcoin (simulé)"""
        # TODO: API Binance ou CoinGecko
        return np.random.uniform(-5, 5)

    def detect_market_regime(self, df: pd.DataFrame) -> str:
        """
        Détecter le régime de marché actuel

        Args:
            df: DataFrame avec prix GOLD

        Returns:
            Régime: BULL, BEAR, SIDEWAYS, HIGH_VOLATILITY
        """
        try:
            if df is None or len(df) < 100:
                return 'NORMAL'

            # Calculer ATR pour volatilité
            if 'atr_percent' in df.columns:
                atr = df['atr_percent'].iloc[-1]
                atr_mean = df['atr_percent'].tail(50).mean()

                if atr > atr_mean * 1.5:
                    self.regime = 'HIGH_VOLATILITY'
                    return self.regime

            # Calculer tendance
            if 'ema_fast' in df.columns and 'ema_slow' in df.columns:
                ema_fast = df['ema_fast'].iloc[-1]
                ema_slow = df['ema_slow'].iloc[-1]

                price = df['close'].iloc[-1]
                price_20_ago = df['close'].iloc[-20]
                trend_strength = (price - price_20_ago) / price_20_ago * 100

                if ema_fast > ema_slow and trend_strength > 2:
                    self.regime = 'BULL'
                elif ema_fast < ema_slow and trend_strength < -2:
                    self.regime = 'BEAR'
                else:
                    self.regime = 'SIDEWAYS'

                return self.regime

            self.regime = 'NORMAL'
            return self.regime

        except Exception as e:
            logger.error(f"❌ Erreur détection régime : {e}")
            self.regime = 'NORMAL'
            return self.regime

    def get_correlation_factor(self, symbol: str) -> float:
        """
        Obtenir le facteur de corrélation avec un actif

        Args:
            symbol: Symbole de l'actif (DXY, OIL, VIX, BTC, SPX)

        Returns:
            Corrélation (-1 à 1)
        """
        return self.correlations.get(symbol, 0)

    def adjust_signal_with_correlations(self, base_signal: int, base_confidence: float) -> Tuple[int, float]:
        """
        Ajuster un signal de trading selon les corrélations

        Args:
            base_signal: Signal de base (1=CALL, -1=PUT, 0=NEUTRAL)
            base_confidence: Confiance de base (0-1)

        Returns:
            Signal ajusté, confiance ajustée
        """
        try:
            sentiment = self.get_market_sentiment()

            # Ajuster la confiance selon le sentiment
            if sentiment['sentiment'] == 'BULLISH_GOLD' and base_signal == 1:
                # Sentiment et signal alignés = boost confiance
                adjusted_confidence = min(1.0, base_confidence * 1.2)
                logger.info(f"   📈 Sentiment BULLISH aligné - Confiance boostée à {adjusted_confidence:.2%}")
            elif sentiment['sentiment'] == 'BEARISH_GOLD' and base_signal == -1:
                # Sentiment et signal alignés = boost confiance
                adjusted_confidence = min(1.0, base_confidence * 1.2)
                logger.info(f"   📉 Sentiment BEARISH aligné - Confiance boostée à {adjusted_confidence:.2%}")
            elif abs(sentiment['score']) > 50:
                # Sentiment très fort mais opposé au signal = réduire confiance
                adjusted_confidence = base_confidence * 0.7
                logger.warning(f"   ⚠️ Sentiment opposé au signal - Confiance réduite à {adjusted_confidence:.2%}")
            else:
                adjusted_confidence = base_confidence

            # Ajuster selon le régime
            if self.regime == 'HIGH_VOLATILITY':
                # En haute volatilité, être plus prudent
                adjusted_confidence *= 0.85
                logger.warning(f"   ⚡ Haute volatilité - Confiance ajustée à {adjusted_confidence:.2%}")

            return base_signal, adjusted_confidence

        except Exception as e:
            logger.error(f"❌ Erreur ajustement : {e}")
            return base_signal, base_confidence

    def print_market_analysis(self):
        """Afficher l'analyse de marché complète"""
        try:
            sentiment = self.get_market_sentiment()

            logger.info("\n" + "="*60)
            logger.info("🌍 ANALYSE DE MARCHÉ")
            logger.info("="*60)
            logger.info(f"Sentiment Global  : {sentiment['sentiment']}")
            logger.info(f"Score Sentiment   : {sentiment['score']}/100")
            logger.info(f"Régime de Marché  : {sentiment['regime']}")
            logger.info(f"\nFacteurs:")
            for reason in sentiment['reasons']:
                logger.info(f"  • {reason}")
            logger.info("="*60 + "\n")

        except Exception as e:
            logger.error(f"❌ Erreur affichage : {e}")


# Test du module
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    config = {}
    mi = MarketIntelligence(config)

    # Test sentiment
    mi.print_market_analysis()

    # Test ajustement signal
    signal, confidence = mi.adjust_signal_with_correlations(1, 0.65)
    print(f"\nSignal ajusté: {signal}, Confiance: {confidence:.2%}")
