"""
Auto retrainer and live-manager for GOLD_TradingBot

Purpose:
- Periodically fetch latest data from MT5 (if enabled), combine with local CSV
- Decide whether to retrain based on config rules (min new candles, time since last retrain, failure analysis)
- Train model(s) safely (optionally on subset first), save artifacts
- Optionally apply new model for live trading (requires --apply-trades and MT5 credentials)

Safety:
- By default script runs in dry-run (no retrain, no trades). Use --execute to actually retrain, --apply-trades to allow trading.
- Catches exceptions and reports; integrates failure_analyzer to decide to skip retrain if recent failures.

Usage:
  python tools/auto_retrainer.py [--execute] [--apply-trades]

"""
import argparse
import logging
import os
import sys
import time
from datetime import datetime, timedelta

# Ensure repo root is importable
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.mt5_connector import MT5Connector
from tools.train_from_csv import CSVDataImporter
from core.advanced_ml_model import AdvancedTradingMLModel
import pandas as pd
from core.failure_analyzer import TradingFailureAnalyzer


def setup_logging():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--execute', action='store_true', help='Perform retrain (default: dry-run)')
    p.add_argument('--apply-trades', action='store_true', help='Allow placing live orders (requires MT5 connected)')
    return p.parse_args()


def should_retrain(config, data_path, last_retrain_time):
    # Rule examples: retrain if new candles > threshold OR time since last retrain > interval
    try:
        df = CSVDataImporter(config).import_csv(data_path)
        if df is None:
            logging.warning('No CSV data')
            return False, 'no_data'

        latest_timestamp = pd.to_datetime(df['timestamp']).max()
        new_minutes = (datetime.utcnow() - latest_timestamp).total_seconds() / 60.0
        # If data is very recent, consider retrain candidate
        # Simple rule: retrain if last_retrain_time is None or > configured interval
        interval_hours = config.get('auto_retraining', {}).get('retrain_interval_hours', 24)
        if last_retrain_time is None or (datetime.utcnow() - last_retrain_time) > timedelta(hours=interval_hours):
            return True, 'time'

        # Otherwise check if there are enough new candles (placeholder)
        return False, 'no_trigger'
    except Exception as e:
        logging.error(f'Error checking retrain condition: {e}')
        return False, 'error'


def main():
    setup_logging()
    args = parse_args()

    cfg_path = os.path.join(ROOT, 'config.yaml')
    import yaml
    if os.path.exists(cfg_path):
        with open(cfg_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    else:
        config = {}

    data_csv = os.path.join(ROOT, 'data', 'gold_trading_data_main.csv')

    # Failure analyzer decides if we should avoid retrain
    failure_analyzer = TradingFailureAnalyzer(config.get('failure_learning', {}))
    report = failure_analyzer.generate_failure_report()
    max_failures = config.get('auto_retraining', {}).get('max_failures_before_skip', 5)
    total_failures = report.get('total_failures', 0) if isinstance(report, dict) else 0
    if total_failures and total_failures > max_failures:
        logging.info(f'Recent failures ({total_failures}) exceed threshold ({max_failures}) — skipping retrain per failure analyzer')
        return

    # Placeholder for last_retrain_time tracking — read from file if exists
    last_retrain_file = os.path.join(ROOT, 'models', 'last_retrain.txt')
    last_retrain_time = None
    if os.path.exists(last_retrain_file):
        try:
            with open(last_retrain_file, 'r') as f:
                ts = f.read().strip()
                last_retrain_time = datetime.fromisoformat(ts)
        except Exception:
            last_retrain_time = None

    # Decision to retrain
    do_retrain, reason = should_retrain(config, data_csv, last_retrain_time)
    logging.info(f'Retrain decision: {do_retrain} (reason: {reason})')

    if not do_retrain:
        logging.info('Dry-run: nothing to do')
        return

    if not args.execute:
        logging.info('Dry-run mode (use --execute to actually retrain)')
        return

    # Execute retrain
    logging.info('Starting retrain...')
    importer = CSVDataImporter(config)
    df = importer.import_csv(data_csv)
    indicators = None
    try:
        from core.technical_indicators import TechnicalIndicators
        indicators = TechnicalIndicators(config.get('indicators', {}))
        df_ind = indicators.add_all_indicators(df)
    except Exception as e:
        logging.error(f'Error computing indicators: {e}')
        return

    ml = AdvancedTradingMLModel(config.get('model', {}))
    try:
        ml.train(df_ind, test_size=config.get('model', {}).get('test_size', 0.2))
        # Update last retrain time
        with open(last_retrain_file, 'w') as f:
            f.write(datetime.utcnow().isoformat())
    except Exception as e:
        logging.error(f'Retrain failed: {e}')
        return

    logging.info('Retrain completed and model saved')

    # Optionally apply trades (requires MT5 connection)
    if args.apply_trades:
        logging.info('Applying trades per new model (requires MT5)')
        mt5_cfg = config.get('mt5', {})
        connector = MT5Connector(mt5_cfg)
        if not connector.connect(mt5_cfg.get('login'), mt5_cfg.get('password'), mt5_cfg.get('server')):
            logging.error('MT5 connect failed — cannot apply trades')
            return

        # Simple trade example: if ml.should_trade returns True, open position
        try:
            ok, direction_or_confidence, extra = ml.should_trade(df_ind, min_confidence=config.get('model', {}).get('min_confidence', 0.01))
            if ok:
                direction = 'BUY' if direction_or_confidence == 'CALL' else 'SELL'
                lots = connector.calculate_lot_size(100, config.get('strategy', {}).get('stop_loss_pips', 100))
                connector.open_position(direction, lots, sl_pips=config.get('strategy', {}).get('stop_loss_pips', 100), tp_pips=config.get('strategy', {}).get('take_profit_pips', 200), comment='AutoRetrainTrade')
            else:
                logging.info(f'No trade: {direction_or_confidence}')
        except Exception as e:
            logging.error(f'Error applying trade: {e}')
        finally:
            connector.disconnect()


if __name__ == '__main__':
    main()
