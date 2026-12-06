# The dip, the comeback and the bear on one budget

From `research/combined.py`. 1,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 159 | +14.7% | +14.5% | 11,332 | 15,938 | 12,900 | 15,500 |
| 2007–14 | Comeback | 75 | 41 | +16.6% | +14.7% | 16,999 | 30,249 | 13,200 | 22,800 |
| 2007–14 | Bear | 20 | 14 | +21.3% | +22.9% | 2,583 | 4,101 | 3,600 | 6,000 |
| 2007–14 | **All three** | 290 | 214 | +16.2% | +15.2% | 30,913 | 50,288 | 26,000 | 38,600 |
| 2011–18 | Dip | 170 | 125 | +13.1% | +13.6% | 8,053 | 14,694 | 8,900 | 12,700 |
| 2011–18 | Comeback | 48 | 33 | +18.9% | +16.9% | 12,602 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 4 | +26.1% | +28.3% | 536 | 722 | 1,600 | 2,000 |
| 2011–18 | **All three** | 223 | 162 | +16.4% | +15.5% | 21,192 | 34,169 | 18,500 | 24,700 |
| 2015–22 | Dip | 223 | 215 | +15.7% | +15.6% | 12,865 | 13,814 | 17,300 | 17,400 |
| 2015–22 | Comeback | 93 | 66 | +17.5% | +18.2% | 17,428 | 28,486 | 19,200 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | **All three** | 336 | 301 | +17.2% | +17.7% | 31,766 | 43,773 | 38,500 | 47,000 |
| 2019–26 | Dip | 276 | 191 | +21.3% | +19.1% | 22,178 | 31,298 | 13,100 | 20,700 |
| 2019–26 | Comeback | 92 | 57 | +17.7% | +21.1% | 18,374 | 46,586 | 17,200 | 26,000 |
| 2019–26 | Bear | 20 | 10 | +51.1% | +65.7% | 1,634 | 2,454 | 2,000 | 6,000 |
| 2019–26 | **All three** | 388 | 258 | +20.2% | +20.9% | 42,186 | 80,339 | 30,300 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 690 (80%) | +15.3% | +15.0% |
| Comeback | 308 | 197 (64%) | +17.3% | +16.2% |
| Bear | 65 | 48 (74%) | +23.1% | +24.4% |
| **All three** | 1237 | 935 (76%) | +16.8% | +16.2% |

## The whole account (shared run, idle money in SPY) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 48,500 | 91,395 | +15.3% | 83,586 | +13.1% | 80,894 | +12.3% | 29,073 |
| 2011–18 | 48,500 | 82,046 | +12.7% | 73,644 | +10.1% | 69,348 | +8.7% | 35,490 |
| 2015–22 | 48,500 | 82,596 | +12.9% | 73,078 | +9.9% | 65,942 | +7.5% | 22,029 |
| 2019–26 | 48,500 | 101,734 | +18.1% | 88,701 | +14.8% | 86,407 | +14.2% | 27,571 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 24 | 52 | dip 15 / 21, comeback 3 / 31, bear 6 / 0 | 58 of 2014 | 126 | 2008-11-11 | 29,373 |
| 2011–18 | 8 | 53 | dip 1 / 44, comeback 6 / 9, bear 1 / 0 | 11 of 2012 | 48 | 2011-09-16 | 36,590 |
| 2015–22 | 0 | 35 | dip 0 / 8, comeback 0 / 27, bear 0 / 0 | 0 of 2014 | 0 | — | 28,029 |
| 2019–26 | 24 | 106 | dip 4 / 81, comeback 10 / 25, bear 10 / 0 | 33 of 1993 | 65 | 2020-04-07 | 28,671 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 22 | 7 / 27 | 17 / 3 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 8 / 53 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 12 | 0 / 5 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 9 | 24 / 14 | 0 / 75 | 0 / 8 | 0 | 0 | 0 | 0 |
