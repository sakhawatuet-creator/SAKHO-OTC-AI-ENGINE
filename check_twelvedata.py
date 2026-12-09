import os
import json
import urllib.request
import urllib.parse
import pandas as pd

from main import run_engine

API_KEY = os.environ.get("TWELVE_DATA_API_KEY")

if not API_KEY:
    raise SystemExit("ERROR: Twelve Data key missing")

params = urllib.parse.urlencode({
    "symbol": "EUR/USD",
    "interval": "5min",
    "outputsize": 300,
    "timezone": "UTC"
})

url = "https://api.twelvedata.com/time_series?" + params

request = urllib.request.Request(
    url,
    headers={
        "Authorization": "apikey " + API_KEY,
        "User-Agent": "SAKHO-ENGINE/1.0"
    }
)

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode())

    if data.get("status") == "error":
        raise Exception(data.get("message", "API error"))

    values = data.get("values", [])

    if len(values) < 250:
        raise Exception(
            f"Only {len(values)} candles received; need 250"
        )

    df = pd.DataFrame(values)

    df = df.rename(columns={
        "datetime": "time"
    })

    for col in ["open", "high", "low", "close"]:
        df[col] = pd.to_numeric(df[col], errors="raise")

    df = df.sort_values("time").reset_index(drop=True)

    df[["open", "high", "low", "close"]].to_csv(
        "candles.csv", index=False
    )

    result = run_engine("candles.csv", "M5")

    print("================================")
    print("SAKHO TWELVE DATA CONNECTION OK")
    print("PAIR: EUR/USD")
    print("TIMEFRAME: M5")
    print("CANDLES:", len(df))
    print("LATEST CANDLE:", df.iloc[-1]["time"])
    print("SIGNAL:", result["signal"])
    print("BUY SCORE:", result.get("buy_score", 0))
    print("SELL SCORE:", result.get("sell_score", 0))
    print("REASON:", result.get("reasons", result.get("reason", "")))
    print("================================")

except Exception as error:
    raise SystemExit("SAKHO CONNECTION FAILED: " + str(error))
