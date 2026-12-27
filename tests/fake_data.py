"""Made-up prices for the tests, so no test ever touches real results."""

import pandas as pd


def make_market(closes, vix=20.0, volume=1_000, start="2020-01-01"):
    """Build a clean table from a list of closes. Each day opens at its close."""
    closes = pd.Series(closes, dtype=float)
    closes.index = pd.bdate_range(start, periods=len(closes))
    return pd.DataFrame({
        "open": closes,
        "high": closes + 1,
        "low": closes - 1,
        "close": closes,
        "volume": volume,
        "vix": vix,
        "news_count": 0,
    })
