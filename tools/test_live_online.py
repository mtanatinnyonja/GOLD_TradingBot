"""Small dry-run tester for the OnlineLearning live monitor

This script attaches a MT5Connector to the OnlineLearningModel but keeps
model files in the OS temp directory so it won't overwrite repo models.

Usage:
  python tools/test_live_online.py --duration 60 --poll 10 --dry-run

It will:
 - connect to MT5 (re-using logged-in terminal if credentials not provided in config)
 - create an OnlineLearningModel instance
 - redirect model/scaler/history paths to temp files
 - attach connector and start the live monitor for `duration` seconds
 - stop and print stats

This is non-invasive: it does not modify tracked repo files.
"""

import argparse
import time
import tempfile
import os
import logging

# Ensure project root on sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.mt5_connector import MT5Connector
from core.online_learning import OnlineLearningModel
import yaml

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('test_live_online')


def load_config(path='config.yaml'):
    if not os.path.exists(path):
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--duration', '-t', type=int, default=60, help='How long to run the live monitor (seconds)')
    parser.add_argument('--poll', '-p', type=int, default=30, help='Poll interval seconds')
    parser.add_argument('--dry-run', action='store_true', help='Do not write repo files, use temp files instead')
    args = parser.parse_args()

    cfg = load_config()
    mt5_cfg = cfg.get('mt5', {})

    connector = MT5Connector(mt5_cfg)
    logger.info('Connecting to MT5 (will reuse logged-in terminal if any)')
    if not connector.connect():
        logger.error('Cannot connect to MT5. Exiting.')
        return 2

    online = OnlineLearningModel(cfg)

    # Redirect model files to temp if dry-run
    if args.dry_run:
        tdir = tempfile.gettempdir()
        online.model_path = os.path.join(tdir, 'online_model_test.pkl')
        online.scaler_path = os.path.join(tdir, 'online_scaler_test.pkl')
        online.history_path = os.path.join(tdir, 'online_history_test.json')
        logger.info(f'Using temp paths: {online.model_path}, {online.scaler_path}, {online.history_path}')

    # Attach connector with a tiny feature extractor
    def fe(deal, ctx=None):
        try:
            # minimal features: price, volume, profit
            return [deal.get('price') or 0.0, deal.get('volume') or 0.0, float(deal.get('profit') or 0.0)]
        except Exception:
            return [0.0, 0.0, 0.0]

    online.attach_connector(connector, feature_extractor=fe)

    logger.info('Starting live monitor (dry-run=%s) ...' % args.dry_run)
    online.start_live_monitor(poll_interval_sec=args.poll)

    try:
        time.sleep(args.duration)
    except KeyboardInterrupt:
        logger.info('Interrupted by user')

    online.stop_live_monitor()

    stats = online.get_current_stats()
    logger.info('Online learner stats after run: %s' % stats)

    connector.disconnect()
    logger.info('Test finished')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
