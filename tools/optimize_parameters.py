"""
Outil d'optimisation des paramètres pour améliorer les performances du bot
"""

import pandas as pd
import numpy as np
import logging
import sys
import os
from pathlib import Path
from itertools import product
import yaml

# Ajouter le parent directory au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.advanced_ml_model import AdvancedTradingMLModel
from core.technical_indicators import TechnicalIndicators
from tools.backtester_advanced import AdvancedBacktester

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ParameterOptimizer:
    """Optimiseur de paramètres pour le trading bot"""

    def __init__(self, config_file='config.yaml'):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])

    def optimize_confidence_threshold(self, df, confidence_range=None):
        """
        Optimiser le seuil de confiance

        Args:
            df: DataFrame avec données
            confidence_range: Liste des seuils à tester
        """
        if confidence_range is None:
            confidence_range = [0.01, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]

        logger.info("\n" + "="*70)
        logger.info("🎯 OPTIMISATION DU SEUIL DE CONFIANCE")
        logger.info("="*70)

        results = []

        for conf in confidence_range:
            logger.info(f"\nTest seuil: {conf}")

            # Modifier config temporairement
            original_conf = self.ml_model.config['min_confidence']
            self.ml_model.config['min_confidence'] = conf

            # Backtester
            backtester = AdvancedBacktester(self.config['strategy'], self.ml_model, self.indicators)
            result = backtester.backtest_strategy(df)

            # Restaurer
            self.ml_model.config['min_confidence'] = original_conf

            if result:
                results.append({
                    'confidence': conf,
                    'roi': result['roi'],
                    'win_rate': result['win_rate'],
                    'profit_factor': result['profit_factor'],
                    'total_trades': result['total_trades']
                })

                logger.info(f"  ROI: {result['roi']:+.2f}%, Win Rate: {result['win_rate']:.1%}, Trades: {result['total_trades']}")
            else:
                logger.info(f"  ❌ Aucun résultat")

        # Meilleur résultat
        if results:
            best = max(results, key=lambda x: x['roi'])
            logger.info(f"\n✅ Meilleur seuil: {best['confidence']} (ROI: {best['roi']:+.2f}%)")
            return best

        return None

    def optimize_model_params(self, df, param_grid=None):
        """
        Optimiser les paramètres du modèle

        Args:
            df: DataFrame avec données
            param_grid: Grille de paramètres à tester
        """
        if param_grid is None:
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [10, 20, None],
                'min_samples_split': [2, 5, 10]
            }

        logger.info("\n" + "="*70)
        logger.info("🔧 OPTIMISATION DES PARAMÈTRES DU MODÈLE")
        logger.info("="*70)

        # Préparer features une fois
        X, y = self.ml_model.prepare_features(df)
        if X is None:
            return None

        from sklearn.model_selection import cross_val_score
        from sklearn.ensemble import RandomForestClassifier

        results = []

        # Générer combinaisons
        keys = param_grid.keys()
        values = param_grid.values()
        combinations = list(product(*values))

        for combo in combinations:
            params = dict(zip(keys, combo))
            logger.info(f"Test params: {params}")

            # Entraîner modèle
            model = RandomForestClassifier(random_state=42, **params)
            scores = cross_val_score(model, X, y, cv=3, scoring='accuracy')

            mean_score = np.mean(scores)
            results.append({
                'params': params,
                'accuracy': mean_score
            })

            logger.info(f"  Accuracy CV: {mean_score:.3f}")

        # Meilleur
        if results:
            best = max(results, key=lambda x: x['accuracy'])
            logger.info(f"\n✅ Meilleurs params: {best['params']} (Accuracy: {best['accuracy']:.3f})")
            return best

        return None

    def optimize_strategy_params(self, df, param_ranges=None):
        """
        Optimiser les paramètres de stratégie (TP/SL)

        Args:
            df: DataFrame avec données
            param_ranges: Plages de paramètres
        """
        if param_ranges is None:
            param_ranges = {
                'stop_loss_pips': [20, 30, 50, 75],
                'take_profit_pips': [30, 50, 100, 150],
                'risk_per_trade_percent': [0.5, 1.0, 1.5, 2.0]
            }

        logger.info("\n" + "="*70)
        logger.info("📈 OPTIMISATION DES PARAMÈTRES DE STRATÉGIE")
        logger.info("="*70)

        results = []

        # Générer combinaisons
        keys = param_ranges.keys()
        values = param_ranges.values()
        combinations = list(product(*values))

        for combo in combinations:
            params = dict(zip(keys, combo))
            logger.info(f"Test stratégie: {params}")

            # Modifier config temporairement
            original_config = self.config['strategy'].copy()
            self.config['strategy'].update(params)

            # Backtester
            backtester = AdvancedBacktester(self.config['strategy'], self.ml_model, self.indicators)
            result = backtester.backtest_strategy(df)

            # Restaurer
            self.config['strategy'] = original_config

            if result and result['total_trades'] > 0:
                results.append({
                    'params': params,
                    'roi': result['roi'],
                    'win_rate': result['win_rate'],
                    'profit_factor': result['profit_factor'],
                    'total_trades': result['total_trades']
                })

                logger.info(f"  ROI: {result['roi']:+.2f}%, Win Rate: {result['win_rate']:.1%}, Trades: {result['total_trades']}")
            else:
                logger.info(f"  ❌ Aucun trade")

        # Meilleur
        if results:
            best = max(results, key=lambda x: x['roi'])
            logger.info(f"\n✅ Meilleure stratégie: {best['params']} (ROI: {best['roi']:+.2f}%)")
            return best

        return None

def main():
    """Fonction principale"""
    optimizer = ParameterOptimizer()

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
    df = optimizer.indicators.add_all_indicators(df)
    if df is None:
        return

    # Entraîner modèle
    accuracy = optimizer.ml_model.train(df)
    if accuracy is None:
        return

    # Optimisations
    logger.info("\n🚀 DÉBUT OPTIMISATION")

    # 1. Seuil de confiance
    best_conf = optimizer.optimize_confidence_threshold(df)

    # 2. Paramètres modèle (commenté car long)
    # best_model = optimizer.optimize_model_params(df)

    # 3. Paramètres stratégie
    best_strategy = optimizer.optimize_strategy_params(df)

    # Résumé
    logger.info("\n" + "="*70)
    logger.info("📊 RÉSULTATS OPTIMISATION")
    logger.info("="*70)

    if best_conf:
        logger.info(f"🔹 Meilleur seuil confiance: {best_conf['confidence']} (ROI: {best_conf['roi']:+.2f}%)")

    if best_strategy:
        logger.info(f"🔹 Meilleure stratégie: {best_strategy['params']} (ROI: {best_strategy['roi']:+.2f}%)")

    logger.info("\n💡 RECOMMANDATIONS")
    logger.info("- Mettre à jour config.yaml avec les meilleurs paramètres")
    logger.info("- Relancer l'entraînement avec TRAIN_ML.bat")

if __name__ == "__main__":
    main()