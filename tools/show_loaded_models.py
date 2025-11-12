"""Script de diagnostic : affiche les modèles ML que le bot va charger

Usage:
  python show_loaded_models.py

Affiche les fichiers modèles/scalers présents, tente de charger l'ensemble
et imprime un rapport lisible.
"""
import os
import sys
import yaml

# Ajouter la racine du projet au path pour pouvoir importer core.*
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.advanced_ml_model import AdvancedTradingMLModel


def main():
    cfg_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.yaml')
    if not os.path.exists(cfg_path):
        print("config.yaml introuvable, utilisation de config par défaut minimal.")
        config = {'model': {}}
    else:
        with open(cfg_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

    ml = AdvancedTradingMLModel(config.get('model', {}))

    print("\n=== Diagnostic des modèles dans 'models/' ===\n")

    # Lister les fichiers existants
    try:
        files = os.listdir(ml.model_path)
    except Exception as e:
        print(f"Impossible de lister {ml.model_path}: {e}")
        return

    models = sorted([f for f in files if f.startswith('model_advanced_') and f.endswith('.pkl')])
    scalers = sorted([f for f in files if f.startswith('scaler_advanced_') and f.endswith('.pkl')])

    print(f"Fichiers modèles trouvés: {len(models)}")
    for m in models:
        print(f"  - {m}")

    print(f"Fichiers scalers trouvés: {len(scalers)}")
    for s in scalers:
        print(f"  - {s}")

    # Essayer de charger tous les modèles (ensemble)
    print('\nTentative de chargement de tous les modèles (load_all_models)...')
    ok = ml.load_all_models()
    if ok:
        print(f"➡️ ENSEMBLE créé avec {len(ml.models)} modèles")
        print("Modèles chargés:")
        for name in ml.models.keys():
            print(f"  - {name}")
        print('\nFeature columns (extraites):')
        print(', '.join(ml.feature_columns[:20]) + (', ...' if len(ml.feature_columns)>20 else ''))
    else:
        print("⚠️ Aucun ensemble multi-modèles chargé. Essai du fallback (latest)...")
        loaded = ml.load_model()
        if loaded and ml.ensemble_model:
            print("✅ Modèle latest chargé en fallback")
            print('Modèles disponibles dans ml.models:')
            for k in ml.models.keys():
                print(f"  - {k}")
        else:
            print("❌ Aucun modèle valide trouvé.")


if __name__ == '__main__':
    main()
