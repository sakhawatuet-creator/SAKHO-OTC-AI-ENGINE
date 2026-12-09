import pandas as pd

from indicators import calculate_indicators
from candle_analysis import analyze_candles
from signal_engine import generate_signal


def run_engine(file_path, timeframe="M1"):

    try:
        df = pd.read_csv(file_path)

        required = ["open", "high", "low", "close"]

        if not all(col in df.columns for col in required):
            raise ValueError("Missing OHLC candle columns")

        df = df[required].apply(pd.to_numeric, errors="coerce")
        df = df.dropna().reset_index(drop=True)

        if len(df) < 250:
            return {
                "signal": "HOLD",
                "reason": "Need at least 250 candles"
            }

        # Calculate indicators
        df = calculate_indicators(df)

        # Analyse candle patterns
        df = analyze_candles(df)

        # Generate signal
        result = generate_signal(df)

        result["timeframe"] = timeframe

        return result

    except Exception as error:

        return {
            "signal": "HOLD",
            "reason": str(error)
        }


if __name__ == "__main__":

    result = run_engine("candles.csv", "M1")

    print("\n===== SAKHO OTC AI ENGINE =====")
    print("Signal:", result["signal"])
    print("Score:", result.get("score", 0))
    print("BUY:", result.get("buy_score", 0))
    print("SELL:", result.get("sell_score", 0))
    print("Reason:", result.get("reason", "Analysis completed"))
    print("===============================\n")
