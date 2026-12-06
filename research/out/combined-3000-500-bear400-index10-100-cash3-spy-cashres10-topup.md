# The dip, the comeback and the bear on one budget

From `research/combined.py`. 3,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 166 | +14.1% | +14.5% | 12,157 | 15,938 | 13,200 | 15,500 |
| 2007–14 | Comeback | 75 | 38 | +14.2% | +14.7% | 12,313 | 30,249 | 11,200 | 22,800 |
| 2007–14 | Bear | 20 | 20 | +22.9% | +22.9% | 4,101 | 4,101 | 6,000 | 6,000 |
| 2007–14 | Index | – | – | +13.9% | – | 15,322 | – | 46,930 (value) | – |
| 2007–14 | **All three** | 290 | 224 | +15.2% | +15.2% | 28,570 | 50,288 | 24,400 | 38,600 |
| 2011–18 | Dip | 170 | 135 | +13.2% | +13.6% | 9,464 | 14,694 | 9,300 | 12,700 |
| 2011–18 | Comeback | 48 | 34 | +18.4% | +16.9% | 12,226 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +8.7% | – | 11,316 | – | 52,450 (value) | – |
| 2011–18 | **All three** | 223 | 174 | +16.0% | +15.5% | 22,412 | 34,169 | 18,800 | 24,700 |
| 2015–22 | Dip | 223 | 223 | +15.6% | +15.6% | 13,814 | 13,814 | 17,400 | 17,400 |
| 2015–22 | Comeback | 93 | 69 | +17.0% | +18.2% | 18,589 | 28,486 | 20,000 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | +1.2% | – | 811 | – | 31,722 (value) | – |
| 2015–22 | **All three** | 336 | 312 | +16.9% | +17.7% | 33,875 | 43,773 | 39,400 | 47,000 |
| 2019–26 | Dip | 276 | 217 | +19.3% | +19.1% | 23,119 | 31,298 | 15,200 | 20,700 |
| 2019–26 | Comeback | 92 | 63 | +19.7% | +21.1% | 25,149 | 46,586 | 19,200 | 26,000 |
| 2019–26 | Bear | 20 | 20 | +65.7% | +65.7% | 2,454 | 2,454 | 6,000 | 6,000 |
| 2019–26 | Index | – | – | +13.3% | – | 11,577 | – | 43,031 (value) | – |
| 2019–26 | **All three** | 388 | 300 | +20.5% | +20.9% | 50,722 | 80,339 | 34,400 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 741 (86%) | +14.8% | +15.0% |
| Comeback | 308 | 204 (66%) | +16.2% | +16.2% |
| Bear | 65 | 65 (100%) | +24.4% | +24.4% |
| Index | – | – | +10.5% | – |
| **All three** | 1237 | 1010 (82%) | +16.2% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 53,034 | 97,607 | +13.9% | 93,788 | +13.0% | 90,978 | +12.3% | 51,432 |
| 2011–18 | 50,863 | 85,234 | +11.9% | 79,167 | +10.2% | 74,394 | +8.8% | 49,164 |
| 2015–22 | 50,500 | 85,820 | +12.3% | 77,387 | +9.9% | 69,806 | +7.6% | 25,638 |
| 2019–26 | 53,618 | 116,598 | +17.7% | 103,940 | +15.1% | 100,939 | +14.5% | 44,450 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 44 | 22 | dip 18 / 11, comeback 26 / 11, bear 0 / 0 | 32 of 2014 | 33 | 2008-10-28 | 52,245 |
| 2011–18 | 15 | 34 | dip 1 / 34, comeback 14 / 0, bear 0 / 0 | 8 of 2012 | 43 | 2011-08-29 | 57,436 |
| 2015–22 | 0 | 24 | dip 0 / 0, comeback 0 / 24, bear 0 / 0 | 0 of 2014 | 0 | — | 36,125 |
| 2019–26 | 35 | 53 | dip 9 / 50, comeback 26 / 3, bear 0 / 0 | 28 of 1993 | 36 | 2020-03-30 | 48,295 |

**New money put in for the bear** (for bear buys the budget could not pay):

- 2007–14: 2,534 on 3 days (2008-11-11: 634, 2008-11-25: 1,200, 2008-12-10: 700)
- 2011–18: 363 on 2 days (2011-08-29: 63, 2011-09-26: 299)
- 2015–22: none
- 2019–26: 3,118 on 6 days (2020-03-30: 119, 2020-04-14: 700, 2020-04-22: 400, 2020-04-28: 800, 2020-05-12: 700, 2020-05-21: 400)

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 11 | 16 / 11 | 28 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 15 / 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 1 | 0 / 5 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 2 | 32 / 0 | 0 / 50 | 3 / 1 | 0 | 0 | 0 | 0 |
