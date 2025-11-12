"""
SCRIPT MASTER - Pipeline complet de création d'un bot rentable
Import CSV → Entraînement ML avancé → Backtesting → Optimisation → Trading Live
"""

import logging
import sys
import os
from pathlib import Path
import pandas as pd
from datetime import datetime

# Ajouter le parent directory au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Imports locaux
from tools.train_from_csv import TrainingPipeline, create_sample_csv
from core.advanced_ml_model import AdvancedTradingMLModel
from tools.backtester_advanced import AdvancedBacktester, WalkForwardValidator
from tools.optimize_strategy import StrategyOptimizer, BenchmarkSuite
import yaml
from core.technical_indicators import TechnicalIndicators

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MasterTrainingPipeline:
    """Pipeline MASTER complet"""

    def __init__(self, config_file='config.yaml'):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])
        self.csv_importer = TrainingPipeline(config_file)

    def run_full_pipeline(self, csv_path):
        """
        Exécuter le pipeline complet

        Args:
            csv_path: Chemin du fichier CSV

        Returns:
            Succès ou non
        """
        logger.info("\n" + "="*80)
        logger.info("🚀 PIPELINE MASTER - BOT TRADING RENTABLE")
        logger.info("="*80 + "\n")

        # Étape 1 : Import et validation
        logger.info("📊 ÉTAPE 1/5 : IMPORT ET VALIDATION DES DONNÉES")
        logger.info("-"*80)
        df = self._import_data(csv_path)
        if df is None:
            return False

        # Étape 2 : Indicateurs et entraînement
        logger.info("\n🔧 ÉTAPE 2/5 : CALCUL DES INDICATEURS ET ENTRAÎNEMENT ML")
        logger.info("-"*80)
        df = self.indicators.add_all_indicators(df)
        if df is None:
            return False

        accuracy = self.ml_model.train(df)
        if accuracy is None:
            return False

        # Étape 3 : Backtesting simple
        logger.info("\n📈 ÉTAPE 3/5 : BACKTESTING SIMPLE")
        logger.info("-"*80)
        backtester = AdvancedBacktester(self.config['strategy'], self.ml_model, self.indicators)
        result_simple = backtester.backtest_strategy(df)

        if result_simple is None:
            logger.warning("⚠️  Backtesting simple échoué, passage à l'étape 4")
        else:
            if result_simple['roi'] < 5.0:
                logger.warning(f"⚠️  ROI faible: {result_simple['roi']:.2f}%")

        # Étape 4 : Walk-Forward validation
        logger.info("\n🔄 ÉTAPE 4/5 : VALIDATION WALK-FORWARD")
        logger.info("-"*80)
        validator = WalkForwardValidator(self.config['strategy'], self.ml_model, self.indicators)
        result_wf = validator.validate(df)

        # Étape 5 : Optimization et benchmarks
        logger.info("\n⚙️  ÉTAPE 5/5 : OPTIMISATION ET BENCHMARKS")
        logger.info("-"*80)
        optimizer = StrategyOptimizer()
        best_params = optimizer.optimize(df, n_combinations=5)

        if best_params:
            logger.info(f"\n✅ Meilleurs paramètres trouvés :")
            for key, value in best_params['params'].items():
                logger.info(f"   {key}: {value}")

        # Rapport final
        self._print_final_report(result_simple, result_wf, best_params)

        return True

    def _import_data(self, csv_path):
        """Importer et valider les données"""
        if not os.path.exists(csv_path):
            logger.error(f"❌ Fichier non trouvé : {csv_path}")
            return None

        logger.info(f"📂 Import : {csv_path}")

        df = pd.read_csv(csv_path)

        # Validation basique
        required_cols = ['timestamp', 'open', 'high', 'low', 'close']
        missing = [c for c in required_cols if c not in df.columns]

        if missing:
            logger.error(f"❌ Colonnes manquantes : {missing}")
            return None

        # Conversion types
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        for col in ['open', 'high', 'low', 'close']:
            df[col] = pd.to_numeric(df[col])

        if 'volume' not in df.columns:
            df['volume'] = 1.0

        df = df.sort_values('timestamp').reset_index(drop=True)

        logger.info(f"✅ {len(df)} bougies chargées")
        logger.info(f"   Date: {df['timestamp'].min()} → {df['timestamp'].max()}")

        return df

    def _print_final_report(self, result_simple, result_wf, best_params):
        """Afficher le rapport final"""
        logger.info("\n" + "="*80)
        logger.info("📊 RAPPORT FINAL - ANALYSE COMPLÈTE")
        logger.info("="*80 + "\n")

        logger.info("1️⃣  BACKTEST SIMPLE")
        if result_simple:
            logger.info(f"   ROI: {result_simple['roi']:+.2f}%")
            logger.info(f"   Win Rate: {result_simple['win_rate']:.1%}")
            logger.info(f"   Profit Factor: {result_simple['profit_factor']:.2f}")
            logger.info(f"   Trades: {result_simple['total_trades']}")
        else:
            logger.info("   ❌ N/A")

        logger.info("\n2️⃣  WALK-FORWARD VALIDATION")
        if result_wf:
            logger.info(f"   Fenêtres: {result_wf.get('num_windows', 0)}")
            logger.info(f"   ROI moyen: {result_wf.get('avg_roi', 0):+.2f}%")
            logger.info(f"   Win Rate moyen: {result_wf.get('avg_win_rate', 0):.1%}")
            logger.info(f"   Profit Factor moyen: {result_wf.get('avg_profit_factor', 0):.2f}")
        else:
            logger.info("   ❌ N/A")

        logger.info("\n3️⃣  OPTIMISATION")
        if best_params:
            logger.info(f"   ✅ Meilleurs paramètres trouvés")
            logger.info(f"   ROI optimal: {best_params.get('roi', 0):+.2f}%")
            logger.info(f"   Win Rate optimal: {best_params.get('win_rate', 0):.1%}")
        else:
            logger.info("   ⚠️  N/A")

        logger.info("\n" + "="*80)
        logger.info("💾 Modèles sauvegardés dans 'models/'")
        logger.info("🎯 Prêt pour le trading live !")
        logger.info("="*80 + "\n")

        # Recommandations
        logger.info("📋 RECOMMANDATIONS")
        logger.info("-"*80)

        if result_simple and result_simple['roi'] > 5.0:
            logger.info("✅ ROI satisfaisant en backtest")
        elif result_simple:
            logger.info("⚠️  ROI faible, considérez l'ajustement des paramètres")

        if result_wf and result_wf.get('avg_roi', 0) > 3.0:
            logger.info("✅ Stratégie robuste (Walk-Forward valide)")
        elif result_wf:
            logger.info("⚠️  Robustesse limitée, test supplémentaire recommandé")

        logger.info("\n💡 PROCHAINES ÉTAPES")
        logger.info("-"*80)
        logger.info("1. Vérifier les paramètres optimisés dans le rapport")
        logger.info("2. Appliquer les meilleurs paramètres dans config.yaml")
        logger.info("3. Lancer le bot: python gold_trading_bot.py")
        logger.info("4. Utiliser le mode DEMO pour valider avant le trading réel")
        logger.info("-"*80 + "\n")


def print_menu():
    """Afficher le menu principal"""
    print("\n" + "="*80)
    print("🚀 BOT TRADING GOLD - SYSTÈME AUTONOME ET RENTABLE")
    print("="*80 + "\n")
    print("Options:")
    print("  1. Créer données d'exemple")
    print("  2. Entraîner depuis CSV")
    print("  3. Pipeline complet (Recommandé)")
    print("  4. Quitter")
    print("\nChoisir une option (1-4): ", end="")


def main():
    """Fonction principale"""
    if len(sys.argv) > 1:
        # Mode ligne de commande
        mode = sys.argv[1]
        csv_file = sys.argv[2] if len(sys.argv) > 2 else "data/gold.csv"
        
        # Convertir chemin relatif en absolu par rapport à la racine du projet
        if not os.path.isabs(csv_file):
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            csv_file = os.path.join(project_root, csv_file)
        
        if mode == "--create-sample":
            create_sample_csv()
        elif mode == "--train":
            pipeline = TrainingPipeline()
            pipeline.train_from_csv(csv_file)
        elif mode == "--full":
            master = MasterTrainingPipeline()
            master.run_full_pipeline(csv_file)
        else:
            print(f"Mode inconnu: {mode}")
    else:
        # Mode interactif
        while True:
            print_menu()

            choice = input().strip()

            if choice == "1":
                logger.info("\n📝 Création de données d'exemple...")
                csv_path = create_sample_csv()
                logger.info(f"✅ Fichier créé : {csv_path}\n")

            elif choice == "2":
                csv_file = input("\nChemin du fichier CSV: ").strip()
                
                # Convertir chemin relatif en absolu
                if not os.path.isabs(csv_file):
                    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    csv_file = os.path.join(project_root, csv_file)

                if os.path.exists(csv_file):
                    pipeline = TrainingPipeline()
                    pipeline.train_from_csv(csv_file)
                else:
                    logger.error(f"❌ Fichier non trouvé: {csv_file}")

            elif choice == "3":
                csv_file = input("\nChemin du fichier CSV: ").strip()
                
                # Convertir chemin relatif en absolu
                if not os.path.isabs(csv_file):
                    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    csv_file = os.path.join(project_root, csv_file)

                if os.path.exists(csv_file):
                    master = MasterTrainingPipeline()
                    if master.run_full_pipeline(csv_file):
                        logger.info("\n✅ Pipeline réussi !")
                    else:
                        logger.error("\n❌ Pipeline échoué")
                else:
                    logger.error(f"❌ Fichier non trouvé: {csv_file}")

            elif choice == "4":
                print("\n👋 Au revoir !\n")
                break

            else:
                print("❌ Option invalide\n")


if __name__ == "__main__":
    main()
