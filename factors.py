"""The five factors. One short function each.

The first four return a vote for every day:
    +1 good for buying,  -1 good for selling,  0 no opinion.
The fifth, news_day, can only block a new trade.

Every vote uses today's close and older days. Nothing from the future.
"""

import config


def trend(market):
    """Is the price above its 200-day average? Big moves often last for months."""
    close = market["close"]
    average = close.rolling(config.TREND_DAYS).mean()
    return vote(good=close > average, bad=close < average)


def dip(market):
    """Where is today in the last 5 closes? Fast moves often come back a little."""
    close = market["close"]
    lowest = close.rolling(config.DIP_DAYS).min()
    highest = close.rolling(config.DIP_DAYS).max()
    place = (close - lowest) / (highest - lowest)   # 0 = lowest, 1 = highest
    return vote(good=place <= config.DIP_LOW, bad=place >= config.DIP_HIGH)


def fear(market):
    """Is VIX above its 20-day average? Rising fear often comes with falling prices."""
    vix = market["vix"]
    average = vix.rolling(config.FEAR_DAYS).mean()
    return vote(good=vix < average, bad=vix > average)


def volume(market):
    """Was there more volume on up days or on down days? It shows the stronger side."""
    change = market["close"].diff()
    up = market["volume"].where(change > 0, 0).rolling(config.VOLUME_DAYS).sum()
    down = market["volume"].where(change < 0, 0).rolling(config.VOLUME_DAYS).sum()
    return vote(good=up > down, bad=up < down)


def news_day(market):
    """Is there big news before the end of the next trading day?

    news_count goes up by one at each news date. So if the next row has a
    higher count than today, news is coming. This also catches news on a day
    when the market is closed, like a jobs report on Good Friday.
    Looking at the next row is fair here: news dates are published in advance.
    The very last row has no next day, so it is always False.
    """
    return market["news_count"].shift(-1) > market["news_count"]


def vote(good, bad):
    """+1 where good is true, -1 where bad is true, 0 everywhere else."""
    return good.astype(int) - bad.astype(int)


# To add a new factor: write one function above, then add one line here.
VOTING_FACTORS = {
    "trend": trend,
    "dip": dip,
    "fear": fear,
    "volume": volume,
}
