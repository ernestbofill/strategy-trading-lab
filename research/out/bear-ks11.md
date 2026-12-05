# bear-ks11

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/bear-indexes.json` with `pool=["^KS11"]`. Prices to 2026-12-04, in dollars.

```json
{
  "template": "bear",
  "pool": [
    "^KS11"
  ],
  "years": 20,
  "yearsAPeriod": 4,
  "budget": 1500,
  "perTrade": 300,
  "tradesAStock": 5,
  "monthlyLimit": 1500,
  "feePct": 0.1,
  "spreadPct": 0.1,
  "seed": 20261125,
  "rules": {
    "drawdownPct": 25,
    "highDays": 126,
    "reboundPct": 5,
    "stepEveryDays": 10,
    "rearm": true
  }
}
```

Money-weighted (IRR) on the money invested: idle cash is left out. *All* is the average of the periods' rates, the worst year of any.

## A year, on average

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | +23.8% | +1.4% | – | +8.6% | -52.3% | -4.6% |
| 1 · S&P 500 (SPY), monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | +13.7% | -1.6% | -2.6% | -3.6% | +27.9% | +6.8% |

## Worst calendar year

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | -15.6% (2008) | -4.8% (2014) | – | -24.9% (2022) | -24.8% (2026) | -24.9% (2022) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | -42.3% (2008) | -16.5% (2011) | -18.2% (2018) | -24.5% (2022) | -12.1% (2024) | -42.3% (2008) |

## Budget at work

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 56% | 79% | 0% | 67% | 8% | 42% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Trades

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 5 | 5 | 0 | 5 | 5 | 20 |
| 1 · S&P 500 (SPY), monthly | 48 | 48 | 48 | 48 | 48 | 240 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 48 | 48 | 48 | 48 | 48 | 240 |

## Spent (of 1,500 a period)

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 6,000 (80%) |
| 1 · S&P 500 (SPY), monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |

## Value at the end

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 2,414 | 1,570 | 0 | 1,871 | 1,199 | 7,054 |
| 1 · S&P 500 (SPY), monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,972 | 1,451 | 1,424 | 1,393 | 2,534 | 8,774 |

## Strategy minus SPY, points a year

| | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | +17.5 | -16.4 | – | +2.2 | -68.0 | -15.2 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +10.1 | +3.1 | – | +12.2 | -80.2 | -11.4 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–10 | 1 | 1 | 1,500 | 2,414 | 95 | – |
| 2011–14 | 1 | 1 | 1,500 | 1,570 | 0 | – |
| 2015–18 | 1 | 0 | 0 | 0 | 0 | – |
| 2019–22 | 1 | 1 | 1,500 | 1,871 | 0 | – |
| 2023–26 | 1 | 1 | 1,500 | 1,199 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–10 | ^KS11 | 5 | 1,500 | 2,414 | +61.0% |
| 2011–14 | ^KS11 | 5 | 1,500 | 1,570 | +4.6% |
| 2019–22 | ^KS11 | 5 | 1,500 | 1,871 | +24.8% |
| 2023–26 | ^KS11 | 5 | 1,500 | 1,199 | -20.1% |
