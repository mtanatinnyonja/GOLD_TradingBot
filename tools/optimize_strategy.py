"""
Optimiseur automatique des paramètres de la stratégie
Grid search pour trouver les meilleurs paramètres
"""

import yaml
import logging
import itertools
import sys
import os
from pathlib import Path
import pandas as pd

# Ajouter le parent directory au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel
from tools.backtester_advanced import AdvancedBacktester, WalkForwardValidator

logger = logging.getLogger(__name__)


class StrategyOptimizer:
    """Optimiseur de paramètres de stratégie"""

    def __init__(self, config_file='config.yaml'):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])

        # Paramètres à optimiser
        self.param_grid = {
            'risk_per_trade_percent': [1.0, 1.5, 2.0, 2.5, 3.0],
            'take_profit_pips': [40, 50, 60, 80],
            'stop_loss_pips': [20, 25, 30, 40],
            'min_confidence': [0.55, 0.60, 0.65, 0.70],
        }

        self.results = []

    def optimize(self, df, n_combinations=None):
        """
        Optimiser la stratégie

        Args:
            df: DataFrame avec indicateurs
            n_combinations: Limiter le nombre de combinaisons (None = toutes)

        Returns:
            Meilleurs paramètres
        """
        logger.info("\n" + "="*70)
        logger.info("🔧 OPTIMISATION DE STRATÉGIE")
        logger.info("="*70 + "\n")

        # Entraîner le modèle d'abord
        logger.info("🤖 Entraînement du modèle ML...\n")
        X, y = self.ml_model.prepare_features(df)
        if X is not None and y is not None:
            self.ml_model.train(X, y, test_size=0.2)
        else:
            logger.error("❌ Impossible de préparer les features")
            return None

        # Générer toutes les combinaisons
        combinations = self._generate_combinations()

        if n_combinations:
            combinations = combinations[:n_combinations]

        logger.info(f"🎯 {len(combinations)} combinaisons à tester\n")

        # Tester chaque combinaison
        for i, params in enumerate(combinations):
            logger.info(f"[{i+1}/{len(combinations)}] Test params: {params}")

            # Mettre à jour la config
            self._apply_params(params)

            # Backtester
            backtester = AdvancedBacktester(self.config['strategy'], self.ml_model, self.indicators)
            result = backtester.backtest_strategy(df)

            if result:
                result['params'] = params
                self.results.append(result)
                logger.info(f"   ROI: {result['roi']:+.2f}% | WR: {result['win_rate']:.1%} | PF: {result['profit_factor']:.2f}\n")
            else:
                logger.warning("   ❌ Erreur backtest\n")

        # Trouver les meilleurs
        if self.results:
            return self._find_best_params()

        return None

    def _generate_combinations(self):
        """Générer les combinaisons de paramètres"""
        keys = self.param_grid.keys()
        values = self.param_grid.values()

        combinations = []
        for combo in itertools.product(*values):
            param_dict = dict(zip(keys, combo))
            combinations.append(param_dict)

        return combinations

    def _apply_params(self, params):
        """Appliquer les paramètres à la config"""
        for key, value in params.items():
            if key in self.config['strategy']:
                self.config['strategy'][key] = value

    def _find_best_params(self):
        """Trouver les meilleurs paramètres"""
        # Trier par ROI
        results_sorted = sorted(self.results, key=lambda x: x['roi'], reverse=True)

        logger.info("\n" + "="*70)
        logger.info("🏆 TOP 10 MEILLEURS PARAMÈTRES")
        logger.info("="*70 + "\n")

        for i, result in enumerate(results_sorted[:10]):
            logger.info(f"{i+1}. {result['params']}")
            logger.info(f"   ROI: {result['roi']:+.2f}% | WR: {result['win_rate']:.1%} | PF: {result['profit_factor']:.2f}")
            logger.info(f"   Trades: {result['total_trades']} | Profit: {result['total_profit']:+.2f} USD\n")

        best = results_sorted[0]
        logger.info("="*70)
        logger.info(f"✅ MEILLEURS PARAMÈTRES : {best['params']}")
        logger.info("="*70 + "\n")

        return best


class BenchmarkSuite:
    """Suite de benchmarks pour tester la stratégie"""

    def __init__(self, config_file='config.yaml'):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])

    def run_benchmarks(self, df):
        """Exécuter les benchmarks"""
        logger.info("\n" + "="*70)
        logger.info("📊 SUITE DE BENCHMARKS")
        logger.info("="*70 + "\n")

        # Benchmark 1: Backtest simple
        logger.info("1️⃣  BACKTEST SIMPLE")
        logger.info("-"*70)
        backtester = AdvancedBacktester(self.config['strategy'], self.ml_model, self.indicators)
        result1 = backtester.backtest_strategy(df)

        # Benchmark 2: Walk-Forward validation
        logger.info("\n2️⃣  WALK-FORWARD VALIDATION")
        logger.info("-"*70)
        validator = WalkForwardValidator(self.config['strategy'], self.ml_model, self.indicators)
        result2 = validator.validate(df)

        # Benchmark 3: Stress test (volatilité élevée)
        logger.info("\n3️⃣  STRESS TEST (Volatilité élevée)")
        logger.info("-"*70)
        df_volatility = self._create_high_volatility_scenario(df)
        result3 = backtester.backtest_strategy(df_volatility)

        # Benchmark 4: Sideways market
        logger.info("\n4️⃣  SIDEWAYS MARKET (Range-bound)")
        logger.info("-"*70)
        df_sideways = self._create_sideways_scenario(df)
        result4 = backtester.backtest_strategy(df_sideways)

        # Résumé
        self._print_benchmark_summary(result1, result2, result3, result4)

        return {
            'simple_backtest': result1,
            'walk_forward': result2,
            'stress_test': result3,
            'sideways_market': result4
        }

    def _create_high_volatility_scenario(self, df):
        """Créer un scénario de volatilité élevée"""
        df_vol = df.copy()
        df_vol['high'] = df_vol['high'] * 1.3
        df_vol['low'] = df_vol['low'] * 0.7
        return df_vol

    def _create_sideways_scenario(self, df):
        """Créer un scénario sideways (range-bound)"""
        df_sideways = df.copy()
        df_sideways['close'] = df_sideways['close'].rolling(5).mean()
        df_sideways['high'] = df_sideways['high'].rolling(5).mean()
        df_sideways['low'] = df_sideways['low'].rolling(5).mean()
        return df_sideways

    def _print_benchmark_summary(self, result1, result2, result3, result4):
        """Afficher le résumé des benchmarks"""
        logger.info("\n" + "="*70)
        logger.info("📊 RÉSUMÉ DES BENCHMARKS")
        logger.info("="*70 + "\n")

        results = {
            'Simple Backtest': result1,
            'Walk-Forward': result2,
            'Stress Test': result3,
            'Sideways Market': result4
        }

        for name, result in results.items():
            if result:
                logger.info(f"{name}:")
                logger.info(f"  ROI: {result.get('roi', 'N/A'):+.2f}%")
                logger.info(f"  Win Rate: {result.get('win_rate', 0):.1%}")
                logger.info(f"  Profit Factor: {result.get('profit_factor', 0):.2f}")
                logger.info(f"  Profit: {result.get('total_profit', 0):+.2f} USD")
            else:
                logger.info(f"{name}: N/A")
            logger.info("")


def main():
    """Fonction principale"""
    import sys

    logger.info("\n" + "="*70)
    logger.info("🚀 OUTIL D'OPTIMISATION DE STRATÉGIE")
    logger.info("="*70 + "\n")

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python optimize_strategy.py <csv_file> [--optimize|--benchmark]")
        print("\nExemple:")
        print("  python optimize_strategy.py data/gold.csv --optimize")
        print("  python optimize_strategy.py data/gold.csv --benchmark")
        return

    csv_file = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "--benchmark"

    # Charger les données
    logger.info(f"📂 Chargement : {csv_file}")
    df = pd.read_csv(csv_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp').reset_index(drop=True)

    logger.info(f"✅ {len(df)} bougies chargées\n")

    # Ajouter les indicateurs
    logger.info("🔧 Calcul des indicateurs...")
    indicators = TechnicalIndicators(None)
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    indicators = TechnicalIndicators(config['indicators'])
    df = indicators.add_all_indicators(df)
    logger.info("✅ Indicateurs calculés\n")

    if mode == "--optimize":
        # Optimisation
        optimizer = StrategyOptimizer()
        best = optimizer.optimize(df, n_combinations=10)

        if best:
            logger.info("\n💡 Appliquez les meilleurs paramètres dans config.yaml")

    else:  # benchmark
        # Benchmarks
        benchmark = BenchmarkSuite()
        benchmark.run_benchmarks(df)

        logger.info("\n💡 Utilisez --optimize pour trouver les meilleurs paramètres")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    main()
