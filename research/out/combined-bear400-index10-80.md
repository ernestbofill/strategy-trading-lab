# The dip, the comeback and the bear on one budget

From `research/combined.py`. 1,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 159 | +14.6% | +14.5% | 11,163 | 15,938 | 12,900 | 15,500 |
| 2007–14 | Comeback | 75 | 38 | +16.1% | +14.7% | 14,630 | 30,249 | 12,000 | 22,800 |
| 2007–14 | Bear | 20 | 12 | +21.0% | +22.9% | 2,108 | 4,101 | 2,800 | 6,000 |
| 2007–14 | Index | – | – | +12.4% | – | 12,341 | – | 40,175 (value) | – |
| 2007–14 | **All three** | 290 | 209 | +15.8% | +15.2% | 27,901 | 50,288 | 24,800 | 38,600 |
| 2011–18 | Dip | 170 | 125 | +13.1% | +13.6% | 8,053 | 14,694 | 8,900 | 12,700 |
| 2011–18 | Comeback | 48 | 31 | +19.1% | +16.9% | 11,096 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 4 | +26.1% | +28.3% | 536 | 722 | 1,600 | 2,000 |
| 2011–18 | Index | – | – | +8.8% | – | 10,845 | – | 39,110 (value) | – |
| 2011–18 | **All three** | 223 | 160 | +16.2% | +15.5% | 19,686 | 34,169 | 18,000 | 24,700 |
| 2015–22 | Dip | 223 | 215 | +15.7% | +15.6% | 12,865 | 13,814 | 17,300 | 17,400 |
| 2015–22 | Comeback | 93 | 66 | +17.5% | +18.2% | 17,428 | 28,486 | 19,200 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | -1.2% | – | -852 | – | 33,779 (value) | – |
| 2015–22 | **All three** | 336 | 301 | +17.2% | +17.7% | 31,766 | 43,773 | 38,500 | 47,000 |
| 2019–26 | Dip | 276 | 191 | +19.8% | +19.1% | 19,630 | 31,298 | 13,300 | 20,700 |
| 2019–26 | Comeback | 92 | 55 | +17.7% | +21.1% | 16,917 | 46,586 | 16,400 | 26,000 |
| 2019–26 | Bear | 20 | 11 | +55.0% | +65.7% | 1,704 | 2,454 | 2,400 | 6,000 |
| 2019–26 | Index | – | – | +13.1% | – | 12,182 | – | 39,166 (value) | – |
| 2019–26 | **All three** | 388 | 257 | +19.5% | +20.9% | 38,252 | 80,339 | 29,700 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 690 (80%) | +15.0% | +15.0% |
| Comeback | 308 | 190 (62%) | +17.0% | +16.2% |
| Bear | 65 | 47 (72%) | +23.3% | +24.4% |
| Index | – | – | +9.2% | – |
| **All three** | 1237 | 927 (75%) | +16.5% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 80%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 48,500 | 88,742 | +14.6% | 83,586 | +13.1% | 80,894 | +12.3% | 42,139 |
| 2011–18 | 48,500 | 79,031 | +11.8% | 73,644 | +10.1% | 69,348 | +8.7% | 45,512 |
| 2015–22 | 48,500 | 79,414 | +11.9% | 73,078 | +9.9% | 65,942 | +7.5% | 21,177 |
| 2019–26 | 48,500 | 98,934 | +17.4% | 88,701 | +14.8% | 86,407 | +14.2% | 39,646 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 52 | 29 | dip 15 / 21, comeback 29 / 8, bear 8 / 0 | 15 of 2014 | 32 | 2008-12-10 | 43,011 |
| 2011–18 | 15 | 48 | dip 1 / 44, comeback 13 / 4, bear 1 / 0 | 3 of 2012 | 33 | 2011-08-29 | 52,683 |
| 2015–22 | 0 | 35 | dip 0 / 8, comeback 0 / 27, bear 0 / 0 | 0 of 2014 | 0 | — | 33,779 |
| 2019–26 | 52 | 79 | dip 10 / 75, comeback 33 / 4, bear 9 / 0 | 0 of 1993 | 41 | — | 43,017 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 1 / 21 | 28 / 8 | 23 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 15 / 48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 12 | 0 / 5 | 0 | 0 | 0 / 2 | 0 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 2 / 8 | 42 / 0 | 0 / 71 | 8 / 0 | 0 | 0 | 0 | 0 |
