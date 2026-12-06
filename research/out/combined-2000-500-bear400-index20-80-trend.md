# The dip, the comeback and the bear on one budget

From `research/combined.py`. 2,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 158 | +14.3% | +14.5% | 11,329 | 15,938 | 13,100 | 15,500 |
| 2007–14 | Comeback | 75 | 36 | +14.7% | +14.7% | 11,675 | 30,249 | 10,400 | 22,800 |
| 2007–14 | Bear | 20 | 14 | +21.3% | +22.9% | 2,583 | 4,101 | 3,600 | 6,000 |
| 2007–14 | Index | – | – | +13.3% | – | 12,310 | – | 40,096 (value) | – |
| 2007–14 | **All three** | 290 | 208 | +15.1% | +15.2% | 25,587 | 50,288 | 23,500 | 38,600 |
| 2011–18 | Dip | 170 | 130 | +13.8% | +13.6% | 9,364 | 14,694 | 9,200 | 12,700 |
| 2011–18 | Comeback | 48 | 31 | +19.1% | +16.9% | 11,096 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +8.6% | – | 8,870 | – | 38,145 (value) | – |
| 2011–18 | **All three** | 223 | 166 | +16.6% | +15.5% | 21,182 | 34,169 | 18,300 | 24,700 |
| 2015–22 | Dip | 223 | 218 | +15.4% | +15.6% | 13,215 | 13,814 | 17,200 | 17,400 |
| 2015–22 | Comeback | 93 | 67 | +17.4% | +18.2% | 18,024 | 28,486 | 19,600 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | +4.4% | – | 2,388 | – | 35,235 (value) | – |
| 2015–22 | **All three** | 336 | 305 | +17.0% | +17.7% | 32,712 | 43,773 | 38,800 | 47,000 |
| 2019–26 | Dip | 276 | 195 | +19.7% | +19.1% | 20,285 | 31,298 | 13,700 | 20,700 |
| 2019–26 | Comeback | 92 | 53 | +19.1% | +21.1% | 17,819 | 46,586 | 15,600 | 26,000 |
| 2019–26 | Bear | 20 | 14 | +67.7% | +65.7% | 2,029 | 2,454 | 3,600 | 6,000 |
| 2019–26 | Index | – | – | +12.3% | – | 10,970 | – | 39,982 (value) | – |
| 2019–26 | **All three** | 388 | 262 | +20.4% | +20.9% | 40,133 | 80,339 | 29,300 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 701 (81%) | +15.0% | +15.0% |
| Comeback | 308 | 187 (61%) | +16.5% | +16.2% |
| Bear | 65 | 53 (82%) | +23.7% | +24.4% |
| Index | – | – | +10.5% | – |
| **All three** | 1237 | 941 (76%) | +16.2% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 80%, following the Index trend rules) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 49,500 | 87,397 | +13.4% | 85,304 | +12.9% | 82,606 | +12.1% | 42,845 |
| 2011–18 | 49,500 | 79,552 | +11.2% | 75,957 | +10.2% | 71,444 | +8.7% | 44,486 |
| 2015–22 | 49,500 | 84,600 | +12.7% | 75,233 | +9.9% | 67,874 | +7.5% | 25,931 |
| 2019–26 | 49,500 | 100,603 | +17.0% | 91,962 | +14.9% | 89,520 | +14.2% | 40,196 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 63 | 19 | dip 21 / 16, comeback 36 / 3, bear 6 / 0 | 0 of 2014 | 29 | — | 43,728 |
| 2011–18 | 18 | 39 | dip 1 / 39, comeback 17 / 0, bear 0 / 0 | 0 of 2012 | 5 | — | 48,017 |
| 2015–22 | 8 | 23 | dip 2 / 3, comeback 6 / 20, bear 0 / 0 | 0 of 2014 | 0 | — | 36,182 |
| 2019–26 | 60 | 66 | dip 17 / 64, comeback 37 / 2, bear 6 / 0 | 0 of 1993 | 29 | — | 43,450 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 2 / 16 | 30 / 3 | 31 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 18 / 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 3 / 3 | 3 / 2 | 0 | 0 | 0 / 2 | 2 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 6 / 2 | 43 / 0 | 0 / 64 | 11 / 0 | 0 | 0 | 0 | 0 |
