#!/usr/bin/env python3
"""
Script d'entraînement de l'IA LSTM pour compléter les modèles ML classiques
Lance l'entraînement en arrière-plan pour ne pas bloquer le bot
"""

import os
import sys
import logging
import json
from datetime import datetime

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.advanced_ai_model import AdvancedAIModel
from tools.train_from_csv import CSVDataImporter
from core.technical_indicators import TechnicalIndicators

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs', 'lstm_training.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def load_config():
    """Charger la configuration depuis config.yaml"""
    try:
        import yaml
        # Chemin relatif depuis tools/ vers la racine
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.yaml')
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.warning(f"⚠️ Impossible de charger config.yaml: {e}")
        return {}

def train_lstm_model():
    """Entraîner un modèle LSTM pour compléter l'ensemble ML"""

    logger.info("🚀 Début entraînement IA LSTM...")

    try:
        # Configuration
        config = load_config()
        config.update({
            'model_type': 'lstm',  # Spécifiquement LSTM
            'lookback_candles': 50,
            'min_confidence': 0.65
        })

        # Chemins relatifs à la racine du projet
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(project_root, 'data', 'gold_history_latest.csv')

        # Charger les données
        logger.info("📊 Chargement des données...")
        importer = CSVDataImporter(config)
        df = importer.import_csv(csv_path)

        if df is None or len(df) < 1000:
            logger.error("❌ Pas assez de données pour entraîner LSTM")
            return False

        # Ajouter les indicateurs
        logger.info("📈 Calcul des indicateurs techniques...")
        indicators = TechnicalIndicators(config.get('indicators', {}))
        df_with_indicators = indicators.add_all_indicators(df)

        if df_with_indicators is None or len(df_with_indicators) < 1000:
            logger.error("❌ Erreur calcul indicateurs")
            return False

        # Créer le modèle IA avancé
        logger.info("🧠 Initialisation modèle LSTM...")
        ai_model = AdvancedAIModel(config)

        # Entraîner le modèle LSTM
        logger.info("⏳ Début entraînement LSTM (cela peut prendre du temps)...")
        accuracy = ai_model.train(df_with_indicators, test_size=0.2)

        if accuracy is None:
            logger.error("❌ Échec entraînement LSTM")
            return False

        logger.info(".2%")

        # Sauvegarder le modèle
        logger.info("💾 Sauvegarde du modèle LSTM...")
        ai_model.save_model()

        # Vérifier que le modèle est bien sauvegardé
        lstm_file = os.path.join(project_root, "models", "lstm_latest.h5")
        if os.path.exists(lstm_file):
            file_size = os.path.getsize(lstm_file) / (1024 * 1024)  # MB
            logger.info(".1f")
        else:
            logger.warning("⚠️ Fichier LSTM non trouvé après sauvegarde")

        # Créer un fichier de statut pour indiquer que l'IA LSTM est prête
        status_file = os.path.join(project_root, "models", "lstm_training_complete.json")
        status = {
            'completed_at': datetime.now().isoformat(),
            'accuracy': accuracy,
            'model_file': lstm_file,
            'training_samples': len(df_with_indicators),
            'status': 'ready'
        }

        with open(status_file, 'w') as f:
            json.dump(status, f, indent=2)

        logger.info("✅ Entraînement LSTM terminé avec succès !")
        logger.info("🎯 L'IA LSTM est maintenant disponible pour améliorer vos prédictions")

        return True

    except Exception as e:
        logger.error(f"❌ Erreur entraînement LSTM: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

if __name__ == "__main__":
    logger.info("🤖 Script d'entraînement IA LSTM démarré")
    success = train_lstm_model()

    if success:
        logger.info("🎉 IA LSTM entraînée et prête à être utilisée !")
        sys.exit(0)
    else:
        logger.error("💥 Échec de l'entraînement IA LSTM")
        sys.exit(1)