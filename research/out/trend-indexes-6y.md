# Index trend on world indexes

From `research/index_tests.py`: the app's *Index trend* rules (`research/backtest`) on each index alone, settings `research/settings/trend-indexes-6y.json`. Lines: *Trend*: all in 3% above the SMA 200 (up to 10% above it), all out 3% below. Baseline: the same index, an equal share of the budget every month of the period (*Monthly*).

- **Currency:** each index in its own, with no exchange rate (300 is 300 of that currency).
- **Dividends:** included for SPY and the DAX (a total-return index); the other indexes are price only, so their strategy and monthly lines both leave dividends out.
- **Money-weighted (IRR)** on the money invested: idle cash is left out. *Budget at work* and *Budget used* show how much of it was invested.
- **Left out:** KOSPI (Korea) 2023–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).
- **Left out:** KOSPI (Korea) 2021–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).
- **Prices start late on Yahoo:** NIFTY 50 (India) from 2007-09-17, so it sits out the periods before.

```json
{
  "title": "Index trend",
  "template": "trend",
  "pool": [
    "SPY"
  ],
  "years": 22,
  "yearsAPeriod": 6,
  "periodStep": 4,
  "periodCount": 5,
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

## Summary, all periods

IRR: a year, the average of the periods where the line bought (not those bought under 6 months before the end). Gap: the strategy minus monthly, the average over the periods where it bought. Budget at work: the share invested, on average over the days. Budget used: what was spent, of the periods' budgets.

| Index | IRR Trend | IRR Monthly | Gap Trend | At work Trend | At work Monthly | Used Trend | Used Monthly | Periods bought Trend |
|---|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | +11.7% | +10.5% | +1.2 | 79% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| Nasdaq Composite | +13.9% | +11.0% | +3.0 | 75% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| FTSE 100 (UK) | +2.0% | +3.9% | -2.0 | 70% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| DAX 40 (Germany) | +10.2% | +7.0% | +3.2 | 72% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| IBEX 35 (Spain) | +4.6% | +2.6% | +2.0 | 57% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| Nikkei 225 (Japan) | +2.8% | +7.5% | -4.7 | 55% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |
| KOSPI (Korea) | +6.8% | +2.9% | +3.9 | 58% | 51% | 7,500 (100%) | 7,500 (100%) | 4 of 4 |
| NIFTY 50 (India) | +8.6% | +11.7% | -3.1 | 57% | 40% | 7,500 (80%) | 7,500 (80%) | 4 of 5 |
| Bovespa (Brazil) | +0.8% | +8.2% | -7.3 | 59% | 51% | 9,375 (100%) | 9,375 (100%) | 5 of 5 |

## Money-weighted return (IRR), a year

– in a strategy line: nothing bought in that period. In brackets: bought less than 6 months before the period's end, so the rate annualizes a few weeks; left out of the averages and the gaps.

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | +11.2% | +16.4% | +10.2% | +10.0% | +10.8% | +11.7% |
| S&P 500 (SPY) | Monthly | +4.0% | +17.6% | +8.2% | +8.6% | +14.2% | +10.5% |
| Nasdaq Composite | Trend | +7.9% | +16.9% | +11.0% | +19.0% | +14.8% | +13.9% |
| Nasdaq Composite | Monthly | +6.6% | +18.6% | +9.8% | +5.5% | +14.3% | +11.0% |
| FTSE 100 (UK) | Trend | +5.9% | +3.1% | -0.7% | -3.1% | +4.7% | +2.0% |
| FTSE 100 (UK) | Monthly | +3.0% | +5.0% | -0.4% | +1.8% | +10.3% | +3.9% |
| DAX 40 (Germany) | Trend | +18.2% | +11.1% | +8.3% | +0.7% | +12.6% | +10.2% |
| DAX 40 (Germany) | Monthly | +6.3% | +12.4% | +0.5% | +2.6% | +13.1% | +7.0% |
| IBEX 35 (Spain) | Trend | +10.9% | +0.3% | +0.8% | -4.6% | +15.6% | +4.6% |
| IBEX 35 (Spain) | Monthly | -4.1% | +3.4% | -4.1% | -2.2% | +20.2% | +2.6% |
| Nikkei 225 (Japan) | Trend | +6.1% | +4.6% | +6.0% | -3.9% | +1.2% | +2.8% |
| Nikkei 225 (Japan) | Monthly | -5.6% | +16.5% | +4.8% | +3.7% | +18.2% | +7.5% |
| KOSPI (Korea) | Trend | +20.0% | -2.1% | -3.1% | +12.3% | – | +6.8% |
| KOSPI (Korea) | Monthly | +12.4% | +2.0% | -0.8% | -2.0% | – | +2.9% |
| NIFTY 50 (India) | Trend | – | +11.1% | +6.2% | +10.1% | +6.9% | +8.6% |
| NIFTY 50 (India) | Monthly | – | +14.6% | +10.1% | +13.5% | +8.5% | +11.7% |
| Bovespa (Brazil) | Trend | +18.2% | -16.4% | -0.4% | +5.2% | -2.5% | +0.8% |
| Bovespa (Brazil) | Monthly | +14.9% | -4.1% | +14.0% | +6.0% | +10.0% | +8.2% |

## The strategy minus monthly: money-weighted (IRR), points a year

All: the average over the periods where it bought.

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | +7.2 | -1.2 | +2.0 | +1.4 | -3.5 | +1.2 |
| Nasdaq Composite | Trend | +1.3 | -1.7 | +1.2 | +13.5 | +0.5 | +3.0 |
| FTSE 100 (UK) | Trend | +2.9 | -1.9 | -0.3 | -4.9 | -5.6 | -2.0 |
| DAX 40 (Germany) | Trend | +11.9 | -1.3 | +7.8 | -1.9 | -0.4 | +3.2 |
| IBEX 35 (Spain) | Trend | +15.0 | -3.1 | +4.9 | -2.4 | -4.7 | +2.0 |
| Nikkei 225 (Japan) | Trend | +11.7 | -11.8 | +1.3 | -7.6 | -17.1 | -4.7 |
| KOSPI (Korea) | Trend | +7.6 | -4.2 | -2.2 | +14.3 | – | +3.9 |
| NIFTY 50 (India) | Trend | – | -3.5 | -3.8 | -3.4 | -1.6 | -3.1 |
| Bovespa (Brazil) | Trend | +3.3 | -12.3 | -14.4 | -0.8 | -12.5 | -7.3 |

## Worst calendar year

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | +2.1% (2007) | -2.5% (2011) | -11.0% (2015) | -20.8% (2022) | -20.8% (2022) | -20.8% (2022) |
| S&P 500 (SPY) | Monthly | -37.9% (2008) | +1.3% (2011) | -5.3% (2018) | -17.8% (2022) | -16.1% (2022) | -37.9% (2008) |
| Nasdaq Composite | Trend | -5.8% (2005) | -2.9% (2011) | -9.6% (2015) | -10.4% (2022) | -10.4% (2022) | -10.4% (2022) |
| Nasdaq Composite | Monthly | -41.6% (2008) | -2.6% (2011) | -5.0% (2018) | -32.8% (2022) | -31.2% (2022) | -41.6% (2008) |
| FTSE 100 (UK) | Trend | -10.5% (2007) | -6.8% (2012) | -12.8% (2018) | -13.0% (2022) | -13.0% (2022) | -13.0% (2022) |
| FTSE 100 (UK) | Monthly | -31.5% (2008) | -5.6% (2011) | -12.9% (2018) | -14.1% (2018) | +1.2% (2022) | -31.5% (2008) |
| DAX 40 (Germany) | Trend | -8.2% (2008) | -5.1% (2014) | -11.3% (2018) | -11.5% (2020) | -6.8% (2022) | -11.5% (2020) |
| DAX 40 (Germany) | Monthly | -40.4% (2008) | -15.8% (2011) | -18.9% (2018) | -21.0% (2018) | -8.0% (2022) | -40.4% (2008) |
| IBEX 35 (Spain) | Trend | -23.1% (2010) | -23.1% (2010) | -14.9% (2015) | -8.7% (2022) | -8.7% (2022) | -23.1% (2010) |
| IBEX 35 (Spain) | Monthly | -39.5% (2008) | -15.1% (2011) | -15.5% (2018) | -17.0% (2018) | -4.1% (2022) | -39.5% (2008) |
| Nikkei 225 (Japan) | Trend | -7.7% (2010) | -14.5% (2011) | -14.0% (2018) | -14.1% (2021) | -18.5% (2021) | -18.5% (2021) |
| Nikkei 225 (Japan) | Monthly | -42.9% (2008) | -18.2% (2011) | -12.7% (2018) | -14.8% (2018) | -9.2% (2022) | -42.9% (2008) |
| KOSPI (Korea) | Trend | -16.8% (2008) | -15.2% (2012) | -11.7% (2014) | -4.0% (2018) | – | -16.8% (2008) |
| KOSPI (Korea) | Monthly | -41.3% (2008) | -11.9% (2011) | -17.8% (2018) | -24.6% (2022) | – | -41.3% (2008) |
| NIFTY 50 (India) | Trend | – | -16.7% (2011) | -11.9% (2013) | -7.9% (2022) | -7.9% (2022) | -16.7% (2011) |
| NIFTY 50 (India) | Monthly | – | -25.1% (2011) | -4.9% (2015) | +2.4% (2018) | -0.7% (2026) | -25.1% (2011) |
| Bovespa (Brazil) | Trend | -17.4% (2010) | -17.4% (2010) | -18.5% (2013) | -15.8% (2022) | -15.8% (2022) | -18.5% (2013) |
| Bovespa (Brazil) | Monthly | -42.5% (2008) | -17.5% (2011) | -15.4% (2015) | -12.6% (2021) | -16.5% (2021) | -42.5% (2008) |

## Budget at work

The share of the budget invested, on average over the period's days.

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 70% | 81% | 90% | 77% | 78% | 79% |
| S&P 500 (SPY) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nasdaq Composite | Trend | 60% | 79% | 87% | 76% | 75% | 75% |
| Nasdaq Composite | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| FTSE 100 (UK) | Trend | 67% | 72% | 70% | 63% | 76% | 70% |
| FTSE 100 (UK) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| DAX 40 (Germany) | Trend | 76% | 78% | 64% | 60% | 80% | 72% |
| DAX 40 (Germany) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| IBEX 35 (Spain) | Trend | 61% | 50% | 53% | 42% | 79% | 57% |
| IBEX 35 (Spain) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nikkei 225 (Japan) | Trend | 50% | 50% | 62% | 62% | 51% | 55% |
| Nikkei 225 (Japan) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| KOSPI (Korea) | Trend | 73% | 63% | 48% | 50% | – | 58% |
| KOSPI (Korea) | Monthly | 51% | 51% | 51% | 51% | – | 51% |
| NIFTY 50 (India) | Trend | 0% | 73% | 70% | 78% | 67% | 57% |
| NIFTY 50 (India) | Monthly | 0% | 51% | 51% | 51% | 50% | 40% |
| Bovespa (Brazil) | Trend | 80% | 45% | 45% | 71% | 56% | 59% |
| Bovespa (Brazil) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Budget used (of 1,875 a period)

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| S&P 500 (SPY) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nasdaq Composite | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nasdaq Composite | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| FTSE 100 (UK) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| FTSE 100 (UK) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| DAX 40 (Germany) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| DAX 40 (Germany) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| IBEX 35 (Spain) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| IBEX 35 (Spain) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nikkei 225 (Japan) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Nikkei 225 (Japan) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| KOSPI (Korea) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | – | 7,500 (100%) |
| KOSPI (Korea) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | – | 7,500 (100%) |
| NIFTY 50 (India) | Trend | 0 (0%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 7,500 (80%) |
| NIFTY 50 (India) | Monthly | 0 (0%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 7,500 (80%) |
| Bovespa (Brazil) | Trend | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |
| Bovespa (Brazil) | Monthly | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 1,875 (100%) | 9,375 (100%) |

## Value at the end

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 2,966 | 3,946 | 3,163 | 2,898 | 3,041 | 16,013 |
| S&P 500 (SPY) | Monthly | 2,116 | 3,191 | 2,405 | 2,433 | 2,856 | 13,000 |
| Nasdaq Composite | Trend | 2,576 | 3,919 | 3,232 | 4,138 | 3,463 | 17,328 |
| Nasdaq Composite | Monthly | 2,292 | 3,292 | 2,525 | 2,215 | 2,862 | 13,186 |
| FTSE 100 (UK) | Trend | 2,379 | 2,136 | 1,821 | 1,648 | 2,337 | 10,320 |
| FTSE 100 (UK) | Monthly | 2,054 | 2,181 | 1,852 | 1,981 | 2,548 | 10,616 |
| DAX 40 (Germany) | Trend | 4,048 | 3,068 | 2,533 | 1,922 | 3,309 | 14,881 |
| DAX 40 (Germany) | Monthly | 2,270 | 2,734 | 1,903 | 2,029 | 2,759 | 11,695 |
| IBEX 35 (Spain) | Trend | 2,671 | 1,893 | 1,927 | 1,667 | 3,799 | 11,957 |
| IBEX 35 (Spain) | Monthly | 1,655 | 2,079 | 1,655 | 1,751 | 3,407 | 10,547 |
| Nikkei 225 (Japan) | Trend | 2,230 | 2,220 | 2,338 | 1,633 | 1,974 | 10,394 |
| Nikkei 225 (Japan) | Monthly | 1,581 | 3,085 | 2,168 | 2,098 | 3,215 | 12,147 |
| KOSPI (Korea) | Trend | 4,138 | 1,741 | 1,668 | 2,679 | – | 10,225 |
| KOSPI (Korea) | Monthly | 2,731 | 1,995 | 1,827 | 1,763 | – | 8,316 |
| NIFTY 50 (India) | Trend | 0 | 2,947 | 2,460 | 2,945 | 2,447 | 10,800 |
| NIFTY 50 (India) | Monthly | 0 | 2,920 | 2,544 | 2,824 | 2,410 | 10,698 |
| Bovespa (Brazil) | Trend | 4,124 | 1,252 | 1,848 | 2,298 | 1,690 | 11,213 |
| Bovespa (Brazil) | Monthly | 2,946 | 1,656 | 2,866 | 2,252 | 2,522 | 12,241 |

## Trades

| Index | Line | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Trend | 5 | 5 | 6 | 8 | 10 | 34 |
| Nasdaq Composite | Trend | 9 | 7 | 8 | 6 | 8 | 38 |
| FTSE 100 (UK) | Trend | 9 | 8 | 10 | 11 | 9 | 47 |
| DAX 40 (Germany) | Trend | 5 | 7 | 8 | 11 | 7 | 38 |
| IBEX 35 (Spain) | Trend | 8 | 12 | 12 | 10 | 7 | 49 |
| Nikkei 225 (Japan) | Trend | 9 | 11 | 10 | 16 | 18 | 64 |
| KOSPI (Korea) | Trend | 9 | 14 | 10 | 6 | – | 39 |
| NIFTY 50 (India) | Trend | 0 | 13 | 10 | 11 | 9 | 43 |
| Bovespa (Brazil) | Trend | 13 | 20 | 15 | 14 | 18 | 80 |
