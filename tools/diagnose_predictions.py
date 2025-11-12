"""
Script de diagnostic pour analyser pourquoi aucun trade n'est exécuté
"""

import pandas as pd
import numpy as np
import logging
import sys
import os
from pathlib import Path

# Ajouter le parent directory au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.advanced_ml_model import AdvancedTradingMLModel
from core.technical_indicators import TechnicalIndicators
import yaml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def diagnose_predictions():
    """Diagnostiquer les prédictions du modèle"""

    # Charger config
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # Charger données
    csv_path = 'data/gold_history_latest.csv'
    if not os.path.exists(csv_path):
        logger.error(f"Fichier non trouvé: {csv_path}")
        return

    df = pd.read_csv(csv_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp').reset_index(drop=True)

    logger.info(f"📊 Données chargées: {len(df)} bougies")

    # Indicateurs
    indicators = TechnicalIndicators(config['indicators'])
    df = indicators.add_all_indicators(df)

    if df is None:
        return

    # Modèle
    ml_model = AdvancedTradingMLModel(config['model'])
    accuracy = ml_model.train(df)

    if accuracy is None:
        return

    # Préparer features
    X, y = ml_model.prepare_features(df)

    if X is None:
        return

    # Prédictions
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    predictions = ml_model.model.predict(X_scaled)
    probas = ml_model.model.predict_proba(X_scaled)

    # Analyser
    logger.info("\n" + "="*70)
    logger.info("🔍 ANALYSE DES PRÉDICTIONS")
    logger.info("="*70)

    logger.info(f"Total prédictions: {len(predictions)}")
    logger.info(f"Classe 0 (BAISSE): {np.sum(predictions == 0)}")
    logger.info(f"Classe 1 (HAUSSE): {np.sum(predictions == 1)}")

    # Confiance
    confidences = np.max(probas, axis=1)
    logger.info(f"Confiance moyenne: {np.mean(confidences):.3f}")
    logger.info(f"Confiance min: {np.min(confidences):.3f}")
    logger.info(f"Confiance max: {np.max(confidences):.3f}")

    # Distribution
    thresholds = [0.5, 0.6, 0.7, 0.8, 0.9]
    for thresh in thresholds:
        count = np.sum(confidences >= thresh)
        logger.info(f"Confiance >= {thresh}: {count} ({count/len(confidences)*100:.1f}%)")

    # Vérifier config
    min_conf = config['model'].get('min_confidence', 0.65)
    logger.info(f"\nMin confidence dans config: {min_conf}")

    # Trades potentiels
    high_conf_signals = confidences >= min_conf
    potential_trades = np.sum(high_conf_signals)
    logger.info(f"Signaux avec confiance >= {min_conf}: {potential_trades}")

    if potential_trades == 0:
        logger.warning("❌ Aucun signal avec la confiance minimale requise!")

        # Montrer les plus hautes confiances
        top_indices = np.argsort(confidences)[-10:]
        logger.info("\nTop 10 confiances:")
        for i, idx in enumerate(reversed(top_indices)):
            logger.info(f"{i+1}. Confiance: {confidences[idx]:.3f}, Prédiction: {predictions[idx]}, Proba: {probas[idx]}")

    # Analyser les features
    logger.info(f"\nFeatures shape: {X.shape}")
    logger.info(f"Features manquants: {np.isnan(X).sum()}")
    logger.info(f"Features infinis: {np.isinf(X).sum()}")

if __name__ == "__main__":
    diagnose_predictions()