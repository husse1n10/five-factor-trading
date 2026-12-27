# Backtest report: practice data

Practice: 2017-10-12 to 2022-12-30, start balance $100,000. All results are after trading costs.

## Main results

| Result | Practice |
|---|---|
| Total profit | +1.74% |
| Profit per year | +0.33% |
| Just buying and holding SPY | +50.17% |
| Number of trades | 136 |
| Win rate | 52.2% |
| Largest drop | -5.04% |

![Balance](balance.png)

## Results against the targets

| Rule | Number | Practice |
|---|---|---|
| Profit target per month | +0.50% | 15 of 63 months |
| Max loss per trade | -0.50% | worst -0.96% |
| Max loss per month | -3.00% | worst -1.08% |
| Max loss overall | -10.00% | worst -5.04% |

A price gap can jump past the stop, so one trade can lose more than the limit.

## BUY trades and SELL trades

| Part | Trades | Count | Win rate | Profit |
|---|---|---|---|---|
| Practice | BUY | 88 | 58.0% | $4,063 |
| Practice | SELL | 48 | 41.7% | -$2,323 |

## Did each factor help? (Practice)

| Turned off | Total profit | Largest drop | Trades | Did the factor help? |
|---|---|---|---|---|
| nothing (full system) | +1.74% | -5.04% | 136 | - |
| trend | -4.03% | -5.75% | 79 | Yes (+5.77 points) |
| dip | +6.13% | -3.35% | 98 | No (-4.39 points) |
| fear | +2.32% | -2.48% | 93 | No (-0.58 points) |
| volume | +0.36% | -2.71% | 63 | Yes (+1.38 points) |
| news | +3.23% | -4.68% | 145 | No (-1.49 points) |

Small differences can be luck. This is one market only.

## Profit by year

| Part | Year | Profit |
|---|---|---|
| Practice | 2017 | +1.84% |
| Practice | 2018 | +1.30% |
| Practice | 2019 | +0.47% |
| Practice | 2020 | +0.77% |
| Practice | 2021 | -0.11% |
| Practice | 2022 | -2.49% |

## Profit by month, in percent

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2017 |  |  |  |  |  |  |  |  |  | +0.6 | +1.4 | -0.2 |
| 2018 | +1.7 | -1.0 | -0.3 | -0.0 | -0.2 | -0.1 | +1.3 | -0.6 | -0.2 | -0.4 | -0.2 | +1.6 |
| 2019 | -0.3 | +0.8 | -0.9 | +0.7 | +0.1 | -0.8 | +0.5 | -0.6 | -0.1 | -0.5 | +1.3 | +0.3 |
| 2020 | -0.1 | -0.2 | +1.3 | +0.1 | -0.6 | +0.1 | +0.9 | +1.4 | -0.3 | -1.0 | -0.7 | +0.1 |
| 2021 | -0.5 | +0.1 | +0.2 | +0.9 | -0.7 | -0.5 | +0.7 | +0.3 | -0.5 | +0.1 | -0.6 | +0.3 |
| 2022 | -0.9 | +0.8 | -0.5 | +0.4 | -0.1 | +0.3 | -0.9 | -0.9 | +0.4 | -0.7 | +0.8 | -1.1 |

## Settings used

| Setting | Value |
|---|---|
| buy_line | 0.5 |
| sell_line | -0.5 |
| allow_sell | True |
| stop_atr | 2 |
| target_atr | 3 |
| max_days | 10 |
| risk_per_trade | 0.005 |
| max_loss_month | 0.03 |
| max_loss_total | 0.1 |
| cost | 0.0002 |
