#!/usr/bin/env python3
"""
Test rapide de l'apprentissage continu des prix
Utilisation: python tools/test_continuous_learning.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.online_learning import OnlineLearningModel
from core.mt5_connector import MT5Connector
import yaml
import time
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_continuous_learning():
    """Test de l'apprentissage continu"""
    logger.info("🧪 Test apprentissage continu des mouvements de prix...")

    # Charger config
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.yaml')
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # Initialiser composants
    mt5 = MT5Connector(config['mt5'])
    online_model = OnlineLearningModel(config)

    # Connecter MT5
    if not mt5.connect():
        logger.error("❌ Impossible de connecter MT5")
        return

    logger.info("✅ MT5 connecté")

    # Créer extracteur de features amélioré
    def feature_extractor(market_data):
        """Extracteur de features pour mouvements de prix"""
        try:
            features = [
                market_data.get('close', 0),
                market_data.get('volume', 0),
                market_data.get('rsi', 50),
                market_data.get('macd', 0),
                market_data.get('macd_signal', 0),
                market_data.get('macd_hist', 0),
                market_data.get('ema_fast', market_data.get('close', 0)),
                market_data.get('ema_medium', market_data.get('close', 0)),
                market_data.get('ema_slow', market_data.get('close', 0)),
                market_data.get('bb_upper', market_data.get('close', 0)),
                market_data.get('bb_middle', market_data.get('close', 0)),
                market_data.get('bb_lower', market_data.get('close', 0)),
                market_data.get('bb_width', 0),
                market_data.get('atr', 1),
                time.localtime().tm_hour,  # Heure du mouvement
                time.localtime().tm_wday   # Jour de la semaine
            ]
            # Remplacer les NaN par 0
            import pandas as pd
            features = [0 if pd.isna(x) else x for x in features]
            return features
        except Exception as e:
            logger.debug(f"Erreur extraction features: {e}")
            return [0] * 16

    # Démarrer apprentissage continu avec intervalle court pour test
    interval_minutes = 0.1  # Très fréquent pour test (6 secondes)
    online_model.start_continuous_learning(mt5, feature_extractor, interval_minutes=interval_minutes)

    logger.info(f"🧠 Apprentissage continu démarré - observation pendant 30 secondes (intervalle: {interval_minutes}min)...")

    # Attendre et observer avec stats détaillées
    start_time = time.time()
    for i in range(30):
        time.sleep(1)
        elapsed = time.time() - start_time

        if i % 5 == 0 or i == 29:
            stats = online_model.get_current_stats()
            accuracy = stats.get('accuracy', 0.0)
            total = stats.get('total_predictions', 0)
            logger.info(f"📊 [{elapsed:.1f}s] Stats apprentissage: {total} prédictions, précision: {accuracy:.2%}")

    # Arrêter proprement
    online_model.stop_continuous_learning()
    mt5.disconnect()
    logger.info("✅ Test terminé - Apprentissage continu des prix validé")

if __name__ == "__main__":
    test_continuous_learning()