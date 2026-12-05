# Bear markets on world indexes

From `research/bear_indexes.py`: the app's *Bear markets* rules (`research/backtest`) on each index alone, settings `research/settings/bear-indexes.json`, with the drop at 25% and, relaxed, at 20% below the recent high. Baseline: the same index, an equal share of the budget every month of the period (*Monthly*).

- **Currency:** each index in its own, with no exchange rate (300 is 300 of that currency).
- **Dividends:** included for SPY and the DAX (a total-return index); the other indexes are price only, so their bear and monthly lines both leave dividends out.
- **Money-weighted (IRR)** on the money invested: idle cash is left out. *The whole budget* counts it, as cash at 0%.
- **Left out:** KOSPI (Korea) 2023–26: Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31).
- **Prices start late on Yahoo:** NIFTY 50 (India) from 2007-09-17, so it sits out the periods before.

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

## Summary, all periods

IRR: a year, the average of the periods where the line bought (not those bought under 6 months before the end). Gap: bear minus monthly, the average over the periods where bear bought. Whole budget: the total gain on the budget of all the periods, idle cash included.

| Index | IRR Bear −25% | IRR Bear −20% | IRR Monthly | Gap Bear −25% | Gap Bear −20% | Whole budget Bear −25% | Whole budget Bear −20% | Whole budget Monthly | Periods bought Bear −25% | Periods bought Bear −20% |
|---|---|---|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | +16.9% | +16.9% | +10.5% | +10.6 | +10.6 | +18.2% | +18.2% | +23.7% | 2 of 5 | 2 of 5 |
| Nasdaq Composite | +17.8% | +11.7% | +10.6% | +12.9 | +2.8 | +18.4% | +33.3% | +24.2% | 2 of 5 | 4 of 5 |
| FTSE 100 (UK) | +13.6% | +11.2% | +4.6% | +9.2 | +6.8 | +13.9% | +11.7% | +9.9% | 2 of 5 | 2 of 5 |
| DAX 40 (Germany) | +17.1% | +8.5% | +6.5% | +9.8 | +3.9 | +32.5% | +24.5% | +14.5% | 3 of 5 | 4 of 5 |
| IBEX 35 (Spain) | +3.3% | -0.1% | +3.3% | +5.2 | +1.8 | +8.8% | +1.2% | +8.9% | 4 of 5 | 4 of 5 |
| Nikkei 225 (Japan) | +8.5% | +10.1% | +8.6% | +3.3 | +1.5 | +18.8% | +34.7% | +20.8% | 4 of 5 | 5 of 5 |
| KOSPI (Korea) | +11.3% | +5.8% | +1.5% | +8.4 | +2.9 | +22.6% | +12.4% | +4.0% | 3 of 4 | 4 of 4 |
| NIFTY 50 (India) | +30.6% | +23.8% | +12.2% | +15.0 | +7.4 | +21.0% | +32.5% | +22.3% | 1 of 5 | 2 of 5 |
| Bovespa (Brazil) | +14.9% | +9.4% | +7.9% | +8.1 | +2.6 | +37.2% | +27.3% | +18.5% | 4 of 5 | 5 of 5 |

## Money-weighted return (IRR), a year

– in a bear line: no fall big enough in that period, so nothing bought. In brackets: bought less than 6 months before the period's end, so the rate annualizes a few weeks; left out of the averages and the gaps.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | +18.6% | – | – | +15.3% | – | +16.9% |
| S&P 500 (SPY) | Bear −20% | +18.6% | – | – | +15.3% | – | +16.9% |
| S&P 500 (SPY) | Monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% | +10.5% |
| Nasdaq Composite | Bear −25% | +26.4% | – | – | +9.2% | – | +17.8% |
| Nasdaq Composite | Bear −20% | +3.6% | – | (+897.6%) | +9.8% | +21.7% | +11.7% |
| Nasdaq Composite | Monthly | +10.1% | +18.8% | +7.5% | -0.2% | +16.8% | +10.6% |
| FTSE 100 (UK) | Bear −25% | +17.3% | – | – | +9.9% | – | +13.6% |
| FTSE 100 (UK) | Bear −20% | +12.5% | – | – | +9.9% | – | +11.2% |
| FTSE 100 (UK) | Monthly | +4.9% | +3.5% | -1.5% | +3.8% | +12.3% | +4.6% |
| DAX 40 (Germany) | Bear −25% | +19.6% | +18.9% | – | +12.9% | – | +17.1% |
| DAX 40 (Germany) | Bear −20% | +1.0% | +18.9% | +1.1% | +12.9% | – | +8.5% |
| DAX 40 (Germany) | Monthly | +6.8% | +12.4% | -3.7% | +2.9% | +14.0% | +6.5% |
| IBEX 35 (Spain) | Bear −25% | -0.8% | +6.7% | -0.6% | +8.1% | – | +3.3% |
| IBEX 35 (Spain) | Bear −20% | -9.5% | +6.7% | -5.6% | +8.1% | – | -0.1% |
| IBEX 35 (Spain) | Monthly | -6.9% | +6.8% | -6.7% | -0.6% | +24.0% | +3.3% |
| Nikkei 225 (Japan) | Bear −25% | -8.3% | – | +7.2% | +11.3% | +23.8% | +8.5% |
| Nikkei 225 (Japan) | Bear −20% | -8.3% | +17.5% | +6.3% | +11.3% | +23.8% | +10.1% |
| Nikkei 225 (Japan) | Monthly | -5.3% | +22.3% | +1.4% | +3.0% | +21.4% | +8.6% |
| KOSPI (Korea) | Bear −25% | +23.8% | +1.4% | – | +8.6% | – | +11.3% |
| KOSPI (Korea) | Bear −20% | +7.3% | +1.4% | (-24.9%) | +8.6% | – | +5.8% |
| KOSPI (Korea) | Monthly | +13.8% | -1.6% | -2.5% | -3.6% | – | +1.5% |
| NIFTY 50 (India) | Bear −25% | – | – | – | +30.6% | – | +30.6% |
| NIFTY 50 (India) | Bear −20% | – | +17.1% | – | +30.6% | – | +23.8% |
| NIFTY 50 (India) | Monthly | – | +17.3% | +9.0% | +15.6% | +7.0% | +12.2% |
| Bovespa (Brazil) | Bear −25% | +21.9% | -2.1% | +27.1% | +12.8% | – | +14.9% |
| Bovespa (Brazil) | Bear −20% | +11.5% | -2.1% | +15.6% | +12.8% | (-87.3%) | +9.4% |
| Bovespa (Brazil) | Monthly | +11.6% | -6.0% | +19.5% | +2.5% | +12.0% | +7.9% |

## Bear minus monthly: money-weighted (IRR), points a year

All: the average over the periods where bear bought.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | +12.2 | – | – | +8.9 | – | +10.6 |
| S&P 500 (SPY) | Bear −20% | +12.2 | – | – | +8.9 | – | +10.6 |
| Nasdaq Composite | Bear −25% | +16.3 | – | – | +9.4 | – | +12.9 |
| Nasdaq Composite | Bear −20% | -6.5 | – | (short) | +10.0 | +4.9 | +2.8 |
| FTSE 100 (UK) | Bear −25% | +12.4 | – | – | +6.1 | – | +9.2 |
| FTSE 100 (UK) | Bear −20% | +7.6 | – | – | +6.1 | – | +6.8 |
| DAX 40 (Germany) | Bear −25% | +12.8 | +6.5 | – | +10.0 | – | +9.8 |
| DAX 40 (Germany) | Bear −20% | -5.7 | +6.5 | +4.8 | +10.0 | – | +3.9 |
| IBEX 35 (Spain) | Bear −25% | +6.1 | -0.1 | +6.1 | +8.7 | – | +5.2 |
| IBEX 35 (Spain) | Bear −20% | -2.5 | -0.1 | +1.1 | +8.7 | – | +1.8 |
| Nikkei 225 (Japan) | Bear −25% | -3.0 | – | +5.8 | +8.2 | +2.4 | +3.3 |
| Nikkei 225 (Japan) | Bear −20% | -3.0 | -4.9 | +4.9 | +8.2 | +2.4 | +1.5 |
| KOSPI (Korea) | Bear −25% | +10.0 | +3.1 | – | +12.2 | – | +8.4 |
| KOSPI (Korea) | Bear −20% | -6.5 | +3.0 | (short) | +12.2 | – | +2.9 |
| NIFTY 50 (India) | Bear −25% | – | – | – | +15.0 | – | +15.0 |
| NIFTY 50 (India) | Bear −20% | – | -0.2 | – | +15.0 | – | +7.4 |
| Bovespa (Brazil) | Bear −25% | +10.3 | +3.9 | +7.6 | +10.3 | – | +8.1 |
| Bovespa (Brazil) | Bear −20% | -0.1 | +3.9 | -3.9 | +10.3 | (short) | +2.6 |

## Gain on the whole budget, idle cash included

Value at the end plus the money never spent (cash at 0%), against the budget: the total gain over the period, not a year.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | +44.0% | +0.0% | +0.0% | +47.1% | +0.0% | +18.2% |
| S&P 500 (SPY) | Bear −20% | +44.0% | +0.0% | +0.0% | +47.1% | +0.0% | +18.2% |
| S&P 500 (SPY) | Monthly | +13.7% | +42.4% | +13.7% | +13.7% | +35.2% | +23.7% |
| Nasdaq Composite | Bear −25% | +65.0% | +0.0% | +0.0% | +27.1% | +0.0% | +18.4% |
| Nasdaq Composite | Bear −20% | +10.0% | +0.0% | +0.5% | +44.0% | +111.8% | +33.3% |
| Nasdaq Composite | Monthly | +22.5% | +45.0% | +16.3% | -0.4% | +37.9% | +24.2% |
| FTSE 100 (UK) | Bear −25% | +40.7% | +0.0% | +0.0% | +28.8% | +0.0% | +13.9% |
| FTSE 100 (UK) | Bear −20% | +29.5% | +0.0% | +0.0% | +28.8% | +0.0% | +11.7% |
| FTSE 100 (UK) | Monthly | +10.4% | +7.3% | -3.0% | +8.1% | +26.8% | +9.9% |
| DAX 40 (Germany) | Bear −25% | +46.6% | +77.4% | +0.0% | +38.6% | +0.0% | +32.5% |
| DAX 40 (Germany) | Bear −20% | +2.9% | +77.4% | +3.7% | +38.6% | +0.0% | +24.5% |
| DAX 40 (Germany) | Monthly | +14.6% | +28.1% | -7.3% | +6.1% | +31.0% | +14.5% |
| IBEX 35 (Spain) | Bear −25% | -1.8% | +23.9% | -1.7% | +23.4% | +0.0% | +8.8% |
| IBEX 35 (Spain) | Bear −20% | -24.7% | +23.9% | -16.8% | +23.4% | +0.0% | +1.2% |
| IBEX 35 (Spain) | Monthly | -13.4% | +14.8% | -12.9% | -1.3% | +57.5% | +8.9% |
| Nikkei 225 (Japan) | Bear −25% | -22.0% | +0.0% | +21.5% | +33.2% | +61.5% | +18.8% |
| Nikkei 225 (Japan) | Bear −20% | -22.0% | +81.7% | +19.0% | +33.2% | +61.5% | +34.7% |
| Nikkei 225 (Japan) | Monthly | -10.4% | +55.0% | +2.9% | +6.4% | +50.2% | +20.8% |
| KOSPI (Korea) | Bear −25% | +61.0% | +4.6% | +0.0% | +24.8% | – | +22.6% |
| KOSPI (Korea) | Bear −20% | +22.1% | +4.7% | -2.2% | +24.8% | – | +12.4% |
| KOSPI (Korea) | Monthly | +31.5% | -3.3% | -5.1% | -7.2% | – | +4.0% |
| NIFTY 50 (India) | Bear −25% | +0.0% | +0.0% | +0.0% | +104.9% | +0.0% | +21.0% |
| NIFTY 50 (India) | Bear −20% | +0.0% | +57.7% | +0.0% | +104.9% | +0.0% | +32.5% |
| NIFTY 50 (India) | Monthly | +0.0% | +40.8% | +19.8% | +36.3% | +14.5% | +22.3% |
| Bovespa (Brazil) | Bear −25% | +56.4% | -6.9% | +97.5% | +39.0% | +0.0% | +37.2% |
| Bovespa (Brazil) | Bear −20% | +28.9% | -6.9% | +76.0% | +39.0% | -0.8% | +27.3% |
| Bovespa (Brazil) | Monthly | +26.0% | -11.7% | +46.9% | +5.2% | +26.1% | +18.5% |

## Worst calendar year

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | -1.5% (2008) | – | – | -18.2% (2022) | – | -18.2% (2022) |
| S&P 500 (SPY) | Bear −20% | -1.5% (2008) | – | – | -18.2% (2022) | – | -18.2% (2022) |
| S&P 500 (SPY) | Monthly | -39.6% (2008) | -1.4% (2011) | -5.9% (2018) | -17.4% (2022) | +7.0% (2026) | -39.6% (2008) |
| Nasdaq Composite | Bear −25% | -2.9% (2008) | – | – | -33.1% (2022) | – | -33.1% (2022) |
| Nasdaq Composite | Bear −20% | -37.6% (2008) | – | +2.5% (2018) | -33.1% (2022) | +4.1% (2026) | -37.6% (2008) |
| Nasdaq Composite | Monthly | -43.0% (2008) | -6.7% (2011) | -5.8% (2018) | -32.5% (2022) | +3.2% (2026) | -43.0% (2008) |
| FTSE 100 (UK) | Bear −25% | +9.0% (2010) | – | – | +0.9% (2022) | – | +0.9% (2022) |
| FTSE 100 (UK) | Bear −20% | -3.7% (2008) | – | – | +0.9% (2022) | – | -3.7% (2008) |
| FTSE 100 (UK) | Monthly | -31.8% (2008) | -5.7% (2011) | -13.2% (2018) | -6.7% (2020) | +3.2% (2023) | -31.8% (2008) |
| DAX 40 (Germany) | Bear −25% | +3.1% (2008) | +2.6% (2014) | – | -12.3% (2022) | – | -12.3% (2022) |
| DAX 40 (Germany) | Bear −20% | -30.6% (2008) | +2.6% (2014) | -18.3% (2018) | -12.3% (2022) | – | -30.6% (2008) |
| DAX 40 (Germany) | Monthly | -40.5% (2008) | -20.8% (2011) | -19.4% (2018) | -10.7% (2022) | +6.0% (2026) | -40.5% (2008) |
| IBEX 35 (Spain) | Bear −25% | -17.4% (2010) | -4.7% (2012) | -15.0% (2018) | -5.6% (2022) | – | -17.4% (2010) |
| IBEX 35 (Spain) | Bear −20% | -32.0% (2008) | -4.7% (2012) | -15.0% (2018) | -5.6% (2022) | – | -32.0% (2008) |
| IBEX 35 (Spain) | Monthly | -39.6% (2008) | -21.7% (2011) | -19.4% (2015) | -5.1% (2020) | +12.2% (2026) | -39.6% (2008) |
| Nikkei 225 (Japan) | Bear −25% | -34.9% (2008) | – | -12.1% (2018) | -9.4% (2022) | +9.4% (2024) | -34.9% (2008) |
| Nikkei 225 (Japan) | Bear −20% | -34.9% (2008) | -13.3% (2011) | -12.1% (2018) | -9.4% (2022) | +9.4% (2024) | -34.9% (2008) |
| Nikkei 225 (Japan) | Monthly | -43.9% (2008) | -21.1% (2011) | -13.2% (2018) | -9.3% (2022) | +15.8% (2024) | -43.9% (2008) |
| KOSPI (Korea) | Bear −25% | -15.6% (2008) | -4.8% (2014) | – | -24.9% (2022) | – | -24.9% (2022) |
| KOSPI (Korea) | Bear −20% | -35.7% (2008) | -4.8% (2014) | -4.2% (2018) | -24.9% (2022) | – | -35.7% (2008) |
| KOSPI (Korea) | Monthly | -42.3% (2008) | -16.5% (2011) | -18.2% (2018) | -24.4% (2022) | – | -42.3% (2008) |
| NIFTY 50 (India) | Bear −25% | – | – | – | +4.3% (2022) | – | +4.3% (2022) |
| NIFTY 50 (India) | Bear −20% | – | +6.8% (2013) | – | +4.3% (2022) | – | +4.3% (2022) |
| NIFTY 50 (India) | Monthly | – | -26.9% (2011) | -8.5% (2015) | +4.9% (2022) | +0.1% (2026) | -26.9% (2011) |
| Bovespa (Brazil) | Bear −25% | -19.3% (2008) | -15.5% (2013) | +15.0% (2018) | -12.1% (2021) | – | -19.3% (2008) |
| Bovespa (Brazil) | Bear −20% | -35.6% (2008) | -15.5% (2013) | -14.3% (2015) | -12.1% (2021) | -3.9% (2026) | -35.6% (2008) |
| Bovespa (Brazil) | Monthly | -45.4% (2008) | -15.0% (2011) | -21.9% (2015) | -13.0% (2021) | -10.8% (2024) | -45.4% (2008) |

## Budget at work

The share of the budget invested, on average over the period's days.

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 53% | 0% | 0% | 68% | 0% | 24% |
| S&P 500 (SPY) | Bear −20% | 53% | 0% | 0% | 68% | 0% | 24% |
| S&P 500 (SPY) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nasdaq Composite | Bear −25% | 53% | 0% | 0% | 68% | 0% | 24% |
| Nasdaq Composite | Bear −20% | 68% | 0% | 0% | 98% | 97% | 53% |
| Nasdaq Composite | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| FTSE 100 (UK) | Bear −25% | 53% | 0% | 0% | 67% | 0% | 24% |
| FTSE 100 (UK) | Bear −20% | 55% | 0% | 0% | 67% | 0% | 24% |
| FTSE 100 (UK) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| DAX 40 (Germany) | Bear −25% | 53% | 83% | 0% | 67% | 0% | 41% |
| DAX 40 (Germany) | Bear −20% | 72% | 83% | 82% | 67% | 0% | 61% |
| DAX 40 (Germany) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| IBEX 35 (Spain) | Bear −25% | 55% | 83% | 72% | 68% | 0% | 55% |
| IBEX 35 (Spain) | Bear −20% | 72% | 83% | 79% | 68% | 0% | 60% |
| IBEX 35 (Spain) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| Nikkei 225 (Japan) | Bear −25% | 71% | 0% | 70% | 67% | 57% | 53% |
| Nikkei 225 (Japan) | Bear −20% | 71% | 93% | 72% | 67% | 57% | 72% |
| Nikkei 225 (Japan) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |
| KOSPI (Korea) | Bear −25% | 56% | 79% | 0% | 67% | – | 51% |
| KOSPI (Korea) | Bear −20% | 71% | 81% | 2% | 67% | – | 55% |
| KOSPI (Korea) | Monthly | 51% | 51% | 51% | 51% | – | 51% |
| NIFTY 50 (India) | Bear −25% | 0% | 0% | 0% | 67% | 0% | 13% |
| NIFTY 50 (India) | Bear −20% | 0% | 72% | 0% | 67% | 0% | 28% |
| NIFTY 50 (India) | Monthly | 0% | 51% | 51% | 51% | 50% | 41% |
| Bovespa (Brazil) | Bear −25% | 57% | 83% | 71% | 68% | 0% | 56% |
| Bovespa (Brazil) | Bear −20% | 59% | 83% | 98% | 68% | 0% | 62% |
| Bovespa (Brazil) | Monthly | 51% | 51% | 51% | 51% | 50% | 51% |

## Spent (of 1,500 a period)

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| S&P 500 (SPY) | Bear −20% | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| S&P 500 (SPY) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| Nasdaq Composite | Bear −25% | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| Nasdaq Composite | Bear −20% | 1,500 (100%) | 0 (0%) | 300 (20%) | 1,500 (100%) | 1,500 (100%) | 4,800 |
| Nasdaq Composite | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| FTSE 100 (UK) | Bear −25% | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| FTSE 100 (UK) | Bear −20% | 1,500 (100%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| FTSE 100 (UK) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| DAX 40 (Germany) | Bear −25% | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 4,500 |
| DAX 40 (Germany) | Bear −20% | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 |
| DAX 40 (Germany) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| IBEX 35 (Spain) | Bear −25% | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 |
| IBEX 35 (Spain) | Bear −20% | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 |
| IBEX 35 (Spain) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| Nikkei 225 (Japan) | Bear −25% | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 6,000 |
| Nikkei 225 (Japan) | Bear −20% | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| Nikkei 225 (Japan) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |
| KOSPI (Korea) | Bear −25% | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | – | 4,500 |
| KOSPI (Korea) | Bear −20% | 1,500 (100%) | 1,500 (100%) | 1,200 (80%) | 1,500 (100%) | – | 5,700 |
| KOSPI (Korea) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | – | 6,000 |
| NIFTY 50 (India) | Bear −25% | 0 (0%) | 0 (0%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 1,500 |
| NIFTY 50 (India) | Bear −20% | 0 (0%) | 1,500 (100%) | 0 (0%) | 1,500 (100%) | 0 (0%) | 3,000 |
| NIFTY 50 (India) | Monthly | 0 (0%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 6,000 |
| Bovespa (Brazil) | Bear −25% | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 0 (0%) | 6,000 |
| Bovespa (Brazil) | Bear −20% | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 300 (20%) | 6,300 |
| Bovespa (Brazil) | Monthly | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 1,500 (100%) | 7,500 |

## Value at the end

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 2,160 | 0 | 0 | 2,207 | 0 | 4,367 |
| S&P 500 (SPY) | Bear −20% | 2,160 | 0 | 0 | 2,207 | 0 | 4,367 |
| S&P 500 (SPY) | Monthly | 1,705 | 2,135 | 1,705 | 1,706 | 2,028 | 9,279 |
| Nasdaq Composite | Bear −25% | 2,475 | 0 | 0 | 1,907 | 0 | 4,382 |
| Nasdaq Composite | Bear −20% | 1,650 | 0 | 308 | 2,160 | 3,177 | 7,295 |
| Nasdaq Composite | Monthly | 1,837 | 2,175 | 1,744 | 1,495 | 2,068 | 9,318 |
| FTSE 100 (UK) | Bear −25% | 2,111 | 0 | 0 | 1,932 | 0 | 4,042 |
| FTSE 100 (UK) | Bear −20% | 1,943 | 0 | 0 | 1,932 | 0 | 3,875 |
| FTSE 100 (UK) | Monthly | 1,656 | 1,609 | 1,455 | 1,621 | 1,902 | 8,243 |
| DAX 40 (Germany) | Bear −25% | 2,199 | 2,660 | 0 | 2,080 | 0 | 6,939 |
| DAX 40 (Germany) | Bear −20% | 1,544 | 2,660 | 1,555 | 2,080 | 0 | 7,839 |
| DAX 40 (Germany) | Monthly | 1,719 | 1,921 | 1,390 | 1,591 | 1,965 | 8,586 |
| IBEX 35 (Spain) | Bear −25% | 1,473 | 1,859 | 1,475 | 1,852 | 0 | 6,659 |
| IBEX 35 (Spain) | Bear −20% | 1,129 | 1,859 | 1,248 | 1,852 | 0 | 6,089 |
| IBEX 35 (Spain) | Monthly | 1,300 | 1,721 | 1,306 | 1,481 | 2,362 | 8,170 |
| Nikkei 225 (Japan) | Bear −25% | 1,170 | 0 | 1,822 | 1,999 | 2,422 | 7,414 |
| Nikkei 225 (Japan) | Bear −20% | 1,170 | 2,726 | 1,785 | 1,999 | 2,422 | 10,102 |
| Nikkei 225 (Japan) | Monthly | 1,345 | 2,325 | 1,544 | 1,595 | 2,253 | 9,062 |
| KOSPI (Korea) | Bear −25% | 2,414 | 1,570 | 0 | 1,871 | – | 5,855 |
| KOSPI (Korea) | Bear −20% | 1,832 | 1,571 | 1,168 | 1,871 | – | 6,441 |
| KOSPI (Korea) | Monthly | 1,972 | 1,451 | 1,424 | 1,393 | – | 6,240 |
| NIFTY 50 (India) | Bear −25% | 0 | 0 | 0 | 3,073 | 0 | 3,073 |
| NIFTY 50 (India) | Bear −20% | 0 | 2,366 | 0 | 3,073 | 0 | 5,439 |
| NIFTY 50 (India) | Monthly | 0 | 2,112 | 1,797 | 2,044 | 1,717 | 7,671 |
| Bovespa (Brazil) | Bear −25% | 2,346 | 1,396 | 2,962 | 2,085 | 0 | 8,790 |
| Bovespa (Brazil) | Bear −20% | 1,934 | 1,396 | 2,640 | 2,085 | 288 | 8,345 |
| Bovespa (Brazil) | Monthly | 1,890 | 1,324 | 2,203 | 1,578 | 1,892 | 8,887 |

## Trades

| Index | Line | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 | All |
|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | Bear −25% | 5 | 0 | 0 | 5 | 0 | 10 |
| S&P 500 (SPY) | Bear −20% | 5 | 0 | 0 | 5 | 0 | 10 |
| Nasdaq Composite | Bear −25% | 5 | 0 | 0 | 5 | 0 | 10 |
| Nasdaq Composite | Bear −20% | 5 | 0 | 1 | 5 | 5 | 16 |
| FTSE 100 (UK) | Bear −25% | 5 | 0 | 0 | 5 | 0 | 10 |
| FTSE 100 (UK) | Bear −20% | 5 | 0 | 0 | 5 | 0 | 10 |
| DAX 40 (Germany) | Bear −25% | 5 | 5 | 0 | 5 | 0 | 15 |
| DAX 40 (Germany) | Bear −20% | 5 | 5 | 5 | 5 | 0 | 20 |
| IBEX 35 (Spain) | Bear −25% | 5 | 5 | 5 | 5 | 0 | 20 |
| IBEX 35 (Spain) | Bear −20% | 5 | 5 | 5 | 5 | 0 | 20 |
| Nikkei 225 (Japan) | Bear −25% | 5 | 0 | 5 | 5 | 5 | 20 |
| Nikkei 225 (Japan) | Bear −20% | 5 | 5 | 5 | 5 | 5 | 25 |
| KOSPI (Korea) | Bear −25% | 5 | 5 | 0 | 5 | – | 15 |
| KOSPI (Korea) | Bear −20% | 5 | 5 | 4 | 5 | – | 19 |
| NIFTY 50 (India) | Bear −25% | 0 | 0 | 0 | 5 | 0 | 5 |
| NIFTY 50 (India) | Bear −20% | 0 | 5 | 0 | 5 | 0 | 10 |
| Bovespa (Brazil) | Bear −25% | 5 | 5 | 5 | 5 | 0 | 20 |
| Bovespa (Brazil) | Bear −20% | 5 | 5 | 5 | 5 | 1 | 21 |
