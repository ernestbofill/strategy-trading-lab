# bear-ixic

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/bear-indexes.json` with `pool=["^IXIC"]`. Prices to 2026-12-04, in dollars.

```json
{
  "template": "bear",
  "pool": [
    "^IXIC"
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
| Strategy | +26.4% | – | – | +9.2% | – | +17.8% |
| 1 · S&P 500 (SPY), monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | +10.1% | +18.8% | +7.5% | -0.2% | +16.8% | +10.6% |

## Worst calendar year

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | -2.9% (2008) | – | – | -33.1% (2022) | – | -33.1% (2022) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | -43.1% (2008) | -6.7% (2011) | -5.8% (2018) | -32.5% (2022) | +3.2% (2026) | -43.1% (2008) |

## Budget at work

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 53% | 0% | 0% | 68% | 0% | 24% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Trades

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 5 | 0 | 0 | 5 | 0 | 10 |
| 1 · S&P 500 (SPY), monthly | 48 | 48 | 48 | 48 | 48 | 240 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 48 | 48 | 48 | 48 | 48 | 240 |

## Spent (of 1,500 a period)

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 (40%) |
| 1 · S&P 500 (SPY), monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |

## Value at the end

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 2,475 | 0 | 0 | 1,907 | 0 | 4,382 |
| 1 · S&P 500 (SPY), monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,837 | 2,175 | 1,744 | 1,495 | 2,068 | 9,318 |

## Strategy minus SPY, points a year

| | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | +20.1 | – | – | +2.9 | – | +7.3 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +16.3 | – | – | +9.4 | – | +7.2 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–10 | 1 | 1 | 1,500 | 2,475 | 0 | – |
| 2011–14 | 1 | 0 | 0 | 0 | 0 | – |
| 2015–18 | 1 | 0 | 0 | 0 | 0 | – |
| 2019–22 | 1 | 1 | 1,500 | 1,907 | 102 | – |
| 2023–26 | 1 | 0 | 0 | 0 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–10 | ^IXIC | 5 | 1,500 | 2,475 | +65.0% |
| 2019–22 | ^IXIC | 5 | 1,500 | 1,907 | +27.1% |
