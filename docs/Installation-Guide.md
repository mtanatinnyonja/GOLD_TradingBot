# 🛠️ Installation & Setup Guide

Complete step-by-step installation guide for the GOLD Trading Bot on Windows.

## 🎯 Prerequisites

### System Requirements
- **OS**: Windows 10/11 (64-bit)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Python**: 3.8 or higher
- **Internet**: Stable connection for data/news

### Required Software
1. **Python 3.8+** - [Download here](https://python.org/downloads)
2. **MetaTrader 5** - [Download here](https://metatrader5.com)
3. **Git** (optional) - [Download here](https://git-scm.com)

---

## 📦 Method 1: Auto-Installation (Recommended)

### Step 1: Download the Bot
```bash
# Option A: Download ZIP from GitHub
# Go to: https://github.com/mtanatinnyonja/GOLD_TradingBot
# Click "Code" → "Download ZIP"
# Extract to C:\GOLD_TradingBot\

# Option B: Clone with Git
git clone https://github.com/mtanatinnyonja/GOLD_TradingBot.git
cd GOLD_TradingBot
```

### Step 2: Run Auto-Installer
```bash
# Double-click this file in Explorer:
install_dependencies.bat

# This will automatically:
# ✅ Check Python installation
# ✅ Create virtual environment  
# ✅ Install all required packages
# ✅ Create necessary folders
# ✅ Verify installation
```

**Expected Output:**
```
🚀 GOLD Trading Bot - Installation
==================================
✅ Python 3.9.7 detected
✅ Creating virtual environment...
✅ Installing dependencies...
✅ Creating folders: data/, models/, logs/
✅ Installation completed successfully!

Press any key to continue...
```

### Step 3: Verify Installation
```bash
# Double-click:
start_training.bat

# You should see the main menu:
=======================================
🚀 GOLD TRADING BOT - MENU PRINCIPAL
=======================================
1️⃣  Créer données d'exemple
2️⃣  Entraîner depuis CSV
3️⃣  Pipeline complet ⭐
4️⃣  Lancer le bot
5️⃣  Optimiser paramètres
6️⃣  Installer dépendances
0️⃣  Quitter
```

**✅ Success!** If you see this menu, installation is complete.

---

## 🔧 Method 2: Manual Installation

### Step 1: Install Python
1. Download Python from [python.org](https://python.org/downloads)
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Verify installation:
```bash
python --version
# Should show: Python 3.8.x or higher
```

### Step 2: Download Bot
Download and extract to `C:\GOLD_TradingBot\`

### Step 3: Install Dependencies
```bash
# Open Command Prompt or PowerShell
cd C:\GOLD_TradingBot

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Verify Installation
```bash
python -c "import pandas, numpy, sklearn, xgboost; print('✅ All packages installed!')"
```

---

## 🏢 MetaTrader 5 Setup

### Step 1: Download & Install MT5
1. Go to [MetaTrader5.com](https://metatrader5.com)
2. Download MetaTrader 5
3. Install with default settings
4. Open MetaTrader 5

### Step 2: Create Demo Account
1. Click **"File" → "Open an Account"**
2. Choose a broker (recommended: IC Markets, FXCM, XM)
3. Select **"Demo Account"**
4. Fill in details:
   ```
   Name: [Your Name]
   Email: [Your Email] 
   Phone: [Your Phone]
   Leverage: 1:100 or 1:500
   Deposit: $10,000 (recommended)
   ```
5. Click **"Next"** and complete registration

### Step 3: Add GOLD Symbol
1. In MT5, open **"Market Watch"** (Ctrl+M)
2. Right-click → **"Symbols"**
3. Search for **"GOLD"** or **"XAUUSD"**
4. Double-click to add to Market Watch
5. You should see GOLD price updating

### Step 4: Test Connection
```bash
# In GOLD_TradingBot folder:
python
>>> import MetaTrader5 as mt5
>>> mt5.initialize()
True
>>> mt5.account_info()
# Should show your demo account details
>>> mt5.shutdown()
```

**✅ Success!** If you see account details, MT5 is ready.

---

## ⚙️ Configuration Setup

### Step 1: Basic Configuration
Open `config.yaml` in a text editor:

```yaml
# Basic settings for beginners
trading:
  mode: "demo"              # ← ALWAYS start with demo!
  capital_profile: "micro"  # ← Choose based on your capital

# Choose your capital profile:
# "micro"  = $10-100   (safest, 0.01 lot fixed)
# "small"  = $100-500  (0.01-0.05 lots)  
# "medium" = $500-2000 (0.01-0.20 lots)
# "large"  = $2000+    (0.01-1.0 lots)
```

### Step 2: MT5 Connection (Optional)
```yaml
# If you want to specify account details:
mt5:
  login: 12345678        # Your MT5 account number
  password: "your_pass"  # Your MT5 password  
  server: "YourBroker-Demo"  # Your broker server

# OR leave as 0 to use current MT5 connection:
mt5:
  login: 0      # Uses currently connected MT5 account
  password: ""
  server: ""
```

### Step 3: Risk Settings
```yaml
# Adjust risk based on your comfort level:
strategy:
  risk_per_trade_percent: 2.0  # 2% risk per trade (conservative)
  max_daily_trades: 5          # Max 5 trades per day
  max_daily_loss_percent: 10.0 # Stop if lose 10% in one day
  
  # Take Profit / Stop Loss (in pips)
  take_profit_pips: 50    # Profit target
  stop_loss_pips: 30      # Maximum loss per trade
```

---

## 🧪 First Test Run

### Step 1: Train Your First Model
```bash
# Double-click:
start_training.bat

# Choose option 3: Pipeline complet ⭐
# Press Enter to use sample data
```

**Expected Process:**
```
📊 Import des données CSV...
✅ 1000 bougies chargées
🔧 Calcul des indicateurs techniques...  
✅ 50+ indicateurs calculés
🤖 Entraînement du modèle ML avancé...
✅ Modèle entraîné avec 56.7% d'accuracy
📈 Backtesting en cours...
✅ ROI: +12.4% | Win Rate: 56.7%
💾 Modèle sauvegardé
```

### Step 2: Start Demo Trading
```bash
# Double-click:
run_bot.bat
```

**Expected Output:**
```
🚀 DÉMARRAGE DU BOT DE TRADING GOLD
✅ Connexion établie | Solde : 10000.00 USD  
🤖 Modèle chargé avec succès
📰 Aucune news importante dans les prochaines heures
✅ Bot prêt à trader GOLD !

🔍 Analyse du marché GOLD...
   Pas de signal de trading
⏸️  Trading en pause : Hors horaires de trading
```

### Step 3: Monitor Performance
Watch the logs for trading activity:
```bash
# Look for these patterns:
✅ Signal : BUY (confiance: 68%)
📈 Ouverture position BUY | Lots: 0.01
💼 Position 12345 fermée
✅ Profit: +15.50 USD
```

**To stop**: Press `Ctrl + C`

---

## 🔍 Troubleshooting

### Common Issues & Solutions

#### ❌ "Python is not recognized"
**Problem**: Python not in PATH
**Solution**:
1. Reinstall Python with "Add to PATH" checked
2. OR manually add Python to PATH:
   - Windows Key + R → `sysdm.cpl`
   - Advanced → Environment Variables
   - Add Python installation folder to PATH

#### ❌ "pip is not recognized"  
**Problem**: pip not installed
**Solution**:
```bash
# Download get-pip.py
python get-pip.py

# OR reinstall Python with pip included
```

#### ❌ "Module 'MetaTrader5' not found"
**Problem**: MT5 Python package not installed
**Solution**:
```bash
pip install MetaTrader5

# OR for specific version:
pip install MetaTrader5==5.0.45
```

#### ❌ "Failed to initialize MT5"
**Problem**: MetaTrader 5 not running or not connected
**Solutions**:
1. **Open MetaTrader 5** application
2. **Login** to your demo account  
3. **Add XAUUSD** symbol to Market Watch
4. **Restart the bot**

#### ❌ "Permission denied" errors
**Problem**: Windows security/permissions
**Solutions**:
1. **Run as Administrator**
2. **Disable antivirus** temporarily
3. **Add folder to antivirus exceptions**
4. **Check Windows Defender** SmartScreen

#### ❌ "No trading signals"
**Problem**: Model not finding good opportunities
**Solutions**:
1. **Wait longer** (signals are filtered for quality)
2. **Lower min_confidence** in config.yaml (try 0.55)
3. **Check market hours** (GOLD trades 24/5)
4. **Check for news** blocking trades

#### ❌ "Accuracy too low" 
**Problem**: Model performance below threshold
**Solutions**:
1. **Use more data** (6+ months of history)
2. **Try different timeframe** (H1 works best)
3. **Retrain with your broker's data**
4. **Adjust capital profile**

---

## 🔧 Advanced Setup Options

### Virtual Environment Setup
```bash
# Create isolated Python environment
python -m venv venv_goldbot

# Activate
venv_goldbot\Scripts\activate

# Install packages
pip install -r requirements.txt

# Deactivate when done
deactivate
```

### Multiple Broker Setup
```yaml
# config_icmarkets.yaml
mt5:
  login: 12345
  server: "ICMarkets-Demo"

# config_fxcm.yaml  
mt5:
  login: 67890
  server: "FXCM-Demo"
```

### Development Setup
```bash
# Install additional development tools
pip install pytest black flake8 mypy

# Run code formatter
black .

# Run linter
flake8 .

# Run type checker
mypy .
```

---

## ✅ Installation Checklist

Before you start trading:

**Basic Setup:**
- [ ] Python 3.8+ installed
- [ ] GOLD_TradingBot downloaded  
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Folders created (data/, models/, logs/)
- [ ] MetaTrader 5 installed and running

**Configuration:**
- [ ] config.yaml reviewed and customized
- [ ] Capital profile selected appropriately
- [ ] Mode set to "demo"
- [ ] Risk settings configured conservatively

**Testing:**
- [ ] Sample model trained successfully
- [ ] Backtest results > 5% ROI and > 50% win rate
- [ ] MT5 connection working
- [ ] XAUUSD symbol added to MT5
- [ ] Demo account funded

**First Run:**
- [ ] Bot starts without errors
- [ ] Bot connects to MT5 successfully
- [ ] Bot shows "ready to trade" message
- [ ] Can stop bot cleanly with Ctrl+C

**🎯 You're ready when all boxes are checked!**

---

## 🚀 Next Steps

1. **📚 Read the [Quick Start Guide](Quick-Start-Guide.md)**
2. **🎯 Complete your [First Trading Session](First-Run-Tutorial.md)**
3. **📊 Learn to [Understand Results](Understanding-Results.md)**
4. **⚙️ Master [Configuration](Configuration-Guide.md)**

---

**Need help?** Create an issue: [Get Support](https://github.com/mtanatinnyonja/GOLD_TradingBot/issues/new?template=question.md)