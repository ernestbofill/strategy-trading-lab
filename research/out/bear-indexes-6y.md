# Bear markets on world indexes

From `research/index_tests.py`: the app's *Bear markets* rules (`research/backtest`) on each index alone, settings `research/settings/bear-indexes-6y.json`. Lines: *Bear −25%*: 25% below the recent high. Baseline: the same index, an equal share of the budget every month of the period (*Monthly*).

- **Currency:** each index in its own, with no exchange rate (300 is 300 of that currency).
- **Dividends:** included for SPY and the DAX (a total-return index); the other indexes are price only, so their strategy and monthly lines both leave dividends out.
- **Money-weighted (IRR)** on the money invested: idle cash is left out. *Budget at work* and *Budget used* show how much of it was invested.
- **Left out:** KOSPI (Korea) 2023–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).
- **Left out:** KOSPI (Korea) 2021–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).
- **Prices start late on Yahoo:** NIFTY 50 (India) from 2007-09-17, so it sits out the periods before.

```json
{
  "title": "Bear markets",
  "template": "bear",
  "pool": [
    "^GSPC"
  ],
  "years": 22,
  "yearsAPeriod": 6,
  "periodStep": 4,
  "periodCount": 5,
  "budget": 1875,
  "perTrade": 375,
  "tradesAStock": 5,
  "monthlyLimit": 1875,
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

## Summary, all periods

IRR: a year, the average of the periods where the line bought (not those bought under 6 months before the end). Gap: the strategy minus monthly, the average over the periods where it bought. Budget at work: the share invested, on average over the days. Budget used: what was spent, of the periods' budgets.

| Index | IRR Bear −25% | IRR Monthly | Gap Bear −25% | At work Bear −25% | At work Monthly | Used Bear −25% | Used Monthly | Periods bought Bear −25% |
|---|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | +17.8% | +10.5% | +7.7 | 36% | 51% | 5,625 (60%) | 9,375 (100%) | 3 of 5 |
| Nasdaq Composite | +18.9% | +11.0% | +7.7 | 51% | 51% | 7,500 (80%) | 9,375 (100%) | 4 of 5 |
| FTSE 100 (UK) | +12.0% | +3.9% | +8.8 | 36% | 51% | 5,625 (60%) | 9,375 (100%) | 3 of 5 |
| DAX 40 (Germany) | +16.0% | +7.0% | +8.9 | 36% | 51% | 5,625 (60%) | 9,375 (100%) | 3 of 5 |
| IBEX 35 (Spain) | +2.8% | +2.6% | +4.6 | 45% | 51% | 7,500 (80%) | 9,375 (100%) | 4 of 5 |
| Nikkei 225 (Japan) | +9.6% | +7.5% | +2.1 | 55% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| KOSPI (Korea) | +13.9% | +2.9% | +9.7 | 45% | 51% | 5,625 (75%) | 7,500 (100%) | 3 of 4 |
| NIFTY 50 (India) | +25.4% | +11.7% | +11.3 | 29% | 40% | 3,750 (40%) | 7,500 (80%) | 2 of 5 |
| Bovespa (Brazil) | +12.4% | +8.2% | +4.7 | 54% | 51% | 7,500 (80%) | 9,375 (100%) | 4 of 5 |

## Money-weighted return (IRR), a year

– in a strategy line: nothing bought in that period. In brackets: bought less than 6 months before the period's end, so the rate annualizes a few weeks; left out of the averages and the gaps.

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | +18.6% | +19.5% | – | +15.3% | – | +17.8% |
| S&P 500 (SPY) | Monthly | +4.0% | +17.6% | +8.2% | +8.6% | +14.2% | +10.5% |
| Nasdaq Composite | Bear −25% | +26.4% | +21.7% | – | +9.2% | +18.3% | +18.9% |
| Nasdaq Composite | Monthly | +6.6% | +18.6% | +9.8% | +5.5% | +14.3% | +11.0% |
| FTSE 100 (UK) | Bear −25% | +17.3% | +8.9% | – | +9.9% | – | +12.0% |
| FTSE 100 (UK) | Monthly | +3.0% | +5.0% | -0.4% | +1.8% | +10.3% | +3.9% |
| DAX 40 (Germany) | Bear −25% | +19.6% | +15.6% | – | +12.9% | – | +16.0% |
| DAX 40 (Germany) | Monthly | +6.3% | +12.4% | +0.5% | +2.6% | +13.1% | +7.0% |
| IBEX 35 (Spain) | Bear −25% | -0.8% | +4.5% | -0.6% | +8.1% | – | +2.8% |
| IBEX 35 (Spain) | Monthly | -4.1% | +3.4% | -4.1% | -2.2% | +20.2% | +2.6% |
| Nikkei 225 (Japan) | Bear −25% | -8.3% | +14.2% | +7.2% | +11.3% | +23.8% | +9.6% |
| Nikkei 225 (Japan) | Monthly | -5.6% | +16.5% | +4.8% | +3.7% | +18.2% | +7.5% |
| KOSPI (Korea) | Bear −25% | +23.8% | +9.2% | – | +8.6% | – | +13.9% |
| KOSPI (Korea) | Monthly | +12.4% | +2.0% | -0.8% | -2.0% | – | +2.9% |
| NIFTY 50 (India) | Bear −25% | – | +20.1% | – | +30.6% | – | +25.4% |
| NIFTY 50 (India) | Monthly | – | +14.6% | +10.1% | +13.5% | +8.5% | +11.7% |
| Bovespa (Brazil) | Bear −25% | +21.9% | +3.9% | +11.1% | +12.8% | – | +12.4% |
| Bovespa (Brazil) | Monthly | +14.9% | -4.1% | +14.0% | +6.0% | +10.0% | +8.2% |

## The strategy minus monthly: money-weighted (IRR), points a year

All: the average over the periods where it bought.

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | +14.6 | +1.9 | – | +6.7 | – | +7.7 |
| Nasdaq Composite | Bear −25% | +19.8 | +3.1 | – | +3.8 | +4.0 | +7.7 |
| FTSE 100 (UK) | Bear −25% | +14.3 | +3.9 | – | +8.1 | – | +8.8 |
| DAX 40 (Germany) | Bear −25% | +13.3 | +3.2 | – | +10.3 | – | +8.9 |
| IBEX 35 (Spain) | Bear −25% | +3.3 | +1.1 | +3.5 | +10.4 | – | +4.6 |
| Nikkei 225 (Japan) | Bear −25% | -2.7 | -2.2 | +2.4 | +7.6 | +5.5 | +2.1 |
| KOSPI (Korea) | Bear −25% | +11.4 | +7.2 | – | +10.6 | – | +9.7 |
| NIFTY 50 (India) | Bear −25% | – | +5.5 | – | +17.1 | – | +11.3 |
| Bovespa (Brazil) | Bear −25% | +6.9 | +8.0 | -3.0 | +6.8 | – | +4.7 |

## Worst calendar year

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | -1.5% (2008) | +1.9% (2011) | – | -18.2% (2022) | – | -18.2% (2022) |
| S&P 500 (SPY) | Monthly | -37.9% (2008) | +1.3% (2011) | -5.3% (2018) | -17.8% (2022) | -16.1% (2022) | -37.9% (2008) |
| Nasdaq Composite | Bear −25% | -2.9% (2008) | -1.8% (2011) | – | -33.1% (2022) | -9.6% (2022) | -33.1% (2022) |
| Nasdaq Composite | Monthly | -41.6% (2008) | -2.6% (2011) | -5.0% (2018) | -32.8% (2022) | -31.2% (2022) | -41.6% (2008) |
| FTSE 100 (UK) | Bear −25% | +9.0% (2010) | -5.5% (2011) | – | +0.9% (2022) | – | -5.5% (2011) |
| FTSE 100 (UK) | Monthly | -31.5% (2008) | -5.6% (2011) | -12.9% (2018) | -14.1% (2018) | +1.2% (2022) | -31.5% (2008) |
| DAX 40 (Germany) | Bear −25% | +3.1% (2008) | -14.7% (2011) | – | -12.3% (2022) | – | -14.7% (2011) |
| DAX 40 (Germany) | Monthly | -40.4% (2008) | -15.8% (2011) | -18.9% (2018) | -21.0% (2018) | -8.0% (2022) | -40.4% (2008) |
| IBEX 35 (Spain) | Bear −25% | -17.4% (2010) | -17.4% (2010) | -15.0% (2018) | -5.6% (2022) | – | -17.4% (2010) |
| IBEX 35 (Spain) | Monthly | -39.5% (2008) | -15.1% (2011) | -15.5% (2018) | -17.0% (2018) | -4.1% (2022) | -39.5% (2008) |
| Nikkei 225 (Japan) | Bear −25% | -34.9% (2008) | -17.3% (2011) | -12.1% (2018) | -9.4% (2022) | +9.4% (2024) | -34.9% (2008) |
| Nikkei 225 (Japan) | Monthly | -42.9% (2008) | -18.2% (2011) | -12.7% (2018) | -14.8% (2018) | -9.2% (2022) | -42.9% (2008) |
| KOSPI (Korea) | Bear −25% | -15.6% (2008) | -11.0% (2011) | – | -24.9% (2022) | – | -24.9% (2022) |
| KOSPI (Korea) | Monthly | -41.3% (2008) | -11.9% (2011) | -17.8% (2018) | -24.6% (2022) | – | -41.3% (2008) |
| NIFTY 50 (India) | Bear −25% | – | -24.6% (2011) | – | +4.3% (2022) | – | -24.6% (2011) |
| NIFTY 50 (India) | Monthly | – | -25.1% (2011) | -4.9% (2015) | +2.4% (2018) | -0.7% (2026) | -25.1% (2011) |
| Bovespa (Brazil) | Bear −25% | -19.3% (2008) | -18.1% (2011) | -13.3% (2015) | -12.1% (2021) | – | -19.3% (2008) |
| Bovespa (Brazil) | Monthly | -42.5% (2008) | -17.5% (2011) | -15.4% (2015) | -12.6% (2021) | -16.5% (2021) | -42.5% (2008) |

## Budget at work

The share of the budget invested, on average over the period's days.

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 36% | 99% | 0% | 45% | 0% | 36% |
| S&P 500 (SPY) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nasdaq Composite | Bear −25% | 36% | 99% | 0% | 45% | 75% | 51% |
| Nasdaq Composite | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| FTSE 100 (UK) | Bear −25% | 36% | 98% | 0% | 45% | 0% | 36% |
| FTSE 100 (UK) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| DAX 40 (Germany) | Bear −25% | 36% | 98% | 0% | 45% | 0% | 36% |
| DAX 40 (Germany) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| IBEX 35 (Spain) | Bear −25% | 37% | 98% | 48% | 45% | 0% | 45% |
| IBEX 35 (Spain) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nikkei 225 (Japan) | Bear −25% | 48% | 98% | 47% | 45% | 38% | 55% |
| Nikkei 225 (Japan) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| KOSPI (Korea) | Bear −25% | 37% | 99% | 0% | 45% | – | 45% |
| KOSPI (Korea) | Monthly | 51% | 51% | 51% | 51% | – | 51% |
| NIFTY 50 (India) | Bear −25% | 0% | 99% | 0% | 45% | 0% | 29% |
| NIFTY 50 (India) | Monthly | 0% | 51% | 51% | 51% | 50% | 40% |
| Bovespa (Brazil) | Bear −25% | 38% | 99% | 90% | 46% | 0% | 54% |
| Bovespa (Brazil) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Budget used (of 1,875 a period)

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 1,875 (100%) | 0 (0%) | 5,625 (60%) |
| S&P 500 (SPY) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nasdaq Composite | Bear −25% | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 1,875 (100%) | 1,875 (100%) | 7,500 (80%) |
| Nasdaq Composite | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| FTSE 100 (UK) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 1,875 (100%) | 0 (0%) | 5,625 (60%) |
| FTSE 100 (UK) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| DAX 40 (Germany) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 1,875 (100%) | 0 (0%) | 5,625 (60%) |
| DAX 40 (Germany) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| IBEX 35 (Spain) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 7,500 (80%) |
| IBEX 35 (Spain) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nikkei 225 (Japan) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nikkei 225 (Japan) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| KOSPI (Korea) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 1,875 (100%) | – | 5,625 (75%) |
| KOSPI (Korea) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | – | 7,500 (100%) |
| NIFTY 50 (India) | Bear −25% | 0 (0%) | 1,875 (100%) | 0 (0%) | 1,875 (100%) | 0 (0%) | 3,750 (40%) |
| NIFTY 50 (India) | Monthly | 0 (0%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 7,500 (80%) |
| Bovespa (Brazil) | Bear −25% | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 0 (0%) | 7,500 (80%) |
| Bovespa (Brazil) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |

## Value at the end

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 2,700 | 5,360 | 0 | 2,758 | 0 | 10,819 |
| S&P 500 (SPY) | Monthly | 2,116 | 3,191 | 2,405 | 2,433 | 2,856 | 13,000 |
| Nasdaq Composite | Bear −25% | 3,094 | 5,985 | 0 | 2,384 | 3,968 | 15,432 |
| Nasdaq Composite | Monthly | 2,292 | 3,292 | 2,525 | 2,215 | 2,862 | 13,186 |
| FTSE 100 (UK) | Bear −25% | 2,638 | 3,086 | 0 | 2,415 | 0 | 8,139 |
| FTSE 100 (UK) | Monthly | 2,054 | 2,181 | 1,852 | 1,981 | 2,548 | 10,616 |
| DAX 40 (Germany) | Bear −25% | 2,749 | 4,385 | 0 | 2,600 | 0 | 9,733 |
| DAX 40 (Germany) | Monthly | 2,270 | 2,734 | 1,903 | 2,029 | 2,759 | 11,695 |
| IBEX 35 (Spain) | Bear −25% | 1,842 | 2,429 | 1,843 | 2,315 | 0 | 8,429 |
| IBEX 35 (Spain) | Monthly | 1,655 | 2,079 | 1,655 | 1,751 | 3,407 | 10,547 |
| Nikkei 225 (Japan) | Bear −25% | 1,463 | 4,107 | 2,278 | 2,498 | 3,028 | 13,374 |
| Nikkei 225 (Japan) | Monthly | 1,581 | 3,085 | 2,168 | 2,098 | 3,215 | 12,147 |
| KOSPI (Korea) | Bear −25% | 3,018 | 3,158 | 0 | 2,339 | – | 8,515 |
| KOSPI (Korea) | Monthly | 2,731 | 1,995 | 1,827 | 1,763 | – | 8,316 |
| NIFTY 50 (India) | Bear −25% | 0 | 5,534 | 0 | 3,842 | 0 | 9,376 |
| NIFTY 50 (India) | Monthly | 0 | 2,920 | 2,544 | 2,824 | 2,410 | 10,698 |
| Bovespa (Brazil) | Bear −25% | 2,933 | 2,352 | 3,296 | 2,607 | 0 | 11,187 |
| Bovespa (Brazil) | Monthly | 2,946 | 1,656 | 2,866 | 2,252 | 2,522 | 12,241 |

## Trades

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 5 | 5 | 0 | 5 | 0 | 15 |
| Nasdaq Composite | Bear −25% | 5 | 5 | 0 | 5 | 5 | 20 |
| FTSE 100 (UK) | Bear −25% | 5 | 5 | 0 | 5 | 0 | 15 |
| DAX 40 (Germany) | Bear −25% | 5 | 5 | 0 | 5 | 0 | 15 |
| IBEX 35 (Spain) | Bear −25% | 5 | 5 | 5 | 5 | 0 | 20 |
| Nikkei 225 (Japan) | Bear −25% | 5 | 5 | 5 | 5 | 5 | 25 |
| KOSPI (Korea) | Bear −25% | 5 | 5 | 0 | 5 | – | 15 |
| NIFTY 50 (India) | Bear −25% | 0 | 5 | 0 | 5 | 0 | 10 |
| Bovespa (Brazil) | Bear −25% | 5 | 5 | 5 | 5 | 0 | 20 |
