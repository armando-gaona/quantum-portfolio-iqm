"""Market data: download adjusted prices (Yahoo Finance) and load them.

The prices are NOT included in this repository (Yahoo's terms do not allow redistribution).
Run `python data.py` once to download them into data/prices.csv.
The quantum part of the experiment does not need them: it can use data/statistics.json,
which holds the annual returns and covariances computed from those prices.
"""
import os

import pandas as pd

STOCKS = ["AAPL", "AMZN", "JPM", "JNJ", "XOM", "KO", "WMT", "CAT", "NEE", "VZ"]
INDEX = "^SP500TR"  # S&P 500 total return (dividends reinvested)
PRICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "prices.csv")


def download():
    import yfinance as yf

    # "end" is exclusive: 2026-12-01 gives data up to 30 Nov 2026
    p = yf.download(STOCKS + [INDEX], start="2021-12-01", end="2026-12-01",
                    auto_adjust=True, progress=False)["Close"]
    os.makedirs(os.path.dirname(PRICES_FILE), exist_ok=True)
    p[STOCKS + [INDEX]].to_csv(PRICES_FILE)


def has_prices():
    return os.path.exists(PRICES_FILE)


def load_prices():
    if not has_prices():
        raise FileNotFoundError("data/prices.csv not found. Run `python data.py` to download the prices.")
    return pd.read_csv(PRICES_FILE, index_col=0, parse_dates=True)


if __name__ == "__main__":
    download()
    p = load_prices()
    print("Trading days:", len(p), "| from", p.index[0].date(), "to", p.index[-1].date())
    print("Missing values per column:\n", p.isna().sum().to_string())
    print("Largest daily change per column:\n", p.pct_change().abs().max().round(3).to_string())
