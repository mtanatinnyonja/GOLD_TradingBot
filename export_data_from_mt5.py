"""
Script pour exporter les donnees GOLD depuis MT5 a partir d'une date specifique
Usage: python export_data_from_mt5.py 2024-01-01
"""

import sys
import logging
from datetime import datetime
from mt5_connector import MT5Connector
import yaml

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def export_data(start_date_str, timeframe='H1'):
    """
    Exporter les donnees depuis MT5

    Args:
        start_date_str: Date de debut (format: 2024-01-01)
        timeframe: H1, H4, D1, etc.
    """
    logger.info("=== EXPORT DONNEES GOLD DEPUIS MT5 ===")
    logger.info("")

    # Charger config
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # Creer le connecteur
    mt5 = MT5Connector(config['mt5'])

    # Connexion
    logger.info("Connexion a MT5...")
    if not mt5.connect():
        logger.error("Echec connexion MT5")
        return False

    logger.info("Connecte avec succes")
    logger.info("")

    # Recuperer les donnees
    logger.info(f"Recuperation des donnees GOLD depuis {start_date_str}")
    logger.info(f"Timeframe: {timeframe}")
    logger.info("")

    try:
        # Recuperer beaucoup de bougies (10000)
        df = mt5.get_candles(
            timeframe=timeframe,
            count=10000,
            start_date=start_date_str
        )

        if df is None:
            logger.error("Erreur recuperation donnees")
            return False

        # Sauvegarder en CSV
        filename = f"data/gold_{start_date_str}_to_{datetime.now().strftime('%Y-%m-%d')}.csv"
        df.to_csv(filename, index=False)

        logger.info("")
        logger.info("=== EXPORT REUSSI ===")
        logger.info(f"Fichier sauvegarde: {filename}")
        logger.info(f"Nombre de bougies: {len(df)}")
        logger.info(f"Date debut: {df['timestamp'].min()}")
        logger.info(f"Date fin: {df['timestamp'].max()}")
        logger.info("")
        logger.info("Vous pouvez maintenant utiliser ce fichier avec:")
        logger.info(f"  python master_training.py --full {filename}")

        return True

    except Exception as e:
        logger.error(f"Erreur: {e}")
        return False

    finally:
        mt5.disconnect()


def main():
    if len(sys.argv) < 2:
        print("")
        print("=== EXPORT DONNEES GOLD DEPUIS MT5 ===")
        print("")
        print("Usage:")
        print("  python export_data_from_mt5.py <date_debut> [timeframe]")
        print("")
        print("Exemples:")
        print("  python export_data_from_mt5.py 2024-01-01")
        print("  python export_data_from_mt5.py 2024-01-01 H1")
        print("  python export_data_from_mt5.py 2023-01-01 H1")
        print("")
        print("Formats de date acceptes:")
        print("  - 2024-01-01 (YYYY-MM-DD)")
        print("  - 2024/01/01 (YYYY/MM/DD)")
        print("")
        print("Timeframes acceptes:")
        print("  - M1, M5, M15, M30 (minutes)")
        print("  - H1, H4 (heures)")
        print("  - D1 (jours)")
        print("")
        return

    # Arguments
    start_date = sys.argv[1]
    timeframe = sys.argv[2] if len(sys.argv) > 2 else 'H1'

    # Valider la date
    try:
        datetime.strptime(start_date, "%Y-%m-%d")
    except ValueError:
        try:
            datetime.strptime(start_date, "%Y/%m/%d")
            start_date = start_date.replace('/', '-')
        except ValueError:
            logger.error("Format de date invalide. Utilisez YYYY-MM-DD")
            return

    # Exporter
    success = export_data(start_date, timeframe)

    if not success:
        logger.error("")
        logger.error("Assurez-vous que:")
        logger.error("  1. MT5 est ouvert")
        logger.error("  2. Vous etes connecte a votre compte MT5")
        logger.error("  3. Le symbole XAUUSD est disponible")


if __name__ == "__main__":
    main()
