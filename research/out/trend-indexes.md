# Index trend on world indexes

From `research/index_tests.py`: the app's *Index trend* rules (`research/backtest`) on each index alone, settings `research/settings/trend-indexes.json`. Lines: *Trend*: all in 3% above the SMA 200 (up to 10% above it), all out 3% below. Baseline: the same index, an equal share of the budget every month of the period (*Monthly*).

- **Currency:** each index in its own, with no exchange rate (300 is 300 of that currency).
- **Dividends:** included for SPY and the DAX (a total-return index); the other indexes are price only, so their strategy and monthly lines both leave dividends out.
- **Money-weighted (IRR)** on the money invested: idle cash is left out. *Budget at work* and *Budget used* show how much of it was invested.
- **Left out:** KOSPI (Korea) 2023–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).
- **Prices start late on Yahoo:** NIFTY 50 (India) from 2007-09-17, so it sits out the periods before.

```json
{
  "title": "Index trend",
  "template": "trend",
  "pool": [
    "SPY"
  ],
  "years": 20,
  "yearsAPeriod": 4,
  "budget": 1500,
  "perTrade": null,
  "tradesAStock": 1,
  "monthlyLimit": 1500,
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

## Summary, all periods

IRR: a year, the average of the periods where the line bought (not those bought under 6 months before the end). Gap: the strategy minus monthly, the average over the periods where it bought. Budget at work: the share invested, on average over the days. Budget used: what was spent, of the periods' budgets.

| Index | IRR Trend | IRR Monthly | Gap Trend | At work Trend | At work Monthly | Used Trend | Used Monthly | Periods bought Trend |
|---|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | +11.0% | +10.5% | +0.4 | 74% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |
| Nasdaq Composite | +14.1% | +10.6% | +3.5 | 73% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |
| FTSE 100 (UK) | -0.3% | +4.6% | -4.9 | 62% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |
| DAX 40 (Germany) | +8.9% | +6.5% | +2.5 | 69% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |
| IBEX 35 (Spain) | +0.8% | +3.3% | -2.5 | 53% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |
| Nikkei 225 (Japan) | +3.2% | +8.6% | -5.4 | 57% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |
| KOSPI (Korea) | +4.4% | +1.5% | +2.9 | 51% | 51% | 6,000 (100%) | 6,000 (100%) | 4 of 4 |
| NIFTY 50 (India) | +5.9% | +12.2% | -6.3 | 52% | 41% | 6,000 (80%) | 6,000 (80%) | 4 of 5 |
| Bovespa (Brazil) | -0.7% | +7.9% | -8.6 | 59% | 51% | 7,500 (100%) | 7,500 (100%) | 5 of 5 |

## Money-weighted return (IRR), a year

– in a strategy line: nothing bought in that period. In brackets: bought less than 6 months before the period's end, so the rate annualizes a few weeks; left out of the averages and the gaps.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | +12.0% | +15.2% | +4.4% | +8.9% | +14.4% | +11.0% |
| S&P 500 (SPY) | Monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| Nasdaq Composite | Trend | +14.8% | +14.4% | +4.1% | +20.8% | +16.2% | +14.1% |
| Nasdaq Composite | Monthly | +10.1% | +18.8% | +7.5% | -0.2% | +16.8% | +10.6% |
| FTSE 100 (UK) | Trend | -1.1% | -2.0% | -3.5% | -2.3% | +7.3% | -0.3% |
| FTSE 100 (UK) | Monthly | +4.9% | +3.5% | -1.5% | +3.8% | +12.3% | +4.6% |
| DAX 40 (Germany) | Trend | +16.8% | +6.1% | +6.1% | +1.7% | +14.1% | +8.9% |
| DAX 40 (Germany) | Monthly | +6.8% | +12.4% | -3.7% | +2.9% | +14.0% | +6.5% |
| IBEX 35 (Spain) | Trend | -6.5% | +1.5% | -3.3% | -9.0% | +21.5% | +0.8% |
| IBEX 35 (Spain) | Monthly | -6.9% | +6.8% | -6.7% | -0.6% | +24.0% | +3.3% |
| Nikkei 225 (Japan) | Trend | -2.4% | +6.2% | +7.3% | -8.1% | +12.8% | +3.2% |
| Nikkei 225 (Japan) | Monthly | -5.3% | +22.3% | +1.4% | +3.0% | +21.4% | +8.6% |
| KOSPI (Korea) | Trend | +16.4% | -17.9% | +3.5% | +15.5% | – | +4.4% |
| KOSPI (Korea) | Monthly | +13.8% | -1.6% | -2.5% | -3.6% | – | +1.5% |
| NIFTY 50 (India) | Trend | – | +0.8% | +4.4% | +9.6% | +8.9% | +5.9% |
| NIFTY 50 (India) | Monthly | – | +17.3% | +9.0% | +15.6% | +7.0% | +12.2% |
| Bovespa (Brazil) | Trend | +16.8% | -31.6% | +11.5% | -2.2% | +2.1% | -0.7% |
| Bovespa (Brazil) | Monthly | +11.6% | -6.0% | +19.5% | +2.5% | +12.0% | +7.9% |

## The strategy minus monthly: money-weighted (IRR), points a year

All: the average over the periods where it bought.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | +5.7 | -2.7 | -2.0 | +2.5 | -1.4 | +0.4 |
| Nasdaq Composite | Trend | +4.7 | -4.4 | -3.4 | +21.0 | -0.6 | +3.5 |
| FTSE 100 (UK) | Trend | -6.0 | -5.4 | -2.0 | -6.1 | -5.0 | -4.9 |
| DAX 40 (Germany) | Trend | +10.0 | -6.3 | +9.8 | -1.2 | +0.1 | +2.5 |
| IBEX 35 (Spain) | Trend | +0.5 | -5.3 | +3.4 | -8.3 | -2.6 | -2.5 |
| Nikkei 225 (Japan) | Trend | +2.9 | -16.2 | +5.9 | -11.1 | -8.6 | -5.4 |
| KOSPI (Korea) | Trend | +2.7 | -16.3 | +6.0 | +19.2 | – | +2.9 |
| NIFTY 50 (India) | Trend | – | -16.5 | -4.6 | -6.0 | +2.0 | -6.3 |
| Bovespa (Brazil) | Trend | +5.2 | -25.5 | -8.0 | -4.7 | -9.9 | -8.6 |

## Worst calendar year

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | +2.2% (2007) | -4.5% (2011) | -10.6% (2015) | -20.8% (2022) | -0.9% (2026) | -20.8% (2022) |
| S&P 500 (SPY) | Monthly | -39.6% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.6% (2008) |
| Nasdaq Composite | Trend | -5.4% (2008) | -1.9% (2011) | -9.1% (2015) | -10.4% (2022) | -4.0% (2026) | -10.4% (2022) |
| Nasdaq Composite | Monthly | -43.0% (2008) | -6.7% (2011) | -5.8% (2018) | -32.5% (2022) | +3.2% (2026) | -43.0% (2008) |
| FTSE 100 (UK) | Trend | -11.9% (2007) | -7.5% (2011) | -12.8% (2018) | -13.0% (2022) | -4.4% (2023) | -13.0% (2022) |
| FTSE 100 (UK) | Monthly | -31.8% (2008) | -5.7% (2011) | -13.2% (2018) | -6.7% (2020) | +3.2% (2023) | -31.8% (2008) |
| DAX 40 (Germany) | Trend | -8.2% (2008) | -5.1% (2014) | -11.3% (2018) | -11.5% (2020) | +0.9% (2026) | -11.5% (2020) |
| DAX 40 (Germany) | Monthly | -40.5% (2008) | -20.8% (2011) | -19.4% (2018) | -10.7% (2022) | +6.0% (2026) | -40.5% (2008) |
| IBEX 35 (Spain) | Trend | -23.1% (2010) | -6.0% (2014) | -14.9% (2015) | -8.7% (2022) | +10.0% (2023) | -23.1% (2010) |
| IBEX 35 (Spain) | Monthly | -39.6% (2008) | -21.7% (2011) | -19.4% (2015) | -5.1% (2020) | +12.2% (2026) | -39.6% (2008) |
| Nikkei 225 (Japan) | Trend | -7.7% (2010) | -15.9% (2011) | -14.0% (2018) | -14.1% (2021) | -7.5% (2024) | -15.9% (2011) |
| Nikkei 225 (Japan) | Monthly | -43.9% (2008) | -21.1% (2011) | -13.2% (2018) | -9.3% (2022) | +15.8% (2024) | -43.9% (2008) |
| KOSPI (Korea) | Trend | -16.8% (2008) | -15.2% (2012) | -6.7% (2015) | +1.2% (2019) | – | -16.8% (2008) |
| KOSPI (Korea) | Monthly | -42.3% (2008) | -16.5% (2011) | -18.2% (2018) | -24.4% (2022) | – | -42.3% (2008) |
| NIFTY 50 (India) | Trend | – | -16.5% (2011) | -4.0% (2015) | -7.9% (2022) | -3.8% (2026) | -16.5% (2011) |
| NIFTY 50 (India) | Monthly | – | -26.9% (2011) | -8.5% (2015) | +4.9% (2022) | +0.1% (2026) | -26.9% (2011) |
| Bovespa (Brazil) | Trend | -17.4% (2010) | -16.2% (2013) | -9.7% (2015) | -15.8% (2022) | -14.1% (2024) | -17.4% (2010) |
| Bovespa (Brazil) | Monthly | -45.4% (2008) | -15.0% (2011) | -21.9% (2015) | -13.0% (2021) | -10.8% (2024) | -45.4% (2008) |

## Budget at work

The share of the budget invested, on average over the period's days.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 55% | 81% | 75% | 69% | 92% | 74% |
| S&P 500 (SPY) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nasdaq Composite | Trend | 58% | 80% | 68% | 68% | 90% | 73% |
| Nasdaq Composite | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| FTSE 100 (UK) | Trend | 46% | 68% | 58% | 61% | 78% | 62% |
| FTSE 100 (UK) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| DAX 40 (Germany) | Trend | 65% | 70% | 55% | 63% | 92% | 69% |
| DAX 40 (Germany) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| IBEX 35 (Spain) | Trend | 37% | 56% | 37% | 39% | 98% | 53% |
| IBEX 35 (Spain) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nikkei 225 (Japan) | Trend | 40% | 49% | 65% | 49% | 83% | 57% |
| Nikkei 225 (Japan) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| KOSPI (Korea) | Trend | 70% | 43% | 57% | 36% | – | 51% |
| KOSPI (Korea) | Monthly | 51% | 51% | 51% | 51% | – | 51% |
| NIFTY 50 (India) | Trend | 0% | 53% | 65% | 70% | 74% | 52% |
| NIFTY 50 (India) | Monthly | 0% | 51% | 51% | 51% | 50% | 41% |
| Bovespa (Brazil) | Trend | 72% | 26% | 64% | 61% | 72% | 59% |
| Bovespa (Brazil) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Budget used (of 1,500 a period)

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| S&P 500 (SPY) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| Nasdaq Composite | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| Nasdaq Composite | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| FTSE 100 (UK) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| FTSE 100 (UK) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| DAX 40 (Germany) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| DAX 40 (Germany) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| IBEX 35 (Spain) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| IBEX 35 (Spain) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| Nikkei 225 (Japan) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| Nikkei 225 (Japan) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| KOSPI (Korea) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | – | 6,000 (100%) |
| KOSPI (Korea) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | – | 6,000 (100%) |
| NIFTY 50 (India) | Trend | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 6,000 (80%) |
| NIFTY 50 (India) | Monthly | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 6,000 (80%) |
| Bovespa (Brazil) | Trend | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |
| Bovespa (Brazil) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 (100%) |

## Value at the end

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 1,953 | 2,427 | 1,739 | 1,902 | 2,434 | 10,455 |
| S&P 500 (SPY) | Monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| Nasdaq Composite | Trend | 2,114 | 2,323 | 1,710 | 2,513 | 2,547 | 11,206 |
| Nasdaq Composite | Monthly | 1,837 | 2,175 | 1,744 | 1,495 | 2,068 | 9,318 |
| FTSE 100 (UK) | Trend | 1,462 | 1,410 | 1,368 | 1,415 | 1,878 | 7,533 |
| FTSE 100 (UK) | Monthly | 1,656 | 1,609 | 1,455 | 1,621 | 1,902 | 8,243 |
| DAX 40 (Germany) | Trend | 2,268 | 1,807 | 1,707 | 1,565 | 2,414 | 9,761 |
| DAX 40 (Germany) | Monthly | 1,719 | 1,921 | 1,390 | 1,591 | 1,965 | 8,586 |
| IBEX 35 (Spain) | Trend | 1,358 | 1,555 | 1,412 | 1,267 | 3,180 | 8,771 |
| IBEX 35 (Spain) | Monthly | 1,300 | 1,721 | 1,306 | 1,481 | 2,362 | 8,170 |
| Nikkei 225 (Japan) | Trend | 1,441 | 1,756 | 1,798 | 1,276 | 2,239 | 8,509 |
| Nikkei 225 (Japan) | Monthly | 1,345 | 2,325 | 1,544 | 1,595 | 2,253 | 9,062 |
| KOSPI (Korea) | Trend | 2,308 | 1,011 | 1,632 | 1,884 | – | 6,834 |
| KOSPI (Korea) | Monthly | 1,972 | 1,451 | 1,424 | 1,393 | – | 6,240 |
| NIFTY 50 (India) | Trend | 0 | 1,537 | 1,688 | 1,976 | 1,922 | 7,122 |
| NIFTY 50 (India) | Monthly | 0 | 2,112 | 1,797 | 2,044 | 1,717 | 7,671 |
| Bovespa (Brazil) | Trend | 2,326 | 806 | 2,027 | 1,425 | 1,601 | 8,184 |
| Bovespa (Brazil) | Monthly | 1,890 | 1,324 | 2,203 | 1,578 | 1,892 | 8,887 |

## Trades

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 5 | 3 | 6 | 6 | 6 | 26 |
| Nasdaq Composite | Trend | 5 | 5 | 8 | 4 | 6 | 28 |
| FTSE 100 (UK) | Trend | 9 | 6 | 8 | 7 | 5 | 35 |
| DAX 40 (Germany) | Trend | 3 | 7 | 6 | 7 | 5 | 28 |
| IBEX 35 (Spain) | Trend | 8 | 8 | 6 | 8 | 3 | 33 |
| Nikkei 225 (Japan) | Trend | 5 | 9 | 6 | 12 | 8 | 40 |
| KOSPI (Korea) | Trend | 7 | 12 | 4 | 4 | – | 27 |
| NIFTY 50 (India) | Trend | 0 | 11 | 6 | 9 | 5 | 31 |
| Bovespa (Brazil) | Trend | 9 | 16 | 7 | 10 | 12 | 54 |
