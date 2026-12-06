# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 168 | +14.2% | +14.5% | 12,446 | 15,938 | 13,400 | 15,500 |
| 2007–14 | Comeback | 75 | 39 | +14.7% | +14.7% | 13,194 | 30,249 | 11,200 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 4,101 | 4,101 | 6,000 | 6,000 |
| 2007–14 | Index | – | – | +14.2% | – | 19,839 | – | 54,473 (value) | – |
| 2007–14 | **All three** | 290 | 227 | +15.4% | +15.2% | 29,741 | 50,288 | 24,600 | 38,600 |
| 2011–18 | Dip | 170 | 135 | +13.2% | +13.6% | 9,464 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 34 | +18.4% | +16.9% | 12,226 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +9.6% | – | 14,457 | – | 51,812 (value) | – |
| 2011–18 | **All three** | 223 | 174 | +16.0% | +15.5% | 22,412 | 34,169 | 18,800 | 24,700 |
| 2015–22 | Dip | 223 | 223 | +15.6% | +15.6% | 13,814 | 13,814 | 17,400 | 17,400 |
| 2015–22 | Comeback | 93 | 69 | +17.0% | +18.2% | 18,589 | 28,486 | 20,000 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | +3.5% | – | 3,171 | – | 39,359 (value) | – |
| 2015–22 | **All three** | 336 | 312 | +16.9% | +17.7% | 33,875 | 43,773 | 39,400 | 47,000 |
| 2019–26 | Dip | 276 | 215 | +19.4% | +19.1% | 23,027 | 31,298 | 15,000 | 20,700 |
| 2019–26 | Comeback | 92 | 63 | +20.0% | +21.1% | 25,559 | 46,586 | 19,200 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 2,454 | 2,454 | 6,000 | 6,000 |
| 2019–26 | Index | – | – | +13.5% | – | 15,581 | – | 50,839 (value) | – |
| 2019–26 | **All three** | 388 | 298 | +20.7% | +20.9% | 51,041 | 80,339 | 34,200 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 741 (86%) | +14.8% | +15.0% |
| Comeback | 308 | 205 (67%) | +16.5% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +11.3% | – |
| **All three** | 1237 | 1011 (82%) | +16.3% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 53,406 | 102,985 | +14.9% | 94,726 | +13.0% | 91,901 | +12.4% | 55,232 |
| 2011–18 | 50,929 | 87,799 | +12.6% | 79,328 | +10.2% | 74,547 | +8.8% | 51,728 |
| 2015–22 | 50,500 | 87,546 | +12.8% | 77,387 | +9.9% | 69,806 | +7.6% | 27,364 |
| 2019–26 | 53,295 | 119,917 | +18.6% | 103,005 | +15.1% | 100,042 | +14.4% | 46,456 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 43 | 20 | dip 16 / 11, comeback 27 / 9, bear 0 / 0 | 32 of 2014 | 33 | 2008-10-28 | 56,162 |
| 2011–18 | 15 | 34 | dip 1 / 34, comeback 14 / 0, bear 0 / 0 | 18 of 2012 | 43 | 2011-08-29 | 59,970 |
| 2015–22 | 0 | 24 | dip 0 / 0, comeback 0 / 24, bear 0 / 0 | 0 of 2014 | 0 | — | 39,359 |
| 2019–26 | 33 | 57 | dip 9 / 52, comeback 24 / 5, bear 0 / 0 | 26 of 1993 | 36 | 2020-04-14 | 50,839 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 2,906 on 4 days (2008-10-28: 314, 2008-11-11: 738, 2008-11-25: 1,200, 2008-12-10: 654)
- 2011–18: 429 on 2 days (2011-08-29: 112, 2011-09-26: 318)
- 2015–22: none
- 2019–26: 2,795 on 5 days (2020-04-14: 503, 2020-04-22: 400, 2020-04-28: 800, 2020-05-12: 692, 2020-05-21: 400)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 11 | 18 / 9 | 25 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 15 / 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 1 | 0 / 5 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 2 | 33 / 0 | 0 / 52 | 0 / 3 | 0 | 0 | 0 | 0 |
