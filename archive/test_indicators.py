from core.technical_indicators import TechnicalIndicators
from core.mt5_connector import MT5Connector
import yaml

# Charger config
with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Tester les indicateurs
mt5 = MT5Connector(config['mt5'])
indicators = TechnicalIndicators(config['indicators'])

if mt5.connect():
    df = mt5.get_candles(timeframe='H1', count=100)
    if df is not None:
        print(f'Données récupérées: {len(df)} lignes')
        df_with_indicators = indicators.add_all_indicators(df)
        if df_with_indicators is not None:
            print(f'Indicateurs calculés: {len(df_with_indicators)} lignes')
            latest = df_with_indicators.iloc[-1]
            print('Indicateurs disponibles:')
            for col in ['ema_fast', 'ema_medium', 'ema_slow', 'adx', 'rsi', 'macd', 'macd_signal', 'macd_hist', 'bb_upper', 'bb_lower', 'bb_middle', 'bb_width', 'atr']:
                if col in latest.index:
                    print(f'  {col}: {latest[col]:.4f}')
                else:
                    print(f'  {col}: MANQUANT')
        else:
            print('Erreur calcul indicateurs')
    else:
        print('Erreur récupération données')
else:
    print('Erreur connexion MT5')