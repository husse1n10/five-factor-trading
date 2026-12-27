import pandas as pd

import config
import engine
from sample import sample_market


def test_average_of_half_gives_buy():
    votes = {"trend": 1, "dip": 1, "fear": -1, "volume": 1}
    action, reason = engine.decide(votes, news_next=False)
    assert action == "BUY"
    assert reason == ("BUY. Trend +1, dip +1, fear -1, volume +1. "
                      "Average 0.50. No big news on the next trading day.")


def test_average_of_minus_half_gives_sell():
    votes = {"trend": -1, "dip": 0, "fear": -1, "volume": 0}
    assert engine.decide(votes, news_next=False)[0] == "SELL"


def test_weak_votes_stay_out():
    votes = {"trend": 1, "dip": 0, "fear": -1, "volume": 1}
    assert engine.decide(votes, news_next=False)[0] == "STAY OUT"


def test_news_day_blocks_the_trade():
    votes = {"trend": 1, "dip": 1, "fear": 1, "volume": 1}
    action, reason = engine.decide(votes, news_next=True)
    assert action == "STAY OUT"
    assert "Big news" in reason


def test_sell_switch_turns_sell_trades_off(monkeypatch):
    monkeypatch.setattr(config, "ALLOW_SELL", False)
    votes = {"trend": -1, "dip": -1, "fear": -1, "volume": -1}
    assert engine.decide(votes, news_next=False)[0] == "STAY OUT"


def test_future_prices_do_not_change_todays_decision():
    market = sample_market()
    before = engine.decide_all(market)

    today = market.index[300]
    changed = market.copy()
    price_columns = ["open", "high", "low", "close", "volume", "vix"]
    changed[price_columns] = changed[price_columns].astype(float)
    changed.loc[changed.index > today, price_columns] *= 3
    after = engine.decide_all(changed)

    pd.testing.assert_frame_equal(before.loc[:today], after.loc[:today])
    assert not before.equals(after)             # the change did reach later days


def test_a_factor_can_be_turned_off():
    decisions = engine.decide_all(sample_market(), turned_off="fear")
    assert "fear" not in decisions["reason"].iloc[-1].lower()


def test_news_factor_can_be_turned_off():
    market = sample_market()
    market["news_count"] = range(len(market))   # news every day
    actions = engine.decide_all(market)["action"].iloc[:-1]   # last day has no next day
    assert set(actions) == {"STAY OUT"}
    assert "BUY" in set(engine.decide_all(market, turned_off="news")["action"])
