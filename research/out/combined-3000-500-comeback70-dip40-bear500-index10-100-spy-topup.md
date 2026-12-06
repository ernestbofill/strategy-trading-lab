# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost), the comeback 70%, the dip 40%. Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 500 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 161 | +14.6% | +14.5% | 11,990 | 15,938 | 13,100 | 15,500 |
| 2007–14 | Comeback | 75 | 42 | +13.5% | +14.7% | 13,314 | 30,249 | 12,400 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 5,126 | 5,126 | 7,500 | 7,500 |
| 2007–14 | Index | – | – | +14.5% | – | 21,575 | – | 56,454 (value) | – |
| 2007–14 | **All three** | 290 | 223 | +15.2% | +15.3% | 30,430 | 51,313 | 25,500 | 40,100 |
| 2011–18 | Dip | 170 | 131 | +13.7% | +13.6% | 9,429 | 14,694 | 9,200 | 12,700 |
| 2011–18 | Comeback | 48 | 35 | +17.5% | +16.9% | 12,117 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 903 | 903 | 2,500 | 2,500 |
| 2011–18 | Index | – | – | +9.7% | – | 14,936 | – | 52,249 (value) | – |
| 2011–18 | **All three** | 223 | 171 | +16.1% | +15.6% | 22,449 | 34,350 | 18,700 | 24,700 |
| 2015–22 | Dip | 223 | 211 | +15.2% | +15.6% | 12,771 | 13,814 | 16,400 | 17,400 |
| 2015–22 | Comeback | 93 | 85 | +17.7% | +18.2% | 25,578 | 28,486 | 24,800 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,841 | 1,841 | 7,500 | 7,500 |
| 2015–22 | Index | – | – | -2.1% | – | -1,334 | – | 32,472 (value) | – |
| 2015–22 | **All three** | 336 | 316 | +17.4% | +17.8% | 40,190 | 44,141 | 43,700 | 47,500 |
| 2019–26 | Dip | 276 | 202 | +20.1% | +19.1% | 22,245 | 31,298 | 14,000 | 20,700 |
| 2019–26 | Comeback | 92 | 67 | +18.8% | +21.1% | 25,883 | 46,586 | 21,200 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 3,068 | 3,068 | 7,500 | 7,500 |
| 2019–26 | Index | – | – | +13.3% | – | 17,282 | – | 55,134 (value) | – |
| 2019–26 | **All three** | 388 | 289 | +20.6% | +21.0% | 51,196 | 80,952 | 35,200 | 47,700 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 705 (82%) | +15.2% | +15.0% |
| Comeback | 308 | 229 (74%) | +15.8% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.3% | – |
| **All three** | 1237 | 999 (81%) | +16.3% | +16.3% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 55,348 | 107,352 | +14.9% | 99,720 | +13.2% | 96,820 | +12.6% | 59,092 |
| 2011–18 | 51,354 | 88,740 | +12.5% | 80,366 | +10.3% | 75,535 | +8.9% | 52,832 |
| 2015–22 | 51,793 | 90,648 | +13.1% | 79,166 | +10.0% | 71,443 | +7.6% | 21,136 |
| 2019–26 | 55,066 | 123,544 | +18.2% | 108,100 | +15.2% | 104,917 | +14.6% | 50,829 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 51 | 16 | dip 18 / 16, comeback 33 / 0, bear 0 / 0 | 33 of 2014 | 43 | 2008-10-28 | 60,052 |
| 2011–18 | 14 | 38 | dip 1 / 38, comeback 13 / 0, bear 0 / 0 | 33 of 2012 | 43 | 2011-08-29 | 61,134 |
| 2015–22 | 18 | 2 | dip 10 / 2, comeback 8 / 0, bear 0 / 0 | 13 of 2014 | 19 | 2020-05-12 | 32,472 |
| 2019–26 | 34 | 65 | dip 9 / 65, comeback 25 / 0, bear 0 / 0 | 36 of 1993 | 41 | 2020-03-30 | 55,514 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 4,848 on 4 days (2008-10-28: 1,355, 2008-11-11: 1,038, 2008-11-25: 1,500, 2008-12-10: 955)
- 2011–18: 854 on 3 days (2011-08-29: 337, 2011-09-12: 18, 2011-09-26: 500)
- 2015–22: 1,293 on 2 days (2020-05-12: 793, 2020-05-21: 500)
- 2019–26: 4,566 on 6 days (2020-03-30: 615, 2020-04-14: 959, 2020-04-22: 500, 2020-04-28: 1,000, 2020-05-12: 991, 2020-05-21: 500)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 16 | 25 / 0 | 26 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 14 / 38 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 2 | 1 / 0 | 0 | 0 | 0 | 17 / 0 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 1 | 34 / 0 | 0 / 64 | 0 | 0 | 0 | 0 | 0 |
