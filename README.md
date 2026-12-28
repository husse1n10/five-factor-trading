# Five-factor trading system

A small Python program that trades SPY on past daily prices. SPY is a fund that
follows about 500 big US companies. Each day the program looks at five factors
and decides: BUY, SELL or STAY OUT. It writes the reason for every decision.

No real money is used. This is a hackathon project, not trading advice.

- [Watch the demo video](https://youtu.be/Kqe93kPdmGw) (3 minutes)
- [Read the proposal](Hussein_Hamdan_Proposal_Dumroo.pdf) (one page, with the AI log)

## Results

| | Practice (Oct 2017 to Dec 2022) | Unseen (Jan 2023 to Dec 2026) |
|---|---|---|
| Total profit, after costs | +1.74% | +3.33% |
| Just holding SPY | +50.17% | +92.58% |
| Trades | 136 | 103 |
| Win rate | 52.2% | 47.6% |
| Largest drop | -5.04% | -3.83% |
| Months that reached the +0.5% target | 15 of 63 | 11 of 48 |

![Balance over time](results/final/balance.png)

The rules were frozen first. Then the unseen data was used once, and nothing was
changed after it. The system made much less than holding SPY, and a profit this
small can be luck. SELL trades lost money in both parts.

- [Full report](results/final/report.md): profit by month and year, and every target
- [All unseen trades](results/final/unseen_trades.csv), each one with its reason

The reason for the first unseen trade, for example: "SELL. Trend -1, dip -1,
fear +1, volume -1. Average -0.50. No big news on the next trading day."

## How to run it

You need Python 3.11 or newer. On Windows, use Command Prompt.

**1. Get the code and install**

```
git clone https://github.com/husse1n10/five-factor-trading.git
cd five-factor-trading
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

No Git? Press **Code**, then **Download ZIP** on GitHub, and open the folder.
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

For example, a file that starts 3 to 10 trading days later gives +1.30% in
practice, not +1.74%.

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

The news day factor is my own idea. After a loss in my own trading, I learned
never to trade the news.

### Why these factors, and did they help?

The last two columns show the change in total profit, in points, from having the
factor. Each one was measured by turning that factor off.

| Factor | Why | Practice | Unseen |
|---|---|---|---|
| Trend | Big moves often last for months | +5.77 | +3.77 |
| Dip | Fast moves often come back a little | -4.39 | +0.29 |
| Fear | Fear often rises when prices fall | -0.58 | +3.29 |
| Volume | It shows if buyers or sellers are stronger | +1.38 | +7.28 |
| News day | Prices can jump on news, and the dates are public in advance | -1.49 | -1.43 |

Small differences can be luck. No factor was removed after seeing these numbers,
because that would only fit the rules to the past.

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
- A trade can lose more than 0.5%: a price gap can jump past the stop, and costs
  come on top of it.
- Jobs and CPI reports come out at 8:30 New York time, before the market opens at 9:30.
  So the rule blocks the trade that starts after the news, not the one opened the day
  before. This was found after the final test, so the rule was not changed.
- The loss limits were never reached in this test, so it can't show if they help.
- The news rule blocks new trades. It does not close a trade that is already open.
- After a loss limit is hit, no new trades start, but an open trade keeps its own stop.
- Emergency Fed meetings are not in the news file, because nobody knew them before.
- A day with a missing number is removed. The SPY file has one: April 20, 2026.
