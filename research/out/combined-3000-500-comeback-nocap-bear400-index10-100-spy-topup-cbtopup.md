# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost), the comeback no cap. Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 164 | +14.1% | +14.5% | 11,835 | 15,938 | 13,100 | 15,500 |
| 2007–14 | Comeback | 75 | 75 | +14.7% | +14.7% | 30,249 | 30,249 | 22,800 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 4,101 | 4,101 | 6,000 | 6,000 |
| 2007–14 | Index | – | – | +14.7% | – | 24,840 | – | 70,018 (value) | – |
| 2007–14 | **All three** | 290 | 259 | +15.1% | +15.2% | 46,184 | 50,288 | 35,500 | 38,600 |
| 2011–18 | Dip | 170 | 135 | +13.2% | +13.6% | 9,464 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 48 | +16.9% | +16.9% | 18,753 | 18,753 | 12,000 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +9.8% | – | 16,867 | – | 58,271 (value) | – |
| 2011–18 | **All three** | 223 | 188 | +15.8% | +15.5% | 28,939 | 34,169 | 21,200 | 24,700 |
| 2015–22 | Dip | 223 | 209 | +15.4% | +15.6% | 12,879 | 13,814 | 16,000 | 17,400 |
| 2015–22 | Comeback | 93 | 93 | +18.2% | +18.2% | 28,486 | 28,486 | 27,600 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | -2.5% | – | -1,550 | – | 30,770 (value) | – |
| 2015–22 | **All three** | 336 | 322 | +17.6% | +17.7% | 42,838 | 43,773 | 45,600 | 47,000 |
| 2019–26 | Dip | 276 | 264 | +18.1% | +19.1% | 27,280 | 31,298 | 19,900 | 20,700 |
| 2019–26 | Comeback | 92 | 92 | +21.1% | +21.1% | 46,586 | 46,586 | 26,000 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 2,454 | 2,454 | 6,000 | 6,000 |
| 2019–26 | Index | – | – | +15.5% | – | 23,790 | – | 73,020 (value) | – |
| 2019–26 | **All three** | 388 | 376 | +20.5% | +20.9% | 76,321 | 80,339 | 46,000 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 772 (89%) | +14.7% | +15.0% |
| Comeback | 308 | 308 (100%) | +16.2% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.8% | – |
| **All three** | 1237 | 1145 (93%) | +16.2% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 68,646 | 139,670 | +15.0% | 128,958 | +13.3% | 125,397 | +12.7% | 69,125 |
| 2011–18 | 57,216 | 103,023 | +12.6% | 94,374 | +10.8% | 88,687 | +9.4% | 62,645 |
| 2015–22 | 52,681 | 93,969 | +13.5% | 81,140 | +10.1% | 73,270 | +7.7% | 20,221 |
| 2019–26 | 70,576 | 170,687 | +19.0% | 151,122 | +16.4% | 146,898 | +15.7% | 77,834 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 20 | 11 | dip 20 / 11, comeback 0 / 0, bear 0 / 0 | 15 of 2014 | 18 | 2008-12-10 | 70,292 |
| 2011–18 | 1 | 34 | dip 1 / 34, comeback 0 / 0, bear 0 / 0 | 0 of 2012 | 0 | — | 71,775 |
| 2015–22 | 14 | 0 | dip 14 / 0, comeback 0 / 0, bear 0 / 0 | 0 of 2014 | 6 | — | 30,770 |
| 2019–26 | 12 | 0 | dip 12 / 0, comeback 0 / 0, bear 0 / 0 | 16 of 1993 | 19 | 2020-04-28 | 83,655 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 266 on 1 day (2008-12-10: 266)
- 2011–18: none
- 2015–22: none
- 2019–26: 1,469 on 3 days (2020-04-28: 377, 2020-05-12: 692, 2020-05-21: 400)

**New money put in for the comeback** (for comeback buys the budget could not pay):

- 2007–14: 17,880 on 20 days
- 2011–18: 6,716 on 9 days
- 2015–22: 2,181 on 3 days (2016-02-18: 90, 2016-02-22: 396, 2020-03-27: 1,695)
- 2019–26: 18,607 on 20 days

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 11 | 1 / 0 | 19 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 1 / 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 | 0 | 0 | 0 | 0 | 14 / 0 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 10 / 0 | 1 / 0 | 1 / 0 | 0 | 0 | 0 | 0 |
