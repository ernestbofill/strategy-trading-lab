# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost), the comeback 60%. Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 500 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 171 | +13.0% | +14.5% | 11,091 | 15,938 | 13,300 | 15,500 |
| 2007–14 | Comeback | 75 | 41 | +13.8% | +14.7% | 13,519 | 30,249 | 12,400 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 5,126 | 5,126 | 7,500 | 7,500 |
| 2007–14 | Index | – | – | +14.7% | – | 21,364 | – | 56,686 (value) | – |
| 2007–14 | **All three** | 290 | 232 | +14.7% | +15.3% | 29,736 | 51,313 | 25,500 | 40,100 |
| 2011–18 | Dip | 170 | 135 | +14.2% | +13.6% | 10,482 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 33 | +19.0% | +16.9% | 11,822 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 903 | 903 | 2,500 | 2,500 |
| 2011–18 | Index | – | – | +9.7% | – | 14,975 | – | 51,814 (value) | – |
| 2011–18 | **All three** | 223 | 173 | +16.8% | +15.6% | 23,207 | 34,350 | 18,400 | 24,700 |
| 2015–22 | Dip | 223 | 220 | +15.4% | +15.6% | 13,437 | 13,814 | 17,100 | 17,400 |
| 2015–22 | Comeback | 93 | 79 | +17.2% | +18.2% | 22,614 | 28,486 | 22,800 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,841 | 1,841 | 7,500 | 7,500 |
| 2015–22 | Index | – | – | -0.8% | – | -520 | – | 33,483 (value) | – |
| 2015–22 | **All three** | 336 | 319 | +17.1% | +17.8% | 37,892 | 44,141 | 42,400 | 47,500 |
| 2019–26 | Dip | 276 | 223 | +19.1% | +19.1% | 23,633 | 31,298 | 15,700 | 20,700 |
| 2019–26 | Comeback | 92 | 66 | +18.9% | +21.1% | 25,104 | 46,586 | 20,800 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 3,068 | 3,068 | 7,500 | 7,500 |
| 2019–26 | Index | – | – | +13.2% | – | 15,509 | – | 53,400 (value) | – |
| 2019–26 | **All three** | 388 | 309 | +20.2% | +21.0% | 51,805 | 80,952 | 36,500 | 47,700 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 749 (87%) | +14.5% | +15.0% |
| Comeback | 308 | 219 (71%) | +16.0% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.4% | – |
| **All three** | 1237 | 1033 (84%) | +16.1% | +16.3% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 55,575 | 106,675 | +14.6% | 100,277 | +13.2% | 97,368 | +12.6% | 58,808 |
| 2011–18 | 50,931 | 89,114 | +12.9% | 79,343 | +10.3% | 74,561 | +8.8% | 52,916 |
| 2015–22 | 50,500 | 87,872 | +12.9% | 77,387 | +9.9% | 69,806 | +7.6% | 21,977 |
| 2019–26 | 54,803 | 122,117 | +18.1% | 107,301 | +15.2% | 104,147 | +14.5% | 48,848 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 64 | 18 | dip 27 / 18, comeback 37 / 0, bear 0 / 0 | 43 of 2014 | 43 | 2008-10-14 | 59,772 |
| 2011–18 | 16 | 39 | dip 1 / 39, comeback 15 / 0, bear 0 / 0 | 33 of 2012 | 33 | 2011-08-29 | 61,158 |
| 2015–22 | 6 | 14 | dip 4 / 0, comeback 2 / 14, bear 0 / 0 | 0 of 2014 | 0 | — | 33,483 |
| 2019–26 | 35 | 53 | dip 9 / 53, comeback 26 / 0, bear 0 / 0 | 36 of 1993 | 36 | 2020-03-30 | 53,400 |

**Paid after waiting** (up to 10 trading days, the last close within 5% of its price; each one is also among the refused above, on its first day):

- 2007–14: dip 21, comeback 3
- 2011–18: dip 5, comeback 0
- 2015–22: dip 1, comeback 2
- 2019–26: dip 9, comeback 0

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 5,075 on 5 days (2008-10-14: 83, 2008-10-28: 1,500, 2008-11-11: 1,038, 2008-11-25: 1,500, 2008-12-10: 955)
- 2011–18: 431 on 1 day (2011-09-26: 431)
- 2015–22: none
- 2019–26: 4,303 on 6 days (2020-03-30: 352, 2020-04-14: 959, 2020-04-22: 500, 2020-04-28: 1,000, 2020-05-12: 991, 2020-05-21: 500)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 18 | 28 / 0 | 36 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 16 / 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 | 2 / 3 | 0 | 0 | 0 | 4 / 11 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 1 / 0 | 34 / 0 | 0 / 53 | 0 | 0 | 0 | 0 | 0 |
