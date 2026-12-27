"""Plays the decisions day by day: entry, exit, size, costs and loss limits."""

import numpy as np
import pandas as pd

import config


def run_backtest(market, decisions, start=None):
    """Trade every day from start to the last day in the table.

    A decision is made after the close. The trade starts at the next open.
    Returns a table of trades and the balance at the end of each day.
    """
    atr = average_daily_move(market)
    first_row = first_trading_row(market, start)
    last_row = len(market) - 1

    balance = config.START_BALANCE      # closed trades only
    equity = balance                    # closed trades + the open trade
    highest = month_start = balance
    stopped_this_month = stopped_for_good = False
    trade = None
    trades, equity_by_day = [], {}

    for row in range(first_row, last_row + 1):
        today = market.iloc[row]

        if is_new_month(market.index, row):
            month_start = equity
            stopped_this_month = False

        # 1. Open a trade at today's open, using yesterday's decision.
        yesterday = decisions.iloc[row - 1]
        may_trade = not (stopped_this_month or stopped_for_good)
        if trade is None and may_trade and yesterday["action"] != "STAY OUT":
            trade = open_trade(yesterday, today, balance, atr.iloc[row - 1])

        # 2. Check if today closes the trade.
        equity = balance
        if trade:
            trade["days"] += 1
            exit_price, exit_reason = check_exit(trade, today)
            if exit_price is None and row == last_row:
                exit_price, exit_reason = today["close"], "end of test"

            if exit_price is None:
                equity = balance + profit(trade, today["close"])
            else:
                trades.append(close_trade(trade, today.name, exit_price,
                                          exit_reason, balance))
                balance += trades[-1]["profit"]
                equity = balance
                trade = None

        # 3. Check the loss limits at the end of the day.
        highest = max(highest, equity)
        if equity <= month_start * (1 - config.MAX_LOSS_MONTH):
            stopped_this_month = True
        if equity <= highest * (1 - config.MAX_LOSS_TOTAL):
            stopped_for_good = True
        equity_by_day[today.name] = equity

    return pd.DataFrame(trades), pd.Series(equity_by_day, name="balance")


def open_trade(decision, today, balance, atr):
    """Start a trade at today's open. Returns None if we can't buy one share."""
    price = today["open"]
    shares = position_size(balance, price, atr)
    if shares == 0:
        return None
    side = 1 if decision["action"] == "BUY" else -1   # +1 earns when price rises
    return {
        "action": decision["action"],
        "side": side,
        "shares": shares,
        "entry_day": today.name,
        "entry": price,
        "stop": price - side * config.STOP_ATR * atr,
        "target": price + side * config.TARGET_ATR * atr,
        "days": 0,
        "reason": decision["reason"],
    }


def close_trade(trade, day, price, exit_reason, balance):
    """Add the exit details to the trade."""
    dollars = profit(trade, price)
    return {
        **trade,
        "exit_day": day,
        "exit": price,
        "exit_reason": exit_reason,
        "profit": dollars,
        "profit_percent": 100 * dollars / balance,
    }


def position_size(balance, price, atr):
    """How many shares, so that a hit on the stop loses 0.5% of the balance."""
    risk_in_dollars = balance * config.RISK_PER_TRADE
    stop_distance = config.STOP_ATR * atr
    shares_by_risk = risk_in_dollars / stop_distance
    shares_we_can_pay = balance / price
    return int(min(shares_by_risk, shares_we_can_pay))   # int() rounds down


def check_exit(trade, day):
    """Return the exit price and the reason, or (None, None) to stay in.

    The stop is checked first. We only have daily prices, so if the stop and
    the target are both hit, we can't know which came first. We take the loss.
    """
    side, stop, target = trade["side"], trade["stop"], trade["target"]
    if side == 1:       # BUY: a low price hurts, a high price helps
        stop_hit, target_hit = day["low"] <= stop, day["high"] >= target
        opened_past_stop = day["open"] < stop
    else:               # SELL: a high price hurts, a low price helps
        stop_hit, target_hit = day["high"] >= stop, day["low"] <= target
        opened_past_stop = day["open"] > stop

    if stop_hit:
        # A gap can jump past the stop. Then we only get the open price.
        return (day["open"] if opened_past_stop else stop), "stop loss"
    if target_hit:
        return target, "take profit"
    if trade["days"] >= config.MAX_DAYS:
        return day["close"], "time limit"
    return None, None


def profit(trade, price):
    """Profit in dollars if the trade closes at this price, after costs."""
    move = (price - trade["entry"]) * trade["side"]
    cost = (trade["entry"] + price) * config.COST
    return trade["shares"] * (move - cost)


def average_daily_move(market):
    """ATR: the average size of a daily move, counting jumps from the last close."""
    last_close = market["close"].shift(1)
    highest = np.maximum(market["high"], last_close)
    lowest = np.minimum(market["low"], last_close)
    return (highest - lowest).rolling(config.ATR_DAYS).mean()


def first_trading_row(market, start):
    """The first row we may trade. Row 0 has no day before it to decide on."""
    if start is None:
        return config.ATR_DAYS + 1
    return max(market.index.searchsorted(pd.Timestamp(start)), 1)


def is_new_month(days, row):
    return days[row].month != days[row - 1].month
