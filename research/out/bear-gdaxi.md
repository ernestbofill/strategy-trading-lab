# bear-gdaxi

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/bear-indexes.json` with `pool=["^GDAXI"]`. Prices to 2026-12-04, in dollars.

```json
{
  "template": "bear",
  "pool": [
    "^GDAXI"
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
| Strategy | +19.6% | +18.9% | – | +12.9% | – | +17.1% |
| 1 · S&P 500 (SPY), monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | +6.8% | +12.4% | -3.7% | +2.9% | +14.0% | +6.5% |

## Worst calendar year

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | +3.1% (2008) | +2.7% (2014) | – | -12.3% (2022) | – | -12.3% (2022) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | -40.5% (2008) | -20.8% (2011) | -19.4% (2018) | -10.7% (2022) | +6.0% (2026) | -40.5% (2008) |

## Budget at work

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 53% | 83% | 0% | 67% | 0% | 41% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Trades

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 5 | 5 | 0 | 5 | 0 | 15 |
| 1 · S&P 500 (SPY), monthly | 48 | 48 | 48 | 48 | 48 | 240 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 48 | 48 | 48 | 48 | 48 | 240 |

## Spent (of 1,500 a period)

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 4,500 (60%) |
| 1 · S&P 500 (SPY), monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |

## Value at the end

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 2,199 | 2,660 | 0 | 2,080 | 0 | 6,939 |
| 1 · S&P 500 (SPY), monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,719 | 1,921 | 1,390 | 1,591 | 1,965 | 8,586 |

## Strategy minus SPY, points a year

| | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | +13.3 | +1.1 | – | +6.5 | – | +6.6 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +12.8 | +6.5 | – | +10.0 | – | +10.7 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–10 | 1 | 1 | 1,500 | 2,199 | 0 | – |
| 2011–14 | 1 | 1 | 1,500 | 2,660 | 0 | – |
| 2015–18 | 1 | 0 | 0 | 0 | 0 | – |
| 2019–22 | 1 | 1 | 1,500 | 2,080 | 0 | – |
| 2023–26 | 1 | 0 | 0 | 0 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–10 | ^GDAXI | 5 | 1,500 | 2,199 | +46.6% |
| 2011–14 | ^GDAXI | 5 | 1,500 | 2,660 | +77.4% |
| 2019–22 | ^GDAXI | 5 | 1,500 | 2,080 | +38.6% |
