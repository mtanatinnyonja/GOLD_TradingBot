"""
Module de détection et analyse des news économiques pour le trading GOLD
Extension avec historique et analyse d'impact
"""

import requests
import json
from datetime import datetime, timedelta
import pytz
import logging
import time
from typing import List, Dict, Optional, Tuple
import os
import pandas as pd
from collections import defaultdict

logger = logging.getLogger(__name__)


class NewsImpactAnalyzer:
    """Analyseur d'impact des news sur le marché"""

    def __init__(self, news_history_file='data/news_history.json'):
        self.news_history_file = news_history_file
        self.impact_patterns = defaultdict(list)  # title -> list of impacts
        self.load_news_history()

    def load_news_history(self):
        """Charger l'historique des news depuis le fichier"""
        try:
            if os.path.exists(self.news_history_file):
                with open(self.news_history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.impact_patterns = defaultdict(list, data.get('impact_patterns', {}))
                    logger.info(f"📚 {len(self.impact_patterns)} patterns de news chargés")
            else:
                logger.info("ℹ️ Aucun historique de news trouvé, création nouvelle base")
        except Exception as e:
            logger.warning(f"⚠️ Erreur chargement historique news: {e}")

    def save_news_history(self):
        """Sauvegarder l'historique des news"""
        try:
            os.makedirs('data', exist_ok=True)
            data = {
                'impact_patterns': dict(self.impact_patterns),
                'last_updated': datetime.now().isoformat(),
                'total_patterns': len(self.impact_patterns)
            }
            with open(self.news_history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str, ensure_ascii=False)
            logger.debug("💾 Historique news sauvegardé")
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde historique news: {e}")

    def record_news_impact(self, news_title: str, impact_data: Dict):
        """Enregistrer l'impact d'une news sur le marché"""
        try:
            impact_entry = {
                'timestamp': datetime.now().isoformat(),
                'title': news_title,
                'impact': impact_data
            }
            self.impact_patterns[news_title].append(impact_entry)

            # Garder seulement les 50 derniers impacts par type de news
            if len(self.impact_patterns[news_title]) > 50:
                self.impact_patterns[news_title] = self.impact_patterns[news_title][-50:]

            self.save_news_history()
            logger.info(f"📝 Impact enregistré pour: {news_title}")
        except Exception as e:
            logger.error(f"❌ Erreur enregistrement impact: {e}")

    def predict_news_impact(self, news_title: str) -> Dict:
        """Prédire l'impact d'une news basé sur l'historique"""
        if news_title not in self.impact_patterns:
            return {'confidence': 0.0, 'avg_impact': 0.0, 'direction': 'unknown'}

        impacts = self.impact_patterns[news_title]
        if not impacts:
            return {'confidence': 0.0, 'avg_impact': 0.0, 'direction': 'unknown'}

        # Analyser les impacts passés
        impact_values = []
        directions = []

        for impact in impacts:
            impact_data = impact.get('impact', {})
            price_change = impact_data.get('price_change_pct', 0)
            direction = impact_data.get('direction', 'neutral')

            impact_values.append(abs(price_change))
            directions.append(direction)

        avg_impact = sum(impact_values) / len(impact_values) if impact_values else 0
        confidence = min(len(impacts) / 10.0, 1.0)  # Plus on a d'exemples, plus on est confiant

        # Direction majoritaire
        from collections import Counter
        direction_counts = Counter(directions)
        main_direction = direction_counts.most_common(1)[0][0] if direction_counts else 'neutral'

        return {
            'confidence': confidence,
            'avg_impact': avg_impact,
            'direction': main_direction,
            'sample_size': len(impacts)
        }


class EconomicNewsDetector:
    """Détecteur de news économiques en temps réel avec historique"""

    def __init__(self, config):
        """
        Initialisation du détecteur de news

        Args:
            config: Configuration des news
        """
        self.config = config
        self.api_key = config.get('forex_factory_api_key', '')

        # Événements qui impactent fortement le GOLD
        self.high_impact_events = [
            'Non-Farm Payrolls', 'NFP', 'Employment',
            'Federal Funds Rate', 'Interest Rate', 'FOMC',
            'CPI', 'Consumer Price Index', 'Inflation',
            'GDP', 'Gross Domestic Product',
            'Unemployment', 'Jobless Claims',
            'Fed Chair', 'Powell Speech', 'Yellen Speech',
            'Retail Sales', 'Core CPI',
            'PPI', 'Producer Price Index',
            'ISM Manufacturing', 'PMI'
        ]

        # Cache des news
        self.news_cache = []
        self.last_update = None
        self.last_api_call = None  # Pour éviter spam API
        self.min_api_interval = 300  # 5 minutes minimum entre appels

        # NOUVEAU: Analyseur d'impact des news
        self.impact_analyzer = NewsImpactAnalyzer()
        
    def fetch_economic_calendar(self) -> List[Dict]:
        """
        Récupérer le calendrier économique avec protection anti-spam
        
        Returns:
            Liste des événements économiques
        """
        try:
            # Vérifier si on peut faire un appel API
            now = datetime.now()
            if self.last_api_call is not None:
                time_since_last = (now - self.last_api_call).total_seconds()
                if time_since_last < self.min_api_interval:
                    logger.debug(f"⏳ API limitée, utilisation cache (dernier appel: {time_since_last:.0f}s)")
                    return self.news_cache
            
            # API ForexFactory (gratuite)
            url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
            
            logger.debug(f"🔍 Appel API calendrier économique...")
            response = requests.get(url, timeout=10)
            self.last_api_call = now
            
            if response.status_code == 200:
                data = response.json()
                self.news_cache = data  # Mettre en cache
                logger.info(f"✅ Calendrier économique récupéré : {len(data)} événements")
                return data
                
            elif response.status_code == 429:
                logger.warning(f"⚠️ API limitée (429) - utilisation cache pour 10min")
                # Augmenter temporairement l'intervalle
                self.min_api_interval = 600  # 10 minutes
                return self.news_cache
                
            else:
                logger.warning(f"⚠️ Erreur API calendrier : {response.status_code}")
                return self.news_cache  # Utiliser cache en cas d'erreur
                
        except Exception as e:
            logger.error(f"❌ Erreur récupération calendrier : {e}")
            return self.news_cache  # Utiliser cache en cas d'erreur
    
    def parse_event(self, event: Dict) -> Optional[Dict]:
        """
        Parser un événement économique
        
        Args:
            event: Événement brut de l'API
            
        Returns:
            Événement formaté ou None
        """
        try:
            # Extraire les infos importantes
            title = event.get('title', '')
            impact = event.get('impact', '')
            country = event.get('country', '')
            date_str = event.get('date', '')
            
            # Ignorer les événements faible impact
            if impact not in ['High', 'Medium']:
                return None
            
            # Parser la date
            try:
                event_time = datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%S%z')
            except:
                try:
                    event_time = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                    event_time = pytz.UTC.localize(event_time)
                except:
                    return None
            
            # Vérifier si l'événement concerne les USA (principal impact sur GOLD)
            if country not in ['USD', 'US', 'USA']:
                impact = 'Low'  # Réduire l'importance
            
            # Vérifier si c'est un événement haute importance
            is_high_impact = any(keyword in title for keyword in self.high_impact_events)
            
            return {
                'title': title,
                'impact': 'High' if is_high_impact else impact,
                'country': country,
                'time': event_time,
                'forecast': event.get('forecast', ''),
                'previous': event.get('previous', '')
            }
            
        except Exception as e:
            logger.debug(f"Erreur parsing event : {e}")
            return None
    
    def update_news_cache(self) -> bool:
        """
        Mettre à jour le cache des news
        
        Returns:
            True si mis à jour avec succès
        """
        # Vérifier si mise à jour nécessaire (toutes les heures)
        if self.last_update:
            time_diff = datetime.now(pytz.UTC) - self.last_update
            if time_diff < timedelta(hours=1):
                return True  # Cache encore valide
        
        logger.info("🔄 Mise à jour du calendrier économique...")
        
        # Récupérer les événements
        raw_events = self.fetch_economic_calendar()
        
        # Parser les événements
        parsed_events = []
        for event in raw_events:
            parsed = self.parse_event(event)
            if parsed:
                parsed_events.append(parsed)
        
        # Trier par date
        parsed_events.sort(key=lambda x: x['time'])
        
        # Mettre à jour le cache
        self.news_cache = parsed_events
        self.last_update = datetime.now(pytz.UTC)
        
        logger.info(f"✅ Cache mis à jour : {len(parsed_events)} événements importants")
        
        return True
    
    def get_upcoming_news(self, hours_ahead: int = 24) -> List[Dict]:
        """
        Récupérer les prochaines news importantes
        
        Args:
            hours_ahead: Nombre d'heures à regarder en avance
            
        Returns:
            Liste des événements à venir
        """
        # Mettre à jour le cache si nécessaire
        self.update_news_cache()
        
        now = datetime.now(pytz.UTC)
        future_time = now + timedelta(hours=hours_ahead)
        
        upcoming = [
            event for event in self.news_cache
            if now <= event['time'] <= future_time
        ]
        
        return upcoming
    
    def is_news_time(self, minutes_before: int = 15, minutes_after: int = 30) -> tuple:
        """
        Vérifier si on est proche d'une news importante
        
        Args:
            minutes_before: Minutes avant la news
            minutes_after: Minutes après la news
            
        Returns:
            (is_news_time, event_info, time_to_event)
        """
        # Mettre à jour le cache
        self.update_news_cache()
        
        now = datetime.now(pytz.UTC)
        
        for event in self.news_cache:
            time_diff = (event['time'] - now).total_seconds() / 60  # En minutes
            
            # Vérifier si on est dans la fenêtre de news
            if -minutes_after <= time_diff <= minutes_before:
                return True, event, time_diff
        
        return False, None, None
    
    def should_stop_trading(self) -> tuple:
        """
        Déterminer si on doit arrêter de trader à cause d'une news
        
        Returns:
            (should_stop, reason, event)
        """
        is_news, event, time_to_event = self.is_news_time(
            minutes_before=self.config.get('stop_before_news_min', 15),
            minutes_after=self.config.get('stop_after_news_min', 30)
        )
        
        if is_news:
            if event['impact'] == 'High':
                if time_to_event > 0:
                    reason = f"⚠️ News HAUTE importance dans {int(time_to_event)} min : {event['title']}"
                else:
                    reason = f"⚠️ News HAUTE importance en cours : {event['title']}"
                return True, reason, event
            elif event['impact'] == 'Medium':
                reason = f"⚠️ News moyenne importance : {event['title']}"
                return False, reason, event  # On peut trader mais avec précaution
        
        return False, None, None
    
    def can_trade_news(self, event: Dict) -> bool:
        """
        Déterminer si on peut trader pendant cette news
        
        Args:
            event: Événement économique
            
        Returns:
            True si on peut trader
        """
        if not self.config.get('enable_news_trading', False):
            return False
        
        # Uniquement les news haute importance
        if event['impact'] != 'High':
            return False
        
        # Uniquement les news USA
        if event['country'] not in ['USD', 'US', 'USA']:
            return False
        
        # Liste blanche d'événements tradables
        tradable_events = ['NFP', 'Non-Farm Payrolls', 'CPI', 'Interest Rate']
        
        return any(keyword in event['title'] for keyword in tradable_events)
    
    def get_news_trade_direction(self, event: Dict, actual: float, forecast: float) -> Optional[str]:
        """
        Déterminer la direction du trade basé sur la news
        
        Args:
            event: Événement économique
            actual: Valeur réelle
            forecast: Valeur prévue
            
        Returns:
            "BUY" ou "SELL" ou None
        """
        if actual is None or forecast is None:
            return None
        
        # Logique pour le GOLD
        # Si données US meilleures que prévu → USD fort → GOLD baisse → SELL
        # Si données US pires que prévu → USD faible → GOLD monte → BUY
        
        difference = actual - forecast
        
        # Événements positifs pour USD (négatifs pour GOLD)
        positive_for_usd = [
            'NFP', 'Employment', 'GDP', 'Retail Sales', 
            'ISM Manufacturing', 'Consumer Confidence'
        ]
        
        # Événements négatifs pour USD (positifs pour GOLD)
        negative_for_usd = [
            'Unemployment', 'Inflation', 'CPI', 'PPI'
        ]
        
        is_positive_event = any(keyword in event['title'] for keyword in positive_for_usd)
        is_negative_event = any(keyword in event['title'] for keyword in negative_for_usd)
        
        if is_positive_event:
            # Mieux que prévu → USD monte → GOLD baisse
            if difference > 0:
                return "SELL"
            else:
                return "BUY"
        elif is_negative_event:
            # Inflation plus haute que prévu → GOLD monte
            if difference > 0:
                return "BUY"
            else:
                return "SELL"
        
        return None
    
    def print_upcoming_news(self, hours: int = 8):
        """Afficher les prochaines news importantes"""
        upcoming = self.get_upcoming_news(hours_ahead=hours)
        
        if not upcoming:
            logger.info("📰 Aucune news importante dans les prochaines heures")
            return
        
        logger.info(f"\n{'='*60}")
        logger.info(f"📰 PROCHAINES NEWS IMPORTANTES ({hours}h)")
        logger.info(f"{'='*60}")
        
        for event in upcoming:
            time_str = event['time'].strftime('%H:%M %Z')
            impact_emoji = "🔴" if event['impact'] == 'High' else "🟡"
            
            logger.info(f"{impact_emoji} {time_str} | {event['country']} | {event['title']}")
            if event.get('forecast'):
                logger.info(f"   Prévision: {event['forecast']} | Précédent: {event.get('previous', 'N/A')}")
        
        logger.info(f"{'='*60}\n")
    
    def get_news_summary(self) -> Dict:
        """
        Obtenir un résumé des news
        
        Returns:
            Dictionnaire avec statistiques
        """
        self.update_news_cache()
        
        now = datetime.now(pytz.UTC)
        next_24h = now + timedelta(hours=24)
        
        upcoming = [e for e in self.news_cache if now <= e['time'] <= next_24h]
        high_impact = [e for e in upcoming if e['impact'] == 'High']
        
        next_high_impact = high_impact[0] if high_impact else None
        
        return {
            'total_upcoming': len(upcoming),
            'high_impact_count': len(high_impact),
            'next_high_impact': next_high_impact,
            'should_avoid_trading': len([e for e in high_impact if (e['time'] - now).total_seconds() < 1800]) > 0
        }
    
    def analyze_news_impact(self, news_event: Dict, current_price: float, post_news_price: float) -> Dict:
        """Analyser l'impact d'une news sur le prix"""
        try:
            price_change = ((post_news_price - current_price) / current_price) * 100
            direction = 'bullish' if price_change > 0.1 else 'bearish' if price_change < -0.1 else 'neutral'
            impact_magnitude = abs(price_change)

            impact_data = {
                'price_change_pct': price_change,
                'direction': direction,
                'magnitude': impact_magnitude,
                'pre_news_price': current_price,
                'post_news_price': post_news_price,
                'timestamp': datetime.now().isoformat(),
                'news_title': news_event.get('title', ''),
                'impact': 'high' if impact_magnitude > 0.5 else 'medium' if impact_magnitude > 0.2 else 'low'
            }

            # Enregistrer dans l'historique
            self.impact_analyzer.record_news_impact(news_event.get('title', ''), impact_data)

            return impact_data
        except Exception as e:
            logger.error(f"❌ Erreur analyse impact news: {e}")
            return {}

    def get_news_trading_signal(self, news_event: Dict) -> Tuple[bool, str, float]:
        """Générer un signal de trading basé sur l'historique des news"""
        try:
            title = news_event.get('title', '')
            prediction = self.impact_analyzer.predict_news_impact(title)

            if prediction['confidence'] > 0.6:  # Confiance suffisante
                if prediction['direction'] == 'bullish':
                    return True, "CALL", prediction['confidence']
                elif prediction['direction'] == 'bearish':
                    return True, "PUT", prediction['confidence']

            return False, "HOLD", prediction['confidence']
        except Exception as e:
            logger.error(f"❌ Erreur génération signal news: {e}")
            return False, "HOLD", 0.0


# Test du module
if __name__ == "__main__":
    import yaml
    
    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Configuration de test
    test_config = {
        'stop_before_news_min': 15,
        'stop_after_news_min': 30,
        'enable_news_trading': False
    }
    
    # Créer le détecteur
    detector = EconomicNewsDetector(test_config)
    
    # Afficher les prochaines news
    detector.print_upcoming_news(hours=24)
    
    # Vérifier si on doit arrêter de trader
    should_stop, reason, event = detector.should_stop_trading()
    
    if should_stop:
        print(f"\n⚠️ ARRÊT DU TRADING : {reason}")
    else:
        print(f"\n✅ Pas de news importante, trading autorisé")
    
    # Résumé
    summary = detector.get_news_summary()
    print(f"\n📊 Résumé :")
    print(f"   News dans les 24h : {summary['total_upcoming']}")
    print(f"   News haute importance : {summary['high_impact_count']}")
    
    if summary['next_high_impact']:
        next_event = summary['next_high_impact']
        print(f"   Prochaine news importante : {next_event['title']} à {next_event['time'].strftime('%H:%M')}")
