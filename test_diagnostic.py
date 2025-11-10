#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de diagnostic pour identifier les problèmes du bot
"""

import yaml
import sys
import logging
import pandas as pd

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_mt5_connection():
    """Test connexion MT5"""
    logger.info("=== TEST CONNEXION MT5 ===")
    try:
        from mt5_connector import MT5Connector
        
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        mt5 = MT5Connector(config['mt5'])
        
        if mt5.connect():
            logger.info("✅ Connexion MT5 réussie")
            
            # Test récupération de données
            df = mt5.get_candles(timeframe="H1", count=200)
            if df is not None:
                logger.info(f"✅ {len(df)} bougies récupérées")
                logger.info(f"Colonnes: {list(df.columns)}")
                logger.info(f"Période: {df['timestamp'].min()} à {df['timestamp'].max()}")
                return df
            else:
                logger.error("❌ Pas de données récupérées")
                return None
        else:
            logger.error("❌ Connexion MT5 échouée")
            return None
            
    except Exception as e:
        logger.error(f"❌ Erreur MT5: {e}")
        return None

def test_technical_indicators(df):
    """Test indicateurs techniques"""
    if df is None:
        return None
        
    logger.info("\n=== TEST INDICATEURS TECHNIQUES ===")
    try:
        from technical_indicators import TechnicalIndicators
        
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        indicators = TechnicalIndicators(config['indicators'])
        
        logger.info(f"DataFrame entrée: {len(df)} lignes")
        df_with_indicators = indicators.add_all_indicators(df)
        
        if df_with_indicators is not None:
            logger.info(f"✅ Indicateurs calculés: {len(df_with_indicators)} lignes")
            logger.info(f"Colonnes: {len(df_with_indicators.columns)} features")
            return df_with_indicators
        else:
            logger.error("❌ Échec calcul indicateurs")
            return None
            
    except Exception as e:
        logger.error(f"❌ Erreur indicateurs: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_ml_model(df_with_indicators):
    """Test modèle ML"""
    if df_with_indicators is None:
        return None
        
    logger.info("\n=== TEST MODELE ML ===")
    try:
        from advanced_ml_model import AdvancedTradingMLModel
        
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        ml_model = AdvancedTradingMLModel(config['model'])
        
        if ml_model.load_model():
            logger.info("✅ Modèle ML chargé")
            
            # Test prédiction
            should_trade, direction, confidence = ml_model.should_trade(df_with_indicators)
            logger.info(f"Résultat: should_trade={should_trade}, direction={direction}, confidence={confidence:.2%}")
            
            return True
        else:
            logger.error("❌ Échec chargement modèle ML")
            return False
            
    except Exception as e:
        logger.error(f"❌ Erreur modèle ML: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Test complet"""
    logger.info("🔍 DIAGNOSTIC COMPLET DU BOT")
    logger.info("=" * 50)
    
    # Test 1: MT5
    df = test_mt5_connection()
    if df is None:
        logger.error("❌ Arrêt - pas de données MT5")
        return
    
    # Test 2: Indicateurs
    df_with_indicators = test_technical_indicators(df)
    if df_with_indicators is None:
        logger.error("❌ Arrêt - pas d'indicateurs")
        return
    
    # Test 3: ML
    ml_ok = test_ml_model(df_with_indicators)
    if not ml_ok:
        logger.error("❌ Problème modèle ML")
    
    logger.info("\n" + "=" * 50)
    logger.info("✅ Diagnostic terminé")

if __name__ == "__main__":
    main()