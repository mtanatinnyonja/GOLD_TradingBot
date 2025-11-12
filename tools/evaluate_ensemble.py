"""Évaluer l'ensemble de modèles sauvegardés sur un holdout chronologique.

Usage:
  python evaluate_ensemble.py --csv data/gold_trading_data_main.csv --test_size 0.2

Le script :
 - charge les données et calcule les indicateurs
 - charge tous les modèles via AdvancedTradingMLModel.load_all_models()
 - prépare X,y via ml.prepare_features()
 - applique les scalers individuels pour chaque modèle et moyenne les probabilités
 - calcule les métriques sur le holdout (dernier test_size fraction)
"""
import os
import sys
import argparse
import yaml
import numpy as np

# Ajouter racine au path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report, roc_auc_score
from tools.train_from_csv import CSVDataImporter
from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--csv', default='data/gold_trading_data_main.csv')
    p.add_argument('--test_size', type=float, default=0.2)
    return p.parse_args()


def main():
    args = parse_args()

    # Load config
    cfg_path = os.path.join(ROOT, 'config.yaml')
    if os.path.exists(cfg_path):
        with open(cfg_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    else:
        config = {'indicators': {}, 'model': {}}

    # Import CSV
    importer = CSVDataImporter(config)
    df = importer.import_csv(args.csv)
    if df is None:
        print('Erreur import CSV')
        return

    # Compute indicators
    indicators = TechnicalIndicators(config.get('indicators', {}))
    df_ind = indicators.add_all_indicators(df)
    if df_ind is None:
        print('Erreur calcul indicateurs')
        return

    # Initialize ML model and load ensemble
    ml = AdvancedTradingMLModel(config.get('model', {}))
    ok = ml.load_all_models()
    if not ok:
        print('Aucun ensemble multi-modèles chargé. Essayez de créer plusieurs modèles d\'entraînement.')
        # Try fallback
        if not ml.load_model():
            print('Fallback: pas de modèle latest non plus. Abandon.')
            return

    print(f"Ensemble loaded: {len(ml.models)} models")

    # Prepare features
    X, y = ml.prepare_features(df_ind)
    if X is None:
        print('Impossible de préparer les features')
        return

    n_samples = len(X)
    split_idx = int(n_samples * (1 - args.test_size))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    print(f"Samples total: {n_samples} | Train: {len(X_train)} | Test: {len(X_test)}")

    # For each model, compute probas on X_test using its scaler
    all_probas = []
    model_names = []
    for name, model in ml.models.items():
        scaler = ml.scalers.get(name)
        try:
            if scaler is not None:
                Xt = scaler.transform(X_test)
            else:
                # fallback to global scaler
                Xt = ml.scaler.transform(X_test)

            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(Xt)[:, 1]
            else:
                pred = model.predict(Xt)
                proba = np.array(pred)

            all_probas.append(proba)
            model_names.append(name)
            print(f"  Model {name}: proba shape {proba.shape}")
        except Exception as e:
            print(f"  Erreur pour modèle {name}: {e}")

    if len(all_probas) == 0:
        print('Aucune probabilité calculée par les modèles')
        return

    # Average probabilities (equal weights)
    mean_proba = np.mean(np.vstack(all_probas), axis=0)
    y_pred = (mean_proba >= 0.5).astype(int)

    # Metrics
    cm = confusion_matrix(y_test, y_pred)
    report = classification_report(y_test, y_pred, digits=4)
    try:
        auc = roc_auc_score(y_test, mean_proba)
    except Exception:
        auc = float('nan')

    print('\n=== Résultats sur holdout ===')
    print(f'Confusion matrix:\n{cm}')
    print('\nClassification report:\n')
    print(report)
    print(f'ROC-AUC: {auc:.4f}')


if __name__ == '__main__':
    main()
