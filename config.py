# SAKHO OTC AI SIGNAL ENGINE
# Version 1.0

BOT_NAME = "SAKHO OTC AI ENGINE"
VERSION = "1.0"

# Trading timeframes
TIMEFRAMES = ["M1", "M5"]

# Trading pairs
PAIRS = [
    "EUR/USD",
    "GBP/USD",
    "USD/JPY",
    "AUD/USD",
    "USD/CHF",
    "EUR/JPY"
]

# Technical indicators
EMA_FAST = 20
EMA_MEDIUM = 50
EMA_SLOW = 200

RSI_PERIOD = 14
ADX_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

# Signal configuration
BUY_THRESHOLD = 80
SELL_THRESHOLD = 80
MINIMUM_SCORE_GAP = 10

# Trading settings
EXPIRY_MINUTES = 1
MINIMUM_CANDLES = 250

# Signal options
SIGNALS = ["BUY", "SELL", "HOLD"]

# Safety
LIVE_TRADING = False
MARTINGALE = False
