import os
from dotenv import load_dotenv
from binance.client import Client

# Load environment variables from .env file
load_dotenv()

# --- Binance Testnet API credentials ---
API_KEY = os.getenv("BINANCE_TESTNET_API_KEY", "")
API_SECRET = os.getenv("BINANCE_TESTNET_API_SECRET", "")

# --- Trading pair ---
SYMBOL = "BTCUSDT"

# --- Kline (candlestick) interval ---
KLINE_INTERVAL = Client.KLINE_INTERVAL_1MINUTE

# --- SMA strategy parameters ---
SMA_SHORT_PERIOD = 7   # Fast moving average window
SMA_LONG_PERIOD = 25   # Slow moving average window

# --- Trade parameters ---
TRADE_QUANTITY = 0.001  # Amount of BTC per trade

# --- Bot loop interval (seconds) ---
CHECK_INTERVAL = 60
