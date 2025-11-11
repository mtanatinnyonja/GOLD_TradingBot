"""
Script d'entraînement manuel initial
À lancer AVANT de démarrer l'apprentissage automatique
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import yaml
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_manual_first():
    """
    Workflow d'entraînement manuel initial:
    1. Vérifier les données CSV
    2. Entraîner le modèle batch (RF/XGB)
    3. Initialiser le modèle online
    4. Créer les fichiers de config pour auto-learning
    """

    print("=" * 60)
    print("🎓 ENTRAÎNEMENT MANUEL INITIAL")
    print("=" * 60)
    print()

    # Charger config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    # Étape 1: Vérifier CSV
    print("📁 [1/4] Vérification des données CSV...")
    csv_file = 'data/gold_history_latest.csv'

    if not os.path.exists(csv_file):
        print(f"❌ ERREUR: {csv_file} introuvable!")
        print()
        print("Téléchargez d'abord les données:")
        print("  python -m tools.download_mt5_data")
        return False

    print(f"✅ Fichier trouvé: {csv_file}")

    # Compter les lignes
    with open(csv_file, 'r') as f:
        lines = sum(1 for _ in f) - 1  # -1 pour header

    print(f"📊 Données disponibles: {lines:,} lignes")
    print()

    # Étape 2: Entraîner modèle batch
    print("🤖 [2/4] Entraînement du modèle batch (RF/XGB)...")
    print("Cela peut prendre plusieurs minutes...")
    print()

    try:
        from tools.train_from_csv import main as train_main
        success = train_main(csv_file)

        if not success:
            print("❌ Erreur lors de l'entraînement batch")
            return False

        print("✅ Modèle batch entraîné avec succès")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

    print()

    # Étape 3: Initialiser modèle online
    print("🔥 [3/4] Initialisation du modèle online...")

    try:
        from core.online_learning import OnlineLearningModel

        online_model = OnlineLearningModel(config)

        # Pré-entraîner avec un petit batch des données CSV
        print("📚 Pré-entraînement avec 100 dernières lignes du CSV...")

        import pandas as pd
        df = pd.read_csv(csv_file)

        # Prendre les 100 dernières lignes
        recent_data = df.tail(100)

        # Préparer features simples
        from core.advanced_ml_model import AdvancedTradingMLModel
        ml_model = AdvancedTradingMLModel(config)

        X, y = ml_model.prepare_features(recent_data)

        if X is not None and len(X) > 0:
            # Entraîner le modèle online
            online_model.partial_fit(X, y)
            online_model.save_model()

            print(f"✅ Modèle online pré-entraîné sur {len(X)} exemples")
            print(f"📊 Précision initiale: {online_model.current_accuracy:.2%}")
        else:
            print("⚠️ Impossible de pré-entraîner (pas assez de données)")
            print("   Le modèle online démarrera à 50%")

    except Exception as e:
        print(f"⚠️ Avertissement: {e}")
        print("   Le modèle online démarrera sans pré-entraînement")

    print()

    # Étape 4: Créer fichier de configuration
    print("⚙️ [4/4] Configuration du workflow...")

    workflow_config = {
        'manual_training_completed': True,
        'manual_training_date': datetime.now().isoformat(),
        'auto_learning_enabled': True,
        'csv_file_used': csv_file,
        'initial_data_points': lines
    }

    import json
    with open('models/training_workflow.json', 'w') as f:
        json.dump(workflow_config, f, indent=2)

    print("✅ Configuration sauvegardée")
    print()

    # Résumé
    print("=" * 60)
    print("🎉 ENTRAÎNEMENT MANUEL TERMINÉ!")
    print("=" * 60)
    print()
    print("📦 Modèles créés:")

    models_dir = 'models'
    if os.path.exists(models_dir):
        pkl_files = [f for f in os.listdir(models_dir) if f.endswith('.pkl')]
        for pkl in pkl_files:
            size = os.path.getsize(os.path.join(models_dir, pkl)) / 1024
            print(f"  • {pkl} ({size:.1f} KB)")

    print()
    print("📊 Rapports:")
    if os.path.exists('models/models_report.json'):
        print("  • models/models_report.json ✅")
    if os.path.exists('models/learning_history.json'):
        print("  • models/learning_history.json ✅")

    print()
    print("🚀 PROCHAINES ÉTAPES:")
    print()
    print("1. Lancer le bot:")
    print("   python gold_bot.py")
    print()
    print("2. Ouvrir le dashboard:")
    print("   START_DASHBOARD.bat")
    print()
    print("3. L'apprentissage automatique démarrera:")
    print("   • Apprentissage online après chaque trade ✅")
    print("   • Réentraînement batch toutes les 24h ✅")
    print()
    print("=" * 60)

    return True


if __name__ == "__main__":
    success = train_manual_first()

    if success:
        print()
        input("Appuyez sur Entrée pour quitter...")
        sys.exit(0)
    else:
        print()
        print("❌ L'entraînement a échoué")
        input("Appuyez sur Entrée pour quitter...")
        sys.exit(1)
