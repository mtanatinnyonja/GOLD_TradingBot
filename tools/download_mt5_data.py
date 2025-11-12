"""
Script de téléchargement des données historiques depuis MetaTrader 5
Télécharge les données GOLD (XAUUSD) depuis une date donnée
"""

import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta
import logging
import os

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def detect_gold_symbol():
    """
    Détecter automatiquement le symbole GOLD disponible sur ce broker
    Essaie plusieurs variantes courantes
    """
    gold_symbols = [
        'XAUUSD',     # Standard (IC Markets, FTMO, etc.)
        'XAUUSD.a',   # XM suffix
        'XAUUSD.',    # Certains brokers
        'XAUUSDm',     # Variante Exness / broker avec suffixe 'm'
        'XAUUSDM',    # XM variante (XAUUSD Micro)
        'GOLD',       # Alias commun
        'GOLD.',      # Avec point
        'XAU/USD',    # Format slash
        'XAUUSD#',    # Avec hashtag
    ]
    
    for symbol in gold_symbols:
        if mt5.symbol_select(symbol, True):
            logger.info(f"✅ Symbole GOLD détecté: {symbol}")
            return symbol
    
    logger.error("❌ Aucun symbole GOLD trouvé sur ce broker")
    logger.info("💡 Symboles testés: " + ", ".join(gold_symbols))
    return None


def download_mt5_data(symbol=None, timeframe=mt5.TIMEFRAME_H1, start_date=None, output_file=None):
    """
    Télécharger les données historiques depuis MT5

    Args:
        symbol: Symbole à télécharger (défaut: auto-détection)
        timeframe: Timeframe MT5 (défaut: H1)
        start_date: Date de début (défaut: 5 ans en arrière)
        output_file: Fichier de sortie CSV (défaut: data/gold_history_YYYYMMDD.csv)

    Returns:
        DataFrame avec les données ou None en cas d'erreur
    """

    # Date par défaut: 5 ans en arrière (recommandé pour l'entraînement)
    if start_date is None:
        start_date = datetime.now() - timedelta(days=5*365)

    # Fichier de sortie par défaut
    if output_file is None:
        # Sauvegarder directement sous gold_history_latest.csv
        output_file = 'data/gold_history_latest.csv'

    # Créer le dossier data s'il n'existe pas
    os.makedirs('data', exist_ok=True)

    logger.info("=" * 70)
    logger.info("📥 TÉLÉCHARGEMENT DES DONNÉES MT5")
    logger.info("=" * 70)
    logger.info(f"Symbole: {symbol}")
    logger.info(f"Timeframe: H1")
    logger.info(f"Date de début: {start_date.strftime('%Y-%m-%d')}")
    logger.info(f"Date de fin: {datetime.now().strftime('%Y-%m-%d')}")
    logger.info("")

    # Connexion à MT5
    logger.info("🔌 Connexion à MetaTrader 5...")
    if not mt5.initialize():
        logger.error("❌ Impossible de se connecter à MT5")
        logger.error("   Assurez-vous que MT5 est installé et en cours d'exécution")
        return None

    logger.info("✅ Connecté à MT5")

    # Détection automatique du symbole si non spécifié
    if symbol is None:
        symbol = detect_gold_symbol()
        if symbol is None:
            mt5.shutdown()
            return None
    else:
        # Vérifier le symbole spécifié
        if not mt5.symbol_select(symbol, True):
            logger.warning(f"⚠️ Symbole {symbol} non disponible, tentative de détection automatique...")
            symbol = detect_gold_symbol()
            if symbol is None:
                mt5.shutdown()
                return None

    logger.info(f"✅ Symbole {symbol} sélectionné")

    # Télécharger les données
    logger.info("")
    logger.info("⏳ Téléchargement des données en cours...")

    try:
        # Calculer le nombre de barres à télécharger
        end_date = datetime.now()

        # Télécharger les données
        rates = mt5.copy_rates_range(symbol, timeframe, start_date, end_date)

        if rates is None or len(rates) == 0:
            logger.error("❌ Aucune donnée reçue")
            mt5.shutdown()
            return None

        # Convertir en DataFrame
        df = pd.DataFrame(rates)

        # Convertir le timestamp en datetime
        df['time'] = pd.to_datetime(df['time'], unit='s')

        # Renommer les colonnes pour correspondre au format attendu
        df = df.rename(columns={
            'time': 'timestamp',
            'tick_volume': 'volume'
        })

        # Sélectionner les colonnes nécessaires
        df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]

        # Informations sur les données
        logger.info(f"✅ Téléchargement terminé!")
        logger.info("")
        logger.info("📊 STATISTIQUES DES DONNÉES")
        logger.info(f"   Nombre de bougies: {len(df):,}")
        logger.info(f"   Première bougie: {df['timestamp'].min()}")
        logger.info(f"   Dernière bougie: {df['timestamp'].max()}")
        logger.info(f"   Prix min: {df['low'].min():.2f}")
        logger.info(f"   Prix max: {df['high'].max():.2f}")
        logger.info("")

        # Sauvegarder en CSV (écraser directement l'ancien fichier)
        logger.info(f"💾 Sauvegarde dans: {output_file}")
        
        df.to_csv(output_file, index=False)
        logger.info("✅ Fichier sauvegardé avec succès!")
        
        # Nettoyer les anciens fichiers avec timestamp (plus nécessaires)
        try:
            import glob
            data_dir = os.path.dirname(output_file)
            # Supprimer tous les fichiers gold_history_*.csv sauf latest
            all_gold_files = glob.glob(os.path.join(data_dir, 'gold_history_*.csv'))
            for old_file in all_gold_files:
                filename = os.path.basename(old_file)
                # Supprimer tous les fichiers sauf gold_history_latest.csv
                if filename != 'gold_history_latest.csv':
                    os.remove(old_file)
                    logger.info(f"🧹 Ancien fichier nettoyé: {filename}")
        except Exception as e:
            logger.warning(f"⚠️ Erreur lors du nettoyage: {e}")
        
        logger.info("")

        # Afficher un aperçu
        logger.info("📋 APERÇU DES DONNÉES (5 premières lignes)")
        print(df.head().to_string())
        logger.info("")

        logger.info("=" * 70)
        logger.info("✅ TÉLÉCHARGEMENT TERMINÉ AVEC SUCCÈS!")
        logger.info("=" * 70)
        logger.info("")
        logger.info(f"📁 Fichier créé: {output_file}")
        logger.info(f"📊 Nombre de lignes: {len(df):,}")
        logger.info("")
        logger.info("Vous pouvez maintenant entraîner le modèle avec:")
        logger.info(f"   python train_from_csv.py {output_file}")
        logger.info("")

        # Fermer la connexion
        mt5.shutdown()

        return df

    except Exception as e:
        logger.error(f"❌ Erreur lors du téléchargement: {e}")
        mt5.shutdown()
        return None


def main():
    """Fonction principale"""
    import sys

    # Paramètres par défaut
    symbol = None  # Auto-détection
    start_date = datetime.now() - timedelta(days=5*365)  # 5 ans par défaut

    # Vérifier les arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        # Si c'est une date
        if arg.replace('-', '').isdigit() and len(arg) == 10:
            try:
                start_date = datetime.strptime(arg, '%Y-%m-%d')
            except ValueError:
                print("❌ Format de date invalide. Utilisez: YYYY-MM-DD")
                print("Exemple: python download_mt5_data.py 2020-01-01")
                return
        else:
            # Sinon c'est un symbole
            symbol = arg
            print(f"🔍 Utilisation du symbole spécifié: {symbol}")
    
    if len(sys.argv) > 2:
        # Deuxième argument = date
        try:
            start_date = datetime.strptime(sys.argv[2], '%Y-%m-%d')
        except ValueError:
            print("❌ Format de date invalide pour le deuxième argument")
            return

    # Télécharger les données
    df = download_mt5_data(symbol=symbol, start_date=start_date)

    if df is not None:
        print("")
        print("🎉 Téléchargement réussi!")
        print("")


if __name__ == "__main__":
    main()
