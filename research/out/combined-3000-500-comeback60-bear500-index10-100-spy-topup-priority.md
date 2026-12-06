# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost), the comeback 60%. Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 500 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 162 | +14.3% | +14.5% | 11,953 | 15,938 | 13,000 | 15,500 |
| 2007–14 | Comeback | 75 | 42 | +13.7% | +14.7% | 13,068 | 30,249 | 11,600 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 5,126 | 5,126 | 7,500 | 7,500 |
| 2007–14 | Index | – | – | +14.8% | – | 22,189 | – | 56,498 (value) | – |
| 2007–14 | **All three** | 290 | 224 | +15.2% | +15.3% | 30,147 | 51,313 | 24,600 | 40,100 |
| 2011–18 | Dip | 170 | 135 | +13.2% | +13.6% | 9,464 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 33 | +19.0% | +16.9% | 11,822 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 903 | 903 | 2,500 | 2,500 |
| 2011–18 | Index | – | – | +9.7% | – | 14,951 | – | 51,814 (value) | – |
| 2011–18 | **All three** | 223 | 173 | +16.3% | +15.6% | 22,189 | 34,350 | 18,400 | 24,700 |
| 2015–22 | Dip | 223 | 219 | +15.3% | +15.6% | 13,284 | 13,814 | 17,000 | 17,400 |
| 2015–22 | Comeback | 93 | 79 | +17.5% | +18.2% | 23,140 | 28,486 | 22,800 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,841 | 1,841 | 7,500 | 7,500 |
| 2015–22 | Index | – | – | -0.6% | – | -422 | – | 33,678 (value) | – |
| 2015–22 | **All three** | 336 | 318 | +17.2% | +17.8% | 38,265 | 44,141 | 42,300 | 47,500 |
| 2019–26 | Dip | 276 | 223 | +19.0% | +19.1% | 23,363 | 31,298 | 15,800 | 20,700 |
| 2019–26 | Comeback | 92 | 66 | +18.9% | +21.1% | 25,104 | 46,586 | 20,800 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 3,068 | 3,068 | 7,500 | 7,500 |
| 2019–26 | Index | – | – | +13.3% | – | 15,609 | – | 53,431 (value) | – |
| 2019–26 | **All three** | 388 | 309 | +20.1% | +21.0% | 51,535 | 80,952 | 36,600 | 47,700 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 739 (86%) | +14.8% | +15.0% |
| Comeback | 308 | 220 (71%) | +16.0% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.5% | – |
| **All three** | 1237 | 1024 (83%) | +16.3% | +16.3% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 55,391 | 107,727 | +14.9% | 99,828 | +13.2% | 96,926 | +12.6% | 60,878 |
| 2011–18 | 50,931 | 88,071 | +12.6% | 79,343 | +10.3% | 74,561 | +8.8% | 52,805 |
| 2015–22 | 50,500 | 88,343 | +13.0% | 77,387 | +9.9% | 69,806 | +7.6% | 22,140 |
| 2019–26 | 54,803 | 121,947 | +18.1% | 107,301 | +15.2% | 104,147 | +14.5% | 48,878 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 55 | 11 | dip 22 / 11, comeback 33 / 0, bear 0 / 0 | 38 of 2014 | 43 | 2008-10-15 | 61,838 |
| 2011–18 | 16 | 34 | dip 1 / 34, comeback 15 / 0, bear 0 / 0 | 33 of 2012 | 33 | 2011-08-29 | 61,047 |
| 2015–22 | 6 | 12 | dip 4 / 0, comeback 2 / 12, bear 0 / 0 | 0 of 2014 | 0 | — | 33,678 |
| 2019–26 | 35 | 44 | dip 9 / 44, comeback 26 / 0, bear 0 / 0 | 36 of 1993 | 36 | 2020-03-30 | 53,431 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 4,891 on 4 days (2008-10-28: 1,398, 2008-11-11: 1,038, 2008-11-25: 1,500, 2008-12-10: 955)
- 2011–18: 431 on 1 day (2011-09-26: 431)
- 2015–22: none
- 2019–26: 4,303 on 6 days (2020-03-30: 352, 2020-04-14: 959, 2020-04-22: 500, 2020-04-28: 1,000, 2020-05-12: 991, 2020-05-21: 500)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 11 | 26 / 0 | 29 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 16 / 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 | 2 / 1 | 0 | 0 | 0 | 4 / 11 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 1 / 0 | 34 / 0 | 0 / 44 | 0 | 0 | 0 | 0 | 0 |
