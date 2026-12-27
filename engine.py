"""Joins the factor votes into one decision, with the reason in words."""

import pandas as pd

import config
import factors


def decide(votes, news_next):
    """Decide for one day.

    votes is a dictionary like {"trend": 1, "dip": 0, "fear": -1, "volume": 1}.
    news_next is True when there is big news on the next trading day.
    Returns the action (BUY, SELL or STAY OUT) and the reason.
    """
    average = sum(votes.values()) / len(votes)

    if news_next:
        action = "STAY OUT"
    elif average >= config.BUY_LINE:
        action = "BUY"
    elif average <= config.SELL_LINE and config.ALLOW_SELL:
        action = "SELL"
    else:
        action = "STAY OUT"

    return action, explain(action, votes, average, news_next)


def explain(action, votes, average, news_next):
    """Write the reason as a short text."""
    parts = []
    for name, vote in votes.items():
        parts.append(f"{name} {vote:+d}" if vote else f"{name} 0")
    vote_text = ", ".join(parts).capitalize()
    news_text = "Big news" if news_next else "No big news"
    return (f"{action}. {vote_text}. Average {average:.2f}. "
            f"{news_text} on the next trading day.")


def decide_all(market, turned_off=None):
    """Decide for every day. turned_off is the name of one factor to skip."""
    votes = {}
    for name, factor in factors.VOTING_FACTORS.items():
        if name != turned_off:
            votes[name] = factor(market)
    votes = pd.DataFrame(votes)

    news_next = factors.news_day(market)
    if turned_off == "news":
        news_next[:] = False

    decisions = []
    for day in market.index:
        decisions.append(decide(votes.loc[day].to_dict(), news_next[day]))
    return pd.DataFrame(decisions, columns=["action", "reason"], index=market.index)
