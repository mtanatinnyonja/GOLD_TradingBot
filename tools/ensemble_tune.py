"""
Quick ensemble tuning and calibration helper.

What it does:
- Loads the ensemble models using AdvancedTradingMLModel.load_all_models()
- Prepares features for the CSV (same preprocessing used by training)
- Computes per-model probabilities on train/test split
- Performs a threshold sweep and prints precision/recall/f1 for many thresholds
- Trains a simple LogisticRegression meta-calibrator on train probs and evaluates on test
- Prints recommended thresholds (F1-maximizing and recall-constrained)

Usage:
  python tools/ensemble_tune.py --csv data\gold_trading_data_main.csv --test_size 0.2

This script is fast (only prediction + a tiny meta-model) and intended for diagnostics.
"""
import argparse
import logging
import os
import sys
import yaml
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support, roc_auc_score

# Ensure repo root is on sys.path so `core` package is importable
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.train_from_csv import CSVDataImporter
from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel


def setup_logging():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def load_and_prepare(csv_path, test_size):
    # Load config.yaml if present
    cfg_path = os.path.join(ROOT, 'config.yaml')
    if os.path.exists(cfg_path):
        with open(cfg_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    else:
        config = {'indicators': {}, 'model': {}}

    logging.info(f"📂 Lecture du fichier : {csv_path}")
    importer = CSVDataImporter(config)
    df = importer.import_csv(csv_path)
    if df is None:
        raise RuntimeError('Erreur import CSV')

    indicators = TechnicalIndicators(config.get('indicators', {}))
    df_ind = indicators.add_all_indicators(df)
    if df_ind is None:
        raise RuntimeError('Erreur calcul indicateurs')

    ml = AdvancedTradingMLModel(config.get('model', {}))
    X, y = ml.prepare_features(df_ind)
    if X is None:
        raise RuntimeError('Impossible de préparer les features')

    n = len(X)
    split = int(n * (1 - test_size))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    logging.info(f"Samples total: {n} | Train: {len(X_train)} | Test: {len(X_test)}")
    return ml, X_train, X_test, y_train, y_test


def predict_ensemble_probs(ml, X):
    # load all models into ml.models
    ml.load_all_models()
    if not ml.models:
        raise RuntimeError('No models found in ensemble')
    probs = []
    for name, m in ml.models.items():
        # use the model-specific scaler if present
        scaler = ml.scalers.get(name)
        if scaler is not None:
            Xt = scaler.transform(X)
        else:
            Xt = ml.scaler.transform(X)

        # assume predict_proba available
        if hasattr(m, 'predict_proba'):
            p = m.predict_proba(Xt)[:, 1]
        else:
            p = m.predict(Xt)
        probs.append(p)
    probs = np.vstack(probs).T  # shape (n_samples, n_models)
    avg = probs.mean(axis=1)
    return probs, avg


def threshold_sweep(y_true, probs, thresholds=None):
    if thresholds is None:
        thresholds = np.linspace(0.01, 0.99, 99)
    best = {'th': None, 'f1': -1}
    results = []
    for th in thresholds:
        preds = (probs >= th).astype(int)
        p, r, f1, _ = precision_recall_fscore_support(y_true, preds, average='binary', zero_division=0)
        results.append((th, p, r, f1))
        if f1 > best['f1']:
            best = {'th': th, 'f1': f1, 'p': p, 'r': r}
    return best, results


def train_meta_calibrator(train_probs, y_train):
    # train logistic regression on per-model probs
    meta = LogisticRegression(solver='liblinear')
    meta.fit(train_probs, y_train)
    return meta


def main():
    setup_logging()
    p = argparse.ArgumentParser()
    p.add_argument('--csv', required=False, default='data/gold_trading_data_main.csv')
    p.add_argument('--test_size', type=float, default=0.2)
    args = p.parse_args()

    ml, X_train, X_test, y_train, y_test = load_and_prepare(args.csv, args.test_size)

    logging.info('🔍 Calcul des probabilités sur train ...')
    train_probs_matrix, train_avg = predict_ensemble_probs(ml, X_train)
    logging.info('🔍 Calcul des probabilités sur test ...')
    test_probs_matrix, test_avg = predict_ensemble_probs(ml, X_test)

    # quick checks
    logging.info(f"Train avg prob mean: {train_avg.mean():.4f} std: {train_avg.std():.4f}")
    logging.info(f"Test avg prob mean: {test_avg.mean():.4f} std: {test_avg.std():.4f}")

    # threshold sweep on test
    best, results = threshold_sweep(y_test, test_avg)
    logging.info('=== Threshold sweep (test) summary ===')
    logging.info(f"Best F1 on test: {best['f1']:.4f} at threshold {best['th']:.3f} (prec {best['p']:.4f} rec {best['r']:.4f})")

    # train a small meta-calibrator on train probs
    logging.info('🔧 Entraînement d\'un meta-calibrateur (LogisticRegression) sur train probs...')
    meta = train_meta_calibrator(train_probs_matrix, y_train)
    cal_test = meta.predict_proba(test_probs_matrix)[:, 1]
    auc = roc_auc_score(y_test, cal_test)
    logging.info(f'ROC-AUC après calibration méta: {auc:.4f}')

    # threshold sweep on calibrated probs
    best_cal, results_cal = threshold_sweep(y_test, cal_test)
    logging.info('=== Threshold sweep after calibration ===')
    logging.info(f"Best F1 after calib: {best_cal['f1']:.4f} at threshold {best_cal['th']:.3f} (prec {best_cal['p']:.4f} rec {best_cal['r']:.4f})")

    # print short table of some thresholds
    logging.info('Top thresholds (pre-calibration)')
    for th, p, r, f1 in sorted(results, key=lambda x: x[3], reverse=True)[:5]:
        logging.info(f'th={th:.3f} p={p:.4f} r={r:.4f} f1={f1:.4f}')

    logging.info('Top thresholds (post-calibration)')
    for th, p, r, f1 in sorted(results_cal, key=lambda x: x[3], reverse=True)[:5]:
        logging.info(f'th={th:.3f} p={p:.4f} r={r:.4f} f1={f1:.4f}')

    # final recommendation
    logging.info('=== RECOMMENDATION ===')
    logging.info(f"If you want to maximize F1 use threshold {best_cal['th']:.3f} (F1 {best_cal['f1']:.4f}).")
    logging.info('If you need higher recall (catch more hausses), pick a lower threshold (e.g., 0.3 or less) and consider calibration + re-training with class balance.')


if __name__ == '__main__':
    main()
