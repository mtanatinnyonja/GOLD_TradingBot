#!/usr/bin/env python3
"""CLI tool to sync MT5 trade history into logs/trades_history.json

Usage:
  python tools/sync_mt5_history.py [--days N] [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--output PATH] [--dry-run]

This script uses the MT5Connector in `core/mt5_connector.py` and the project's
`config.yaml` to connect to MT5 (re-using the logged-in terminal if credentials
are not provided in the config). It fetches deals, deduplicates them against
`logs/trades_history.json` and appends new entries.
"""

import argparse
import json
import os
import sys
import shutil
from datetime import datetime
import logging
import traceback

import yaml

# Ensure project root is on sys.path so `core` package imports work when this script
# is executed from the tools/ folder or via START_BOT.bat
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.mt5_connector import MT5Connector


def load_config(path='config.yaml'):
    if not os.path.exists(path):
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def parse_date(s):
    if s is None:
        return None
    try:
        return datetime.fromisoformat(s)
    except Exception:
        # try yyyy-mm-dd
        return datetime.strptime(s, '%Y-%m-%d')


def main():
    parser = argparse.ArgumentParser(description='Synchronise MT5 deal history into logs/trades_history.json')
    parser.add_argument('--days', '-d', type=int, default=90, help='Number of days in the past to fetch when no local history')
    parser.add_argument('--start', '-s', type=str, help='Start date (ISO or YYYY-MM-DD)')
    parser.add_argument('--end', '-e', type=str, help='End date (ISO or YYYY-MM-DD)')
    parser.add_argument('--output', '-o', type=str, default='logs/trades_history.json', help='Output history path')
    parser.add_argument('--dry-run', action='store_true', help="Don't write file, just print summary")
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging')

    args = parser.parse_args()

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger('sync_mt5_history')

    cfg = load_config()
    mt5_cfg = cfg.get('mt5', {})

    connector = MT5Connector(mt5_cfg)

    logger.info('Initialising connection to MetaTrader 5...')
    connected = False
    try:
        login = mt5_cfg.get('login', 0)
        password = mt5_cfg.get('password', '')
        server = mt5_cfg.get('server', '')
        if login and password and server:
            connected = connector.connect(login=login, password=password, server=server)
        else:
            connected = connector.connect()
    except Exception as e:
        logger.error(f'Connection error: {e}')
        return 2

    if not connected:
        logger.error('Failed to connect to MT5')
        return 1

    logger.info('Connected to MT5. Preparing to fetch deals...')

    out_path = args.output
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)

    # Load existing history
    if os.path.exists(out_path):
        try:
            with open(out_path, 'r', encoding='utf-8') as f:
                existing = json.load(f)
        except Exception:
            existing = []
    else:
        existing = []

    existing_ids = set()
    for h in existing:
        for key in ('mt5_id', 'deal', 'order', 'position_id', 'ticket'):
            if key in h and h[key] is not None:
                existing_ids.add(str(h[key]))

    start_date = parse_date(args.start)
    end_date = parse_date(args.end)

    try:
        deals = connector.get_trade_history_deals(since_days=args.days, start_date=start_date, end_date=end_date)
    except Exception as e:
        logger.error(f'Error fetching deals: {e}')
        return 3

    added = 0
    for d in deals:
        mid = d.get('mt5_id') or d.get('deal') or d.get('order') or d.get('position_id')
        if mid is None:
            mid = f"{d.get('time')}-{d.get('symbol')}-{d.get('price')}"
        if str(mid) in existing_ids:
            continue
        entry = {
            'mt5_id': mid,
            'timestamp': d.get('time') or d.get('timestamp'),
            'symbol': d.get('symbol'),
            'volume': d.get('volume'),
            'price': d.get('price'),
            'profit': d.get('profit'),
            'comment': d.get('comment')
        }
        existing.append(entry)
        existing_ids.add(str(mid))
        added += 1

    logger.info(f'Found {len(deals)} deals from MT5, {added} new')

    # Sort and keep recent
    try:
        existing_sorted = sorted(existing, key=lambda x: x.get('timestamp') or x.get('time') or '')
    except Exception:
        existing_sorted = existing

    # Persist raw deals dump for audit/debug (even if empty)
    try:
        os.makedirs('logs', exist_ok=True)
        raw_dump_path = os.path.join('logs', f"mt5_deals_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        raw_serializable = []
        if deals:
            for d in deals:
                try:
                    # d might be a simple dict (from wrapper) or an MT5 object
                    if isinstance(d, dict):
                        raw_serializable.append(d)
                    else:
                        raw_serializable.append({
                            'ticket': int(getattr(d, 'ticket', None) or 0),
                            'symbol': getattr(d, 'symbol', None),
                            'time': datetime.fromtimestamp(getattr(d, 'time', 0)).isoformat() if getattr(d, 'time', None) else None,
                            'type': int(getattr(d, 'type', 0)) if getattr(d, 'type', None) else None,
                            'volume': float(getattr(d, 'volume', 0)) if getattr(d, 'volume', None) else None,
                            'price': float(getattr(d, 'price', 0)) if getattr(d, 'price', None) else None,
                            'profit': float(getattr(d, 'profit', 0)) if getattr(d, 'profit', None) else None,
                            'comment': getattr(d, 'comment', None),
                        })
                except Exception:
                    # best-effort: fallback to string repr
                    try:
                        raw_serializable.append(str(d))
                    except Exception:
                        raw_serializable.append({'raw': repr(d)})

        # write raw dump
        with open(raw_dump_path, 'w', encoding='utf-8') as rf:
            json.dump({'fetched_at': datetime.now().isoformat(), 'count': len(raw_serializable), 'deals': raw_serializable}, rf, indent=2, ensure_ascii=False)
        logger.info(f"✅ Raw MT5 deals dump written to: {raw_dump_path}")
    except Exception as e:
        logger.warning(f"⚠️ Impossible d'écrire le dump brut des deals MT5: {e}\n{traceback.format_exc()}")

    # Write history file with backup and meta information
    if not args.dry_run:
        try:
            # Backup existing
            if os.path.exists(out_path):
                bak_path = out_path + f".bak.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                shutil.copy2(out_path, bak_path)
                logger.info(f"Backup existing history to: {bak_path}")

            # Keep only the last 5000 entries
            trimmed = existing_sorted[-5000:]
            with open(out_path, 'w', encoding='utf-8') as f:
                json.dump(trimmed, f, indent=2, default=str, ensure_ascii=False)
            logger.info(f'Wrote history to {out_path} (total {len(trimmed)})')

            # write meta diagnostics
            try:
                account = None
                try:
                    acct = connector.get_account_info_dict() or {}
                    account = {
                        'login': acct.get('login'),
                        'server': acct.get('server'),
                        'balance': acct.get('balance'),
                        'equity': acct.get('equity')
                    }
                except Exception:
                    account = None

                meta = {
                    'written_at': datetime.now().isoformat(),
                    'mt5_account': account,
                    'mt5_actual_symbol': getattr(connector, 'symbol', None),
                    'source_file': out_path,
                    'entries': len(trimmed)
                }
                meta_path = os.path.join('logs', 'trades_history_meta.json')
                with open(meta_path, 'w', encoding='utf-8') as mf:
                    json.dump(meta, mf, indent=2, ensure_ascii=False, default=str)
                logger.info(f"Wrote meta diagnostics to: {meta_path}")
            except Exception:
                logger.warning("⚠️ Impossible d'écrire les meta diagnostics")

        except Exception as e:
            logger.error(f'Failed to write history: {e}')
            connector.disconnect()
            return 4
    else:
        logger.info('Dry-run: no file written')

    connector.disconnect()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
