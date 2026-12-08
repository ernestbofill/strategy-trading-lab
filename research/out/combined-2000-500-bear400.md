# The dip, the comeback and the bear on one budget

From `research/combined.py`. 2,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 165 | +15.2% | +14.5% | 12,942 | 15,938 | 13,400 | 15,500 |
| 2007–14 | Comeback | 75 | 42 | +15.9% | +14.7% | 16,383 | 30,249 | 12,800 | 22,800 |
| 2007–14 | Bear | 20 | 14 | +21.3% | +22.9% | 2,583 | 4,101 | 3,600 | 6,000 |
| 2007–14 | **All three** | 290 | 221 | +16.0% | +15.2% | 31,909 | 50,288 | 26,000 | 38,600 |
| 2011–18 | Dip | 170 | 131 | +14.2% | +13.6% | 9,944 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 34 | +19.2% | +16.9% | 12,835 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 3 | +26.6% | +28.3% | 421 | 722 | 1,200 | 2,000 |
| 2011–18 | **All three** | 223 | 168 | +16.8% | +15.5% | 23,199 | 34,169 | 18,500 | 24,700 |
| 2015–22 | Dip | 223 | 220 | +15.6% | +15.6% | 13,512 | 13,814 | 17,400 | 17,400 |
| 2015–22 | Comeback | 93 | 67 | +17.7% | +18.2% | 18,365 | 28,486 | 19,600 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | **All three** | 336 | 307 | +17.3% | +17.7% | 33,350 | 43,773 | 39,000 | 47,000 |
| 2019–26 | Dip | 276 | 196 | +21.1% | +19.1% | 22,833 | 31,298 | 13,300 | 20,700 |
| 2019–26 | Comeback | 92 | 58 | +17.6% | +21.1% | 18,862 | 46,586 | 17,200 | 26,000 |
| 2019–26 | Bear | 20 | 10 | +51.1% | +65.7% | 1,634 | 2,454 | 2,000 | 6,000 |
| 2019–26 | **All three** | 388 | 264 | +20.0% | +20.9% | 43,328 | 80,339 | 30,500 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 712 (82%) | +15.7% | +15.0% |
| Comeback | 308 | 201 (65%) | +17.0% | +16.2% |
| Bear | 65 | 47 (72%) | +23.1% | +24.4% |
| **All three** | 1237 | 960 (78%) | +16.7% | +16.2% |

## The whole account (shared run, idle money in SPY) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 49,500 | 94,019 | +15.1% | 85,304 | +12.9% | 82,606 | +12.1% | 29,824 |
| 2011–18 | 49,500 | 85,390 | +12.9% | 75,957 | +10.2% | 71,444 | +8.7% | 36,953 |
| 2015–22 | 49,500 | 85,507 | +12.9% | 75,233 | +9.9% | 67,874 | +7.5% | 23,683 |
| 2019–26 | 49,500 | 105,171 | +18.0% | 91,962 | +14.9% | 89,520 | +14.2% | 28,845 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 22 | 47 | dip 14 / 16, comeback 2 / 31, bear 6 / 0 | 45 of 2014 | 120 | 2009-08-18 | 30,124 |
| 2011–18 | 5 | 50 | dip 0 / 39, comeback 3 / 11, bear 2 / 0 | 6 of 2012 | 28 | 2011-09-23 | 38,053 |
| 2015–22 | 0 | 29 | dip 0 / 3, comeback 0 / 26, bear 0 / 0 | 0 of 2014 | 0 | — | 29,683 |
| 2019–26 | 23 | 101 | dip 3 / 77, comeback 10 / 24, bear 10 / 0 | 28 of 1993 | 47 | 2020-04-15 | 29,945 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 16 | 6 / 28 | 16 / 3 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 5 / 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 5 | 0 / 6 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 3 | 23 / 15 | 0 / 75 | 0 / 8 | 0 | 0 | 0 | 0 |
