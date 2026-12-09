import pandas as pd
from config import BUY_THRESHOLD, SELL_THRESHOLD, MINIMUM_SCORE_GAP


def generate_signal(df):
    if len(df) < 205:
        return {
            "signal": "HOLD",
            "score": 0,
            "reason": "Insufficient candle data"
        }

    row = df.iloc[-1]
    previous = df.iloc[-2]

    buy = 0
    sell = 0
    reasons = []

    # EMA trend
    if row["EMA20"] > row["EMA50"] > row["EMA200"]:
        buy += 25
        reasons.append("Bullish EMA trend")

    elif row["EMA20"] < row["EMA50"] < row["EMA200"]:
        sell += 25
        reasons.append("Bearish EMA trend")

    # RSI
    if 50 < row["RSI"] < 70:
        buy += 15

    elif 30 < row["RSI"] < 50:
        sell += 15

    # ADX and directional confirmation
    if row["ADX"] >= 18:
        if row["PLUS_DI"] > row["MINUS_DI"]:
            buy += 20
        elif row["MINUS_DI"] > row["PLUS_DI"]:
            sell += 20

    # MACD
    if row["MACD_HIST"] > 0:
        buy += 20
    elif row["MACD_HIST"] < 0:
        sell += 20

    # Candle confirmation
    if row["BULLISH"]:
        buy += 20
    elif row["BEARISH"]:
        sell += 20

    # Final decision
    difference = abs(buy - sell)

    if buy >= BUY_THRESHOLD and difference >= MINIMUM_SCORE_GAP:
        signal = "BUY"
        score = buy

    elif sell >= SELL_THRESHOLD and difference >= MINIMUM_SCORE_GAP:
        signal = "SELL"
        score = sell

    else:
        signal = "HOLD"
        score = max(buy, sell)

    return {
        "signal": signal,
        "buy_score": buy,
        "sell_score": sell,
        "score": score,
        "reasons": reasons
    }
