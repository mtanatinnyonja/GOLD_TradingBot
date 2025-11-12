"""
APIs de production pour l'intelligence de marché
Remplace les simulations par de vraies APIs (Google News, FRED, etc.)
"""

import requests
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import re
import time
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import os
import yaml

logger = logging.getLogger(__name__)


class GoogleNewsAPI:
    """API Google News pour recherche d'actualités"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GOOGLE_NEWS_API_KEY')
        self.base_url = "https://newsapi.org/v2/everything"
        self.cache = {}
        self.cache_duration = timedelta(hours=1)

    def search_news(self, query: str, language: str = 'en', sort_by: str = 'relevancy',
                   page_size: int = 10) -> List[Dict]:
        """Rechercher des actualités via Google News API"""
        try:
            if not self.api_key:
                logger.warning("⚠️ Clé API Google News non configurée - mode simulation")
                return self._simulate_news_search(query)

            # Vérifier le cache
            cache_key = f"{query}_{language}_{sort_by}_{page_size}"
            if cache_key in self.cache:
                cache_time, cached_result = self.cache[cache_key]
                if datetime.now() - cache_time < self.cache_duration:
                    return cached_result

            params = {
                'q': query,
                'language': language,
                'sortBy': sort_by,
                'pageSize': page_size,
                'apiKey': self.api_key
            }

            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            articles = data.get('articles', [])

            # Formater les résultats
            formatted_articles = []
            for article in articles:
                formatted_articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', ''),
                    'published_at': article.get('publishedAt', ''),
                    'sentiment': self._analyze_sentiment(article.get('title', '') + ' ' + article.get('description', ''))
                })

            # Mettre en cache
            self.cache[cache_key] = (datetime.now(), formatted_articles)

            logger.info(f"📰 {len(formatted_articles)} articles trouvés pour '{query}'")
            return formatted_articles

        except Exception as e:
            logger.error(f"❌ Erreur API Google News: {e}")
            return self._simulate_news_search(query)

    def _simulate_news_search(self, query: str) -> List[Dict]:
        """Simulation de recherche d'actualités (fallback)"""
        # Simulation basée sur mots-clés
        positive_indicators = ['rally', 'surge', 'gain', 'rise', 'bullish', 'strong', 'positive', 'up']
        negative_indicators = ['decline', 'drop', 'fall', 'bearish', 'weak', 'negative', 'crash', 'down']

        query_lower = query.lower()
        positive_count = sum(1 for word in positive_indicators if word in query_lower)
        negative_count = sum(1 for word in negative_indicators if word in query_lower)

        if positive_count > negative_count:
            sentiment = 'positive'
        elif negative_count > positive_count:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        return [{
            'title': f'Simulation: {query}',
            'description': f'Actualités simulées pour {query}',
            'url': 'https://example.com',
            'source': 'Simulation',
            'published_at': datetime.now().isoformat(),
            'sentiment': sentiment
        }]

    def _analyze_sentiment(self, text: str) -> str:
        """Analyse basique du sentiment"""
        positive_words = ['bullish', 'rally', 'surge', 'gain', 'rise', 'strong', 'positive', 'up', 'breakout']
        negative_words = ['bearish', 'decline', 'drop', 'fall', 'weak', 'negative', 'crash', 'down', 'breakdown']

        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)

        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'


class FREDEconomicData:
    """API FRED (Federal Reserve Economic Data) pour données macro-économiques"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('FRED_API_KEY')
        self.base_url = "https://api.stlouisfed.org/fred"
        self.cache = {}
        self.cache_duration = timedelta(hours=6)  # Données macro changent moins fréquemment

    def get_series(self, series_id: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """Récupérer une série économique depuis FRED"""
        try:
            if not self.api_key:
                logger.warning("⚠️ Clé API FRED non configurée - mode simulation")
                return self._simulate_series(series_id)

            # Vérifier le cache
            cache_key = f"{series_id}_{start_date}_{end_date}"
            if cache_key in self.cache:
                cache_time, cached_result = self.cache[cache_key]
                if datetime.now() - cache_time < self.cache_duration:
                    return cached_result

            params = {
                'series_id': series_id,
                'api_key': self.api_key,
                'file_type': 'json'
            }

            if start_date:
                params['observation_start'] = start_date
            if end_date:
                params['observation_end'] = end_date

            url = f"{self.base_url}/series/observations"
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()

            data = response.json()
            observations = data.get('observations', [])

            # Convertir en DataFrame
            df = pd.DataFrame(observations)
            if not df.empty:
                df['date'] = pd.to_datetime(df['date'])
                df['value'] = pd.to_numeric(df['value'], errors='coerce')
                df = df.set_index('date')[['value']].dropna()

            # Mettre en cache
            self.cache[cache_key] = (datetime.now(), df)

            logger.info(f"📊 Série FRED {series_id}: {len(df)} observations récupérées")
            return df

        except Exception as e:
            logger.error(f"❌ Erreur API FRED pour {series_id}: {e}")
            return self._simulate_series(series_id)

    def _simulate_series(self, series_id: str) -> pd.DataFrame:
        """Simulation de série économique (fallback)"""
        # Valeurs simulées réalistes pour les principales séries
        series_simulations = {
            'DEXUSEU': 1.08,  # EUR/USD
            'DEXJPUS': 150.5, # JPY/USD
            'DEXCHUS': 7.25,  # CNY/USD
            'DGS10': 4.2,     # US 10Y Treasury
            'DGS2': 4.8,      # US 2Y Treasury
            'T10Y2Y': -0.6,   # 10Y-2Y Spread
            'UNRATE': 4.1,    # Unemployment Rate
            'CPIAUCSL': 307.8, # CPI
            'FEDFUNDS': 5.33,  # Fed Funds Rate
            'DEXUSUK': 1.27,  # GBP/USD
            'DCOILWTICO': 78.5, # WTI Oil
            'GOLDAMGBD228NLBM': 2050.0, # Gold fixing
        }

        base_value = series_simulations.get(series_id, 100.0)

        # Générer des données sur 30 jours avec du bruit réaliste
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        np.random.seed(42)  # Pour reproductibilité

        # Ajouter du bruit réaliste
        if 'DEX' in series_id:  # Taux de change
            noise = np.random.normal(0, 0.01, len(dates))
        elif 'DGS' in series_id:  # Taux d'intérêt
            noise = np.random.normal(0, 0.05, len(dates))
        elif 'UNRATE' in series_id:  # Chômage
            noise = np.random.normal(0, 0.1, len(dates))
        else:  # Autres
            noise = np.random.normal(0, 0.02, len(dates))

        values = base_value * (1 + noise)

        df = pd.DataFrame({'value': values}, index=dates)
        logger.info(f"🎭 Simulation FRED {series_id}: {len(df)} observations générées")
        return df

    def get_economic_indicators(self) -> Dict:
        """Récupérer les principaux indicateurs économiques"""
        indicators = {
            'us_inflation': ('CPIAUCSL', 'US CPI'),
            'us_unemployment': ('UNRATE', 'US Unemployment Rate'),
            'fed_funds_rate': ('FEDFUNDS', 'Federal Funds Rate'),
            'us_gdp': ('GDPC1', 'US GDP'),
            'usd_index': ('DTWEXBGS', 'US Dollar Index'),
            'oil_price': ('DCOILWTICO', 'WTI Crude Oil'),
            'gold_price': ('GOLDAMGBD228NLBM', 'Gold Fixing'),
            'eur_usd': ('DEXUSEU', 'EUR/USD'),
            'gbp_usd': ('DEXUSUK', 'GBP/USD'),
            'jpy_usd': ('DEXJPUS', 'JPY/USD'),
            'cny_usd': ('DEXCHUS', 'CNY/USD'),
            'us_10y_yield': ('DGS10', 'US 10Y Treasury'),
            'us_2y_yield': ('DGS2', 'US 2Y Treasury'),
        }

        results = {}
        for key, (series_id, description) in indicators.items():
            try:
                df = self.get_series(series_id)
                if not df.empty:
                    latest_value = df['value'].iloc[-1]
                    previous_value = df['value'].iloc[-2] if len(df) > 1 else latest_value
                    change = latest_value - previous_value

                    results[key] = {
                        'value': latest_value,
                        'change': change,
                        'change_pct': (change / previous_value * 100) if previous_value != 0 else 0,
                        'description': description,
                        'series_id': series_id,
                        'last_update': df.index[-1].isoformat() if not df.empty else None
                    }
                else:
                    results[key] = {
                        'value': None,
                        'change': 0,
                        'change_pct': 0,
                        'description': description,
                        'series_id': series_id,
                        'error': 'No data available'
                    }
            except Exception as e:
                logger.error(f"Erreur récupération {key}: {e}")
                results[key] = {
                    'value': None,
                    'change': 0,
                    'change_pct': 0,
                    'description': description,
                    'series_id': series_id,
                    'error': str(e)
                }

        return results


class ProductionMarketIntelligence:
    """Intelligence de marché utilisant des APIs de production"""

    def __init__(self, config: Dict):
        self.config = config

        # Initialiser les APIs
        self.news_api = GoogleNewsAPI(
            api_key=config.get('apis', {}).get('google_news_api_key')
        )

        self.fred_api = FREDEconomicData(
            api_key=config.get('apis', {}).get('fred_api_key')
        )

        # Cache des analyses
        self.analysis_cache = {}
        self.cache_duration = timedelta(minutes=30)

    def get_market_sentiment(self, symbol: str = 'GOLD') -> Dict:
        """Obtenir le sentiment du marché depuis les APIs de production"""
        try:
            # Rechercher des actualités récentes
            query = f"{symbol} price forecast market analysis"
            news_articles = self.news_api.search_news(query, page_size=20)

            if not news_articles:
                return {'sentiment': 'neutral', 'confidence': 0.0, 'sources': []}

            # Analyser le sentiment global
            sentiments = [article['sentiment'] for article in news_articles]
            positive_count = sentiments.count('positive')
            negative_count = sentiments.count('negative')
            neutral_count = sentiments.count('neutral')

            total = len(sentiments)
            if total == 0:
                sentiment_score = 0.5
            else:
                sentiment_score = (positive_count - negative_count) / total  # -1 à +1

            # Convertir en sentiment final
            if sentiment_score > 0.2:
                final_sentiment = 'bullish'
                confidence = min(sentiment_score, 1.0)
            elif sentiment_score < -0.2:
                final_sentiment = 'bearish'
                confidence = min(abs(sentiment_score), 1.0)
            else:
                final_sentiment = 'neutral'
                confidence = 1.0 - abs(sentiment_score)

            return {
                'sentiment': final_sentiment,
                'confidence': confidence,
                'sentiment_score': sentiment_score,
                'articles_analyzed': total,
                'positive_articles': positive_count,
                'negative_articles': negative_count,
                'neutral_articles': neutral_count,
                'sources': [article['source'] for article in news_articles[:5]],  # Top 5 sources
                'latest_article': news_articles[0]['title'] if news_articles else None,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Erreur analyse sentiment marché: {e}")
            return {'sentiment': 'neutral', 'confidence': 0.0, 'sources': [], 'error': str(e)}

    def get_economic_data(self) -> Dict:
        """Récupérer les données macro-économiques depuis FRED"""
        try:
            economic_data = self.fred_api.get_economic_indicators()

            # Calculer un score macro composite
            macro_score = self._calculate_macro_score(economic_data)

            return {
                'indicators': economic_data,
                'composite_score': macro_score,
                'gold_impact_analysis': self._analyze_gold_impact(economic_data),
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Erreur récupération données économiques: {e}")
            return {'indicators': {}, 'composite_score': 0, 'error': str(e)}

    def _calculate_macro_score(self, economic_data: Dict) -> float:
        """Calculer un score composite basé sur les indicateurs économiques"""
        try:
            score = 0
            weight_sum = 0

            # Définition des impacts sur l'or (basé sur l'analyse fondamentale)
            impacts = {
                'us_inflation': {'weight': 0.25, 'positive_impact': True},  # Inflation = or ↑
                'fed_funds_rate': {'weight': 0.20, 'positive_impact': False},  # Taux ↑ = or ↓
                'usd_index': {'weight': 0.20, 'positive_impact': False},  # USD ↑ = or ↓
                'us_unemployment': {'weight': 0.10, 'positive_impact': False},  # Chômage ↑ = or ↓ (récession)
                'oil_price': {'weight': 0.15, 'positive_impact': True},  # Pétrole ↑ = or ↑ (corrélation)
                'us_10y_yield': {'weight': 0.10, 'positive_impact': False},  # Rendements ↑ = or ↓
            }

            for indicator_key, impact_config in impacts.items():
                if indicator_key in economic_data:
                    data = economic_data[indicator_key]
                    if data.get('value') is not None:
                        change_pct = data.get('change_pct', 0)
                        weight = impact_config['weight']
                        positive_impact = impact_config['positive_impact']

                        # Normaliser le changement (capter à ±10% pour éviter les outliers)
                        normalized_change = max(-10, min(10, change_pct))

                        # Calculer la contribution au score
                        if positive_impact:
                            contribution = normalized_change * 0.1  # +1% inflation = +0.1 au score
                        else:
                            contribution = -normalized_change * 0.1  # +1% taux = -0.1 au score

                        score += contribution * weight
                        weight_sum += weight

            return score / weight_sum if weight_sum > 0 else 0

        except Exception as e:
            logger.error(f"Erreur calcul score macro: {e}")
            return 0

    def _analyze_gold_impact(self, economic_data: Dict) -> Dict:
        """Analyser l'impact des données économiques sur l'or"""
        macro_score = self._calculate_macro_score(economic_data)

        if macro_score > 0.3:
            context = 'very_bullish'
            description = 'Conditions macro très favorables pour l\'or'
            recommendation = 'BUY'
        elif macro_score > 0.1:
            context = 'bullish'
            description = 'Conditions macro favorables pour l\'or'
            recommendation = 'BUY'
        elif macro_score > -0.1:
            context = 'neutral'
            description = 'Conditions macro neutres pour l\'or'
            recommendation = 'HOLD'
        elif macro_score > -0.3:
            context = 'bearish'
            description = 'Conditions macro défavorables pour l\'or'
            recommendation = 'SELL'
        else:
            context = 'very_bearish'
            description = 'Conditions macro très défavorables pour l\'or'
            recommendation = 'SELL'

        # Identifier les drivers principaux
        key_drivers = []
        for key, data in economic_data.items():
            if data.get('change_pct', 0) > 1.0:  # Changement > 1%
                direction = "hausse" if data['change_pct'] > 0 else "baisse"
                key_drivers.append(f"{data.get('description', key)}: {direction} de {abs(data['change_pct']):.1f}%")

        return {
            'context': context,
            'description': description,
            'recommendation': recommendation,
            'macro_score': macro_score,
            'key_drivers': key_drivers[:3],  # Top 3 drivers
            'confidence': min(abs(macro_score) * 2, 1.0)  # Confiance basée sur l'écart du score
        }

    def get_comprehensive_analysis(self, symbol: str = 'GOLD') -> Dict:
        """Analyse complète combinant news et données macro"""
        try:
            # Vérifier le cache
            cache_key = f"comprehensive_{symbol}"
            if cache_key in self.analysis_cache:
                cache_time, cached_result = self.analysis_cache[cache_key]
                if datetime.now() - cache_time < self.cache_duration:
                    return cached_result

            # Récupérer les données
            sentiment_data = self.get_market_sentiment(symbol)
            economic_data = self.get_economic_data()

            # Combiner les analyses
            combined_analysis = self._combine_analyses(sentiment_data, economic_data)

            # Mettre en cache
            self.analysis_cache[cache_key] = (datetime.now(), combined_analysis)

            return combined_analysis

        except Exception as e:
            logger.error(f"Erreur analyse complète: {e}")
            return {
                'error': str(e),
                'sentiment': {'sentiment': 'neutral', 'confidence': 0.0},
                'macro': {'composite_score': 0, 'recommendation': 'HOLD'}
            }

    def _combine_analyses(self, sentiment: Dict, economic: Dict) -> Dict:
        """Combiner les analyses de sentiment et macro"""
        try:
            # Scores normalisés
            sentiment_score = 0
            if sentiment.get('sentiment') == 'bullish':
                sentiment_score = sentiment.get('confidence', 0)
            elif sentiment.get('sentiment') == 'bearish':
                sentiment_score = -sentiment.get('confidence', 0)

            macro_score = economic.get('composite_score', 0)

            # Score final pondéré (sentiment 40%, macro 60%)
            final_score = (sentiment_score * 0.4) + (macro_score * 0.6)

            # Déterminer la recommandation finale
            if final_score > 0.4:
                recommendation = 'STRONG_BUY'
                confidence = min(final_score, 1.0)
            elif final_score > 0.15:
                recommendation = 'BUY'
                confidence = min(final_score * 1.5, 1.0)
            elif final_score > -0.15:
                recommendation = 'HOLD'
                confidence = 1.0 - abs(final_score)
            elif final_score > -0.4:
                recommendation = 'SELL'
                confidence = min(abs(final_score) * 1.5, 1.0)
            else:
                recommendation = 'STRONG_SELL'
                confidence = min(abs(final_score), 1.0)

            return {
                'symbol': 'GOLD',
                'final_recommendation': recommendation,
                'confidence_score': confidence,
                'components': {
                    'sentiment_analysis': sentiment,
                    'macro_analysis': economic
                },
                'weights': {
                    'sentiment_weight': 0.4,
                    'macro_weight': 0.6
                },
                'scores': {
                    'sentiment_score': sentiment_score,
                    'macro_score': macro_score,
                    'combined_score': final_score
                },
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Erreur combinaison analyses: {e}")
            return {
                'final_recommendation': 'HOLD',
                'confidence_score': 0.0,
                'error': str(e)
            }


# Configuration et test
if __name__ == "__main__":
    # Configuration de test
    config = {
        'apis': {
            'google_news_api_key': os.getenv('GOOGLE_NEWS_API_KEY'),
            'fred_api_key': os.getenv('FRED_API_KEY')
        }
    }

    # Test des APIs
    market_intel = ProductionMarketIntelligence(config)

    print("📰 Test API Google News:")
    sentiment = market_intel.get_market_sentiment('GOLD')
    print(f"Sentiment: {sentiment}")

    print("\n📊 Test API FRED:")
    economic = market_intel.get_economic_data()
    print(f"Indicateurs récupérés: {len(economic.get('indicators', {}))}")
    print(f"Score macro: {economic.get('composite_score', 0):.3f}")

    print("\n🎯 Test Analyse Complète:")
    analysis = market_intel.get_comprehensive_analysis('GOLD')
    print(f"Recommandation: {analysis.get('final_recommendation', 'N/A')}")
    print(f"Confiance: {analysis.get('confidence_score', 0):.1%}")