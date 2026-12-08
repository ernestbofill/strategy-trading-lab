# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost), the comeback 70%. Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 500 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 166 | +14.3% | +14.5% | 12,303 | 15,938 | 13,300 | 15,500 |
| 2007–14 | Comeback | 75 | 41 | +13.8% | +14.7% | 12,883 | 30,249 | 11,600 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 5,126 | 5,126 | 7,500 | 7,500 |
| 2007–14 | Index | – | – | +14.8% | – | 22,145 | – | 56,498 (value) | – |
| 2007–14 | **All three** | 290 | 227 | +15.2% | +15.3% | 30,312 | 51,313 | 24,900 | 40,100 |
| 2011–18 | Dip | 170 | 135 | +13.2% | +13.6% | 9,464 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 34 | +18.4% | +16.9% | 12,226 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 903 | 903 | 2,500 | 2,500 |
| 2011–18 | Index | – | – | +9.7% | – | 14,955 | – | 52,224 (value) | – |
| 2011–18 | **All three** | 223 | 174 | +16.1% | +15.6% | 22,593 | 34,350 | 18,800 | 24,700 |
| 2015–22 | Dip | 223 | 213 | +15.3% | +15.6% | 13,015 | 13,814 | 16,400 | 17,400 |
| 2015–22 | Comeback | 93 | 85 | +17.9% | +18.2% | 25,334 | 28,486 | 24,800 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,841 | 1,841 | 7,500 | 7,500 |
| 2015–22 | Index | – | – | -1.9% | – | -1,258 | – | 32,472 (value) | – |
| 2015–22 | **All three** | 336 | 318 | +17.5% | +17.8% | 40,190 | 44,141 | 43,700 | 47,500 |
| 2019–26 | Dip | 276 | 225 | +18.9% | +19.1% | 23,453 | 31,298 | 16,000 | 20,700 |
| 2019–26 | Comeback | 92 | 67 | +18.9% | +21.1% | 25,394 | 46,586 | 20,800 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 3,068 | 3,068 | 7,500 | 7,500 |
| 2019–26 | Index | – | – | +13.3% | – | 15,871 | – | 54,588 (value) | – |
| 2019–26 | **All three** | 388 | 312 | +20.1% | +21.0% | 51,915 | 80,952 | 36,800 | 47,700 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 739 (86%) | +14.8% | +15.0% |
| Comeback | 308 | 227 (74%) | +16.1% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.4% | – |
| **All three** | 1237 | 1031 (83%) | +16.3% | +16.3% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 55,391 | 107,848 | +15.0% | 99,828 | +13.2% | 96,926 | +12.6% | 60,457 |
| 2011–18 | 51,330 | 88,878 | +12.6% | 80,308 | +10.3% | 75,480 | +8.9% | 52,807 |
| 2015–22 | 51,472 | 90,404 | +13.2% | 78,721 | +10.0% | 71,033 | +7.6% | 21,136 |
| 2019–26 | 55,242 | 123,028 | +18.0% | 108,636 | +15.2% | 105,433 | +14.6% | 49,959 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 52 | 11 | dip 18 / 11, comeback 34 / 0, bear 0 / 0 | 38 of 2014 | 43 | 2008-10-15 | 61,418 |
| 2011–18 | 15 | 34 | dip 1 / 34, comeback 14 / 0, bear 0 / 0 | 33 of 2012 | 43 | 2011-08-29 | 61,106 |
| 2015–22 | 18 | 0 | dip 10 / 0, comeback 8 / 0, bear 0 / 0 | 13 of 2014 | 13 | 2020-05-12 | 32,472 |
| 2019–26 | 34 | 42 | dip 9 / 42, comeback 25 / 0, bear 0 / 0 | 36 of 1993 | 41 | 2020-03-30 | 54,588 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 4,891 on 4 days (2008-10-28: 1,398, 2008-11-11: 1,038, 2008-11-25: 1,500, 2008-12-10: 955)
- 2011–18: 830 on 3 days (2011-08-29: 312, 2011-09-12: 18, 2011-09-26: 500)
- 2015–22: 972 on 2 days (2020-05-12: 472, 2020-05-21: 500)
- 2019–26: 4,742 on 6 days (2020-03-30: 791, 2020-04-14: 959, 2020-04-22: 500, 2020-04-28: 1,000, 2020-05-12: 991, 2020-05-21: 500)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 11 | 26 / 0 | 26 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 15 / 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 | 2 / 0 | 0 | 0 | 0 | 16 / 0 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 1 / 0 | 33 / 0 | 0 / 42 | 0 | 0 | 0 | 0 | 0 |
