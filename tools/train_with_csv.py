"""
Helper to train models from a provided CSV (e.g. exported from XM MT5).

Usage:
    python tools\train_with_csv.py --csv data\gold_history_xm.csv --chunks 5 [--archive-old]

What it does:
- Validates the CSV exists and has minimum columns
- Optionally archives old models by calling archive_models.archive_models()
- Launches `python -m tools.train_from_csv <csv> --chunks <n>` as a subprocess and streams logs

This wrapper improves safety and documents the recommended workflow.
"""
import os
import argparse
import subprocess
import sys
import time
import csv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(ROOT, 'data')
TOOLS_DIR = os.path.join(ROOT, 'tools')


def validate_csv(path, min_cols=5):
    if not os.path.exists(path):
        print(f'CSV not found: {path}')
        return False
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header or len(header) < min_cols:
                print(f'CSV header invalid or too few columns ({len(header) if header else 0} found).')
                return False
    except Exception as e:
        print(f'Failed to read CSV: {e}')
        return False
    return True


def run_training(csv_path, chunks=5):
    cmd = [sys.executable, '-m', 'tools.train_from_csv', csv_path, '--chunks', str(chunks)]
    print('Running training command: ' + ' '.join(cmd))
    proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        while True:
            line = proc.stdout.readline()
            if not line and proc.poll() is not None:
                break
            if line:
                print(line.rstrip('\n'))
        return proc.poll()
    except KeyboardInterrupt:
        print('Interrupted by user, terminating training process...')
        proc.terminate()
        proc.wait()
        return -1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train models from a CSV (wrapper)')
    parser.add_argument('--csv', required=True, help='Path to CSV file (e.g. data/gold_history_xm.csv)')
    parser.add_argument('--chunks', type=int, default=5, help='Number of chunks for chunked training')
    parser.add_argument('--archive-old', action='store_true', help='Archive old models before training')
    parser.add_argument('--remove-latest', action='store_true', help='When archiving, also move files named latest')
    args = parser.parse_args()

    csv_path = os.path.abspath(args.csv)

    if not validate_csv(csv_path):
        print('\nCSV validation failed. Please ensure the file exists and has columns: timestamp,open,high,low,close,volume')
        sys.exit(2)

    if args.archive_old:
        try:
            # import here to avoid circular issues
            from tools import archive_models
            archive_models.archive_models(keep_latest=not args.remove_latest)
        except Exception as e:
            print(f'Failed to archive old models: {e}')

    code = run_training(csv_path, chunks=args.chunks)
    if code == 0:
        print('\nTraining finished successfully.')
    else:
        print(f'\nTraining exited with code {code}')
    sys.exit(code if code is not None else 0)
