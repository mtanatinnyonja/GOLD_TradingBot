"""
Module d'analyse des échecs de trading pour apprentissage automatique
Permet au bot d'apprendre de ses erreurs et d'améliorer ses performances
"""

import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class TradingFailureAnalyzer:
    """Analyseur des échecs de trading pour apprentissage"""
    
    def __init__(self, config):
        """
        Initialisation de l'analyseur d'échecs
        
        Args:
            config: Configuration du bot
        """
        self.config = config
        self.failure_log_file = "logs/trading_failures.json"
        self.analysis_file = "logs/failure_analysis.json"
        self.learning_file = "models/failure_patterns.json"
        
        # Types d'échecs trackés
        self.failure_types = {
            'ORDER_REJECTED': 'Ordre rejeté par le broker',
            'INSUFFICIENT_MARGIN': 'Marge insuffisante',
            'MARKET_CLOSED': 'Marché fermé',
            'INVALID_PRICE': 'Prix invalide',
            'CONNECTION_LOST': 'Perte de connexion',
            'SLIPPAGE_HIGH': 'Slippage trop élevé',
            'NEWS_IMPACT': 'Impact news non prévu',
            'ML_OVERCONFIDENT': 'ML trop confiant sur signal faible',
            'VOLATILITY_SPIKE': 'Pic de volatilité imprévu',
            'SPREAD_TOO_WIDE': 'Spread trop large'
        }
        
        # Patterns appris
        self.learned_patterns = self._load_learned_patterns()
        
        logger.info("🔍 Analyseur d'échecs initialisé")
    
    def log_trading_failure(self, failure_data: Dict):
        """
        Logger un échec de trading
        
        Args:
            failure_data: Données de l'échec
        """
        try:
            # Structure de l'échec
            failure_entry = {
                'timestamp': datetime.now().isoformat(),
                'failure_type': failure_data.get('type', 'UNKNOWN'),
                'error_message': failure_data.get('message', ''),
                'error_code': failure_data.get('code', None),
                'market_conditions': {
                    'price': failure_data.get('price', None),
                    'spread': failure_data.get('spread', None),
                    'volatility': failure_data.get('volatility', None),
                    'time_of_day': datetime.now().hour,
                    'day_of_week': datetime.now().weekday()
                },
                'ml_signals': {
                    'confidence': failure_data.get('ml_confidence', None),
                    'direction': failure_data.get('direction', None),
                    'signal_strength': failure_data.get('signal_strength', None)
                },
                'trading_context': {
                    'lot_size': failure_data.get('lot_size', None),
                    'tp_pips': failure_data.get('tp_pips', None),
                    'sl_pips': failure_data.get('sl_pips', None),
                    'account_balance': failure_data.get('balance', None),
                    'trades_today': failure_data.get('trades_today', 0)
                },
                'technical_indicators': failure_data.get('indicators', {}),
                'news_context': failure_data.get('news', {})
            }
            
            # Sauvegarder l'échec
            self._append_to_log(failure_entry)
            
            # Analyser immédiatement le pattern
            self._analyze_failure_pattern(failure_entry)
            
            logger.warning(f"🔥 Échec enregistré: {failure_entry['failure_type']} - {failure_entry['error_message'][:50]}")
            
        except Exception as e:
            logger.error(f"❌ Erreur logging échec: {e}")
    
    def _append_to_log(self, failure_entry: Dict):
        """Ajouter un échec au log"""
        try:
            # Charger log existant
            failures = []
            if os.path.exists(self.failure_log_file):
                with open(self.failure_log_file, 'r', encoding='utf-8') as f:
                    failures = json.load(f)
            
            # Ajouter nouvel échec
            failures.append(failure_entry)
            
            # Garder seulement les 1000 derniers échecs
            if len(failures) > 1000:
                failures = failures[-1000:]
            
            # Sauvegarder
            os.makedirs(os.path.dirname(self.failure_log_file), exist_ok=True)
            with open(self.failure_log_file, 'w', encoding='utf-8') as f:
                json.dump(failures, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde échec: {e}")
    
    def _analyze_failure_pattern(self, failure_entry: Dict):
        """Analyser un pattern d'échec pour apprentissage"""
        try:
            failure_type = failure_entry['failure_type']
            
            # Identifier des patterns
            patterns = []
            
            # Pattern 1: Échecs récurrents à certaines heures
            hour = failure_entry['market_conditions']['time_of_day']
            if self._is_problematic_hour(hour, failure_type):
                patterns.append({
                    'type': 'TIME_PATTERN',
                    'rule': f"Éviter {failure_type} entre {hour}h et {hour+1}h",
                    'confidence': 0.7
                })
            
            # Pattern 2: Échecs avec volatilité élevée
            volatility = failure_entry['market_conditions'].get('volatility')
            if volatility and volatility > self._get_volatility_threshold():
                patterns.append({
                    'type': 'VOLATILITY_PATTERN',
                    'rule': f"Éviter trading si ATR > {volatility:.2f}",
                    'confidence': 0.8
                })
            
            # Pattern 3: ML over-confiant
            ml_conf = failure_entry['ml_signals'].get('confidence')
            if ml_conf and failure_type == 'ORDER_REJECTED':
                if ml_conf > 0.85:  # ML très confiant mais échec
                    patterns.append({
                        'type': 'ML_OVERCONFIDENCE',
                        'rule': f"Réduire confiance ML si > 0.85 pendant volatilité",
                        'confidence': 0.6
                    })
            
            # Pattern 4: Spread trop large
            spread = failure_entry['market_conditions'].get('spread')
            if spread and spread > 20:  # Spread > 20 pips
                patterns.append({
                    'type': 'SPREAD_PATTERN',
                    'rule': f"Éviter trading si spread > 20 pips",
                    'confidence': 0.9
                })
            
            # Sauvegarder patterns appris
            if patterns:
                self._save_learned_patterns(patterns)
                logger.info(f"🧠 {len(patterns)} nouveaux patterns appris de l'échec")
                
        except Exception as e:
            logger.error(f"❌ Erreur analyse pattern: {e}")
    
    def _is_problematic_hour(self, hour: int, failure_type: str) -> bool:
        """Vérifier si une heure est problématique"""
        try:
            # Charger historique des échecs
            if not os.path.exists(self.failure_log_file):
                return False
            
            with open(self.failure_log_file, 'r', encoding='utf-8') as f:
                failures = json.load(f)
            
            # Compter échecs cette heure
            hour_failures = [f for f in failures 
                           if f['market_conditions']['time_of_day'] == hour
                           and f['failure_type'] == failure_type]
            
            # Si > 3 échecs dans cette heure, c'est problématique
            return len(hour_failures) > 3
            
        except:
            return False
    
    def _get_volatility_threshold(self) -> float:
        """Calculer seuil de volatilité problématique"""
        # Valeur par défaut basée sur GOLD
        return 15.0  # ATR en points GOLD
    
    def _save_learned_patterns(self, new_patterns: List[Dict]):
        """Sauvegarder les patterns appris"""
        try:
            # Charger patterns existants
            existing_patterns = self.learned_patterns.copy()
            
            # Ajouter nouveaux patterns
            for pattern in new_patterns:
                pattern_key = f"{pattern['type']}_{hash(pattern['rule'])}"
                existing_patterns[pattern_key] = {
                    'pattern': pattern,
                    'created_at': datetime.now().isoformat(),
                    'usage_count': 0,
                    'success_rate': 0.0
                }
            
            # Sauvegarder
            os.makedirs(os.path.dirname(self.learning_file), exist_ok=True)
            with open(self.learning_file, 'w', encoding='utf-8') as f:
                json.dump(existing_patterns, f, indent=2, ensure_ascii=False)
            
            self.learned_patterns = existing_patterns
            
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde patterns: {e}")
    
    def _load_learned_patterns(self) -> Dict:
        """Charger les patterns appris"""
        try:
            if os.path.exists(self.learning_file):
                with open(self.learning_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except:
            return {}
    
    def should_avoid_trading(self, trading_context: Dict) -> tuple:
        """
        Vérifier si le trading doit être évité basé sur les patterns appris
        
        Args:
            trading_context: Context actuel du trading
            
        Returns:
            (should_avoid: bool, reason: str)
        """
        try:
            current_hour = datetime.now().hour
            volatility = trading_context.get('volatility', 0)
            spread = trading_context.get('spread', 0)
            ml_confidence = trading_context.get('ml_confidence', 0)
            
            # Vérifier chaque pattern appris
            for pattern_key, pattern_data in self.learned_patterns.items():
                pattern = pattern_data['pattern']
                
                # Pattern temporel
                if pattern['type'] == 'TIME_PATTERN':
                    if f"{current_hour}h" in pattern['rule']:
                        return True, f"Pattern appris: {pattern['rule']}"
                
                # Pattern volatilité
                elif pattern['type'] == 'VOLATILITY_PATTERN':
                    if volatility > self._get_volatility_threshold():
                        return True, f"Pattern appris: {pattern['rule']}"
                
                # Pattern spread
                elif pattern['type'] == 'SPREAD_PATTERN':
                    if spread > 20:
                        return True, f"Pattern appris: {pattern['rule']}"
                
                # Pattern ML over-confiance
                elif pattern['type'] == 'ML_OVERCONFIDENCE':
                    if ml_confidence > 0.85 and volatility > 10:
                        return True, f"Pattern appris: {pattern['rule']}"
            
            return False, "Aucun pattern d'échec détecté"
            
        except Exception as e:
            logger.error(f"❌ Erreur vérification patterns: {e}")
            return False, "Erreur analyse patterns"
    
    def generate_failure_report(self) -> Dict:
        """Générer un rapport d'analyse des échecs"""
        try:
            if not os.path.exists(self.failure_log_file):
                return {'message': 'Aucun échec enregistré'}
            
            with open(self.failure_log_file, 'r', encoding='utf-8') as f:
                failures = json.load(f)
            
            if not failures:
                return {'message': 'Aucun échec enregistré'}
            
            # Analyser les échecs
            df = pd.DataFrame(failures)
            
            report = {
                'total_failures': len(failures),
                'failure_types': df['failure_type'].value_counts().to_dict(),
                'most_problematic_hours': [],
                'common_patterns': [],
                'learned_patterns_count': len(self.learned_patterns),
                'recommendations': []
            }
            
            # Heures problématiques
            if 'market_conditions' in df.columns:
                hour_failures = pd.DataFrame(df['market_conditions'].tolist())['time_of_day'].value_counts()
                report['most_problematic_hours'] = hour_failures.head(3).to_dict()
            
            # Recommandations basées sur l'analyse
            if 'ORDER_REJECTED' in report['failure_types']:
                report['recommendations'].append("Vérifier les conditions de marché avant ordre")
            
            if 'SPREAD_TOO_WIDE' in report['failure_types']:
                report['recommendations'].append("Ajouter vérification du spread")
            
            return report
            
        except Exception as e:
            logger.error(f"❌ Erreur génération rapport: {e}")
            return {'error': str(e)}


if __name__ == "__main__":
    # Test du module
    logging.basicConfig(level=logging.INFO)
    
    print("🔍 Test analyseur d'échecs")
    
    config = {}
    analyzer = TradingFailureAnalyzer(config)
    
    # Simuler un échec
    test_failure = {
        'type': 'ORDER_REJECTED',
        'message': 'Insufficient funds',
        'price': 4085.50,
        'spread': 15,
        'volatility': 12.5,
        'ml_confidence': 0.75,
        'direction': 'BUY'
    }
    
    analyzer.log_trading_failure(test_failure)
    print("✅ Échec test enregistré")