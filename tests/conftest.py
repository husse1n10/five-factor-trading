"""Keep the plan's numbers during the tests.

The tests check that the rules work, not which numbers were chosen. So you
can change config.py, and the tests still pass.
"""

import pytest

import config

PLAN_NUMBERS = {
    "BUY_LINE": 0.5, "SELL_LINE": -0.5, "ALLOW_SELL": True,
    "STOP_ATR": 2, "TARGET_ATR": 3, "MAX_DAYS": 10, "ATR_DAYS": 14,
    "START_BALANCE": 100_000, "RISK_PER_TRADE": 0.005, "COST": 0.0002,
    "MAX_LOSS_MONTH": 0.03, "MAX_LOSS_TOTAL": 0.10, "MONTH_TARGET": 0.005,
}


@pytest.fixture(autouse=True)
def plan_numbers(monkeypatch):
    for name, number in PLAN_NUMBERS.items():
        monkeypatch.setattr(config, name, number)
