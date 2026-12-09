import argparse
import json
import pandas as pd

from feed_5s import validate_5s_data
from engine_5s import generate_signal


def run_engine(file_path):

    try:
        # Load candle data
        data = pd.read_csv(file_path)

        # Validate 5-second candles
        candles = validate_5s_data(data)

        # Generate signal
        result = generate_signal(candles)

        return {
            "engine": "SAKHO 5S AI",
            "status": "SUCCESS",
            **result
        }

    except Exception as error:

        return {
            "engine": "SAKHO 5S AI",
            "status": "ERROR",
            "message": str(error)
        }


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--file",
        required=True,
        help="Path to 5-second candle CSV"
    )

    args = parser.parse_args()

    result = run_engine(args.file)

    print(json.dumps(result, indent=4))
