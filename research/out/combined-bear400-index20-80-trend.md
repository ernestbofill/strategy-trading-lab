# The dip, the comeback and the bear on one budget

From `research/combined.py`. 1,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 153 | +14.0% | +14.5% | 10,125 | 15,938 | 12,800 | 15,500 |
| 2007–14 | Comeback | 75 | 35 | +15.2% | +14.7% | 11,871 | 30,249 | 10,400 | 22,800 |
| 2007–14 | Bear | 20 | 14 | +21.3% | +22.9% | 2,583 | 4,101 | 3,600 | 6,000 |
| 2007–14 | Index | – | – | +13.2% | – | 11,865 | – | 39,277 (value) | – |
| 2007–14 | **All three** | 290 | 202 | +15.2% | +15.2% | 24,580 | 50,288 | 23,200 | 38,600 |
| 2011–18 | Dip | 170 | 125 | +13.1% | +13.6% | 8,053 | 14,694 | 8,900 | 12,700 |
| 2011–18 | Comeback | 48 | 31 | +19.1% | +16.9% | 11,096 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 4 | +26.1% | +28.3% | 536 | 722 | 1,600 | 2,000 |
| 2011–18 | Index | – | – | +8.5% | – | 8,369 | – | 37,325 (value) | – |
| 2011–18 | **All three** | 223 | 160 | +16.2% | +15.5% | 19,686 | 34,169 | 18,000 | 24,700 |
| 2015–22 | Dip | 223 | 212 | +15.4% | +15.6% | 12,420 | 13,814 | 17,000 | 17,400 |
| 2015–22 | Comeback | 93 | 65 | +16.6% | +18.2% | 16,738 | 28,486 | 19,200 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | +4.2% | – | 2,097 | – | 33,602 (value) | – |
| 2015–22 | **All three** | 336 | 297 | +16.6% | +17.7% | 30,630 | 43,773 | 38,200 | 47,000 |
| 2019–26 | Dip | 276 | 190 | +19.9% | +19.1% | 19,574 | 31,298 | 13,200 | 20,700 |
| 2019–26 | Comeback | 92 | 52 | +18.6% | +21.1% | 16,490 | 46,586 | 15,200 | 26,000 |
| 2019–26 | Bear | 20 | 13 | +67.1% | +65.7% | 1,950 | 2,454 | 3,200 | 6,000 |
| 2019–26 | Index | – | – | +12.2% | – | 10,499 | – | 39,166 (value) | – |
| 2019–26 | **All three** | 388 | 255 | +20.3% | +20.9% | 38,014 | 80,339 | 28,400 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 680 (79%) | +14.7% | +15.0% |
| Comeback | 308 | 183 (59%) | +16.6% | +16.2% |
| Bear | 65 | 51 (78%) | +23.3% | +24.4% |
| Index | – | – | +10.4% | – |
| **All three** | 1237 | 914 (74%) | +16.2% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 80%, following the Index trend rules) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 48,500 | 84,945 | +13.5% | 83,586 | +13.1% | 80,894 | +12.3% | 41,648 |
| 2011–18 | 48,500 | 76,555 | +11.0% | 73,644 | +10.1% | 69,348 | +8.7% | 43,035 |
| 2015–22 | 48,500 | 81,227 | +12.5% | 73,078 | +9.9% | 65,942 | +7.5% | 23,676 |
| 2019–26 | 48,500 | 97,012 | +17.0% | 88,701 | +14.8% | 86,407 | +14.2% | 38,511 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 61 | 27 | dip 21 / 21, comeback 34 / 6, bear 6 / 0 | 13 of 2014 | 33 | 2008-11-11 | 42,519 |
| 2011–18 | 19 | 44 | dip 1 / 44, comeback 17 / 0, bear 1 / 0 | 0 of 2012 | 33 | — | 46,516 |
| 2015–22 | 7 | 32 | dip 3 / 8, comeback 4 / 24, bear 0 / 0 | 0 of 2014 | 0 | — | 33,602 |
| 2019–26 | 61 | 72 | dip 15 / 71, comeback 39 / 1, bear 7 / 0 | 0 of 1993 | 34 | — | 41,723 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 3 / 21 | 27 / 6 | 31 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 19 / 44 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 4 / 8 | 0 / 5 | 0 | 0 | 0 / 2 | 3 / 17 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 7 / 4 | 43 / 0 | 0 / 68 | 11 / 0 | 0 | 0 | 0 | 0 |
