# The dip, the comeback and the bear on one budget

From `research/combined.py`. 1,500 at the start and 350 on each month's first trading day; no strategy holds more than 50% of the money put in so far (at cost), the comeback 60%. Dip 100 a trade (3 a stock), comeback 400 (1 a stock), both on the leaders list drawn again every 27 months; bear 100 a trade (5 a cycle) on SPY, the Nasdaq and the DAX. Sells: dip and comeback 28 months after leaving the list, bear at the drop's old high. 8-year periods, 4 years apart. *Unlimited*: every signal paid. IRR on each strategy's buys, sales and the value held at the end; the idle budget is assumed in SPY.

## Money-weighted, by period

| Period | Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited | Gain shared | Gain unlimited | Most at cost shared | Most at cost unlimited |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | Dip | 195 | 149 | +14.1% | +14.5% | 9,739 | 15,938 | 12,200 | 15,500 |
| 2007–14 | Comeback | 75 | 38 | +15.6% | +14.7% | 13,779 | 30,249 | 11,600 | 22,800 |
| 2007–14 | Bear | 20 | 18 | +22.8% | +22.9% | 902 | 1,025 | 1,300 | 1,500 |
| 2007–14 | **All three** | 290 | 205 | +15.2% | +14.8% | 24,421 | 47,212 | 23,800 | 37,500 |
| 2011–18 | Dip | 170 | 118 | +14.0% | +13.6% | 8,339 | 14,694 | 8,500 | 12,700 |
| 2011–18 | Comeback | 48 | 33 | +18.9% | +16.9% | 12,602 | 18,753 | 9,600 | 12,000 |
| 2011–18 | Bear | 5 | 5 | +28.3% | +28.3% | 181 | 181 | 500 | 500 |
| 2011–18 | **All three** | 223 | 156 | +16.7% | +15.3% | 21,121 | 33,628 | 18,100 | 24,700 |
| 2015–22 | Dip | 223 | 204 | +15.3% | +15.6% | 12,184 | 13,814 | 16,100 | 17,400 |
| 2015–22 | Comeback | 93 | 60 | +17.4% | +18.2% | 15,132 | 28,486 | 16,800 | 27,600 |
| 2015–22 | Bear | 20 | 20 | +71.1% | +71.1% | 368 | 368 | 1,500 | 1,500 |
| 2015–22 | **All three** | 336 | 284 | +16.6% | +17.4% | 27,684 | 42,668 | 33,400 | 45,500 |
| 2019–26 | Dip | 276 | 171 | +22.1% | +19.1% | 19,276 | 31,298 | 12,100 | 20,700 |
| 2019–26 | Comeback | 92 | 53 | +17.8% | +21.1% | 16,758 | 46,586 | 15,600 | 26,000 |
| 2019–26 | Bear | 20 | 13 | +57.8% | +65.7% | 461 | 614 | 800 | 1,500 |
| 2019–26 | **All three** | 388 | 237 | +20.1% | +20.4% | 36,496 | 78,498 | 27,200 | 46,700 |

## Pooled over the 4 periods

| Strategy | Signals | Paid (shared) | IRR shared | IRR unlimited |
|---|---|---|---|---|
| Dip | 864 | 642 (74%) | +15.2% | +15.0% |
| Comeback | 308 | 184 (60%) | +16.8% | +16.2% |
| Bear | 65 | 56 (86%) | +24.3% | +24.4% |
| **All three** | 1237 | 882 (71%) | +16.2% | +15.9% |

## The whole account (shared run, idle money in SPY) against every deposit in SPY or in the 3 indexes

| Period | Put in | Account at the end | IRR | All in SPY | IRR SPY | All in the 3 indexes | IRR 3 indexes | Free at the end |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 34,750 | 64,918 | +14.7% | 59,884 | +12.8% | 57,996 | +12.1% | 15,190 |
| 2011–18 | 34,750 | 62,277 | +13.7% | 53,401 | +10.2% | 50,221 | +8.7% | 20,891 |
| 2015–22 | 34,750 | 61,046 | +13.3% | 52,878 | +9.9% | 47,705 | +7.5% | 12,207 |
| 2019–26 | 34,750 | 76,732 | +18.9% | 64,700 | +14.9% | 62,975 | +14.2% | 12,607 |

## Bottlenecks (shared run)

| Period | Refused: budget | Refused: cap | By strategy (budget / cap; the bear reserve counts as budget) | Days the budget was below 100 | Below 400 | First day below 100 | Most idle |
|---|---|---|---|---|---|---|---|
| 2007–14 | 54 | 31 | dip 24 / 22, comeback 28 / 9, bear 2 / 0 | 137 of 2014 | 327 | 2007-12-05 | 15,540 |
| 2011–18 | 7 | 60 | dip 0 / 52, comeback 7 / 8, bear 0 / 0 | 5 of 2012 | 54 | 2011-09-26 | 22,291 |
| 2015–22 | 5 | 47 | dip 0 / 19, comeback 5 / 28, bear 0 / 0 | 0 of 2014 | 51 | — | 18,657 |
| 2019–26 | 52 | 99 | dip 9 / 96, comeback 36 / 3, bear 7 / 0 | 99 of 1993 | 365 | 2019-05-15 | 14,857 |

**Refused by year** (budget / cap):

| Period | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 3 / 22 | 21 / 9 | 30 / 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |
| 2011–18 |  |  |  |  | 7 / 52 | 0 | 0 / 8 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |
| 2015–22 |  |  |  |  |  |  |  |  | 0 / 12 | 0 / 6 | 0 | 1 / 0 | 4 / 0 | 0 / 18 | 0 / 11 | 0 |  |  |  |  |
| 2019–26 |  |  |  |  |  |  |  |  |  |  |  |  | 3 / 10 | 38 / 9 | 0 / 80 | 11 / 0 | 0 | 0 | 0 | 0 |
