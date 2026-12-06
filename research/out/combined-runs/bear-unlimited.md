# combined-runs/bear-unlimited

From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `research/settings/bear-indexes-6y.json` with `budget=1000000000`, `monthlyLimit=1000000000`, `perTrade=100`, `years=20`, `yearsAPeriod=8`, `periodCount=4`, `pool=["SPY","^IXIC","^GDAXI"]`. Prices to 2026-12-04, in dollars.

```json
{
  "title": "Bear markets",
  "template": "bear",
  "pool": [
    "SPY",
    "^IXIC",
    "^GDAXI"
  ],
  "years": 20,
  "yearsAPeriod": 8,
  "periodStep": 4,
  "periodCount": 4,
  "budget": 1000000000,
  "perTrade": 100,
  "tradesAStock": 5,
  "monthlyLimit": 1000000000,
  "feePct": 0.1,
  "spreadPct": 0.1,
  "seed": 20261125,
  "rules": {
    "drawdownPct": 25,
    "highDays": 126,
    "reboundPct": 5,
    "stepEveryDays": 10,
    "rearm": true
  },
  "variants": [
    {
      "label": "Bear \u221225%",
      "set": {},
      "note": "25% below the recent high"
    }
  ]
}
```

Money-weighted (IRR) on the money invested: idle cash is left out. *All* is the average of the periods' rates, the worst year of any.

## A year, on average

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | +16.6% | +9.3% | +11.1% | +17.1% | +13.5% |
| 1 · S&P 500 (SPY), monthly | +13.2% | +10.0% | +9.9% | +14.7% | +11.9% |
| 2 · Same days, same money, the pool | +16.7% | +12.4% | +11.7% | +16.9% | +14.4% |
| 3 · The pool, monthly | +12.4% | +8.6% | +7.4% | +14.1% | +10.6% |

## Worst calendar year

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | -3.1% (2011) | -18.3% (2018) | -21.1% (2022) | -21.1% (2022) | -21.1% (2022) |
| 1 · S&P 500 (SPY), monthly | -39.5% (2008) | -5.0% (2018) | -17.9% (2022) | -17.4% (2022) | -39.5% (2008) |
| 2 · Same days, same money, the pool | -3.2% (2011) | -8.5% (2018) | -20.0% (2022) | -20.0% (2022) | -20.0% (2022) |
| 3 · The pool, monthly | -41.0% (2008) | -9.7% (2011) | -22.4% (2022) | -20.9% (2022) | -41.0% (2008) |

## Budget at work

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 0% | 0% | 0% | 0% | 0% |
| 1 · S&P 500 (SPY), monthly | 51% | 51% | 51% | 50% | 50% |
| 2 · Same days, same money, the pool | 0% | 0% | 0% | 0% | 0% |
| 3 · The pool, monthly | 51% | 51% | 51% | 50% | 50% |

## Trades

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 20 | 5 | 20 | 20 | 65 |
| 1 · S&P 500 (SPY), monthly | 96 | 96 | 96 | 96 | 384 |
| 2 · Same days, same money, the pool | 60 | 15 | 60 | 60 | 195 |
| 3 · The pool, monthly | 288 | 288 | 288 | 288 | 1152 |

## Budget used (of 1,000,000,000 a period)

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 2,000 (0%) | 500 (0%) | 2,000 (0%) | 2,000 (0%) | 6,500 (0%) |
| 1 · S&P 500 (SPY), monthly | 1,000,000,000 (100%) | 1,000,000,000 (100%) | 1,000,000,000 (100%) | 1,000,000,000 (100%) | 4,000,000,000 (100%) |
| 2 · Same days, same money, the pool | 2,000 (0%) | 500 (0%) | 2,000 (0%) | 2,000 (0%) | 6,500 (0%) |
| 3 · The pool, monthly | 1,000,000,000 (100%) | 1,000,000,000 (100%) | 1,000,000,000 (100%) | 1,000,000,000 (100%) | 4,000,000,000 (100%) |

## Value at the end

| Line | 2007–14 | 2011–18 | 2015–22 | 2019–26 (partial) | All |
|---|---|---|---|---|---|
| Strategy | 4,677 | 955 | 2,522 | 5,286 | 13,440 |
| 1 · S&P 500 (SPY), monthly | 1,720,144,936 | 1,505,724,200 | 1,498,195,748 | 1,810,998,861 | 6,535,063,744 |
| 2 · Same days, same money, the pool | 4,710 | 1,171 | 2,557 | 5,237 | 13,674 |
| 3 · The pool, monthly | 1,663,827,026 | 1,418,547,120 | 1,351,563,144 | 1,764,483,580 | 6,198,420,871 |

## Strategy minus SPY, points a year

| | 2007–14 | 2011–18 | 2015–22 | 2019–26 | All |
|---|---|---|---|---|---|
| Strategy vs 1 · S&P 500 (SPY), monthly | +3.4 | -0.7 | +1.2 | +2.4 | +1.6 |
| Strategy vs 2 · Same days, same money, the pool | -0.1 | -3.1 | -0.7 | +0.2 | -0.9 |
| Strategy vs 3 · The pool, monthly | +4.2 | +0.7 | +3.7 | +3.0 | +2.9 |

## Per period

*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.

| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |
|---|---|---|---|---|---|---|
| 2007–14 | 3 | 3 | 2,000 | 4,677 | 0 | – |
| 2011–18 | 3 | 1 | 500 | 955 | 0 | – |
| 2015–22 | 3 | 3 | 2,000 | 2,522 | 0 | – |
| 2019–26 | 3 | 3 | 2,000 | 5,286 | 0 | – |

## Per stock, the strategy's trades

| Period | Stock | Trades | Invested | Value at the end | Return |
|---|---|---|---|---|---|
| 2007–14 | SPY | 5 | 500 | 1,277 | +155.5% |
| 2007–14 | ^GDAXI | 10 | 1,000 | 1,926 | +92.6% |
| 2007–14 | ^IXIC | 5 | 500 | 1,473 | +194.6% |
| 2011–18 | ^GDAXI | 5 | 500 | 955 | +91.0% |
| 2015–22 | SPY | 5 | 500 | 736 | +47.1% |
| 2015–22 | ^GDAXI | 5 | 500 | 693 | +38.6% |
| 2015–22 | ^IXIC | 10 | 1,000 | 1,094 | +9.4% |
| 2019–26 | SPY | 5 | 500 | 1,468 | +193.6% |
| 2019–26 | ^GDAXI | 5 | 500 | 1,290 | +158.1% |
| 2019–26 | ^IXIC | 10 | 1,000 | 2,527 | +152.7% |
