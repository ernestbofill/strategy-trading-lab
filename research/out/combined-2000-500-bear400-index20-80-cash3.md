# The dip, the comeback and the bear on one budget

From `research/combined.py`. 2,000 at the start and 500 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost). Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 400 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 156 | +14.2% | +14.5% | 11,021 | 15,938 | 12,800 | 15,500 |
| 2007–14 | Comeback | 75 | 36 | +15.8% | +14.7% | 13,087 | 30,249 | 11,200 | 22,800 |
| 2007–14 | Bear | 20 | 13 | +21.6% | +22.9% | 2,401 | 4,101 | 3,200 | 6,000 |
| 2007–14 | Index | – | – | +12.6% | – | 14,591 | – | 41,012 (value) | – |
| 2007–14 | **All three** | 290 | 205 | +15.6% | +15.2% | 26,509 | 50,288 | 24,000 | 38,600 |
| 2011–18 | Dip | 170 | 130 | +13.8% | +13.6% | 9,364 | 14,694 | 9,200 | 12,700 |
| 2011–18 | Comeback | 48 | 31 | +19.1% | +16.9% | 11,096 | 18,753 | 9,200 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 722 | 722 | 2,000 | 2,000 |
| 2011–18 | Index | – | – | +8.8% | – | 11,397 | – | 39,925 (value) | – |
| 2011–18 | **All three** | 223 | 166 | +16.6% | +15.5% | 21,182 | 34,169 | 18,300 | 24,700 |
| 2015–22 | Dip | 223 | 217 | +15.3% | +15.6% | 13,067 | 13,814 | 17,100 | 17,400 |
| 2015–22 | Comeback | 93 | 67 | +17.4% | +18.2% | 18,024 | 28,486 | 19,600 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 1,472 | 1,472 | 6,000 | 6,000 |
| 2015–22 | Index | – | – | -0.9% | – | -691 | – | 35,235 (value) | – |
| 2015–22 | **All three** | 336 | 304 | +17.0% | +17.7% | 32,564 | 43,773 | 38,700 | 47,000 |
| 2019–26 | Dip | 276 | 195 | +20.3% | +19.1% | 21,395 | 31,298 | 13,700 | 20,700 |
| 2019–26 | Comeback | 92 | 51 | +19.3% | +21.1% | 17,522 | 46,586 | 15,200 | 26,000 |
| 2019–26 | Bear | 20 | 14 | +67.7% | +65.7% | 2,029 | 2,454 | 3,600 | 6,000 |
| 2019–26 | Index | – | – | +13.8% | – | 15,164 | – | 39,982 (value) | – |
| 2019–26 | **All three** | 388 | 260 | +20.8% | +20.9% | 40,947 | 80,339 | 28,900 | 47,200 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 698 (81%) | +15.0% | +15.0% |
| Comeback | 308 | 185 (60%) | +17.1% | +16.2% |
| Bear | 65 | 52 (80%) | +24.1% | +24.4% |
| Index | – | – | +9.7% | – |
| **All three** | 1237 | 935 (76%) | +16.5% | +16.2% |

## The whole account (shared run, idle money in the index strategy, up to 80%) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 49,500 | 90,703 | +14.3% | 85,304 | +12.9% | 82,606 | +12.1% | 44,678 |
| 2011–18 | 49,500 | 82,702 | +12.1% | 75,957 | +10.2% | 71,444 | +8.7% | 47,636 |
| 2015–22 | 49,500 | 81,383 | +11.8% | 75,233 | +9.9% | 67,874 | +7.5% | 22,962 |
| 2019–26 | 49,500 | 105,826 | +18.2% | 91,962 | +14.9% | 89,520 | +14.2% | 44,308 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 69 | 16 | dip 23 / 16, comeback 39 / 0, bear 7 / 0 | 0 of 2014 | 33 | — | 45,549 |
| 2011–18 | 18 | 39 | dip 1 / 39, comeback 17 / 0, bear 0 / 0 | 0 of 2012 | 20 | — | 54,835 |
| 2015–22 | 8 | 24 | dip 3 / 3, comeback 5 / 21, bear 0 / 0 | 0 of 2014 | 0 | — | 36,057 |
| 2019–26 | 60 | 68 | dip 16 / 65, comeback 38 / 3, bear 6 / 0 | 13 of 1993 | 29 | 2020-04-14 | 47,694 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 2 / 16 | 35 / 0 | 32 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 18 / 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 3 / 3 | 2 / 3 | 0 | 0 | 0 / 2 | 3 / 16 | 0 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 3 / 3 | 45 / 0 | 0 / 65 | 12 / 0 | 0 | 0 | 0 | 0 |
