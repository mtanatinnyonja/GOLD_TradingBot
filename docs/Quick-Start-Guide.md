# ⚡ Quick Start Guide - Get Trading in 10 Minutes

This guide will get you from zero to trading in just 10 minutes!

## 🎯 Overview

By the end of this guide, you'll have:
- ✅ Installed the GOLD Trading Bot
- ✅ Trained your first AI model  
- ✅ Run your first backtest
- ✅ Started demo trading

**Estimated Time**: 10 minutes  
**Prerequisites**: Windows 10/11, Internet connection

---

## 🚀 Step 1: Download & Install (2 minutes)

### Option A: Download Release (Recommended)
1. Go to **[Releases](https://github.com/mtanatinnyonja/GOLD_TradingBot/releases)**
2. Download the latest `GOLD_TradingBot_v1.0.0.zip`
3. Extract to `C:\GOLD_TradingBot\`

### Option B: Clone Repository
```bash
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot
```

### Install Dependencies
```bash
# Open terminal in project folder
cd C:\GOLD_TradingBot

# Install all packages
pip install -r requirements.txt
```

**✅ Checkpoint**: No error messages during installation.

---

## ⚙️ Step 2: Quick Configuration (1 minute)

Open `config.yaml` and verify these settings:

```yaml
trading:
  mode: "demo"              # ← ALWAYS start with demo!
  capital_profile: "micro"  # ← Choose your capital level

# Capital profiles:
# "micro"  = $10-100   (safest for beginners)
# "small"  = $100-500  
# "medium" = $500-2000
# "large"  = $2000+
```

**✅ Checkpoint**: Config file shows `mode: "demo"`

---

## 🤖 Step 3: Train Your AI Model (3 minutes)

### Quick Training with Sample Data
```bash
# Run the training script
python train_from_csv.py

# OR for complete training
python master_training.py
```

**What happens:**
1. 📊 Load sample GOLD data (1000+ candles)
2. 🔧 Calculate 50+ technical indicators
3. 🤖 Train ensemble ML model
4. 📈 Run backtest validation
5. 💾 Save trained model

**✅ Checkpoint**: You see "✅ Model trained with accuracy > 55%"

---

## 📈 Step 4: Review Backtest Results (2 minutes)

Look for these key metrics:

```
📊 BACKTEST RESULTS:
✅ Win Rate: 56.7%        ← Should be > 50%
📈 ROI: +12.4%           ← Should be > 5%  
💎 Profit Factor: 1.85   ← Should be > 1.2
📉 Max Drawdown: -8.2%   ← Should be < 20%
```

**🎯 Good Results?**
- ✅ **Win Rate > 50%**: AI is predictive
- ✅ **ROI > 5%**: Strategy is profitable  
- ✅ **Profit Factor > 1.2**: Wins > Losses
- ✅ **Drawdown < 20%**: Controlled risk

**❌ Poor Results?** Try:
1. Use more historical data
2. Adjust `min_confidence` in config
3. Change capital profile

---

## 🎮 Step 5: Start Demo Trading (2 minutes)

### Install & Setup MetaTrader 5
1. **Download MT5**: [MetaTrader5.com](https://www.metatrader5.com)
2. **Install** and **open MT5**
3. **Create demo account** or login
4. **Add XAUUSD** symbol to Market Watch

### Launch the Bot
```bash
# 🤖 AUTONOMOUS MODE with EVOLUTION (NEW v2.2.2 - RECOMMENDED!)
# Bot that learns and improves itself automatically
START_AUTONOMOUS_BOT.bat

# Standard mode (recommended for manual control)
START_BOT.bat

# Live Training mode (bot + auto-retraining)
START_LIVE_TRAINING.bat

# OR run directly:
python gold_bot.py
```

**What you'll see:**
```
🚀 DÉMARRAGE DU BOT DE TRADING GOLD
✅ Connexion établie | Solde : 10000.00 USD
🤖 Modèle chargé avec succès
📰 Prochaines news importantes
✅ Bot prêt à trader GOLD !

🔍 Analyse du marché GOLD...
✅ Signal : CALL (confiance: 68%)
📈 Ouverture position BUY | Lots: 0.01
```

**✅ Checkpoint**: Bot shows "✅ Bot prêt à trader GOLD!"

---

## 🔄 Step 6.5: Enable Live Training (Optional - 1 minute)

For continuous learning, use the Live Training mode:

```bash
# Launch with auto-retraining enabled
START_LIVE_TRAINING.bat
```

**What Live Training does:**
- 🤖 **Trades normally** with current models
- 🧠 **Learns from every trade** (online learning)
- 🔄 **Auto-retrains every 6 hours** with fresh data
- 📊 **Shows live metrics** in dashboard

**✅ Checkpoint**: Logs show "🧠 Online Learning: 75.3% précision"

---

## 🧠 Step 6.7: Try Autonomous Bot (Optional - 1 minute)

For the ultimate hands-free experience, try the **Autonomous Bot with Evolution**:

```bash
# Launch the self-improving bot
START_AUTONOMOUS_BOT.bat
```

**What Autonomous Bot does:**
- 🤖 **Trades independently** - No human intervention needed
- 🧬 **Evolves automatically** - Gets smarter with experience
- 📈 **Self-optimizes** - Adjusts risk, confidence, frequency
- 📱 **Reports progress** - Telegram updates on evolution
- 🛡️ **Learns from mistakes** - Improves performance over time

**Evolution Phases:**
1. **Learning** (0-100 trades): Aggressive trading to collect data
2. **Optimization** (100-500 trades): Fine-tuning parameters  
3. **Mastery** (500+ trades): Expert-level performance

**✅ Checkpoint**: Logs show "🧬 Évolution Bot: Phase LEARNING"

---

## 📊 Step 7: Monitor Your First Trades (30 seconds)

Watch the logs for:

```bash
# Successful signals:
✅ Signal : BUY (confiance: 72%)
📈 Ouverture position BUY | Lots: 0.01

# Trade closures:
💼 Position 12345 fermée
✅ Profit: +15.50 USD | Nouveau solde: 10015.50 USD

# Persistent daily statistics (NEW!):
📊 Stats Journalières: Profit +45.20 USD | Win Rate 71% | Trades: 8/50
```

**To stop the bot**: Press `Ctrl + C`

---

## 🎉 Congratulations! You're Now Trading!

You've successfully:
- ✅ **Installed** the GOLD Trading Bot
- ✅ **Trained** an AI model with 55%+ accuracy  
- ✅ **Validated** the strategy with backtesting
- ✅ **Started** demo trading with MetaTrader 5
- ✅ **Monitored** your first AI-powered trades

---

## 🔄 What's Next?

### Immediate Next Steps (Today)
1. **📊 Monitor for 1 hour** - Watch a few trades
2. **📈 Check performance** - Is it profitable?
3. **⚙️ Adjust settings** - Tweak confidence threshold
4. **📚 Read documentation** - Understand the system

### This Week
1. **📥 Get real data** - Export 1-2 years from MT5
2. **🔄 Retrain model** - Use your broker's data
3. **🧪 Test different profiles** - Try small/medium profiles
4. **📖 Learn the indicators** - Understand what drives decisions

### Before Going Live
1. **📅 Demo trade for 2 weeks** - Build confidence
2. **📊 Track all metrics** - Win rate, drawdown, etc.
3. **⚙️ Optimize settings** - Fine-tune for your style
4. **🛡️ Risk management** - Never risk more than you can lose

---

## 🆘 Troubleshooting

### ❌ "Modèle pas assez performant"
**Solution**: 
- Use more historical data (6+ months)
- Lower `min_confidence` to 0.60
- Try different capital profile

### ❌ "Impossible de se connecter à MT5"
**Solution**:
- Open MetaTrader 5 software
- Login to your demo account
- Add XAUUSD symbol to watchlist
- Restart the bot

### ❌ "Pas de signal de trading"
**Solution**:
- Wait 5-10 minutes (signals are filtered for quality)
- Lower `min_confidence` in config.yaml
- Check if news detection is blocking trades

### ❌ "Module not found" errors
**Solution**:
```bash
# Reinstall dependencies:
pip install -r requirements.txt
# OR run:
install_dependencies.bat
```

---

## 📞 Get Help

**Stuck? Need help?**

- 🐛 **Bug Reports**: [Create Issue](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues/new?template=bug_report.md)
- ❓ **Questions**: [Ask Question](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues/new?template=question.md)
- 📚 **Documentation**: [Full Wiki](https://github.com/mtanatinnyonja/GOLD_TradingBot/wiki)
- 💬 **Community**: Check existing [Issues](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues)

---

## 🎯 Success Metrics

After following this guide, you should achieve:

| Metric | Target | Your Result |
|--------|---------|-------------|
| **Installation Time** | < 5 min | ⏱️ ___ min |
| **Model Accuracy** | > 55% | 📊 ___% |
| **Backtest ROI** | > 5% | 📈 +___%  |
| **Time to First Trade** | < 10 min | ⚡ ___ min |

**🏆 Achievement Unlocked**: You're now running an AI-powered trading bot!

---

**Next: Read the [Complete Guide](Installation-Guide.md) to master advanced features!*