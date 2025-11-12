#!/usr/bin/env python3
"""Compatibility wrapper (kept at repo root for backward compatibility).

This script forwards to `tools/check_deps.py` which is the canonical location.
"""
import os
import sys

ROOT = os.path.abspath(os.path.dirname(__file__))
TOOLS_CHECK = os.path.join(ROOT, 'tools', 'check_deps.py')

if os.path.exists(TOOLS_CHECK):
    # delegate to the tools script
    sys.exit(os.system(f'"{sys.executable}" "{TOOLS_CHECK}"'))
else:
    print('tools/check_deps.py not found - please use tools/check_deps.py')
    sys.exit(1)