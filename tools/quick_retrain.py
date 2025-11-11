#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de réentraînement rapide du modèle ML avec les nouvelles features
"""

import logging
import yaml
import sys
import os

# Ajouter le parent directory au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.mt5_connector import MT5Connector
from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def quick_retrain():
    """Réentraîner rapidement le modèle"""
    
    logger.info("🚀 RÉENTRAÎNEMENT RAPIDE DU MODÈLE")
    logger.info("=" * 50)
    
    # Charger config
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Connexion MT5
    logger.info("📊 Récupération des données...")
    mt5 = MT5Connector(config['mt5'])
    
    if not mt5.connect():
        logger.error("❌ Connexion MT5 impossible")
        return False
    
    # Récupérer plus de données historiques pour l'entraînement
    df = mt5.get_candles(timeframe="H1", count=2000)  # 2000 bougies = ~2-3 mois
    
    if df is None or len(df) < 1000:
        logger.error("❌ Pas assez de données historiques")
        return False
    
    logger.info(f"✅ {len(df)} bougies récupérées")
    
    # Calculer indicateurs
    logger.info("📈 Calcul des indicateurs...")
    indicators = TechnicalIndicators(config['indicators'])
    df_with_indicators = indicators.add_all_indicators(df)
    
    if df_with_indicators is None or len(df_with_indicators) < 500:
        logger.error("❌ Problème avec les indicateurs")
        return False
    
    logger.info(f"✅ {len(df_with_indicators)} lignes avec indicateurs")
    
    # Entraîner modèle
    logger.info("🤖 Entraînement du modèle...")
    model = AdvancedTradingMLModel(config['model'])
    
    accuracy = model.train(df_with_indicators, test_size=0.2)
    
    if accuracy is None:
        logger.error("❌ Échec entraînement")
        return False
    
    logger.info(f"✅ Modèle entraîné avec accuracy: {accuracy:.3f}")
    
    # Sauvegarder
    model.save_model()
    logger.info("💾 Modèle sauvegardé")
    
    # Test rapide
    logger.info("🧪 Test du modèle...")
    should_trade, direction, confidence = model.should_trade(df_with_indicators)
    logger.info(f"Test result: should_trade={should_trade}, direction={direction}, confidence={confidence:.2%}")
    
    return True

if __name__ == "__main__":
    success = quick_retrain()
    if success:
        logger.info("🎉 Réentraînement terminé avec succès!")
        logger.info("💡 Vous pouvez maintenant relancer le bot")
    else:
        logger.error("❌ Échec du réentraînement")