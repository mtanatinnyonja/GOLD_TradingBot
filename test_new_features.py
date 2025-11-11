"""
Script de Test des Nouvelles Fonctionnalités
Vérifie que Telegram et Dashboard sont bien configurés
"""

import yaml
import sys
import os

def test_telegram_config():
    """Tester la configuration Telegram"""
    print("\n" + "="*60)
    print("TEST 1: Configuration Telegram")
    print("="*60)

    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        notifications = config.get('notifications', {})

        if not notifications.get('enabled', False):
            print("INFO: Telegram desactive (c'est OK si vous ne l'utilisez pas)")
            print("Pour activer: voir TELEGRAM_SETUP.md")
            return True

        token = notifications.get('telegram_bot_token', '')
        chat_id = notifications.get('telegram_chat_id', '')

        if not token or not chat_id:
            print("WARN: Telegram active mais token/chat_id manquant")
            print("Suivez le guide: TELEGRAM_SETUP.md")
            return False

        # Vérifier format token
        if ':' not in token or len(token) < 20:
            print("ERREUR: Token Telegram invalide (format incorrect)")
            print("Format attendu: 123456789:ABCdefGHI...")
            return False

        # Vérifier format chat_id
        if not str(chat_id).replace('-', '').isdigit():
            print("WARN: Chat ID Telegram potentiellement invalide")
            print("Format attendu: un nombre (ex: 987654321)")

        print("OK: Configuration Telegram correcte")
        print(f"   Token: {token[:15]}... (masqué)")
        print(f"   Chat ID: {chat_id}")

        # Test connexion
        print("\nTest de connexion a Telegram...")
        try:
            import requests
            url = f"https://api.telegram.org/bot{token}/getMe"
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    bot_username = data['result']['username']
                    print(f"OK: Connexion reussie ! Bot: @{bot_username}")
                    return True
                else:
                    print("ERREUR: Erreur API Telegram")
                    return False
            elif response.status_code == 401:
                print("ERREUR: Token invalide (Unauthorized)")
                return False
            else:
                print(f"WARN: Code HTTP: {response.status_code}")
                return False

        except requests.exceptions.RequestException as e:
            print(f"WARN: Erreur connexion: {e}")
            print("Verifiez votre connexion internet")
            return False

    except FileNotFoundError:
        print("❌ Fichier config.yaml non trouvé")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def test_dashboard_config():
    """Tester la configuration Dashboard"""
    print("\n" + "="*60)
    print("TEST 2: Configuration Dashboard Web")
    print("="*60)

    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        dashboard = config.get('dashboard', {})

        if not dashboard.get('enabled', False):
            print("WARN: Dashboard desactive")
            print("Pour activer: mettre 'enabled: true' dans config.yaml")
            return False

        port = dashboard.get('port', 8050)
        host = dashboard.get('host', '127.0.0.1')

        print("OK: Dashboard active")
        print(f"   URL: http://{host}:{port}")
        print(f"   Auto-open: {dashboard.get('auto_open_browser', True)}")

        # Vérifier dépendances
        print("\nVerification dependances Dashboard...")
        try:
            import dash
            print(f"   OK: dash {dash.__version__}")
        except ImportError:
            print("   ERREUR: dash manquant -> pip install dash")
            return False

        try:
            import plotly
            print(f"   OK: plotly {plotly.__version__}")
        except ImportError:
            print("   ERREUR: plotly manquant -> pip install plotly")
            return False

        print("\nOK: Dashboard pret !")
        print(f"Le dashboard s'ouvrira automatiquement au lancement du bot")

        return True

    except FileNotFoundError:
        print("❌ Fichier config.yaml non trouvé")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def test_module_files():
    """Vérifier que les nouveaux fichiers existent"""
    print("\n" + "="*60)
    print("TEST 3: Fichiers des Nouveaux Modules")
    print("="*60)

    files_to_check = {
        'telegram_notifier.py': 'Module Telegram',
        'web_dashboard.py': 'Module Dashboard',
        'TELEGRAM_SETUP.md': 'Guide Telegram',
        'NOUVELLES_FONCTIONNALITES.md': 'Documentation'
    }

    all_ok = True
    for filename, description in files_to_check.items():
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            print(f"OK: {description}: {filename} ({size} bytes)")
        else:
            print(f"ERREUR: {description}: {filename} MANQUANT")
            all_ok = False

    return all_ok


def test_imports():
    """Tester l'import des modules"""
    print("\n" + "="*60)
    print("TEST 4: Import des Modules Python")
    print("="*60)

    modules = {
        'telegram_notifier': 'TelegramNotifier',
        'web_dashboard': 'TradingDashboard'
    }

    all_ok = True
    for module_name, class_name in modules.items():
        try:
            module = __import__(module_name)
            cls = getattr(module, class_name)
            print(f"OK: {module_name}.{class_name} importe avec succes")
        except ImportError as e:
            print(f"ERREUR: Erreur import {module_name}: {e}")
            all_ok = False
        except AttributeError:
            print(f"WARN: Classe {class_name} non trouvee dans {module_name}")
            all_ok = False

    return all_ok


def main():
    """Lancer tous les tests"""
    print("\n")
    print("="*60)
    print("   TEST DES NOUVELLES FONCTIONNALITES")
    print("="*60)

    results = {
        'Telegram Config': test_telegram_config(),
        'Dashboard Config': test_dashboard_config(),
        'Fichiers Modules': test_module_files(),
        'Import Modules': test_imports()
    }

    print("\n" + "="*60)
    print("RESULTATS")
    print("="*60)

    for test_name, result in results.items():
        status = "OK" if result else "ECHEC"
        print(f"{test_name:20s} : {status}")

    all_passed = all(results.values())

    print("\n" + "="*60)
    if all_passed:
        print("TOUS LES TESTS REUSSIS !")
        print("="*60)
        print("\nVotre bot est pret avec toutes les nouvelles fonctionnalites !")
        print("\nPour activer Telegram: voir TELEGRAM_SETUP.md")
        print("Dashboard: http://127.0.0.1:8050 (apres demarrage bot)")
        print("\nLancez le bot avec: START_BOT.bat\n")
        return 0
    else:
        print("CERTAINS TESTS ONT ECHOUE")
        print("="*60)
        print("\nVerifiez les erreurs ci-dessus")
        print("Consultez NOUVELLES_FONCTIONNALITES.md pour plus d'infos\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
