#!/usr/bin/env python3
"""
Outil d'entraînement IA LSTM pour le Bot de Trading GOLD
Entraîne un modèle LSTM avancé pour compléter l'ensemble ML classique

Usage:
    python -m tools.train_lstm [options]

Options:
    --csv PATH              Fichier CSV avec données historiques (défaut: data/gold_history_latest.csv)
    --model-type TYPE       Type de modèle: 'lstm', 'ensemble', 'hybrid' (défaut: lstm)
    --lookback INT          Nombre de bougies historiques (défaut: 50)
    --min-confidence FLOAT  Confiance minimum (défaut: 0.65)
    --test-size FLOAT       Proportion données test (défaut: 0.2)
    --force                 Forcer réentraînement même si modèle existe
    --verbose               Mode verbose
    --help                  Afficher cette aide

Exemples:
    python -m tools.train_lstm
    python -m tools.train_lstm --csv data/my_data.csv --model-type hybrid
    python -m tools.train_lstm --lookback 100 --min-confidence 0.7 --verbose
"""

import os
import sys
import argparse
import logging
from datetime import datetime

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.advanced_ai_model import AdvancedAIModel
from tools.train_from_csv import CSVDataImporter
from core.technical_indicators import TechnicalIndicators

def setup_logging(verbose=False):
    """Configurer le logging"""
    level = logging.INFO if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )

def load_config():
    """Charger la configuration depuis config.yaml"""
    try:
        import yaml
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"⚠️ Impossible de charger config.yaml: {e}")
        return {}

def train_lstm_model(csv_path=None, model_type='lstm', lookback=50,
                    min_confidence=0.65, test_size=0.2, force=False, verbose=False):
    """
    Entraîner un modèle LSTM

    Args:
        csv_path: Chemin vers le fichier CSV
        model_type: Type de modèle ('lstm', 'ensemble', 'hybrid')
        lookback: Nombre de bougies historiques
        min_confidence: Confiance minimum
        test_size: Proportion données test
        force: Forcer réentraînement
        verbose: Mode verbose

    Returns:
        bool: Succès de l'entraînement
    """

    logger = logging.getLogger(__name__)

    # Configuration
    config = load_config()
    config.update({
        'model_type': model_type,
        'lookback_candles': lookback,
        'min_confidence': min_confidence
    })

    # Vérifier si modèle existe déjà
    model_file = f"models/lstm_latest.h5"
    if os.path.exists(model_file) and not force:
        logger.warning(f"⚠️ Modèle LSTM existe déjà: {model_file}")
        logger.info("   Utilisez --force pour réentraîner")
        return False

    # Charger les données
    logger.info("📊 Chargement des données...")
    if csv_path is None:
        csv_path = 'data/gold_history_latest.csv'

    if not os.path.exists(csv_path):
        logger.error(f"❌ Fichier CSV introuvable: {csv_path}")
        return False

    importer = CSVDataImporter(config)
    df = importer.import_csv(csv_path)

    if df is None or len(df) < 1000:
        logger.error("❌ Pas assez de données pour entraîner LSTM")
        return False

    logger.info(f"✅ Données chargées: {len(df)} lignes")

    # Ajouter les indicateurs techniques
    logger.info("📈 Calcul des indicateurs techniques...")
    indicators = TechnicalIndicators(config.get('indicators', {}))
    df_with_indicators = indicators.add_all_indicators(df)

    if df_with_indicators is None or len(df_with_indicators) < 1000:
        logger.error("❌ Erreur calcul indicateurs")
        return False

    logger.info(f"✅ Indicateurs calculés: {len(df_with_indicators)} lignes")

    # Créer et entraîner le modèle
    logger.info(f"🧠 Initialisation modèle {model_type.upper()}...")
    ai_model = AdvancedAIModel(config)

    logger.info("⏳ Début entraînement (cela peut prendre du temps)...")
    start_time = datetime.now()

    try:
        accuracy = ai_model.train(df_with_indicators, test_size=test_size)

        if accuracy is None:
            logger.error("❌ Échec de l'entraînement")
            return False

        training_time = datetime.now() - start_time

        logger.info(".2%")
        logger.info(f"⏱️ Temps d'entraînement: {training_time}")

        # Sauvegarder le modèle
        logger.info("💾 Sauvegarde du modèle...")
        ai_model.save_model()

        # Vérifier que le modèle est bien sauvegardé
        if os.path.exists(model_file):
            file_size = os.path.getsize(model_file) / (1024 * 1024)  # MB
            logger.info(".1f")
        else:
            logger.warning("⚠️ Fichier modèle non trouvé après sauvegarde")

        # Créer un fichier de statut
        status_file = "models/lstm_training_complete.json"
        status = {
            'completed_at': datetime.now().isoformat(),
            'accuracy': accuracy,
            'model_file': model_file,
            'training_samples': len(df_with_indicators),
            'model_type': model_type,
            'lookback': lookback,
            'min_confidence': min_confidence,
            'training_time_seconds': training_time.total_seconds(),
            'status': 'ready'
        }

        import json
        with open(status_file, 'w') as f:
            json.dump(status, f, indent=2)

        logger.info("✅ Entraînement LSTM terminé avec succès !")
        logger.info("🎯 Le modèle est maintenant disponible pour améliorer vos prédictions")

        return True

    except Exception as e:
        logger.error(f"❌ Erreur entraînement: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def main():
    """Fonction principale"""
    parser = argparse.ArgumentParser(
        description="Entraînement IA LSTM pour Bot de Trading GOLD",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('--csv', type=str, default='data/gold_history_latest.csv',
                       help='Fichier CSV avec données historiques')
    parser.add_argument('--model-type', type=str, default='lstm',
                       choices=['lstm', 'ensemble', 'hybrid'],
                       help='Type de modèle à entraîner')
    parser.add_argument('--lookback', type=int, default=50,
                       help='Nombre de bougies historiques')
    parser.add_argument('--min-confidence', type=float, default=0.65,
                       help='Confiance minimum')
    parser.add_argument('--test-size', type=float, default=0.2,
                       help='Proportion données test')
    parser.add_argument('--force', action='store_true',
                       help='Forcer réentraînement même si modèle existe')
    parser.add_argument('--verbose', action='store_true',
                       help='Mode verbose')

    args = parser.parse_args()

    # Configuration logging
    setup_logging(args.verbose)

    # Afficher configuration
    print("🤖 Entraînement IA LSTM - Bot de Trading GOLD")
    print("=" * 50)
    print(f"Fichier CSV    : {args.csv}")
    print(f"Type modèle    : {args.model_type.upper()}")
    print(f"Lookback       : {args.lookback} bougies")
    print(f"Confiance min  : {args.min_confidence:.1%}")
    print(f"Test size      : {args.test_size:.1%}")
    print(f"Force          : {args.force}")
    print("=" * 50)

    # Lancer l'entraînement
    success = train_lstm_model(
        csv_path=args.csv,
        model_type=args.model_type,
        lookback=args.lookback,
        min_confidence=args.min_confidence,
        test_size=args.test_size,
        force=args.force,
        verbose=args.verbose
    )

    if success:
        print("\n🎉 Entraînement réussi !")
        print("📊 Le modèle LSTM est maintenant disponible")
        sys.exit(0)
    else:
        print("\n💥 Échec de l'entraînement")
        sys.exit(1)

if __name__ == "__main__":
    main()