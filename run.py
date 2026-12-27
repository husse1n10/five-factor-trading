"""Runs everything with one command.

    python run.py            practice data only (2022 and older)
    python run.py --final    the final test on the unseen data. Run it ONCE.
    python run.py --sample   made-up prices, to try the code without the files
"""

import sys

import pandas as pd

import backtest
import config
import data
import engine
import factors
import report
from sample import sample_market


def main(arguments):
    if arguments == []:
        folder, parts = "practice", {"Practice": practice_part()}
    elif arguments == ["--final"]:
        ask_before_final_test()             # stops here if the word is not typed
        folder = "final"
        parts = {"Practice": practice_part(), "Unseen": unseen_part()}
    elif arguments == ["--sample"]:
        folder, parts = "sample", {"Sample": sample_part()}
    else:
        raise SystemExit(__doc__)           # wrong option: show how to run it

    folder = config.RESULTS_FOLDER / folder
    report.save_report(parts, folder)
    for name, part in parts.items():
        report.add_to_log(name, part, log_path())
    print(report.main_table(parts))
    print(f"\nFull report: {folder / 'report.md'}")


def practice_part():
    market = data.load_market()
    show_last_days(market)
    start = market.index[config.TREND_DAYS]     # the long average needs 200 days
    return run_part(market, start)


def unseen_part():
    """Older days are used only to warm up the averages, not to trade."""
    market = data.load_market(include_unseen=True)
    start = market.index[market.index > pd.Timestamp(config.PRACTICE_END)][0]
    return run_part(market, start)


def sample_part():
    print("These prices are made up. The results mean nothing.\n")
    market = sample_market()
    return run_part(market, market.index[config.TREND_DAYS])


def run_part(market, start):
    """Run the full system, then run it again with each factor turned off."""
    decisions = engine.decide_all(market)
    trades, balance = backtest.run_backtest(market, decisions, start)

    without = {}
    for name in [*factors.VOTING_FACTORS, "news"]:
        fewer = engine.decide_all(market, turned_off=name)
        fewer_trades, fewer_balance = backtest.run_backtest(market, fewer, start)
        without[name] = {"trades": fewer_trades, "balance": fewer_balance}

    first_open = market["open"].loc[start]
    last_close = market["close"].iloc[-1]
    return {
        "trades": trades,
        "balance": balance,
        "decisions": decisions[decisions.index >= start],
        "without": without,
        "hold_percent": 100 * (last_close / first_open - 1),
    }


def show_last_days(market, days=5):
    """Print the last few days, so you can check one day by hand."""
    shown = pd.DataFrame({"close": market["close"], "vix": market["vix"]})
    for name, factor in factors.VOTING_FACTORS.items():
        shown[name] = factor(market)
    shown["news_next"] = factors.news_day(market)
    print(f"Practice data: {len(market)} days, "
          f"{market.index[0]:%Y-%m-%d} to {market.index[-1]:%Y-%m-%d}")
    print(shown.tail(days), "\n")


def ask_before_final_test():
    """Make it hard to look at the unseen data by accident."""
    print("This runs the unseen data. Do it once, after your rules are frozen.")
    print(f"Times the unseen data was used before: {times_unseen_was_used()}")
    if input("Type FROZEN to continue: ").strip() != "FROZEN":
        raise SystemExit("Stopped. The unseen data was not touched.")


def times_unseen_was_used():
    if not log_path().exists():
        return 0
    log = pd.read_csv(log_path())
    return int((log["part"] == "Unseen").sum())


def log_path():
    return config.RESULTS_FOLDER / "run_log.csv"


if __name__ == "__main__":
    main(sys.argv[1:])
