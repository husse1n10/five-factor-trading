"""Reads the three files, cleans them, and joins them into one table."""

import pandas as pd

import config

NUMBER_COLUMNS = ["open", "high", "low", "close", "volume"]


def load_market(folder=config.DATA_FOLDER, include_unseen=False):
    """Return one table, one row per trading day, oldest day first.

    Unseen rows are cut off here, before anything else can use them.
    Only the final test asks for them, with include_unseen=True.
    """
    market = read_spy(folder)
    if not include_unseen:
        market = market[market.index <= pd.Timestamp(config.PRACTICE_END)]

    market = remove_bad_rows(market)
    # If VIX has no value for a day, use the last value before it.
    market["vix"] = read_vix(folder).reindex(market.index, method="ffill")
    market["news_count"] = count_news(market.index, read_news_dates(folder))
    return market


def read_spy(folder):
    """Read the Nasdaq file. It is newest first, so sort it."""
    raw = read_csv(folder, config.SPY_FILE)
    prices = pd.DataFrame({
        "open": to_number(raw["Open"]),
        "high": to_number(raw["High"]),
        "low": to_number(raw["Low"]),
        "close": to_number(raw["Close/Last"]),
        "volume": to_number(raw["Volume"]),
    })
    prices.index = pd.to_datetime(raw["Date"], format="%m/%d/%Y")
    return prices.sort_index()


def read_vix(folder):
    """Read the Cboe file. We only need the closing value."""
    raw = read_csv(folder, config.VIX_FILE)
    vix = to_number(raw["CLOSE"])
    vix.index = pd.to_datetime(raw["DATE"], format="%m/%d/%Y")
    return vix.sort_index()


def read_news_dates(folder):
    raw = read_csv(folder, config.NEWS_FILE)
    return pd.to_datetime(raw["date"], format="%Y-%m-%d").sort_values()


def count_news(days, news_dates):
    """For each day, count the news dates up to and including that day."""
    return news_dates.searchsorted(days, side="right")


def remove_bad_rows(market):
    """Remove days with a missing number, or a high below the low.

    We remove the day and do not guess, because a guess is not a real price.
    """
    missing = market[NUMBER_COLUMNS].isna().any(axis=1)
    impossible = market["high"] < market["low"]
    bad = missing | impossible
    for day in market.index[bad]:
        print(f"Removed a bad row in the SPY file: {day:%Y-%m-%d}")
    return market[~bad].copy()


def read_csv(folder, name):
    """Read a file as text. Stop with a clear message if it is missing."""
    path = folder / name
    if not path.exists():
        raise SystemExit(f"Cannot find {path}. See step 3 in README.md.")
    return pd.read_csv(path, dtype=str)


def to_number(column):
    """Turn text like "$1,234.50" into 1234.5. Text like "N/A" becomes empty."""
    clean = column.str.replace("$", "", regex=False)
    clean = clean.str.replace(",", "", regex=False)
    return pd.to_numeric(clean, errors="coerce")
