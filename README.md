# Five-factor trading system

A small Python program that trades SPY on past daily prices. SPY is a fund that
follows about 500 big US companies. Each day the program looks at five factors
and decides: BUY, SELL or STAY OUT. It writes the reason for every decision.

No real money is used. This is a hackathon project, not trading advice.

## How to run it

You need Python 3.11 or newer. On Windows, use Command Prompt.

**1. Install**

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On Mac or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.

**2. Try it now, with made-up prices**

```
python run.py --sample
```

**3. Get the two price files**

They are not in this repository, because Nasdaq and Cboe do not allow sharing them.

- **SPY prices:** open [Nasdaq](https://www.nasdaq.com/market-activity/etf/spy/historical),
  press **MAX**, then **Download historical data**. Save it as `data/spy.csv`.
- **VIX:** open [Cboe](https://www.cboe.com/tradable_products/vix/vix_historical_data)
  and download the VIX history. Save it as `data/VIX_History.csv`.

Nasdaq gives the last 10 years only. If you download it on a later day, the
practice data starts later, so your numbers can be a little different.

**4. Run the backtest on practice data (2022 and older)**

```
python run.py
```

The report is saved in `results/practice/report.md`.

**5. Run the tests**

```
python -m pytest
```

## The unseen data

Prices from January 2023 are hidden. `data.py` cuts them off before anything
else can use them. Only this command uses them, and it asks you to type a word first:

```
python run.py --final
```

Every run adds a line to `results/run_log.csv`, so you can count how many times
the unseen data was used.

## The five factors

| Factor | +1 (good for buying) | -1 (good for selling) |
|---|---|---|
| Trend | close above its 200-day average | close below it |
| Dip | close in the lowest quarter of the last 5 closes | in the highest quarter |
| Fear | VIX below its 20-day average | VIX above it |
| Volume | more volume on up days, last 20 days | more volume on down days |
| News day | no vote: it blocks new trades before a jobs report, CPI or Fed day | |

The average of the four votes decides: +0.5 or more is BUY, -0.5 or less is SELL.

## The files

| File | What it does |
|---|---|
| `config.py` | every number and switch |
| `data.py` | reads and cleans the files, hides the unseen days |
| `factors.py` | one short function for each factor |
| `engine.py` | joins the votes into a decision, with the reason |
| `backtest.py` | entry, exit, size, costs and loss limits |
| `report.py` | the numbers, the tables and the chart |
| `run.py` | runs everything with one command |
| `sample.py` | made-up prices for `--sample` and the tests |
| `tests/` | checks for the rules |

## Known limits

- One market and daily prices only.
- Dividends are not counted. SELL trades pay no fee for borrowing shares.
- A price gap can jump past the stop, so a trade can lose more than 0.5%.
- The news rule blocks new trades. It does not close a trade that is already open.
- After a loss limit is hit, no new trades start, but an open trade keeps its own stop.
- Emergency Fed meetings are not in the news file, because nobody knew them before.
- A day with a missing number is removed. The SPY file has one: April 20, 2026.
