"""
Configuration rapide des paramètres de logging
Permet de réduire la verbosité des logs d'apprentissage continu
"""

import os
import yaml
import argparse
from pathlib import Path


def configure_logging(quiet_mode: bool = None, log_level: str = None):
    """Configure les paramètres de logging"""

    # Charger config actuelle
    config_path = "config.yaml"
    config = {}

    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}
        except Exception as e:
            print(f"⚠️ Erreur chargement config: {e}")

    # Section logging
    if 'logging' not in config:
        config['logging'] = {}

    # Configurer le mode quiet
    if quiet_mode is not None:
        config['logging']['online_learning_quiet'] = quiet_mode
        print(f"✅ Mode quiet apprentissage: {'ACTIVÉ' if quiet_mode else 'DÉSACTIVÉ'}")

    # Configurer le niveau de log
    if log_level:
        config['logging']['level'] = log_level.upper()
        print(f"✅ Niveau de log: {log_level.upper()}")

    # Sauvegarder
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
        print("✅ Configuration sauvegardée dans config.yaml")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")

    # Variables d'environnement (recommandées)
    print("\n🔧 Variables d'environnement recommandées:")
    if quiet_mode:
        print("$env:ONLINE_LEARNING_QUIET = 'true'")
    if log_level:
        print(f"$env:LOG_LEVEL = '{log_level.upper()}'")


def main():
    parser = argparse.ArgumentParser(description='Configuration des logs')
    parser.add_argument('--quiet', action='store_true', help='Activer mode quiet (réduit verbosité apprentissage)')
    parser.add_argument('--verbose', action='store_true', help='Mode verbose (désactiver quiet)')
    parser.add_argument('--level', choices=['debug', 'info', 'warning', 'error'],
                       help='Niveau de logging')

    args = parser.parse_args()

    if not any([args.quiet, args.verbose, args.level]):
        print("📝 Configuration des Logs - GOLD Trading Bot")
        print("=" * 50)
        print()
        print("Options disponibles:")
        print("  --quiet     : Réduit les logs d'apprentissage continu")
        print("  --verbose   : Mode détaillé (désactive quiet)")
        print("  --level     : Niveau de log (debug/info/warning/error)")
        print()
        print("Exemples:")
        print("  python tools/configure_logging.py --quiet")
        print("  python tools/configure_logging.py --level warning")
        print("  python tools/configure_logging.py --quiet --level warning")
        print()
        return

    quiet_mode = None
    if args.quiet:
        quiet_mode = True
    elif args.verbose:
        quiet_mode = False

    configure_logging(quiet_mode=quiet_mode, log_level=args.level)


if __name__ == "__main__":
    main()