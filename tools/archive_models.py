"""
Archive old advanced models and scalers into a timestamped folder.

Usage:
    python tools\archive_models.py [--keep-latest]

- Moves files matching models/model_advanced_*.pkl and models/scaler_advanced_*.pkl
  except those containing 'latest' (unless --keep-latest is False).
- Destination: models/archive_deriv/<YYYYmmdd_HHMMSS>/

This is a safe helper so you don't lose previous models trained on other brokers.
"""
import os
import shutil
from datetime import datetime
import argparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MODELS_DIR = os.path.join(ROOT, 'models')


def ensure_models_dir():
    os.makedirs(MODELS_DIR, exist_ok=True)


def archive_models(keep_latest=True):
    ensure_models_dir()
    files = [f for f in os.listdir(MODELS_DIR) if f.startswith('model_advanced_') and f.endswith('.pkl')]
    scaler_files = [f for f in os.listdir(MODELS_DIR) if f.startswith('scaler_advanced_') and f.endswith('.pkl')]

    to_move = []
    for f in files:
        if not keep_latest and 'latest' in f:
            to_move.append(f)
        elif 'latest' not in f:
            to_move.append(f)

    for f in scaler_files:
        if not keep_latest and 'latest' in f:
            to_move.append(f)
        elif 'latest' not in f:
            to_move.append(f)

    if not to_move:
        print('No models/scalers to archive.')
        return 0

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    dest_dir = os.path.join(MODELS_DIR, f'archive_deriv_{timestamp}')
    os.makedirs(dest_dir, exist_ok=True)

    moved = 0
    for fname in to_move:
        src = os.path.join(MODELS_DIR, fname)
        dst = os.path.join(dest_dir, fname)
        try:
            shutil.move(src, dst)
            print(f'Moved: {fname} -> {dest_dir}')
            moved += 1
        except Exception as e:
            print(f'Failed to move {fname}: {e}')

    print(f'Archived {moved} files to {dest_dir}')
    return moved


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Archive advanced models and scalers')
    parser.add_argument('--keep-latest', dest='keep_latest', action='store_true', help='Keep files named with "latest" (default)')
    parser.add_argument('--remove-latest', dest='keep_latest', action='store_false', help='Also move files containing "latest" into archive')
    parser.set_defaults(keep_latest=True)
    args = parser.parse_args()
    archive_models(keep_latest=args.keep_latest)
