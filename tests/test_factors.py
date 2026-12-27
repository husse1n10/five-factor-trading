import pandas as pd

import factors
from tests.fake_data import make_market


def test_trend_votes_with_the_long_average():
    rising = make_market(range(100, 310))
    falling = make_market(range(310, 100, -1))
    assert factors.trend(rising).iloc[-1] == 1
    assert factors.trend(falling).iloc[-1] == -1


def test_trend_gives_no_vote_before_200_days():
    assert factors.trend(make_market(range(100, 250))).iloc[-1] == 0


def test_dip_votes_against_the_last_move():
    assert factors.dip(make_market([110, 108, 106, 104, 100])).iloc[-1] == 1
    assert factors.dip(make_market([100, 104, 106, 108, 110])).iloc[-1] == -1
    assert factors.dip(make_market([100, 110, 104, 106, 105])).iloc[-1] == 0


def test_fear_votes_minus_one_when_vix_is_high():
    market = make_market([100] * 20)
    market["vix"] = [15.0] * 19 + [30.0]
    assert factors.fear(market).iloc[-1] == -1
    market["vix"] = [15.0] * 19 + [10.0]
    assert factors.fear(market).iloc[-1] == 1


def test_volume_votes_for_the_busier_side():
    closes = [100, 101] * 11                    # up, down, up, down ...
    market = make_market(closes)
    market["volume"] = [1_000, 5_000] * 11      # up days are busier
    assert factors.volume(market).iloc[-1] == 1
    market["volume"] = [5_000, 1_000] * 11      # down days are busier
    assert factors.volume(market).iloc[-1] == -1


def test_news_day_looks_at_the_next_trading_day():
    market = make_market([100, 100, 100, 100])
    market["news_count"] = [0, 0, 1, 1]         # news on the third day
    assert factors.news_day(market).tolist() == [False, True, False, False]
