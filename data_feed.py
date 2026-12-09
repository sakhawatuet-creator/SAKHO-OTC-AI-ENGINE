import pandas as pd


REQUIRED_COLUMNS = [
    "open",
    "high",
    "low",
    "close"
]


def load_candles(file_path):

    df = pd.read_csv(file_path)

    # Normalize column names
    df.columns = [
        col.strip().lower()
        for col in df.columns
    ]

    # Validate candle data
    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    # Convert prices to numeric
    for col in REQUIRED_COLUMNS:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df = df.dropna(
        subset=REQUIRED_COLUMNS
    )

    # Validate OHLC structure
    valid = (
        (df["high"] >= df["low"]) &
        (df["high"] >= df["open"]) &
        (df["high"] >= df["close"]) &
        (df["low"] <= df["open"]) &
        (df["low"] <= df["close"])
    )

    df = df[valid].reset_index(drop=True)

    if len(df) < 250:
        raise ValueError(
            "At least 250 valid candles required"
        )

    return df
