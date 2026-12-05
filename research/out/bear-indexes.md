# Bear markets on world indexes

From `research/bear_indexes.py`: the app's *Bear markets* rules (`research/backtest`) on each index alone, settings `research/settings/bear-indexes.json`. Baseline: the same index, an equal share of the budget every month of the period. Each index in its own currency (no exchange rate), price returns without dividends (the DAX includes them). Money-weighted (IRR) on the money invested: idle cash is left out; *All* is the average of the periods.

Left out: KOSPI (Korea) 2023–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).

```json
{
  "template": "bear",
  "pool": [
    "^GSPC"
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

## Money-weighted return (IRR), a year

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | +16.8% | – | – | +13.2% | – | +15.0% |
| S&P 500 | Monthly | +4.2% | +15.6% | +4.2% | +4.7% | +14.4% | +8.6% |
| Nasdaq Composite | Bear | +26.4% | – | – | +9.2% | – | +17.8% |
| Nasdaq Composite | Monthly | +10.1% | +18.8% | +7.5% | -0.2% | +16.8% | +10.6% |
| Bovespa (Brazil) | Bear | +21.9% | -2.1% | +27.1% | +12.8% | – | +14.9% |
| Bovespa (Brazil) | Monthly | +11.6% | -6.0% | +19.5% | +2.5% | +12.0% | +7.9% |
| KOSPI (Korea) | Bear | +23.8% | +1.4% | – | +8.6% | – | +11.3% |
| KOSPI (Korea) | Monthly | +13.8% | -1.6% | -2.5% | -3.6% | – | +1.5% |
| NIFTY 50 (India) | Bear | – | – | – | +30.6% | – | +30.6% |
| NIFTY 50 (India) | Monthly | – | +17.3% | +9.0% | +15.6% | +7.0% | +12.2% |
| Nikkei 225 (Japan) | Bear | -8.3% | – | +7.2% | +11.3% | +23.8% | +8.5% |
| Nikkei 225 (Japan) | Monthly | -5.3% | +22.3% | +1.4% | +3.0% | +21.4% | +8.6% |
| DAX 40 (Germany) | Bear | +19.6% | +18.9% | – | +12.9% | – | +17.1% |
| DAX 40 (Germany) | Monthly | +6.8% | +12.4% | -3.7% | +2.9% | +14.0% | +6.5% |
| IBEX 35 (Spain) | Bear | -0.8% | +6.7% | -0.6% | +8.1% | – | +3.3% |
| IBEX 35 (Spain) | Monthly | -6.9% | +6.8% | -6.7% | -0.6% | +24.0% | +3.3% |

## Bear minus monthly: money-weighted (IRR), points a year

All: the average over the periods where bear bought.

| Index | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|
| S&P 500 | +12.6 | – | – | +8.6 | – | +10.6 |
| Nasdaq Composite | +16.3 | – | – | +9.4 | – | +12.9 |
| Bovespa (Brazil) | +10.3 | +3.9 | +7.6 | +10.3 | – | +8.1 |
| KOSPI (Korea) | +10.0 | +3.1 | – | +12.2 | – | +8.4 |
| NIFTY 50 (India) | – | – | – | +15.0 | – | +15.0 |
| Nikkei 225 (Japan) | -3.0 | – | +5.8 | +8.2 | +2.4 | +3.3 |
| DAX 40 (Germany) | +12.8 | +6.5 | – | +10.0 | – | +9.8 |
| IBEX 35 (Spain) | +6.1 | -0.1 | +6.1 | +8.7 | – | +5.2 |

## Worst calendar year

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | +0.1% (2008) | – | – | -19.4% (2022) | – | -19.4% (2022) |
| S&P 500 | Monthly | -41.3% (2008) | -3.3% (2011) | -7.6% (2018) | -18.7% (2022) | +5.9% (2026) | -41.3% (2008) |
| Nasdaq Composite | Bear | -2.9% (2008) | – | – | -33.1% (2022) | – | -33.1% (2022) |
| Nasdaq Composite | Monthly | -43.0% (2008) | -6.7% (2011) | -5.8% (2018) | -32.5% (2022) | +3.2% (2026) | -43.0% (2008) |
| Bovespa (Brazil) | Bear | -19.3% (2008) | -15.5% (2013) | +15.0% (2018) | -12.1% (2021) | – | -19.3% (2008) |
| Bovespa (Brazil) | Monthly | -45.4% (2008) | -15.0% (2011) | -21.9% (2015) | -13.0% (2021) | -10.8% (2024) | -45.4% (2008) |
| KOSPI (Korea) | Bear | -15.6% (2008) | -4.8% (2014) | – | -24.9% (2022) | – | -24.9% (2022) |
| KOSPI (Korea) | Monthly | -42.3% (2008) | -16.5% (2011) | -18.2% (2018) | -24.4% (2022) | – | -42.3% (2008) |
| NIFTY 50 (India) | Bear | – | – | – | +4.3% (2022) | – | +4.3% (2022) |
| NIFTY 50 (India) | Monthly | – | -26.9% (2011) | -8.5% (2015) | +4.9% (2022) | +0.1% (2026) | -26.9% (2011) |
| Nikkei 225 (Japan) | Bear | -34.9% (2008) | – | -12.1% (2018) | -9.4% (2022) | +9.4% (2024) | -34.9% (2008) |
| Nikkei 225 (Japan) | Monthly | -43.9% (2008) | -21.1% (2011) | -13.2% (2018) | -9.3% (2022) | +15.8% (2024) | -43.9% (2008) |
| DAX 40 (Germany) | Bear | +3.1% (2008) | +2.6% (2014) | – | -12.3% (2022) | – | -12.3% (2022) |
| DAX 40 (Germany) | Monthly | -40.5% (2008) | -20.8% (2011) | -19.4% (2018) | -10.7% (2022) | +6.0% (2026) | -40.5% (2008) |
| IBEX 35 (Spain) | Bear | -17.4% (2010) | -4.7% (2012) | -15.0% (2018) | -5.6% (2022) | – | -17.4% (2010) |
| IBEX 35 (Spain) | Monthly | -39.6% (2008) | -21.7% (2011) | -19.4% (2015) | -5.1% (2020) | +12.2% (2026) | -39.6% (2008) |

## Budget at work

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | 53% | 0% | 0% | 68% | 0% | 24% |
| S&P 500 | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nasdaq Composite | Bear | 53% | 0% | 0% | 68% | 0% | 24% |
| Nasdaq Composite | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Bovespa (Brazil) | Bear | 57% | 83% | 71% | 68% | 0% | 56% |
| Bovespa (Brazil) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| KOSPI (Korea) | Bear | 56% | 79% | 0% | 67% | – | 51% |
| KOSPI (Korea) | Monthly | 51% | 51% | 51% | 51% | – | 51% |
| NIFTY 50 (India) | Bear | 0% | 0% | 0% | 67% | 0% | 13% |
| NIFTY 50 (India) | Monthly | 0% | 51% | 51% | 51% | 50% | 41% |
| Nikkei 225 (Japan) | Bear | 71% | 0% | 70% | 67% | 57% | 53% |
| Nikkei 225 (Japan) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| DAX 40 (Germany) | Bear | 53% | 83% | 0% | 67% | 0% | 41% |
| DAX 40 (Germany) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| IBEX 35 (Spain) | Bear | 55% | 83% | 72% | 68% | 0% | 55% |
| IBEX 35 (Spain) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Spent (of 1,500 a period)

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| S&P 500 | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| Nasdaq Composite | Bear | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| Nasdaq Composite | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| Bovespa (Brazil) | Bear | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 |
| Bovespa (Brazil) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| KOSPI (Korea) | Bear | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | – | 4,500 |
| KOSPI (Korea) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | – | 6,000 |
| NIFTY 50 (India) | Bear | 0 (0%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 1,500 |
| NIFTY 50 (India) | Monthly | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 6,000 |
| Nikkei 225 (Japan) | Bear | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 6,000 |
| Nikkei 225 (Japan) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| DAX 40 (Germany) | Bear | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 4,500 |
| DAX 40 (Germany) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| IBEX 35 (Spain) | Bear | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 |
| IBEX 35 (Spain) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |

## Value at the end

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | 2,090 | 0 | 0 | 2,103 | 0 | 4,194 |
| S&P 500 | Monthly | 1,635 | 2,044 | 1,634 | 1,648 | 1,976 | 8,937 |
| Nasdaq Composite | Bear | 2,475 | 0 | 0 | 1,907 | 0 | 4,382 |
| Nasdaq Composite | Monthly | 1,837 | 2,175 | 1,744 | 1,495 | 2,068 | 9,318 |
| Bovespa (Brazil) | Bear | 2,346 | 1,396 | 2,962 | 2,085 | 0 | 8,790 |
| Bovespa (Brazil) | Monthly | 1,890 | 1,324 | 2,203 | 1,578 | 1,892 | 8,887 |
| KOSPI (Korea) | Bear | 2,414 | 1,570 | 0 | 1,871 | – | 5,855 |
| KOSPI (Korea) | Monthly | 1,972 | 1,451 | 1,424 | 1,393 | – | 6,240 |
| NIFTY 50 (India) | Bear | 0 | 0 | 0 | 3,073 | 0 | 3,073 |
| NIFTY 50 (India) | Monthly | 0 | 2,112 | 1,797 | 2,044 | 1,717 | 7,671 |
| Nikkei 225 (Japan) | Bear | 1,170 | 0 | 1,822 | 1,999 | 2,422 | 7,414 |
| Nikkei 225 (Japan) | Monthly | 1,345 | 2,325 | 1,544 | 1,595 | 2,253 | 9,062 |
| DAX 40 (Germany) | Bear | 2,199 | 2,660 | 0 | 2,080 | 0 | 6,939 |
| DAX 40 (Germany) | Monthly | 1,719 | 1,921 | 1,390 | 1,591 | 1,965 | 8,586 |
| IBEX 35 (Spain) | Bear | 1,473 | 1,859 | 1,475 | 1,852 | 0 | 6,659 |
| IBEX 35 (Spain) | Monthly | 1,300 | 1,721 | 1,306 | 1,481 | 2,362 | 8,170 |

## The whole budget, idle cash included

Value at the end plus the money never spent (held as cash at 0%), against the budget: the total gain over the period, not a year. Bear waits in cash through a period with no bear market; monthly spends it all.

## Gain on the whole budget

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | +39.3% | +0.0% | +0.0% | +40.2% | +0.0% | +15.9% |
| S&P 500 | Monthly | +9.0% | +36.2% | +8.9% | +9.9% | +31.8% | +19.2% |
| Nasdaq Composite | Bear | +65.0% | +0.0% | +0.0% | +27.1% | +0.0% | +18.4% |
| Nasdaq Composite | Monthly | +22.5% | +45.0% | +16.3% | -0.4% | +37.9% | +24.2% |
| Bovespa (Brazil) | Bear | +56.4% | -6.9% | +97.5% | +39.0% | +0.0% | +37.2% |
| Bovespa (Brazil) | Monthly | +26.0% | -11.7% | +46.9% | +5.2% | +26.1% | +18.5% |
| KOSPI (Korea) | Bear | +61.0% | +4.6% | +0.0% | +24.8% | – | +22.6% |
| KOSPI (Korea) | Monthly | +31.5% | -3.3% | -5.1% | -7.2% | – | +4.0% |
| NIFTY 50 (India) | Bear | +0.0% | +0.0% | +0.0% | +104.9% | +0.0% | +21.0% |
| NIFTY 50 (India) | Monthly | +0.0% | +40.8% | +19.8% | +36.3% | +14.5% | +22.3% |
| Nikkei 225 (Japan) | Bear | -22.0% | +0.0% | +21.5% | +33.2% | +61.5% | +18.8% |
| Nikkei 225 (Japan) | Monthly | -10.4% | +55.0% | +2.9% | +6.4% | +50.2% | +20.8% |
| DAX 40 (Germany) | Bear | +46.6% | +77.4% | +0.0% | +38.6% | +0.0% | +32.5% |
| DAX 40 (Germany) | Monthly | +14.6% | +28.1% | -7.3% | +6.1% | +31.0% | +14.5% |
| IBEX 35 (Spain) | Bear | -1.8% | +23.9% | -1.7% | +23.4% | +0.0% | +8.8% |
| IBEX 35 (Spain) | Monthly | -13.4% | +14.8% | -12.9% | -1.3% | +57.5% | +8.9% |

## Trades

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 | Bear | 5 | 0 | 0 | 5 | 0 | 10 |
| Nasdaq Composite | Bear | 5 | 0 | 0 | 5 | 0 | 10 |
| Bovespa (Brazil) | Bear | 5 | 5 | 5 | 5 | 0 | 20 |
| KOSPI (Korea) | Bear | 5 | 5 | 0 | 5 | – | 15 |
| NIFTY 50 (India) | Bear | 0 | 0 | 0 | 5 | 0 | 5 |
| Nikkei 225 (Japan) | Bear | 5 | 0 | 5 | 5 | 5 | 20 |
| DAX 40 (Germany) | Bear | 5 | 5 | 0 | 5 | 0 | 15 |
| IBEX 35 (Spain) | Bear | 5 | 5 | 5 | 5 | 0 | 20 |

Prices start late on Yahoo: NIFTY 50 (India) from 2007-09-17.
