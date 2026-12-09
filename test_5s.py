import unittest
import pandas as pd
import numpy as np

from datetime import datetime, timezone, timedelta

from feed_5s import validate_5s_data
from engine_5s import generate_signal


def create_test_candles(count=60):

    now = datetime.now(timezone.utc)

    start = now - timedelta(seconds=count * 5 + 5)

    timestamps = [
        start + timedelta(seconds=i * 5)
        for i in range(count)
    ]

    prices = [
        1.10000 + i * 0.00002
        + np.sin(i / 2) * 0.00003
        for i in range(count)
    ]

    data = []

    for i, price in enumerate(prices):

        previous = prices[i - 1] if i > 0 else price

        data.append({
            "timestamp": timestamps[i],
            "open": previous,
            "high": max(previous, price) + 0.00002,
            "low": min(previous, price) - 0.00002,
            "close": price
        })

    return pd.DataFrame(data)


class TestSakho5SEngine(unittest.TestCase):

    def test_candle_validation(self):

        data = create_test_candles()

        result = validate_5s_data(data)

        self.assertEqual(len(result), 60)

    def test_signal_generation(self):

        data = create_test_candles()

        result = generate_signal(data)

        self.assertIn(
            result["signal"],
            ["BUY", "SELL", "HOLD"]
        )

        self.assertGreaterEqual(result["buy_score"], 0)
        self.assertLessEqual(result["buy_score"], 100)

        self.assertGreaterEqual(result["sell_score"], 0)
        self.assertLessEqual(result["sell_score"], 100)

    def test_insufficient_candles(self):

        data = create_test_candles(20)

        result = generate_signal(data)

        self.assertEqual(result["signal"], "HOLD")


if __name__ == "__main__":

    unittest.main()
