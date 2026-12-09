import pandas as pd
import numpy as np


# SAKHO 5-SECOND ENGINE
TIMEFRAME_SECONDS = 5
MIN_CANDLES = 50
SIGNAL_THRESHOLD = 80
MIN_SCORE_GAP = 10


def calculate_indicators(df):
    df = df.copy()

    close = df["close"]
    high = df["high"]
    low = df["low"]

    # Moving averages
    df["EMA20"] = close.ewm(
        span=20, adjust=False
    ).mean()

    df["EMA50"] = close.ewm(
        span=50, adjust=False
    ).mean()

    # RSI
    delta = close.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14, adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14, adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df["RSI"] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = close.ewm(
        span=12, adjust=False
    ).mean()

    ema26 = close.ewm(
        span=26, adjust=False
    ).mean()

    df["MACD"] = ema12 - ema26

    df["MACD_SIGNAL"] = df["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    return df


def generate_signal(df):

    if len(df) < MIN_CANDLES:
        return {
            "signal": "HOLD",
            "reason": "Not enough candles",
            "buy_score": 0,
            "sell_score": 0
        }

    df = calculate_indicators(df)

    row = df.iloc[-1]

    buy = 0
    sell = 0

    # EMA trend: 25 points
    if row["EMA20"] > row["EMA50"]:
        buy += 25
    elif row["EMA20"] < row["EMA50"]:
        sell += 25

    # RSI: 20 points
    if 50 < row["RSI"] < 70:
        buy += 20
    elif 30 < row["RSI"] < 50:
        sell += 20

    # MACD: 25 points
    if row["MACD"] > row["MACD_SIGNAL"]:
        buy += 25
    elif row["MACD"] < row["MACD_SIGNAL"]:
        sell += 25

    # Latest candle direction: 20 points
    if row["close"] > row["open"]:
        buy += 20
    elif row["close"] < row["open"]:
        sell += 20

    # Short-term momentum: 10 points
    if row["close"] > df.iloc[-2]["close"]:
        buy += 10
    elif row["close"] < df.iloc[-2]["close"]:
        sell += 10

    # Final decision
    if (
        buy >= SIGNAL_THRESHOLD
        and buy - sell >= MIN_SCORE_GAP
    ):
        signal = "BUY"

    elif (
        sell >= SIGNAL_THRESHOLD
        and sell - buy >= MIN_SCORE_GAP
    ):
        signal = "SELL"

    else:
        signal = "HOLD"

    return {
        "signal": signal,
        "buy_score": buy,
        "sell_score": sell,
        "rsi": round(float(row["RSI"]), 2),
        "ema20": float(row["EMA20"]),
        "ema50": float(row["EMA50"]),
        "macd": float(row["MACD"]),
        "timestamp": str(df.index[-1])
    }
