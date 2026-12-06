# The dip, the comeback and the bear on one budget

From `research/combined.py`. 1,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 100 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 174 | +15.0% | +14.5% | 13,050 | 15,938 | 14,400 | 15,500 |
| 2007–14 | Comeback | 75 | 42 | +16.4% | +14.7% | 17,184 | 30,249 | 13,200 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 1,025 | 1,025 | 1,500 | 1,500 |
| 2007–14 | **All three** | 290 | 236 | +16.0% | +14.8% | 31,260 | 47,212 | 27,600 | 37,500 |
| 2011–18 | Dip | 170 | 126 | +13.6% | +13.6% | 8,633 | 14,694 | 9,000 | 12,700 |
| 2011–18 | Comeback | 48 | 33 | +18.9% | +16.9% | 12,602 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 181 | 181 | 500 | 500 |
| 2011–18 | **All three** | 223 | 164 | +16.4% | +15.3% | 21,416 | 33,628 | 18,600 | 24,700 |
| 2015–22 | Dip | 223 | 215 | +15.7% | +15.6% | 12,865 | 13,814 | 17,300 | 17,400 |
| 2015–22 | Comeback | 93 | 66 | +17.5% | +18.2% | 17,428 | 28,486 | 19,200 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 368 | 368 | 1,500 | 1,500 |
| 2015–22 | **All three** | 336 | 301 | +16.8% | +17.4% | 30,661 | 42,668 | 37,000 | 45,500 |
| 2019–26 | Dip | 276 | 191 | +22.2% | +19.1% | 23,629 | 31,298 | 13,200 | 20,700 |
| 2019–26 | Comeback | 92 | 57 | +17.7% | +21.1% | 18,374 | 46,586 | 17,200 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 614 | 614 | 1,500 | 1,500 |
| 2019–26 | **All three** | 388 | 268 | +20.3% | +20.4% | 42,617 | 78,498 | 30,400 | 46,700 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 706 (82%) | +15.6% | +15.0% |
| Comeback | 308 | 198 (64%) | +17.2% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| **All three** | 1237 | 969 (78%) | +16.6% | +15.9% |

## The whole account (shared run, idle money in SPY) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 48,500 | 90,851 | +15.1% | 83,586 | +13.1% | 80,894 | +12.3% | 27,188 |
| 2011–18 | 48,500 | 82,241 | +12.7% | 73,644 | +10.1% | 69,348 | +8.7% | 35,034 |
| 2015–22 | 48,500 | 82,741 | +12.9% | 73,078 | +9.9% | 65,942 | +7.5% | 22,298 |
| 2019–26 | 48,500 | 103,059 | +18.4% | 88,701 | +14.8% | 86,407 | +14.2% | 26,614 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 0 | 54 | dip 0 / 21, comeback 0 / 33, bear 0 / 0 | 0 of 2014 | 2 | — | 27,488 |
| 2011–18 | 0 | 59 | dip 0 / 44, comeback 0 / 15, bear 0 / 0 | 0 of 2012 | 0 | — | 36,134 |
| 2015–22 | 0 | 35 | dip 0 / 8, comeback 0 / 27, bear 0 / 0 | 0 of 2014 | 0 | — | 26,798 |
| 2019–26 | 0 | 120 | dip 0 / 85, comeback 0 / 35, bear 0 / 0 | 0 of 1993 | 37 | — | 27,714 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 22 | 0 / 28 | 0 / 4 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 0 / 59 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 12 | 0 / 5 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 9 | 0 / 28 | 0 / 75 | 0 / 8 | 0 | 0 | 0 | 0 |

## What it shows

1. **The budget never runs out; the 50% cap is the only limit.** On no day of the 4 periods is the money not in a position below 100, and it is below 400 (a comeback) on 39 days. All 268 buys refused are refused by the cap.
2. **The cap bites early and in crashes:** in each period's first year or two, when 50% of the money put in is a few thousand (dip 2007, 2011, 2015; comeback 2008, 2011), and in 2020–22 (comeback 2020, dip 2021: 75 refused). The bear is never refused: 500 a cycle, at most 1,500 at cost.
3. **It pays 78% of the signals** (969 of 1,237): the bear 100%, the dip 82%, the comeback 64% (a 400 trade hits the cap first).
4. **The IRR is no worse than with every signal paid:** 16.6% against 15.9% pooled, and the three together within 1.2 points in each period. The exception is the comeback in the crashes: 17.7% against 21.1% in 2019–26 (23 comebacks refused in 2020) and 17.5% against 18.2% in 2015–22. The cap costs gain in money because less is invested: 125,954 against 202,006 over the 4 periods, on 156,300 bought against 216,100.
5. **Half the deposits stay idle.** The three strategies hold 18,600 to 37,000 at cost at most, against 48,500 put in; 22,298 to 35,034 is idle at each period's end. So the index strategy is not a side detail: it holds about half the account.
6. **The whole account beats putting every deposit into SPY in all 4 periods,** by 2.0 to 3.6 points of IRR a year (12.7–18.4% against 9.9–14.8%), 7,265 to 14,358 more at the end on 48,500 put in.

## Caveats

- **A refused buy is lost here.** The app retries it while its window is open, so with the cap a little more would be bought later; the shared run undercounts the paid signals in the crash months.
- **The idle money moves into and out of SPY at no cost,** and the 50% cap counts positions at cost, not at value.
- **The bear mixes currencies** (the DAX in euros, with no exchange rate); KOSPI is left out for its 2026 prices.
- **Same leaders draws, seed and survivorship** as every run here; 2019–26 ends on 2026-12-04.

