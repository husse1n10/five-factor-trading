"""Turns the results into numbers, tables, one chart and report.md.

A "part" is the result of one test: Practice or Unseen. It is a dictionary
with trades, balance, hold_percent, decisions and without.
"""

import matplotlib
matplotlib.use("Agg")                   # save charts to a file, open no window
import matplotlib.pyplot as plt
import pandas as pd

import config

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# --- Numbers -----------------------------------------------------------

def summarise(part):
    """The main numbers of one test. Everything here is in percent or a count."""
    trades, balance = part["trades"], part["balance"]
    growth = balance.iloc[-1] / config.START_BALANCE
    years = len(balance) / 252              # about 252 trading days in a year
    months = profit_by(balance, "month")
    has_trades = len(trades) > 0
    return {
        "profit": 100 * (growth - 1),
        "profit_per_year": 100 * (growth ** (1 / years) - 1),
        "largest_drop": largest_drop(balance),
        "trades": len(trades),
        "win_rate": 100 * (trades["profit"] > 0).mean() if has_trades else 0,
        "worst_trade": trades["profit_percent"].min() if has_trades else 0,
        "months": len(months),
        "months_on_target": int((months >= 100 * config.MONTH_TARGET).sum()),
        "worst_month": months.min(),
    }


def largest_drop(balance):
    """The biggest fall from the highest balance so far, in percent."""
    highest = balance.cummax().clip(lower=config.START_BALANCE)
    return 100 * (balance / highest - 1).min()


def profit_by(balance, period):
    """Profit in percent for each "month" or "year"."""
    groups = balance.index.to_period("M" if period == "month" else "Y")
    end = balance.groupby(groups).last()
    start = end.shift(1, fill_value=config.START_BALANCE)
    return 100 * (end / start - 1)


# --- Tables ------------------------------------------------------------

def table(header, rows):
    """Build a table in Markdown, so it looks good on GitHub."""
    lines = [header, ["---"] * len(header)] + rows
    text = ["| " + " | ".join(str(cell) for cell in line) + " |" for line in lines]
    text[1] = text[1].replace(" ", "")
    return "\n".join(text)


def percent(number):
    return f"{number:+.2f}%"


def dollars(number):
    return f"-${-number:,.0f}" if number < 0 else f"${number:,.0f}"


def main_table(parts):
    """One column for each part, side by side."""
    numbers = [summarise(part) for part in parts.values()]
    holds = [percent(part["hold_percent"]) for part in parts.values()]
    return table(["Result", *parts], [
        ["Total profit", *[percent(n["profit"]) for n in numbers]],
        ["Profit per year", *[percent(n["profit_per_year"]) for n in numbers]],
        ["Just buying and holding SPY", *holds],
        ["Number of trades", *[n["trades"] for n in numbers]],
        ["Win rate", *[f"{n['win_rate']:.1f}%" for n in numbers]],
        ["Largest drop", *[percent(n["largest_drop"]) for n in numbers]],
    ])


def target_table(parts):
    """What we wanted, next to what happened."""
    numbers = [summarise(part) for part in parts.values()]
    on_target = [f"{n['months_on_target']} of {n['months']} months" for n in numbers]
    return table(["Rule", "Number", *parts], [
        ["Profit target per month", percent(100 * config.MONTH_TARGET), *on_target],
        ["Max loss per trade", percent(-100 * config.RISK_PER_TRADE),
         *["worst " + percent(n["worst_trade"]) for n in numbers]],
        ["Max loss per month", percent(-100 * config.MAX_LOSS_MONTH),
         *["worst " + percent(n["worst_month"]) for n in numbers]],
        ["Max loss overall", percent(-100 * config.MAX_LOSS_TOTAL),
         *["worst " + percent(n["largest_drop"]) for n in numbers]],
    ])


def side_table(parts):
    """BUY trades and SELL trades apart."""
    rows = []
    for name, part in parts.items():
        for action in ["BUY", "SELL"]:
            trades = part["trades"]
            if len(trades):
                trades = trades[trades["action"] == action]
            if len(trades) == 0:
                rows.append([name, action, 0, "-", "$0"])
                continue
            wins = 100 * (trades["profit"] > 0).mean()
            rows.append([name, action, len(trades), f"{wins:.1f}%",
                         dollars(trades["profit"].sum())])
    return table(["Part", "Trades", "Count", "Win rate", "Profit"], rows)


def factor_table(part):
    """Turn off one factor at a time. If profit falls, that factor helped."""
    full = summarise(part)
    rows = [["nothing (full system)", percent(full["profit"]),
             percent(full["largest_drop"]), full["trades"], "-"]]
    for name, part_without in part["without"].items():
        numbers = summarise(part_without)
        help_points = full["profit"] - numbers["profit"]
        answer = "Yes" if help_points > 0 else "No"
        rows.append([name, percent(numbers["profit"]),
                     percent(numbers["largest_drop"]), numbers["trades"],
                     f"{answer} ({help_points:+.2f} points)"])
    return table(["Turned off", "Total profit", "Largest drop", "Trades",
                  "Did the factor help?"], rows)


def year_table(parts):
    rows = []
    for name, part in parts.items():
        for year, profit in profit_by(part["balance"], "year").items():
            rows.append([name, year, percent(profit)])
    return table(["Part", "Year", "Profit"], rows)


def month_table(parts):
    """One row for each year, one column for each month."""
    rows = []
    for part in parts.values():
        months = profit_by(part["balance"], "month")
        for year in sorted(set(months.index.year)):
            row = [year] + [""] * 12
            for month, profit in months[months.index.year == year].items():
                row[month.month] = f"{profit:+.1f}"
            rows.append(row)
    return table(["Year", *MONTH_NAMES], rows)


def settings_table():
    """The numbers from config.py that were used for this run."""
    return table(["Setting", "Value"], [[k, v] for k, v in settings().items()])


def settings():
    return {
        "buy_line": config.BUY_LINE,
        "sell_line": config.SELL_LINE,
        "allow_sell": config.ALLOW_SELL,
        "stop_atr": config.STOP_ATR,
        "target_atr": config.TARGET_ATR,
        "max_days": config.MAX_DAYS,
        "risk_per_trade": config.RISK_PER_TRADE,
        "max_loss_month": config.MAX_LOSS_MONTH,
        "max_loss_total": config.MAX_LOSS_TOTAL,
        "cost": config.COST,
    }


# --- Files -------------------------------------------------------------

def save_chart(parts, path):
    """Draw the balance over time. One picture for each part."""
    figure, axes = plt.subplots(len(parts), 1, figsize=(9, 3.6 * len(parts)),
                                squeeze=False)
    for axis, (name, part) in zip(axes[:, 0], parts.items()):
        axis.plot(part["balance"].index, part["balance"], color="#257de0",
                  linewidth=1.8)
        axis.axhline(config.START_BALANCE, color="#8a8a8a", linewidth=1,
                     linestyle="--")
        axis.set_title(f"{name}: balance in dollars (dashed line = start)",
                       loc="left", fontsize=11)
        axis.yaxis.set_major_formatter("${x:,.0f}")
        axis.grid(axis="y", color="#e6e6e6", linewidth=0.8)
        axis.spines[["top", "right", "left"]].set_visible(False)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def save_report(parts, folder):
    """Write report.md, the chart, and the trades and decisions as CSV files."""
    folder.mkdir(parents=True, exist_ok=True)
    save_chart(parts, folder / "balance.png")

    sections = ["# Backtest report: " + " and ".join(parts).lower() + " data"]
    for name, part in parts.items():
        days = part["balance"].index
        sections.append(f"{name}: {days[0]:%Y-%m-%d} to {days[-1]:%Y-%m-%d}, "
                        f"start balance ${config.START_BALANCE:,}. "
                        "All results are after trading costs.")
        part["trades"].to_csv(folder / f"{name.lower()}_trades.csv", index=False)
        part["decisions"].to_csv(folder / f"{name.lower()}_decisions.csv",
                                 index_label="date")

    sections += ["## Main results", main_table(parts), "![Balance](balance.png)",
                 "## Results against the targets", target_table(parts),
                 "A price gap can jump past the stop, so one trade can lose "
                 "more than the limit.",
                 "## BUY trades and SELL trades", side_table(parts)]
    for name, part in parts.items():
        sections += [f"## Did each factor help? ({name})", factor_table(part)]
    sections += ["Small differences can be luck. This is one market only.",
                 "## Profit by year", year_table(parts),
                 "## Profit by month, in percent", month_table(parts),
                 "## Settings used", settings_table()]
    (folder / "report.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")


def add_to_log(name, part, path):
    """Add one line for every run, so every try can be counted."""
    numbers = summarise(part)
    line = {"time": f"{pd.Timestamp.now():%Y-%m-%d %H:%M}", "part": name,
            **settings(),
            "profit_percent": round(numbers["profit"], 2),
            "largest_drop_percent": round(numbers["largest_drop"], 2),
            "win_rate_percent": round(numbers["win_rate"], 1),
            "trades": numbers["trades"]}
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([line]).to_csv(path, mode="a", index=False,
                                header=not path.exists())
