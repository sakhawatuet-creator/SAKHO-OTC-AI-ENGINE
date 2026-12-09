import os
import json
import urllib.request
import urllib.parse

API_KEY = os.environ.get("OTCHARTS_API_KEY")

if not API_KEY:
    raise SystemExit("ERROR: API key not found")

params = urllib.parse.urlencode({
    "venue": "otc",
    "symbol": "EURUSD_otc",
    "tf": 5,
    "limit": 5
})

url = "https://otcharts.com/v1/candles?" + params

request = urllib.request.Request(
    url,
    headers={
        "Authorization": "Bearer " + API_KEY,
        "User-Agent": "SAKHO-5S-Engine/1.0"
    }
)

try:
    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode())

    candles = data.get("candles", [])

    if not candles:
        raise SystemExit("No candles returned")

    print("SAKHO CONNECTION: SUCCESS")
    print("PAIR: EUR/USD OTC")
    print("TIMEFRAME: 5 SECONDS")
    print("CANDLES RECEIVED:", len(candles))

    for candle in candles:
        print({
            "time": candle.get("time"),
            "open": candle.get("open"),
            "high": candle.get("high"),
            "low": candle.get("low"),
            "close": candle.get("close")
        })

except Exception as error:
    raise SystemExit("CONNECTION FAILED: " + str(error))
