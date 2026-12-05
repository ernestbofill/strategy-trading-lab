# bear-ibex

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/bear-indexes.json` with `pool=["^IBEX"]`. Prices to 2026-12-04, in dollars.

```json
{
  "template": "bear",
  "pool": [
    "^IBEX"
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
| Strategy | -0.8% | +6.7% | -0.6% | +8.1% | – | +3.3% |
| 1 · S&P 500 (SPY), monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | -6.9% | +6.8% | -6.7% | -0.6% | +24.0% | +3.3% |

## Worst calendar year

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | -17.4% (2010) | -4.7% (2012) | -15.0% (2018) | -5.6% (2022) | – | -17.4% (2010) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | -39.6% (2008) | -21.7% (2011) | -19.4% (2015) | -5.1% (2020) | +12.2% (2026) | -39.6% (2008) |

## Budget at work

| Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 (partial) | All |
|---|---|---|---|---|---|---|
| Strategy | 55% | 83% | 72% | 68% | 0% | 55% |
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
| Strategy | 1,473 | 1,859 | 1,475 | 1,852 | 0 | 6,659 |
| 1 · S&P 500 (SPY), monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| 2 · Same days, same money, the pool | – | – | – | – | – | – |
| 3 · The pool, monthly | 1,300 | 1,721 | 1,306 | 1,481 | 2,362 | 8,170 |

## Strategy minus SPY, points a year

| | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | -7.2 | -11.1 | -6.9 | +1.7 | – | -7.2 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +6.1 | -0.1 | +6.1 | +8.7 | – | +0.0 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–10 | 1 | 1 | 1,500 | 1,473 | 264 | – |
| 2011–14 | 1 | 1 | 1,500 | 1,859 | 331 | – |
| 2015–18 | 1 | 1 | 1,500 | 1,475 | 0 | – |
| 2019–22 | 1 | 1 | 1,500 | 1,852 | 0 | – |
| 2023–26 | 1 | 0 | 0 | 0 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–10 | ^IBEX | 5 | 1,500 | 1,473 | -1.8% |
| 2011–14 | ^IBEX | 5 | 1,500 | 1,859 | +23.9% |
| 2015–18 | ^IBEX | 5 | 1,500 | 1,475 | -1.7% |
| 2019–22 | ^IBEX | 5 | 1,500 | 1,852 | +23.4% |
