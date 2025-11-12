"""Créer plusieurs modèles avec variations d'hyperparamètres pour construire un vrai ensemble.

Usage:
  python train_ensemble.py --csv data/gold_trading_data_main.csv --subset 5000

Le script:
 - charge et valide le CSV une seule fois
 - calcule les indicateurs une seule fois
 - entraîne plusieurs modèles avec différentes combinaisons d'hyperparamètres
 - chaque entraînement sauvegarde son modèle dans models/ (par save_model())

Par défaut, n'entraîne que sur un sous-ensemble si --subset fourni (utile pour tests rapides).
"""
import os
import sys
import argparse
import yaml
import logging

# Ajouter racine au path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pandas as pd
from tools.train_from_csv import CSVDataImporter
from core.technical_indicators import TechnicalIndicators
from core.advanced_ml_model import AdvancedTradingMLModel


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--csv', default='data/gold_trading_data_main.csv')
    p.add_argument('--subset', type=int, default=0, help='Nombre de lignes à utiliser (0 = tout)')
    return p.parse_args()


def main():
    args = parse_args()

    # Charger config
    cfg_path = os.path.join(ROOT, 'config.yaml')
    if os.path.exists(cfg_path):
        with open(cfg_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    else:
        config = {'indicators': {}, 'model': {}}

    # Logging simple
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # Importer CSV (avec validation)
    importer = CSVDataImporter(config)
    df = importer.import_csv(args.csv)
    if df is None:
        print('Erreur import CSV')
        return

    if args.subset and args.subset > 0:
        df = df.head(args.subset).copy()
        print(f'Using subset: {len(df)} rows')

    # Calculer indicateurs une seule fois
    indicators = TechnicalIndicators(config.get('indicators', {}))
    df_ind = indicators.add_all_indicators(df)
    if df_ind is None:
        print('Erreur calcul indicateurs')
        return

    # Grid simple d'hyperparams (petite grille pour test rapide)
    rf_n = [50, 100]
    rf_max = [8, 10]
    gb_n = [30, 50]

    run_id = 0
    for rfn in rf_n:
        for rfm in rf_max:
            for gbn in gb_n:
                run_id += 1
                print(f'\n--- Run {run_id}: RF n={rfn} max_depth={rfm} | GB n={gbn} ---')

                # Construire config pour ce run
                run_config = config.copy()
                run_config['model'] = config.get('model', {}).copy()
                run_config['model']['rf'] = {
                    'n_estimators': rfn,
                    'max_depth': rfm,
                    'random_state': None
                }
                run_config['model']['gb'] = {
                    'n_estimators': gbn,
                    'learning_rate': 0.1,
                    'max_depth': 5,
                    'random_state': None
                }

                ml = AdvancedTradingMLModel(run_config.get('model', {}))

                # Entraîner (la méthode train sauvegarde le modèle)
                acc = ml.train(df_ind, test_size=0.2)
                print(f'Run {run_id} finished. Test acc: {acc}')

    print('\nAll runs finished.')


if __name__ == '__main__':
    main()
