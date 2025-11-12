#!/usr/bin/env python3
"""Check if MetaTrader5 is installed (moved to tools/)"""

try:
    import MetaTrader5
    print("MetaTrader5 found")
except ImportError:
    print("MetaTrader5 not found")
    exit(1)
