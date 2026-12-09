import pandas as pd
from datetime import datetime, timezone

CANDLE_SECONDS = 5
MAX_DATA_AGE_SECONDS = 15

REQUIRED_COLUMNS = [
    "timestamp",
    "open",
    "high",
    "low",
    "close"
]


def validate_5s_data(data):

    if not isinstance(data, pd.DataFrame):
        raise ValueError("Data must be a pandas DataFrame")

    if len(data) < 50:
        raise ValueError("At least 50 candles are required")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in data.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = data.copy()

    # Convert timestamps
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="coerce"
    )

    if df["timestamp"].isna().any():
        raise ValueError("Invalid candle timestamps")

    # Convert prices to numeric
    for col in ["open", "high", "low", "close"]:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    if df[REQUIRED_COLUMNS[1:]].isna().any().any():
        raise ValueError("Invalid candle prices")

    # Sort candles
    df = df.sort_values("timestamp")

    # Reject duplicate candles
    if df["timestamp"].duplicated().any():
        raise ValueError("Duplicate candles detected")

    # Validate OHLC structure
    if (df["high"] < df["low"]).any():
        raise ValueError("High cannot be below Low")

    if (df["high"] < df["open"]).any():
        raise ValueError("High cannot be below Open")

    if (df["high"] < df["close"]).any():
        raise ValueError("High cannot be below Close")

    if (df["low"] > df["open"]).any():
        raise ValueError("Low cannot be above Open")

    if (df["low"] > df["close"]).any():
        raise ValueError("Low cannot be above Close")

    # Check 5-second intervals
    intervals = df["timestamp"].diff().dropna()

    if not (intervals.dt.total_seconds() == CANDLE_SECONDS).all():
        raise ValueError("Data is not continuous 5-second candles")

    # Reject unfinished candles
    now = datetime.now(timezone.utc)

    candle_end = (
        df["timestamp"].iloc[-1]
        + pd.Timedelta(seconds=CANDLE_SECONDS)
    )

    if candle_end > now:
        raise ValueError("Latest candle is not completed")

    # Reject stale data
    age = (
        pd.Timestamp(now) - candle_end
    ).total_seconds()

    if age > MAX_DATA_AGE_SECONDS:
        raise ValueError("Feed data is stale")

    return df.reset_index(drop=True)


def feed_status(data):

    try:
        validated = validate_5s_data(data)

        return {
            "status": "READY",
            "candles": len(validated),
            "timeframe": "5 seconds",
            "message": "Data validation successful"
        }

    except Exception as error:

        return {
            "status": "REJECTED",
            "message": str(error)
        }
