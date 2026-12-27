import pandas as pd
import pytest

import backtest
import config
from tests.fake_data import make_market


def make_trade(action="BUY"):
    """A trade at 100, with the stop 4 away and the target 6 away."""
    side = 1 if action == "BUY" else -1
    return {"action": action, "side": side, "shares": 100, "entry": 100.0,
            "stop": 100 - 4 * side, "target": 100 + 6 * side, "days": 1}


def make_day(open=100, high=101, low=99, close=100):
    return pd.Series({"open": open, "high": high, "low": low, "close": close})


def always(market, action):
    """The same decision every day."""
    return pd.DataFrame({"action": action, "reason": "test"}, index=market.index)


def only_on(market, row, action):
    """One decision on one row, STAY OUT on every other day."""
    decisions = always(market, "STAY OUT")
    decisions.iloc[row, 0] = action
    return decisions


# --- exits -------------------------------------------------------------

def test_stop_wins_when_stop_and_target_are_hit_on_the_same_day():
    wild_day = make_day(high=110, low=90)
    assert backtest.check_exit(make_trade("BUY"), wild_day) == (96, "stop loss")
    assert backtest.check_exit(make_trade("SELL"), wild_day) == (104, "stop loss")


def test_target_is_hit():
    assert backtest.check_exit(make_trade("BUY"), make_day(high=107)) == (106, "take profit")
    assert backtest.check_exit(make_trade("SELL"), make_day(low=93)) == (94, "take profit")


def test_gap_past_the_stop_exits_at_the_open():
    gap_down = make_day(open=90, high=92, low=88, close=91)
    assert backtest.check_exit(make_trade("BUY"), gap_down) == (90, "stop loss")
    gap_up = make_day(open=110, high=112, low=109, close=111)
    assert backtest.check_exit(make_trade("SELL"), gap_up) == (110, "stop loss")


def test_trade_closes_after_the_time_limit():
    trade = make_trade()
    trade["days"] = config.MAX_DAYS
    assert backtest.check_exit(trade, make_day(close=101)) == (101, "time limit")


def test_quiet_day_keeps_the_trade_open():
    assert backtest.check_exit(make_trade(), make_day()) == (None, None)


# --- size, cost and profit ---------------------------------------------

def test_size_follows_the_risk_rule():
    # 100,000 x 0.005 = 500 dollars of risk. The stop is 2 x 2 = 4 away.
    assert backtest.position_size(100_000, price=100, atr=2) == 125


def test_size_is_never_more_than_the_balance_can_pay():
    shares = backtest.position_size(100_000, price=100, atr=0.01)
    assert shares * 100 <= 100_000


def test_profit_takes_off_the_cost_of_entry_and_exit():
    # 100 shares, 100 to 106: 600 profit. Cost: 0.0002 x (10,000 + 10,600).
    assert backtest.profit(make_trade("BUY"), 106) == pytest.approx(600 - 4.12)
    assert backtest.profit(make_trade("SELL"), 106) == pytest.approx(-600 - 4.12)


# --- the whole loop ----------------------------------------------------

def test_trade_enters_at_the_next_open():
    market = make_market([100] * 30)
    market.iloc[21, market.columns.get_loc("open")] = 100.5
    trades, _ = backtest.run_backtest(market, only_on(market, 20, "BUY"))
    assert trades["entry_day"].iloc[0] == market.index[21]
    assert trades["entry"].iloc[0] == 100.5


def test_normal_stop_loses_about_half_a_percent():
    market = make_market([100] * 22 + [97] * 8)       # low of 96 hits the stop
    trades, balance = backtest.run_backtest(market, only_on(market, 20, "BUY"))
    assert trades["exit_reason"].tolist() == ["stop loss"]
    loss = 1 - balance.iloc[-1] / config.START_BALANCE
    assert loss == pytest.approx(0.005, abs=0.0003)


def test_trade_is_held_for_ten_days():
    market = make_market([100] * 40)
    trades, _ = backtest.run_backtest(market, only_on(market, 20, "BUY"))
    assert trades["exit_day"].iloc[0] == market.index[30]     # rows 21 to 30


def test_profit_percent_is_of_the_balance_before_the_trade():
    market = make_market([100] * 22 + [97] * 8)
    trades, _ = backtest.run_backtest(market, only_on(market, 20, "BUY"))
    expected = 100 * trades["profit"].iloc[0] / config.START_BALANCE
    assert trades["profit_percent"].iloc[0] == pytest.approx(expected)


def test_open_trade_is_closed_on_the_last_day():
    market = make_market([100] * 25)
    trades, _ = backtest.run_backtest(market, only_on(market, 20, "BUY"))
    assert trades["exit_reason"].tolist() == ["end of test"]


def test_balance_changes_by_the_sum_of_all_trades():
    market = make_market([100 + (i % 7) for i in range(120)])
    trades, balance = backtest.run_backtest(market, always(market, "BUY"))
    total = balance.iloc[-1] - config.START_BALANCE
    assert len(trades) > 1
    assert total == pytest.approx(trades["profit"].sum())


def falling_market(days):
    """The price falls 2 dollars a day, so a BUY trade hits its stop every time."""
    return make_market([400 - 2 * day for day in range(days)])


def worst_month(market):
    trades, _ = backtest.run_backtest(market, always(market, "BUY"))
    months = trades["exit_day"].dt.to_period("M")
    return trades["profit"].groupby(months).sum().min() / config.START_BALANCE


def test_no_new_trades_after_the_monthly_loss_limit(monkeypatch):
    monkeypatch.setattr(config, "MAX_LOSS_TOTAL", 1.0)
    monkeypatch.setattr(config, "STOP_ATR", 1)        # a close stop: many losses
    market = falling_market(120)
    assert worst_month(market) > -0.036               # 3%, plus the last trade
    monkeypatch.setattr(config, "MAX_LOSS_MONTH", 1.0)
    assert worst_month(market) < -0.045               # much worse without it


def test_trading_starts_again_in_a_new_month(monkeypatch):
    monkeypatch.setattr(config, "MAX_LOSS_TOTAL", 1.0)
    monkeypatch.setattr(config, "STOP_ATR", 1)
    market = falling_market(120)
    trades, _ = backtest.run_backtest(market, always(market, "BUY"))
    assert trades["entry_day"].dt.month.nunique() >= 5


def test_trading_stops_after_the_overall_loss_limit(monkeypatch):
    monkeypatch.setattr(config, "MAX_LOSS_MONTH", 1.0)
    market = falling_market(150)
    trades, balance = backtest.run_backtest(market, always(market, "BUY"))
    lowest = balance.min() / config.START_BALANCE - 1
    assert -0.106 < lowest <= -0.10
    assert trades["entry_day"].max() < market.index[100]


def test_overall_limit_is_measured_from_the_highest_balance(monkeypatch):
    monkeypatch.setattr(config, "MAX_LOSS_MONTH", 1.0)
    monkeypatch.setattr(config, "MAX_LOSS_TOTAL", 0.05)
    up = [200 + 3 * day for day in range(120)]
    down = [up[-1] - 3 * day for day in range(1, 100)]
    market = make_market(up + down)
    trades, balance = backtest.run_backtest(market, always(market, "BUY"))
    assert balance.max() > 1.05 * config.START_BALANCE
    assert balance.iloc[-1] > config.START_BALANCE       # stopped while still up
    assert trades["entry_day"].max() < market.index[-20]


def test_size_uses_the_move_known_before_the_open():
    market = make_market([100] * 40)
    market.iloc[21, market.columns.get_loc("high")] = 105     # a big entry day
    trades, _ = backtest.run_backtest(market, only_on(market, 20, "BUY"))
    assert trades["stop"].iloc[0] == 96                       # 100 - 2 x 2


def test_start_day_begins_with_a_fresh_balance():
    market = make_market([100] * 60)
    start = market.index[40]
    trades, balance = backtest.run_backtest(market, always(market, "BUY"), start)
    assert balance.index[0] == start
    assert trades["entry_day"].min() == start
