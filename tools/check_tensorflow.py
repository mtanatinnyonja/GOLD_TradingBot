#!/usr/bin/env python3
"""Check TensorFlow availability and environment for GOLD Trading Bot.

This script is non-invasive: it only imports and reports, it does NOT install anything.
"""
import sys
import platform
import json
import os


def main():
    info = {
        'python_version': platform.python_version(),
        'python_executable': sys.executable,
        'platform': platform.platform(),
        'cwd': os.getcwd(),
        'in_goldenv': 'goldenv' in (sys.executable or '').lower(),
    }

    try:
        import tensorflow as tf
        info['tensorflow_installed'] = True
        try:
            info['tensorflow_version'] = tf.__version__
        except Exception:
            info['tensorflow_version'] = 'unknown'

        # Try to list GPU devices if possible
        try:
            gpus = tf.config.list_physical_devices('GPU')
            info['gpu_count'] = len(gpus)
            info['gpus'] = [str(d) for d in gpus]
        except Exception as e:
            info['gpu_error'] = str(e)
    except ImportError:
        info['tensorflow_installed'] = False
    except Exception as e:
        info['tensorflow_error'] = str(e)

    # Print a human-friendly summary plus JSON for easy parsing
    print('=== TensorFlow check summary ===')
    print(f"Python: {info['python_version']} ({info['python_executable']})")
    print(f"Platform: {info['platform']}")
    print(f"Working dir: {info['cwd']}")
    print(f"Detected running inside goldenv? {info['in_goldenv']}")

    if info.get('tensorflow_installed'):
        print(f"TensorFlow installed: {info.get('tensorflow_version')}")
        if 'gpu_count' in info:
            print(f"GPU devices: {info.get('gpu_count')} -> {info.get('gpus')}")
        elif 'gpu_error' in info:
            print(f"GPU detection error: {info.get('gpu_error')}")
    else:
        print('TensorFlow not installed')

    # Also print JSON to stdout for programmatic consumption
    print('\n=== JSON Output ===')
    print(json.dumps(info, indent=2, ensure_ascii=False))

    # Exit code 0 always (non-invasive check)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
