from core.technical_indicators import TechnicalIndicators
from core.mt5_connector import MT5Connector
from core.advanced_ml_model import AdvancedTradingMLModel
import yaml
import logging

# Charger config
with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Setup logging basique pour le test
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Tester les filtres scalping
mt5 = MT5Connector(config['mt5'])
indicators = TechnicalIndicators(config['indicators'])
ml_model = AdvancedTradingMLModel(config['model'])

if mt5.connect():
    df = mt5.get_candles(timeframe='H1', count=100)
    if df is not None:
        print(f'Données récupérées: {len(df)} lignes')
        df_with_indicators = indicators.add_all_indicators(df)
        if df_with_indicators is not None:
            print(f'Indicateurs calculés: {len(df_with_indicators)} lignes')

            # Tester les filtres scalping
            from gold_bot import GoldTradingBot
            bot = GoldTradingBot.__new__(GoldTradingBot)  # Créer instance sans __init__
            bot.config = config

            # Tester _apply_scalping_filters
            result = bot._apply_scalping_filters(df_with_indicators)
            print(f'Filtres scalping: {"PASS" if result else "FAIL"}')

            # Tester ML model
            if ml_model.load_model():
                should_trade, direction, confidence = ml_model.should_trade(df_with_indicators, 0.75)
                print(f'ML Model: should_trade={should_trade}, direction={direction}, confidence={confidence:.3f}')
            else:
                print('Erreur chargement ML model')
        else:
            print('Erreur calcul indicateurs')
    else:
        print('Erreur récupération données')
else:
    print('Erreur connexion MT5')