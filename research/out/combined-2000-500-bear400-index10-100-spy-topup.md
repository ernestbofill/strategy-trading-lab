# The dip, the comeback and the bear on one budget

From `research/combined.py`. 2,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 164 | +14.9% | +14.5% | 12,497 | 15,938 | 13,300 | 15,500 |
| 2007–14 | Comeback | 75 | 38 | +15.3% | +14.7% | 13,612 | 30,249 | 11,600 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 4,101 | 4,101 | 6,000 | 6,000 |
| 2007–14 | Index | – | – | +14.3% | – | 19,218 | – | 53,541 (value) | – |
| 2007–14 | **All three** | 290 | 222 | +16.0% | +15.2% | 30,209 | 50,288 | 24,800 | 38,600 |
| 2011–18 | Dip | 170 | 130 | +13.8% | +13.6% | 9,364 | 14,694 | 9,200 | 12,700 |
| 2011–18 | Comeback | 48 | 32 | +19.4% | +16.9% | 11,635 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +9.7% | – | 14,183 | – | 50,458 (value) | – |
| 2011–18 | **All three** | 223 | 167 | +16.7% | +15.5% | 21,721 | 34,169 | 18,300 | 24,700 |
| 2015–22 | Dip | 223 | 220 | +15.6% | +15.6% | 13,512 | 13,814 | 17,400 | 17,400 |
| 2015–22 | Comeback | 93 | 67 | +17.7% | +18.2% | 18,365 | 28,486 | 19,600 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | +3.1% | – | 2,650 | – | 38,119 (value) | – |
| 2015–22 | **All three** | 336 | 307 | +17.3% | +17.7% | 33,350 | 43,773 | 39,000 | 47,000 |
| 2019–26 | Dip | 276 | 213 | +19.5% | +19.1% | 22,843 | 31,298 | 14,800 | 20,700 |
| 2019–26 | Comeback | 92 | 62 | +19.1% | +21.1% | 22,340 | 46,586 | 18,800 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 2,454 | 2,454 | 6,000 | 6,000 |
| 2019–26 | Index | – | – | +13.5% | – | 15,708 | – | 51,717 (value) | – |
| 2019–26 | **All three** | 388 | 295 | +20.3% | +20.9% | 47,638 | 80,339 | 33,600 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 727 (84%) | +15.3% | +15.0% |
| Comeback | 308 | 199 (65%) | +16.9% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.3% | – |
| **All three** | 1237 | 991 (80%) | +16.8% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 52,492 | 101,920 | +15.3% | 93,225 | +13.3% | 90,403 | +12.6% | 54,029 |
| 2011–18 | 49,611 | 85,515 | +12.9% | 76,234 | +10.2% | 71,708 | +8.7% | 50,449 |
| 2015–22 | 49,500 | 85,499 | +12.9% | 75,233 | +9.9% | 67,874 | +7.5% | 26,333 |
| 2019–26 | 52,968 | 116,314 | +18.2% | 101,757 | +15.1% | 98,866 | +14.5% | 47,276 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 43 | 25 | dip 15 / 16, comeback 28 / 9, bear 0 / 0 | 32 of 2014 | 33 | 2008-10-28 | 54,945 |
| 2011–18 | 14 | 42 | dip 1 / 39, comeback 13 / 3, bear 0 / 0 | 5 of 2012 | 33 | 2011-09-26 | 58,505 |
| 2015–22 | 0 | 29 | dip 0 / 3, comeback 0 / 26, bear 0 / 0 | 0 of 2014 | 0 | — | 38,119 |
| 2019–26 | 33 | 60 | dip 9 / 54, comeback 24 / 6, bear 0 / 0 | 28 of 1993 | 41 | 2020-03-30 | 51,717 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 2,992 on 4 days (2008-10-28: 401, 2008-11-11: 738, 2008-11-25: 1,200, 2008-12-10: 654)
- 2011–18: 111 on 1 day (2011-09-26: 111)
- 2015–22: none
- 2019–26: 3,468 on 6 days (2020-03-30: 524, 2020-04-14: 652, 2020-04-22: 400, 2020-04-28: 800, 2020-05-12: 692, 2020-05-21: 400)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 16 | 19 / 9 | 24 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 14 / 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 5 | 0 / 6 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 3 | 33 / 0 | 0 / 54 | 0 / 3 | 0 | 0 | 0 | 0 |
