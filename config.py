# config.py

# -- API Configuration --
# In a real scenario, you would get these from a secure source
API_KEY = "YOUR_API_KEY"
API_SECRET = "YOUR_API_SECRET"

# -- Trading Parameters --
SYMBOL = "BTC/USDT"
RISK_PER_TRADE = 0.01  # 1% of account balance

# -- Timeframe Configuration --
HIGHER_TIMEFRAMES = ["4h", "1d"]
LOWER_TIMEFRAMES = ["15m", "1h"]
PRIMARY_LOWER_TIMEFRAME = "15m" # The timeframe for final signal confirmation

# -- Order Block Detection Parameters --
# This will be a placeholder for now. We will refine this.
# A higher number means we are looking for stronger moves.
SENSITIVITY = 400

# -- Risk Management --
STOP_LOSS_FACTOR = 1.1 # Multiplier for placing stop loss outside the OB
TAKE_PROFIT_RR = 2.0  # Risk-to-Reward ratio for take profit


