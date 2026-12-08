# The dip, the comeback and the bear on one budget

From `research/combined.py`. 2,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 164 | +15.0% | +14.5% | 12,706 | 15,938 | 13,300 | 15,500 |
| 2007–14 | Comeback | 75 | 39 | +15.7% | +14.7% | 14,329 | 30,249 | 11,600 | 22,800 |
| 2007–14 | Bear | 20 | 12 | +20.7% | +22.9% | 2,061 | 4,101 | 2,800 | 6,000 |
| 2007–14 | Index | – | – | +13.9% | – | 15,121 | – | 46,227 (value) | – |
| 2007–14 | **All three** | 290 | 215 | +15.7% | +15.2% | 29,096 | 50,288 | 24,900 | 38,600 |
| 2011–18 | Dip | 170 | 130 | +13.8% | +13.6% | 9,364 | 14,694 | 9,200 | 12,700 |
| 2011–18 | Comeback | 48 | 32 | +19.4% | +16.9% | 11,635 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 4 | +26.1% | +28.3% | 536 | 722 | 1,600 | 2,000 |
| 2011–18 | Index | – | – | +9.7% | – | 14,067 | – | 50,344 (value) | – |
| 2011–18 | **All three** | 223 | 166 | +16.6% | +15.5% | 21,535 | 34,169 | 18,300 | 24,700 |
| 2015–22 | Dip | 223 | 220 | +15.6% | +15.6% | 13,512 | 13,814 | 17,400 | 17,400 |
| 2015–22 | Comeback | 93 | 67 | +17.7% | +18.2% | 18,365 | 28,486 | 19,600 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | +3.1% | – | 2,650 | – | 38,119 (value) | – |
| 2015–22 | **All three** | 336 | 307 | +17.3% | +17.7% | 33,350 | 43,773 | 39,000 | 47,000 |
| 2019–26 | Dip | 276 | 196 | +20.2% | +19.1% | 21,297 | 31,298 | 13,600 | 20,700 |
| 2019–26 | Comeback | 92 | 57 | +18.1% | +21.1% | 18,892 | 46,586 | 16,800 | 26,000 |
| 2019–26 | Bear | 20 | 11 | +55.0% | +65.7% | 1,704 | 2,454 | 2,400 | 6,000 |
| 2019–26 | Index | – | – | +13.5% | – | 13,462 | – | 46,446 (value) | – |
| 2019–26 | **All three** | 388 | 264 | +19.8% | +20.9% | 41,893 | 80,339 | 30,400 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 710 (82%) | +15.4% | +15.0% |
| Comeback | 308 | 195 (63%) | +16.9% | +16.2% |
| Bear | 65 | 47 (72%) | +23.1% | +24.4% |
| Index | – | – | +10.8% | – |
| **All three** | 1237 | 952 (77%) | +16.5% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 100%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 49,500 | 93,717 | +15.1% | 85,304 | +12.9% | 82,606 | +12.1% | 45,423 |
| 2011–18 | 49,500 | 85,102 | +12.8% | 75,957 | +10.2% | 71,444 | +8.7% | 50,036 |
| 2015–22 | 49,500 | 85,499 | +12.9% | 75,233 | +9.9% | 67,874 | +7.5% | 26,333 |
| 2019–26 | 49,500 | 104,854 | +18.0% | 91,962 | +14.9% | 89,520 | +14.2% | 42,350 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 50 | 25 | dip 15 / 16, comeback 27 / 9, bear 8 / 0 | 13 of 2014 | 31 | 2008-11-11 | 46,227 |
| 2011–18 | 15 | 42 | dip 1 / 39, comeback 13 / 3, bear 1 / 0 | 0 of 2012 | 18 | — | 58,076 |
| 2015–22 | 0 | 29 | dip 0 / 3, comeback 0 / 26, bear 0 / 0 | 0 of 2014 | 0 | — | 38,119 |
| 2019–26 | 50 | 74 | dip 9 / 71, comeback 32 / 3, bear 9 / 0 | 13 of 1993 | 36 | 2020-04-14 | 46,446 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 0 / 16 | 27 / 9 | 23 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 15 / 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 5 | 0 / 6 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 0 / 3 | 42 / 0 | 0 / 71 | 8 / 0 | 0 | 0 | 0 | 0 |
