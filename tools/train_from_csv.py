"""
Script d'entraînement du modèle ML depuis fichiers CSV
Supporte : Import, validation, feature engineering, entraînement et backtesting
"""

import pandas as pd
import numpy as np
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

# Ajouter le parent directory au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel
import yaml

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CSVDataImporter:
    """Importer et valider les données CSV"""

    def __init__(self, config):
        self.config = config
        self.required_columns = ['timestamp', 'open', 'high', 'low', 'close']
        self.optional_columns = ['volume', 'tick_volume']

    def import_csv(self, filepath, timeframe='H1'):
        """
        Importer les données depuis un CSV

        Args:
            filepath: Chemin du fichier CSV
            timeframe: Timeframe des données (H1, M5, D1, etc.)

        Returns:
            DataFrame validé ou None
        """
        try:
            if not os.path.exists(filepath):
                logger.error(f"❌ Fichier non trouvé : {filepath}")
                return None

            logger.info(f"📂 Lecture du fichier : {filepath}")

            # Lire le CSV
            df = pd.read_csv(filepath)

            logger.info(f"✅ Fichier chargé : {len(df)} lignes")

            # Validation
            if not self._validate_data(df):
                return None

            # Nettoyage
            logger.info(f"   Avant nettoyage : {len(df)} lignes")
            df = self._clean_data(df)
            logger.info(f"   Après nettoyage : {len(df)} lignes")

            logger.info(f"✅ Données validées et nettoyées : {len(df)} lignes")

            return df

        except Exception as e:
            logger.error(f"❌ Erreur import CSV : {e}")
            return None

    def _validate_data(self, df):
        """Valider le format des données"""
        # Vérifier les colonnes requises
        missing_cols = [col for col in self.required_columns if col not in df.columns]

        if missing_cols:
            logger.error(f"❌ Colonnes manquantes : {missing_cols}")
            logger.info(f"   Colonnes détectées : {list(df.columns)}")
            return False

        # Vérifier qu'il y a assez de données
        if len(df) < 100:
            logger.error(f"❌ Pas assez de données : {len(df)} < 100")
            return False

        # Vérifier les types (sauf timestamp)
        numeric_cols = ['open', 'high', 'low', 'close']
        for col in numeric_cols:
            try:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            except:
                logger.error(f"❌ Colonne {col} non numérique")
                return False

        # Vérifier la timestamp (sans modifier le DataFrame original)
        try:
            pd.to_datetime(df['timestamp'])  # Juste valider, ne pas assigner
        except:
            logger.error("❌ Colonne 'timestamp' invalide")
            return False

        # Vérifier les valeurs OHLC
        if (df['high'] < df['low']).any():
            logger.error("❌ Valeurs OHLC invalides (high < low)")
            return False

        if ((df['open'] < df['low']) | (df['open'] > df['high'])).any():
            logger.error("❌ Valeurs OHLC invalides (open hors high/low)")
            return False

        logger.info("✅ Validation réussie")
        return True

    def _clean_data(self, df):
        """Nettoyer les données"""
        df = df.copy()

        # Convertir timestamp en datetime AVANT de supprimer les doublons
        df['timestamp'] = pd.to_datetime(df['timestamp'])

        # Supprimer les doublons (maintenant que timestamp est converti)
        df = df.drop_duplicates(subset=['timestamp'], keep='first')

        # Trier par timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)

        # Ajouter le volume s'il manque
        if 'volume' not in df.columns:
            if 'tick_volume' in df.columns:
                df['volume'] = df['tick_volume']
            else:
                df['volume'] = 1.0

        # Remplir les NaN (méthode moderne)
        df = df.ffill().bfill()

        # Supprimer les lignes restantes avec NaN dans les colonnes critiques
        critical_cols = ['open', 'high', 'low', 'close']
        df = df.dropna(subset=critical_cols)

        logger.info(f"🧹 Doublons supprimés, données triées et complétées : {len(df)} lignes")

        return df


class TrainingPipeline:
    """Pipeline d'entraînement complet"""

    def __init__(self, config_file='config.yaml'):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.importer = CSVDataImporter(self.config)
        self.indicators = TechnicalIndicators(self.config['indicators'])
        self.ml_model = AdvancedTradingMLModel(self.config['model'])

    def train_from_csv(self, csv_filepath, test_size=0.2):
        """
        Pipeline complet : import → features → entraînement

        Args:
            csv_filepath: Chemin du CSV
            test_size: Proportion test/train

        Returns:
            Accuracy du modèle
        """
        logger.info("\n" + "="*70)
        logger.info("🚀 PIPELINE D'ENTRAÎNEMENT - IMPORT CSV")
        logger.info("="*70 + "\n")

        # Étape 1 : Import et validation
        logger.info("📊 Étape 1/4 : Import et validation des données")
        df = self.importer.import_csv(csv_filepath)
        if df is None:
            return None

        # Étape 2 : Indicateurs techniques
        logger.info("\n🔧 Étape 2/4 : Calcul des indicateurs techniques")
        df_indicators = self.indicators.add_all_indicators(df)
        if df_indicators is None:
            logger.error("❌ Erreur calcul indicateurs")
            return None

        logger.info(f"✅ {len(df_indicators.columns)} colonnes (OHLC + indicateurs)")

        # Étape 3 : Entraînement du modèle
        logger.info("\n🤖 Étape 3/4 : Entraînement du modèle ML")
        accuracy = self.ml_model.train(df_indicators, test_size=test_size)

        if accuracy is None:
            logger.error("❌ Erreur entraînement")
            return None

        logger.info(f"✅ Modèle entraîné : {accuracy:.2%}")

        # Étape 4 : Backtesting
        logger.info("\n📈 Étape 4/4 : Backtesting du modèle")
        self._backtest_model(df_indicators)

        logger.info("\n" + "="*70)
        logger.info("✅ PIPELINE TERMINÉ AVEC SUCCÈS")
        logger.info("="*70 + "\n")

        return accuracy

    def _backtest_model(self, df):
        """Backtester le modèle"""
        try:
            logger.info("🎯 Backtesting sur les données d'entraînement...")

            # Préparer les features
            X, y = self.ml_model.prepare_features(df)
            if X is None:
                return

            # Prédictions sur toutes les données
            X_scaled = self.ml_model.scaler.transform(X)
            predictions = self.ml_model.model.predict(X_scaled)

            # Calculer les métriques
            if len(predictions) > 0:
                win_rate = np.sum(predictions == y) / len(y) * 100
                logger.info(f"   Taux de réussite : {win_rate:.1f}%")

                # Profit/perte estimé
                winning_trades = np.sum((predictions == 1) & (y == 1)) + np.sum((predictions == 0) & (y == 0))
                losing_trades = len(predictions) - winning_trades

                logger.info(f"   Gagnants : {winning_trades} | Perdants : {losing_trades}")

        except Exception as e:
            logger.warning(f"⚠️ Erreur backtesting : {e}")


def create_sample_csv(output_path='data/sample_gold.csv', num_candles=1000):
    """
    Créer un fichier CSV d'exemple pour test

    Args:
        output_path: Chemin de sortie
        num_candles: Nombre de bougies
    """
    logger.info(f"📝 Création de données d'exemple : {output_path}")

    # Créer le répertoire s'il n'existe pas
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Générer une série de prix réaliste
    dates = pd.date_range(end=datetime.now(), periods=num_candles, freq='H')

    # Mouvement brownien géométrique pour un prix réaliste
    returns = np.random.normal(0.0001, 0.005, num_candles)
    prices = 2330 * np.exp(np.cumsum(returns))

    df = pd.DataFrame({
        'timestamp': dates,
        'open': prices,
        'high': prices * (1 + np.abs(np.random.normal(0, 0.003, num_candles))),
        'low': prices * (1 - np.abs(np.random.normal(0, 0.003, num_candles))),
        'close': prices * (1 + np.random.normal(0, 0.002, num_candles)),
        'volume': np.random.randint(1000, 10000, num_candles)
    })

    # Assurer que high >= low
    df['high'] = df[['high', 'low', 'open', 'close']].max(axis=1)
    df['low'] = df[['high', 'low', 'open', 'close']].min(axis=1)

    df.to_csv(output_path, index=False)
    logger.info(f"✅ Fichier créé : {output_path}")

    return output_path


def main():
    """Fonction principale"""
    import sys
    import argparse

    parser = argparse.ArgumentParser(description='Train models from CSV with optional chunking')
    parser.add_argument('csv', nargs='?', help='Path to CSV file or --create-sample')
    parser.add_argument('--create-sample', action='store_true', help='Create a sample CSV and exit')
    parser.add_argument('--chunks', type=int, default=0, help='Split the CSV into N chronological chunks and train one model per chunk')
    parser.add_argument('--auto-chunk-threshold', type=int, default=50000, help='If CSV rows exceed this, automatically enable chunking into 5 parts')
    parser.add_argument('--chunk-size-days', type=int, default=0, help='Alternate: chunk by approximate days per chunk (overrides --chunks if set)')
    args = parser.parse_args()

    if args.create_sample:
        csv_path = create_sample_csv()
        logger.info(f"✅ Fichier d'exemple créé : {csv_path}\n")
        logger.info("Relancez avec : python train_from_csv.py " + csv_path)
        return

    if not args.csv:
        parser.print_help()
        return

    csv_filepath = args.csv

    # Créer le pipeline
    pipeline = TrainingPipeline()

    # Import CSV once to decide on chunking
    df = pipeline.importer.import_csv(csv_filepath)
    if df is None:
        logger.error("❌ Impossible de charger le CSV")
        return

    n = len(df)
    chunks = args.chunks
    if args.chunk_size_days > 0:
        # compute chunks based on date span
        try:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            start = df['timestamp'].min()
            end = df['timestamp'].max()
            total_days = max(1, (end - start).days)
            chunks = max(1, total_days // args.chunk_size_days)
        except Exception:
            chunks = chunks or 0

    # Auto-chunk for very large datasets
    if chunks == 0 and n > args.auto_chunk_threshold:
        chunks = 5
        logger.info(f"🔀 Grand fichier détecté ({n} lignes) -> activation auto-chunking en {chunks} morceaux")

    if chunks and chunks > 1:
        logger.info(f"📦 Démarrage entraînement par lots: {chunks} chunks chronologiques")
        # Ensure timestamps are datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)

        # Split into roughly equal chronological chunks
        indices = np.linspace(0, n, chunks + 1, dtype=int)
        accuracies = []
        produced_models = []
        models_dir = os.path.join(os.getcwd(), 'models')
        os.makedirs(models_dir, exist_ok=True)
        for i in range(chunks):
            start_idx = indices[i]
            end_idx = indices[i+1]
            if end_idx - start_idx < 100:
                logger.info(f"⚠️ Chunk {i+1} trop petit ({end_idx-start_idx} lignes), saut")
                continue

            chunk_df = df.iloc[start_idx:end_idx].copy()
            logger.info(f"▶ Chunk {i+1}/{chunks} : lignes {start_idx}:{end_idx} ({len(chunk_df)}) - lancement entraînement")

            # Recompute indicators for chunk to ensure consistent features
            chunk_ind = pipeline.indicators.add_all_indicators(chunk_df)
            if chunk_ind is None:
                logger.warning(f"⚠️ Indicateurs introuvables pour chunk {i+1}")
                continue

            # Snapshot existing model files before training this chunk
            before_files = set([f for f in os.listdir(models_dir) if f.endswith('.pkl')])

            acc = pipeline.ml_model.train(chunk_ind)
            if acc is not None:
                accuracies.append(acc)

            # Snapshot after and record new files
            after_files = set([f for f in os.listdir(models_dir) if f.endswith('.pkl')])
            new_files = sorted(list(after_files - before_files))
            if new_files:
                logger.info(f"   ✅ Chunk {i+1} produced model files: {new_files}")
                produced_models.append({
                    'chunk': i+1,
                    'rows': len(chunk_df),
                    'models': new_files,
                    'accuracy': acc
                })

        if accuracies:
            logger.info(f"✅ Entraînement par chunks terminé: moy. accuracy = {np.mean(accuracies):.2%}")
        else:
            logger.error("❌ Aucun chunk n'a pu produire un modèle valide")
        # Save a report with produced models per chunk
        try:
            import json
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            report = {
                'csv': csv_filepath,
                'chunks': chunks,
                'total_rows': n,
                'mean_accuracy': float(np.mean(accuracies)) if accuracies else None,
                'produced_models': produced_models,
                'timestamp': ts
            }
            report_path = os.path.join(models_dir, f'chunk_train_report_{ts}.json')
            with open(report_path, 'w', encoding='utf-8') as rf:
                json.dump(report, rf, indent=2, ensure_ascii=False)
            logger.info(f"💾 Chunk training report saved: {report_path}")
        except Exception as e:
            logger.warning(f"⚠️ Impossible de sauver le rapport chunks: {e}")

    else:
        # Single-run training (existing behavior)
        accuracy = pipeline.train_from_csv(csv_filepath)
        if accuracy:
            logger.info(f"\n🎉 Entraînement réussi ! Accuracy: {accuracy:.2%}")
            logger.info("💾 Modèle sauvegardé dans 'models/'")
            logger.info("🤖 Vous pouvez maintenant lancer le bot !")
        else:
            logger.error("\n❌ Entraînement échoué")


if __name__ == "__main__":
    main()
