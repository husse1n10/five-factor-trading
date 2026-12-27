import pandas as pd
import pytest

import report


def make_part():
    """A tiny result with easy numbers: up 1%, down 2%, up 0.2%."""
    days = pd.to_datetime(["2020-01-02", "2020-01-31", "2020-02-28", "2020-03-31"])
    balance = pd.Series([100_000, 101_000, 98_980, 99_177.96], index=days)
    trades = pd.DataFrame({
        "action": ["BUY", "SELL", "BUY"],
        "profit": [1_000, -2_020, 197.96],
        "profit_percent": [1.0, -2.0, 0.2],
    })
    return {"trades": trades, "balance": balance, "hold_percent": 5.0}


def test_summary_numbers():
    summary = report.summarise(make_part())
    assert summary["profit"] == pytest.approx(-0.82, abs=0.01)
    assert summary["win_rate"] == pytest.approx(66.67, abs=0.01)
    assert summary["largest_drop"] == pytest.approx(-2.0)
    assert summary["trades"] == 3
    assert summary["worst_trade"] == -2.0


def test_month_profit_starts_from_the_start_balance():
    months = report.profit_by(make_part()["balance"], "month")
    assert months.round(2).tolist() == [1.0, -2.0, 0.2]


def test_months_on_target_are_counted():
    summary = report.summarise(make_part())
    assert summary["months"] == 3
    assert summary["months_on_target"] == 1        # only January made 0.5%
    assert summary["worst_month"] == pytest.approx(-2.0)


def test_summary_works_with_no_trades():
    part = make_part()
    part["trades"] = pd.DataFrame()
    part["balance"][:] = 100_000
    summary = report.summarise(part)
    assert summary["trades"] == 0
    assert summary["profit"] == 0


def test_largest_drop_counts_a_loss_on_the_first_day():
    part = make_part()
    part["balance"][:] = 99_000
    assert report.summarise(part)["largest_drop"] == pytest.approx(-1.0)


def test_table_is_markdown():
    text = report.table(["Year", "Profit"], [[2020, "+1.00%"]])
    assert text == "| Year | Profit |\n|---|---|\n| 2020 | +1.00% |"


def test_dollars_put_the_minus_first():
    assert report.dollars(-2323.4) == "-$2,323"
    assert report.dollars(4063) == "$4,063"
