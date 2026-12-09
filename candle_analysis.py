import pandas as pd


def analyze_candles(df):
    df = df.copy()

    # Candle direction
    df["BULLISH"] = df["close"] > df["open"]
    df["BEARISH"] = df["close"] < df["open"]

    # Candle body and wicks
    df["BODY"] = (df["close"] - df["open"]).abs()

    df["UPPER_WICK"] = (
        df["high"] - df[["open", "close"]].max(axis=1)
    )

    df["LOWER_WICK"] = (
        df[["open", "close"]].min(axis=1) - df["low"]
    )

    df["RANGE"] = df["high"] - df["low"]

    # Avoid division by zero
    safe_range = df["RANGE"].replace(0, float("nan"))

    df["BODY_RATIO"] = df["BODY"] / safe_range

    # Pin bar detection
    df["BULLISH_PIN"] = (
        (df["LOWER_WICK"] >= df["BODY"] * 2) &
        (df["UPPER_WICK"] <= df["BODY"])
    )

    df["BEARISH_PIN"] = (
        (df["UPPER_WICK"] >= df["BODY"] * 2) &
        (df["LOWER_WICK"] <= df["BODY"])
    )

    # Engulfing patterns
    previous_open = df["open"].shift(1)
    previous_close = df["close"].shift(1)

    df["BULLISH_ENGULFING"] = (
        (previous_close < previous_open) &
        (df["close"] > df["open"]) &
        (df["open"] <= previous_close) &
        (df["close"] >= previous_open)
    )

    df["BEARISH_ENGULFING"] = (
        (previous_close > previous_open) &
        (df["close"] < df["open"]) &
        (df["open"] >= previous_close) &
        (df["close"] <= previous_open)
    )

    # Consecutive candle direction
    df["TWO_BULLISH"] = (
        df["BULLISH"] & df["BULLISH"].shift(1)
    )

    df["TWO_BEARISH"] = (
        df["BEARISH"] & df["BEARISH"].shift(1)
    )

    return df
