"""
Module d'intelligence web et données macro-économiques
Recherche d'informations pertinentes pour améliorer les prédictions de trading
Support pour APIs de production (Google News, FRED) et mode simulation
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
import os

logger = logging.getLogger(__name__)


class WebIntelligence:
    """Moteur de recherche web pour l'analyse de marché"""

    def __init__(self, config):
        self.config = config
        self.search_enabled = config.get('web_search', {}).get('enabled', False)
        self.max_results = config.get('web_search', {}).get('max_results', 5)
        self.search_interval = config.get('web_search', {}).get('interval_minutes', 60)

        # Cache des recherches
        self.search_cache = {}
        self.last_search_time = {}

        # Sources fiables pour l'économie
        self.reliable_sources = [
            'bloomberg.com', 'reuters.com', 'cnbc.com', 'wsj.com',
            'ft.com', 'economist.com', 'federalreserve.gov',
            'bea.gov', 'bls.gov', 'ecb.europa.eu'
        ]

    def search_market_sentiment(self, query: str) -> Dict:
        """Rechercher le sentiment du marché sur un sujet"""
        try:
            if not self.search_enabled:
                return {'sentiment': 'neutral', 'confidence': 0.0, 'sources': []}

            # Vérifier le cache
            cache_key = f"sentiment_{query}"
            if cache_key in self.search_cache:
                cache_time = self.search_cache[cache_key].get('timestamp')
                if cache_time and (datetime.now() - datetime.fromisoformat(cache_time)).seconds < (self.search_interval * 60):
                    return self.search_cache[cache_key]

            # Recherche simulée (en production, utiliser une vraie API comme Google Custom Search)
            sentiment_data = self._analyze_market_sentiment(query)

            # Mettre en cache
            sentiment_data['timestamp'] = datetime.now().isoformat()
            self.search_cache[cache_key] = sentiment_data

            return sentiment_data

        except Exception as e:
            logger.error(f"❌ Erreur recherche sentiment: {e}")
            return {'sentiment': 'neutral', 'confidence': 0.0, 'sources': []}

    def _analyze_market_sentiment(self, query: str) -> Dict:
        """Analyser le sentiment du marché (implémentation basique)"""
        # En production, ceci utiliserait des APIs comme:
        # - Google News API
        # - Twitter API pour sentiment
        # - News APIs spécialisées

        # Simulation basée sur mots-clés
        positive_words = ['bullish', 'rally', 'surge', 'gain', 'rise', 'up', 'strong', 'positive']
        negative_words = ['bearish', 'decline', 'drop', 'fall', 'down', 'weak', 'negative', 'crash']

        query_lower = query.lower()

        positive_count = sum(1 for word in positive_words if word in query_lower)
        negative_count = sum(1 for word in negative_words if word in query_lower)

        if positive_count > negative_count:
            sentiment = 'bullish'
            confidence = min((positive_count - negative_count) / 5.0, 1.0)
        elif negative_count > positive_count:
            sentiment = 'bearish'
            confidence = min((negative_count - positive_count) / 5.0, 1.0)
        else:
            sentiment = 'neutral'
            confidence = 0.5

        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'sources': ['simulated_search'],
            'query': query
        }

    def get_market_news_summary(self, symbol: str = 'GOLD') -> Dict:
        """Obtenir un résumé des news de marché"""
        try:
            # Recherche de news récentes sur le symbole
            query = f"{symbol} market analysis forecast"
            sentiment = self.search_market_sentiment(query)

            # Analyse technique simulée
            technical_analysis = self._get_technical_summary(symbol)

            return {
                'symbol': symbol,
                'sentiment': sentiment,
                'technical': technical_analysis,
                'timestamp': datetime.now().isoformat(),
                'recommendation': self._generate_recommendation(sentiment, technical_analysis)
            }

        except Exception as e:
            logger.error(f"❌ Erreur résumé news marché: {e}")
            return {}

    def _get_technical_summary(self, symbol: str) -> Dict:
        """Résumé technique simulé"""
        # En production, ceci analyserait les données techniques réelles
        return {
            'trend': 'bullish',  # ou 'bearish', 'sideways'
            'momentum': 'strong',
            'support': 1950.0,
            'resistance': 2100.0,
            'indicators': {
                'rsi': 65,
                'macd': 'bullish',
                'moving_averages': 'golden_cross'
            }
        }

    def _generate_recommendation(self, sentiment: Dict, technical: Dict) -> str:
        """Générer une recommandation basée sur sentiment et analyse technique"""
        sent_score = 1 if sentiment.get('sentiment') == 'bullish' else -1 if sentiment.get('sentiment') == 'bearish' else 0
        tech_score = 1 if technical.get('trend') == 'bullish' else -1 if technical.get('trend') == 'bearish' else 0

        total_score = sent_score + tech_score

        if total_score > 1:
            return "STRONG_BUY"
        elif total_score > 0:
            return "BUY"
        elif total_score < -1:
            return "STRONG_SELL"
        elif total_score < 0:
            return "SELL"
        else:
            return "HOLD"


class MacroDataIntegrator:
    """Intégrateur de données macro-économiques"""

    def __init__(self, config):
        self.config = config
        self.data_cache = {}
        self.cache_duration = timedelta(hours=6)  # Cache de 6h pour les données macro

        # Indicateurs macro importants pour GOLD
        self.macro_indicators = {
            'us_inflation': 'US CPI',
            'us_unemployment': 'US Unemployment Rate',
            'fed_funds_rate': 'Federal Funds Rate',
            'us_gdp': 'US GDP Growth',
            'usd_index': 'US Dollar Index',
            'oil_price': 'WTI Crude Oil',
            'gold_imports': 'China Gold Imports'
        }

    def get_macro_data(self) -> Dict:
        """Récupérer les données macro-économiques actuelles"""
        try:
            macro_data = {}

            # Données simulées (en production, utiliser des APIs comme FRED, Quandl, etc.)
            macro_data['us_inflation'] = {
                'value': 3.1,
                'change': 0.2,
                'trend': 'stable',
                'impact_on_gold': 'positive'  # L'inflation soutient le prix de l'or
            }

            macro_data['fed_funds_rate'] = {
                'value': 5.25,
                'change': 0.25,
                'trend': 'rising',
                'impact_on_gold': 'negative'  # Taux élevés = dollar fort = or moins attractif
            }

            macro_data['usd_index'] = {
                'value': 104.5,
                'change': -0.3,
                'trend': 'weakening',
                'impact_on_gold': 'positive'  # Dollar faible = or plus attractif
            }

            macro_data['oil_price'] = {
                'value': 78.5,
                'change': 2.1,
                'trend': 'rising',
                'impact_on_gold': 'positive'  # Corrélation positive avec l'or
            }

            # Calculer un score macro composite
            macro_score = self._calculate_macro_score(macro_data)
            macro_data['composite_score'] = macro_score

            return macro_data

        except Exception as e:
            logger.error(f"❌ Erreur récupération données macro: {e}")
            return {}

    def _calculate_macro_score(self, macro_data: Dict) -> float:
        """Calculer un score composite basé sur tous les indicateurs macro"""
        try:
            score = 0
            weight_sum = 0

            # Poids des différents indicateurs
            weights = {
                'us_inflation': 0.3,    # Important pour l'or
                'fed_funds_rate': 0.25, # Très important
                'usd_index': 0.25,      # Très important
                'oil_price': 0.2        # Corrélation modérée
            }

            for indicator, data in macro_data.items():
                if indicator in weights and isinstance(data, dict):
                    weight = weights[indicator]
                    impact = data.get('impact_on_gold', 'neutral')

                    if impact == 'positive':
                        indicator_score = 1
                    elif impact == 'negative':
                        indicator_score = -1
                    else:
                        indicator_score = 0

                    # Moduler par la tendance
                    trend = data.get('trend', 'stable')
                    if trend == 'rising' and impact == 'positive':
                        indicator_score *= 1.2
                    elif trend == 'falling' and impact == 'negative':
                        indicator_score *= 1.2

                    score += indicator_score * weight
                    weight_sum += weight

            return score / weight_sum if weight_sum > 0 else 0

        except Exception as e:
            logger.error(f"❌ Erreur calcul score macro: {e}")
            return 0

    def get_gold_market_context(self) -> Dict:
        """Obtenir le contexte macro-économique pour le marché de l'or"""
        try:
            macro_data = self.get_macro_data()

            # Analyser le contexte global
            composite_score = macro_data.get('composite_score', 0)

            if composite_score > 0.5:
                market_context = 'very_bullish'
                description = 'Conditions macro très favorables pour l\'or'
            elif composite_score > 0.2:
                market_context = 'bullish'
                description = 'Conditions macro favorables pour l\'or'
            elif composite_score > -0.2:
                market_context = 'neutral'
                description = 'Conditions macro neutres pour l\'or'
            elif composite_score > -0.5:
                market_context = 'bearish'
                description = 'Conditions macro défavorables pour l\'or'
            else:
                market_context = 'very_bearish'
                description = 'Conditions macro très défavorables pour l\'or'

            return {
                'context': market_context,
                'description': description,
                'composite_score': composite_score,
                'key_drivers': self._identify_key_drivers(macro_data),
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"❌ Erreur analyse contexte or: {e}")
            return {}

    def _identify_key_drivers(self, macro_data: Dict) -> List[str]:
        """Identifier les principaux drivers macro"""
        drivers = []

        for indicator, data in macro_data.items():
            if isinstance(data, dict) and abs(data.get('change', 0)) > 0.1:
                impact = data.get('impact_on_gold', 'neutral')
                if impact != 'neutral':
                    drivers.append(f"{indicator}: {impact} impact ({data.get('change'):+.2f})")

        return drivers[:3]  # Top 3 drivers


class MarketIntelligence:
    """Intelligence de marché utilisant APIs de production ou simulation"""

    def __init__(self, config: Dict):
        self.config = config

        # Déterminer si utiliser les APIs de production
        use_production = config.get('market_intelligence', {}).get('use_production_apis', False)
        fallback_to_simulation = config.get('market_intelligence', {}).get('fallback_to_simulation', True)

        if use_production:
            try:
                self.production_api = ProductionMarketIntelligence(config)
                self.use_production = True
                logger.info("🎯 Mode production activé pour l'intelligence de marché")
            except Exception as e:
                if fallback_to_simulation:
                    logger.warning(f"⚠️ Erreur APIs production, fallback vers simulation: {e}")
                    self.use_production = False
                else:
                    raise e
        else:
            self.use_production = False
            logger.info("🎭 Mode simulation activé pour l'intelligence de marché")

    def get_market_analysis(self, symbol: str = 'GOLD') -> Dict:
        """Obtenir l'analyse de marché"""
        if self.use_production:
            return self.production_api.get_comprehensive_analysis(symbol)
        else:
            # Garder l'ancienne logique de simulation
            return self._get_simulated_analysis(symbol)

    def _get_simulated_analysis(self, symbol: str) -> Dict:
        """Analyse simulée (logique existante)"""
        # Ici vous pouvez garder votre logique de simulation existante
        # ou appeler les méthodes de simulation que vous aviez
        return {
            'final_recommendation': 'HOLD',
            'confidence_score': 0.5,
            'components': {
                'sentiment_analysis': {'sentiment': 'neutral', 'confidence': 0.0},
                'macro_analysis': {'composite_score': 0, 'recommendation': 'HOLD'}
            },
            'mode': 'simulation'
        }
    """Intelligence de marché utilisant APIs de production ou simulation"""

    def __init__(self, config):
        self.config = config

        # Déterminer si utiliser les APIs de production
        use_production = config.get('market_intelligence', {}).get('use_production_apis', False)
        fallback_to_simulation = config.get('market_intelligence', {}).get('fallback_to_simulation', True)

        if use_production:
            try:
                from core.production_apis import ProductionMarketIntelligence
                self.production_api = ProductionMarketIntelligence(config)
                self.use_production = True
                logger.info("🎯 Mode production activé pour l'intelligence de marché")
            except Exception as e:
                if fallback_to_simulation:
                    logger.warning(f"⚠️ Erreur APIs production, fallback vers simulation: {e}")
                    self.use_production = False
                    self._init_simulation_mode()
                else:
                    raise e
        else:
            self.use_production = False
            self._init_simulation_mode()
            logger.info("🎭 Mode simulation activé pour l'intelligence de marché")

    def _init_simulation_mode(self):
        """Initialiser le mode simulation"""
        self.web_intel = WebIntelligence(self.config)
        self.macro_intel = MacroDataIntegrator(self.config)

        # Cache des analyses
        self.analysis_cache = {}
        self.cache_duration = timedelta(minutes=30)

    def get_comprehensive_market_analysis(self, symbol: str = 'GOLD') -> Dict:
        """Analyse complète du marché"""
        if self.use_production:
            return self.production_api.get_comprehensive_analysis(symbol)
        else:
            return self._get_simulated_analysis(symbol)

    def _get_simulated_analysis(self, symbol: str) -> Dict:
        """Analyse simulée utilisant les classes existantes"""
        try:
            # Vérifier le cache
            cache_key = f"analysis_{symbol}"
            if cache_key in self.analysis_cache:
                cache_time = self.analysis_cache[cache_key].get('timestamp')
                if cache_time and (datetime.now() - datetime.fromisoformat(cache_time)).seconds < self.cache_duration.seconds:
                    return self.analysis_cache[cache_key]

            # Collecter toutes les données
            web_data = self.web_intel.get_market_news_summary(symbol)
            macro_data = self.macro_intel.get_gold_market_context()

            # Combiner les analyses
            combined_analysis = self._combine_simulated_analyses(web_data, macro_data)

            # Mettre en cache
            combined_analysis['timestamp'] = datetime.now().isoformat()
            self.analysis_cache[cache_key] = combined_analysis

            return combined_analysis

        except Exception as e:
            logger.error(f"❌ Erreur analyse simulée: {e}")
            return {
                'final_recommendation': 'HOLD',
                'confidence_score': 0.0,
                'error': str(e),
                'mode': 'simulation'
            }

    def _combine_simulated_analyses(self, web_data: Dict, macro_data: Dict) -> Dict:
        """Combiner les analyses web et macro en mode simulation"""
        try:
            # Scores de confiance
            web_confidence = web_data.get('sentiment', {}).get('confidence', 0)
            macro_score = macro_data.get('composite_score', 0)

            # Recommandation finale pondérée
            web_recommendation = web_data.get('recommendation', 'HOLD')
            macro_context = macro_data.get('context', 'neutral')

            # Convertir en scores numériques
            recommendation_scores = {
                'STRONG_BUY': 2, 'BUY': 1, 'HOLD': 0, 'SELL': -1, 'STRONG_SELL': -2
            }

            web_score = recommendation_scores.get(web_recommendation, 0)
            macro_score_numeric = macro_score * 2  # Normaliser

            # Score final pondéré (60% macro, 40% web)
            final_score = (macro_score_numeric * 0.6) + (web_score * 0.4)

            # Convertir en recommandation finale
            if final_score > 1.5:
                final_recommendation = 'STRONG_BUY'
            elif final_score > 0.5:
                final_recommendation = 'BUY'
            elif final_score > -0.5:
                final_recommendation = 'HOLD'
            elif final_score > -1.5:
                final_recommendation = 'SELL'
            else:
                final_recommendation = 'STRONG_SELL'

            return {
                'symbol': 'GOLD',
                'final_recommendation': final_recommendation,
                'confidence_score': min(abs(final_score), 1.0),
                'components': {
                    'web_analysis': web_data,
                    'macro_analysis': macro_data
                },
                'key_insights': macro_data.get('key_drivers', []) + [f"Web sentiment: {web_data.get('sentiment', {}).get('sentiment', 'neutral')}"],
                'mode': 'simulation'
            }

        except Exception as e:
            logger.error(f"❌ Erreur combinaison analyses simulées: {e}")
            return {
                'final_recommendation': 'HOLD',
                'confidence_score': 0.0,
                'error': str(e),
                'mode': 'simulation'
            }


# Test du module
if __name__ == "__main__":
    # Configuration de test
    config = {
        'web_search': {'enabled': True, 'max_results': 5},
        'macro_data': {'enabled': True},
        'market_intelligence': {
            'use_production_apis': False,  # Changer à True pour tester les vraies APIs
            'fallback_to_simulation': True
        },
        'apis': {
            'google_news_api_key': os.getenv('GOOGLE_NEWS_API_KEY'),
            'fred_api_key': os.getenv('FRED_API_KEY')
        }
    }

    print("🧪 Test du module MarketIntelligence...")

    # Test intelligence complète
    market_intel = MarketIntelligence(config)

    if market_intel.use_production:
        print("🎯 Mode production activé")
    else:
        print("🎭 Mode simulation activé")

    analysis = market_intel.get_comprehensive_market_analysis()
    print(f"✅ Analyse complète: {analysis.get('final_recommendation', 'N/A')}")
    print(f"   Confiance: {analysis.get('confidence_score', 0):.1%}")
    print(f"   Mode: {analysis.get('mode', 'unknown')}")

    if 'error' in analysis:
        print(f"   ⚠️ Erreur: {analysis['error']}")