# combined-runs/trend-gdaxi

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/trend-indexes-6y.json` with `years=20`, `yearsAPeriod=8`, `periodCount=4`, `pool=["^GDAXI"]`. Prices to 2026-12-04, in dollars.

```json
{
  "title": "Index trend",
  "template": "trend",
  "pool": [
    "^GDAXI"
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
| Strategy | +11.3% | +6.1% | +3.7% | +8.7% | +7.4% |
| 1 · S&P 500 (SPY), monthly | +13.2% | +10.0% | +9.9% | +14.7% | +11.9% |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | +9.1% | +3.5% | +3.3% | +12.3% | +7.0% |

## Worst calendar year

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | -8.2% (2008) | -11.3% (2018) | -11.5% (2020) | -11.5% (2020) | -11.5% (2020) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -5.0% (2018) | -17.9% (2022) | -17.4% (2022) | -39.5% (2008) |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | -40.5% (2008) | -20.8% (2011) | -19.4% (2018) | -10.7% (2022) | -40.5% (2008) |

## Budget at work

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 71% | 63% | 60% | 77% | 68% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 50% | 50% |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | 51% | 51% | 51% | 50% | 50% |

## Trades

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 9 | 12 | 13 | 11 | 45 |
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
| Strategy | 3,439 | 2,577 | 2,227 | 3,199 | 11,443 |
| 1 · S&P 500 (SPY), monthly | 3,225 | 2,823 | 2,809 | 3,396 | 12,253 |
| 2 · Same days, same money, the pool | – | – | – | – | – |
| 3 · The pool, monthly | 2,724 | 2,162 | 2,140 | 3,079 | 10,105 |

## Strategy minus SPY, points a year

| | 2007–14 | 2011–18 | 2015–22 | 2019–26 | All |
|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | -2.0 | -3.9 | -6.2 | -6.0 | -4.5 |
| Strategy vs 2 · Same days, same money, the pool | – | – | – | – | – |
| Strategy vs 3 · The pool, monthly | +2.1 | +2.6 | +0.5 | -3.6 | +0.4 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–14 | 1 | 1 | 1,875 | 3,439 | 0 | – |
| 2011–18 | 1 | 1 | 1,875 | 2,577 | 0 | – |
| 2015–22 | 1 | 1 | 1,875 | 2,227 | 0 | – |
| 2019–26 | 1 | 1 | 1,875 | 3,199 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–14 | ^GDAXI | 9 | 12,677 | 14,241 | +12.3% |
| 2011–18 | ^GDAXI | 12 | 12,692 | 13,395 | +5.5% |
| 2015–22 | ^GDAXI | 13 | 14,595 | 14,947 | +2.4% |
| 2019–26 | ^GDAXI | 11 | 12,650 | 13,974 | +10.5% |
