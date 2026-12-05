# bear-bvsp

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/bear-indexes.json` with `pool=["^BVSP"]`. Prices to 2026-12-04, in dollars.

```json
{
  "template": "bear",
  "pool": [
    "^BVSP"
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
| Strategy | +21.9% | -2.1% | +27.1% | +12.8% | – | +14.9% |
| 1 · S&P 500 (SPY), monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | +11.6% | -6.1% | +19.5% | +2.5% | +12.1% | +7.9% |

## Worst calendar year

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | -19.3% (2008) | -15.5% (2013) | +15.0% (2018) | -12.1% (2021) | – | -19.3% (2008) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | -45.4% (2008) | -15.0% (2011) | -21.9% (2015) | -13.0% (2021) | -10.8% (2024) | -45.4% (2008) |

## Budget at work

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 57% | 83% | 71% | 68% | 0% | 56% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Trades

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 5 | 5 | 5 | 5 | 0 | 20 |
| 1 · S&P 500 (SPY), monthly | 48 | 48 | 48 | 48 | 48 | 240 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 48 | 48 | 48 | 48 | 48 | 240 |

## Spent (of 1,500 a period)

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 (80%) |
| 1 · S&P 500 (SPY), monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |

## Value at the end

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 2,346 | 1,396 | 2,962 | 2,085 | 0 | 8,790 |
| 1 · S&P 500 (SPY), monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,890 | 1,324 | 2,203 | 1,578 | 1,892 | 8,887 |

## Strategy minus SPY, points a year

| | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | +15.5 | -20.0 | +20.8 | +6.5 | – | +4.4 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +10.3 | +3.9 | +7.6 | +10.3 | – | +7.0 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–10 | 1 | 1 | 1,500 | 2,346 | 102 | – |
| 2011–14 | 1 | 1 | 1,500 | 1,396 | 339 | – |
| 2015–18 | 1 | 1 | 1,500 | 2,962 | 0 | – |
| 2019–22 | 1 | 1 | 1,500 | 2,085 | 0 | – |
| 2023–26 | 1 | 0 | 0 | 0 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–10 | ^BVSP | 5 | 1,500 | 2,346 | +56.4% |
| 2011–14 | ^BVSP | 5 | 1,500 | 1,396 | -6.9% |
| 2015–18 | ^BVSP | 5 | 1,500 | 2,962 | +97.5% |
| 2019–22 | ^BVSP | 5 | 1,500 | 2,085 | +39.0% |
