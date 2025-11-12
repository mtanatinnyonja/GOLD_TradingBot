#!/usr/bin/env python3
"""Simple dependency checker for GOLD Trading Bot (moved to tools/)"""

import importlib.util
import sys

required_modules = ['pandas', 'numpy', 'sklearn']

missing = []
for module in required_modules:
    if importlib.util.find_spec(module) is None:
        missing.append(module)

if missing:
    print(f"Missing modules: {', '.join(missing)}")
    sys.exit(1)
else:
    print("All required modules found")
    sys.exit(0)
