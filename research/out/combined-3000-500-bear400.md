# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 171 | +14.5% | +14.5% | 13,053 | 15,938 | 13,700 | 15,500 |
| 2007–14 | Comeback | 75 | 43 | +15.4% | +14.7% | 16,170 | 30,249 | 12,800 | 22,800 |
| 2007–14 | Bear | 20 | 14 | +21.3% | +22.9% | 2,583 | 4,101 | 3,600 | 6,000 |
| 2007–14 | **All three** | 290 | 228 | +15.4% | +15.2% | 31,806 | 50,288 | 26,300 | 38,600 |
| 2011–18 | Dip | 170 | 136 | +13.6% | +13.6% | 10,044 | 14,694 | 9,400 | 12,700 |
| 2011–18 | Comeback | 48 | 36 | +17.2% | +16.9% | 12,486 | 18,753 | 10,000 | 12,000 |
| 2011–18 | Bear | 5 | 3 | +26.6% | +28.3% | 421 | 722 | 1,200 | 2,000 |
| 2011–18 | **All three** | 223 | 175 | +15.6% | +15.5% | 22,951 | 34,169 | 19,300 | 24,700 |
| 2015–22 | Dip | 223 | 223 | +15.6% | +15.6% | 13,814 | 13,814 | 17,400 | 17,400 |
| 2015–22 | Comeback | 93 | 69 | +17.0% | +18.2% | 18,589 | 28,486 | 20,000 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | **All three** | 336 | 312 | +16.9% | +17.7% | 33,875 | 43,773 | 39,400 | 47,000 |
| 2019–26 | Dip | 276 | 201 | +20.6% | +19.1% | 23,019 | 31,298 | 13,800 | 20,700 |
| 2019–26 | Comeback | 92 | 59 | +19.3% | +21.1% | 22,765 | 46,586 | 17,600 | 26,000 |
| 2019–26 | Bear | 20 | 12 | +63.3% | +65.7% | 1,879 | 2,454 | 2,800 | 6,000 |
| 2019–26 | **All three** | 388 | 272 | +20.6% | +20.9% | 47,663 | 80,339 | 31,400 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 731 (85%) | +15.2% | +15.0% |
| Comeback | 308 | 207 (67%) | +16.4% | +16.2% |
| Bear | 65 | 49 (75%) | +23.3% | +24.4% |
| **All three** | 1237 | 987 (80%) | +16.2% | +16.2% |

## The whole account (shared run, idle money in SPY) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 50,500 | 95,349 | +14.7% | 87,021 | +12.6% | 84,319 | +11.9% | 30,462 |
| 2011–18 | 50,500 | 85,980 | +12.4% | 78,269 | +10.2% | 73,540 | +8.8% | 36,018 |
| 2015–22 | 50,500 | 87,554 | +12.8% | 77,387 | +9.9% | 69,806 | +7.6% | 24,193 |
| 2019–26 | 50,500 | 111,227 | +18.5% | 95,223 | +14.9% | 92,633 | +14.3% | 29,491 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 21 | 41 | dip 13 / 11, comeback 2 / 30, bear 6 / 0 | 45 of 2014 | 99 | 2009-08-18 | 30,762 |
| 2011–18 | 9 | 39 | dip 0 / 34, comeback 7 / 5, bear 2 / 0 | 0 of 2012 | 54 | — | 37,118 |
| 2015–22 | 0 | 24 | dip 0 / 0, comeback 0 / 24, bear 0 / 0 | 0 of 2014 | 0 | — | 30,193 |
| 2019–26 | 13 | 103 | dip 5 / 70, comeback 0 / 33, bear 8 / 0 | 35 of 1993 | 37 | 2020-03-30 | 30,591 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 11 | 6 / 27 | 15 / 3 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 9 / 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 1 | 0 / 5 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 2 | 13 / 23 | 0 / 70 | 0 / 8 | 0 | 0 | 0 | 0 |
