# combined-runs/trend-spy

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/trend-indexes-6y.json` with `years=20`, `yearsAPeriod=8`, `periodCount=4`, `pool=["SPY"]`. Prices to 2026-12-04, in dollars.

```json
{
  "title": "Index trend",
  "template": "trend",
  "pool": [
    "SPY"
  ],
  "years": 20,
  "yearsAPeriod": 8,
  "periodStep": 4,
  "periodCount": 4,
  "budget": 1875,
  "perTrade": null,
  "tradesAStock": 1,
  "monthlyLimit": 1875,
  "feePct": 0.1,
  "spreadPct": 0.1,
  "seed": 20261125,
  "rules": {
    "smaDays": 200,
    "bandPct": 3,
    "maxChasePct": 10,
    "cooldownDays": 10
  },
  "variants": [
    {
      "label": "Trend",
      "set": {},
      "note": "all in 3% above the SMA 200 (up to 10% above it), all out 3% below"
    }
  ]
}
```

Money-weighted (IRR) on the money invested: idle cash is left out. *All* is the average of the periods' rates, the worst year of any.

## A year, on average

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | +13.7% | +9.6% | +6.3% | +11.8% | +10.4% |
| 1 · S&P 500 (SPY), monthly | +13.2% | +10.0% | +9.9% | +14.7% | +11.9% |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | +13.2% | +10.0% | +9.9% | +14.7% | +11.9% |

## Worst calendar year

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | -2.5% (2011) | -11.0% (2015) | -20.8% (2022) | -20.8% (2022) | -20.8% (2022) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -5.0% (2018) | -17.9% (2022) | -17.4% (2022) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | -39.5% (2008) | -5.0% (2018) | -17.9% (2022) | -17.4% (2022) | -39.5% (2008) |

## Budget at work

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 72% | 83% | 72% | 81% | 77% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 50% | 50% |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | 51% | 51% | 51% | 50% | 50% |

## Trades

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 7 | 8 | 12 | 12 | 39 |
| 1 · S&P 500 (SPY), monthly | 96 | 96 | 96 | 96 | 384 |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | 96 | 96 | 96 | 96 | 384 |

## Budget used (of 1,875 a period)

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 7,500 (100%) |
| 1 · S&P 500 (SPY), monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 7,500 (100%) |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 7,500 (100%) |

## Value at the end

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 4,033 | 3,502 | 2,757 | 3,858 | 14,149 |
| 1 · S&P 500 (SPY), monthly | 3,225 | 2,823 | 2,809 | 3,396 | 12,253 |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | 3,225 | 2,823 | 2,809 | 3,396 | 12,253 |

## Strategy minus SPY, points a year

| | 2007–14 | 2011–18 | 2015–22 | 2019–26 | All |
|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | +0.5 | -0.4 | -3.5 | -2.9 | -1.6 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +0.5 | -0.4 | -3.5 | -2.9 | -1.6 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–14 | 1 | 1 | 1,875 | 4,033 | 0 | – |
| 2011–18 | 1 | 1 | 1,875 | 3,502 | 0 | – |
| 2015–22 | 1 | 1 | 1,875 | 2,757 | 0 | – |
| 2019–26 | 1 | 1 | 1,875 | 3,858 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–14 | SPY | 7 | 8,383 | 10,541 | +25.7% |
| 2011–18 | SPY | 8 | 9,034 | 10,661 | +18.0% |
| 2015–22 | SPY | 12 | 12,610 | 13,492 | +7.0% |
| 2019–26 | SPY | 12 | 15,774 | 17,757 | +12.6% |
