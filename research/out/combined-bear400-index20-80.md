# The dip, the comeback and the bear on one budget

From `research/combined.py`. 1,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 155 | +13.9% | +14.5% | 10,209 | 15,938 | 12,800 | 15,500 |
| 2007–14 | Comeback | 75 | 34 | +16.7% | +14.7% | 12,732 | 30,249 | 10,400 | 22,800 |
| 2007–14 | Bear | 20 | 13 | +21.6% | +22.9% | 2,401 | 4,101 | 3,200 | 6,000 |
| 2007–14 | Index | – | – | +12.6% | – | 14,303 | – | 40,175 (value) | – |
| 2007–14 | **All three** | 290 | 202 | +15.8% | +15.2% | 25,343 | 50,288 | 23,200 | 38,600 |
| 2011–18 | Dip | 170 | 125 | +13.1% | +13.6% | 8,053 | 14,694 | 8,900 | 12,700 |
| 2011–18 | Comeback | 48 | 30 | +19.5% | +16.9% | 10,366 | 18,753 | 8,800 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +9.0% | – | 11,342 | – | 39,110 (value) | – |
| 2011–18 | **All three** | 223 | 160 | +16.4% | +15.5% | 19,142 | 34,169 | 17,600 | 24,700 |
| 2015–22 | Dip | 223 | 210 | +15.3% | +15.6% | 12,247 | 13,814 | 16,800 | 17,400 |
| 2015–22 | Comeback | 93 | 65 | +16.6% | +18.2% | 16,738 | 28,486 | 19,200 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | -1.2% | – | -841 | – | 33,472 (value) | – |
| 2015–22 | **All three** | 336 | 295 | +16.6% | +17.7% | 30,457 | 43,773 | 38,000 | 47,000 |
| 2019–26 | Dip | 276 | 190 | +20.5% | +19.1% | 20,752 | 31,298 | 13,300 | 20,700 |
| 2019–26 | Comeback | 92 | 50 | +18.9% | +21.1% | 16,194 | 46,586 | 14,800 | 26,000 |
| 2019–26 | Bear | 20 | 13 | +67.1% | +65.7% | 1,950 | 2,454 | 3,200 | 6,000 |
| 2019–26 | Index | – | – | +13.6% | – | 14,258 | – | 39,166 (value) | – |
| 2019–26 | **All three** | 388 | 253 | +20.8% | +20.9% | 38,896 | 80,339 | 28,100 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 680 (79%) | +14.8% | +15.0% |
| Comeback | 308 | 179 (58%) | +17.4% | +16.2% |
| Bear | 65 | 51 (78%) | +24.0% | +24.4% |
| Index | – | – | +9.8% | – |
| **All three** | 1237 | 910 (74%) | +16.6% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 80%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 48,500 | 88,146 | +14.4% | 83,586 | +13.1% | 80,894 | +12.3% | 44,346 |
| 2011–18 | 48,500 | 78,984 | +11.8% | 73,644 | +10.1% | 69,348 | +8.7% | 46,594 |
| 2015–22 | 48,500 | 78,116 | +11.5% | 73,078 | +9.9% | 65,942 | +7.5% | 20,937 |
| 2019–26 | 48,500 | 101,654 | +18.1% | 88,701 | +14.8% | 86,407 | +14.2% | 41,842 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 67 | 21 | dip 19 / 21, comeback 41 / 0, bear 7 / 0 | 4 of 2014 | 33 | 2008-10-28 | 45,218 |
| 2011–18 | 19 | 44 | dip 1 / 44, comeback 18 / 0, bear 0 / 0 | 0 of 2012 | 20 | — | 53,766 |
| 2015–22 | 10 | 31 | dip 5 / 8, comeback 5 / 23, bear 0 / 0 | 0 of 2014 | 0 | — | 33,472 |
| 2019–26 | 60 | 75 | dip 12 / 74, comeback 41 / 1, bear 7 / 0 | 0 of 1993 | 36 | — | 45,214 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 3 / 21 | 35 / 0 | 29 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 19 / 44 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 4 / 8 | 1 / 4 | 0 | 0 | 0 / 2 | 5 / 17 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 5 / 6 | 43 / 0 | 0 / 69 | 12 / 0 | 0 | 0 | 0 | 0 |
