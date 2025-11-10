# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Wiki documentation
- Contributing guidelines
- Issue templates
- Advanced backtesting metrics

### Changed
- Improved error handling
- Enhanced logging system

### Fixed
- Minor bugs in risk management

## [1.0.0] - 2025-11-10

### Added
- 🚀 **Initial Release - Complete GOLD Trading Bot System**
- 🤖 **Ensemble ML Model** with Random Forest + Gradient Boosting + XGBoost
- 💰 **Advanced Risk Management** using Kelly Criterion
- 📊 **50+ Technical Indicators** (EMA, RSI, MACD, Bollinger, ATR, patterns)
- 📰 **Economic News Detection** with API integration
- 📈 **Advanced Backtesting** with Walk-Forward validation
- ⚙️ **User-friendly Windows Scripts** for easy operation
- 📚 **Comprehensive Documentation** (3 complete guides)
- 🛡️ **Multiple Capital Profiles** (Micro, Small, Medium, Large)
- 🔌 **MetaTrader 5 Integration** for live trading
- 📝 **Professional Logging** with colored output
- 🎯 **Automated Optimization** with 320+ parameter combinations

### Features
- **Machine Learning**:
  - Ensemble voting classifier
  - Feature engineering (50+ variables)
  - Cross-validation with walk-forward analysis
  - Confidence-based trade filtering
  - Model persistence and loading

- **Risk Management**:
  - Kelly Criterion position sizing
  - Dynamic ATR-based stop losses
  - Risk/reward ratio optimization
  - Multi-level protection (daily loss limits)
  - Volatility-adjusted position sizing

- **Technical Analysis**:
  - Moving averages (EMA fast/medium/slow)
  - Momentum indicators (RSI with divergences)
  - Volatility bands (Bollinger with breakouts)
  - Trend indicators (MACD with signals)
  - Price patterns (Doji, Hammer, Engulfing)
  - Volume analysis (VWAP, volume ratios)

- **News Integration**:
  - Real-time economic calendar
  - High-impact event detection
  - Automatic trading suspension
  - News-based volatility adjustments

- **Backtesting**:
  - Historical performance validation
  - Walk-forward robustness testing
  - Comprehensive metrics calculation
  - Stress testing scenarios

- **User Experience**:
  - One-click installation script
  - Interactive training menu
  - Automated model training pipeline
  - Real-time trading dashboard
  - Detailed progress logging

### Performance Metrics
- **Expected Win Rate**: 55-58%
- **Expected ROI**: 15-30% annually
- **Expected Profit Factor**: 1.8-2.5
- **Expected Max Drawdown**: <15%

### Technical Specifications
- **Language**: Python 3.8+
- **ML Libraries**: scikit-learn, XGBoost
- **Trading Platform**: MetaTrader 5
- **Data Processing**: pandas, numpy
- **Technical Analysis**: ta library
- **Configuration**: YAML-based
- **Logging**: colorlog with file output

### Files Structure
```
GOLD_TradingBot/
├── 🐍 Core Python Modules (10 files)
│   ├── gold_trading_bot.py           # Main trading bot
│   ├── advanced_ml_model.py          # ML ensemble model
│   ├── advanced_risk_management.py   # Risk management
│   ├── technical_indicators.py       # Technical analysis
│   ├── news_detector.py             # Economic news
│   ├── mt5_connector.py             # MT5 interface
│   ├── backtester_advanced.py       # Backtesting engine
│   ├── train_from_csv.py            # Data import
│   ├── optimize_strategy.py         # Parameter optimization
│   └── master_training.py           # Main pipeline
│
├── 🖥️ User Interface (3 files)
│   ├── install_dependencies.bat     # Auto-installation
│   ├── start_training.bat          # Interactive menu
│   └── run_bot.bat                 # Bot launcher
│
├── ⚙️ Configuration (2 files)
│   ├── config.yaml                 # Main configuration
│   └── requirements.txt            # Python dependencies
│
└── 📚 Documentation (3 files)
    ├── GUIDE_COMPLET.md            # Complete technical guide
    ├── LISEZ_MOI.txt              # User quick start
    └── EXPORT_DONNEES.txt         # MT5 data export guide
```

### Capital Profiles
- **MICRO** (10-100 USD): 2% risk, 0.01 lot fixed, 50/30 TP/SL
- **SMALL** (100-500 USD): 1.5% risk, 0.01-0.05 lots, 100/50 TP/SL  
- **MEDIUM** (500-2000 USD): 1% risk, 0.01-0.20 lots, 150/75 TP/SL
- **LARGE** (2000+ USD): 1% risk, 0.01-1.0 lots, 200/100 TP/SL

### Security
- Demo mode by default
- No hardcoded credentials
- Secure API key management
- Risk limits enforcement
- Emergency stop functionality

---

## Version History Summary

- **v1.0.0** (2025-11-10): Initial release with complete trading system
- **v0.x.x**: Development versions (internal testing)

---

For more details about specific features, see the [documentation](GUIDE_COMPLET.md) or visit the [Wiki](https://github.com/mtanatinnyonja/GOLD_TradingBot/wiki).