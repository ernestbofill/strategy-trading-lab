# STL2 in 5-year periods every 2 years

Made by `research/stl2/periods.py` (Yahoo prices to 2026-12-17, the committed dataset). Each period is a fresh account from 1 January: 5,000, then 600 a month. The rules are in the script's docstring. In USD, before tax unless noted. *SPY* is every deposit of that run (extra ones too) bought into SPY that day.

## Each period

| Period | Run 1: IRR (SPY) | Run 1: extra deposits | Run 1: largest fall (SPY) | Run 2: IRR (SPY) | Run 2: sold from Trend / extra | Trend alone: IRR (SPY) | Run 1 after tax, sold (SPY sold) |
|---|---|---|---|---|---|---|---|
| 2011–15 | 10.4% (12.2%) | 0 | -14.7% (-18.6%) | 10.4% (12.2%) | 0 / 0 | 9.8% (12.2%) | 8.6% (10.0%) |
| 2013–17 | 12.7% (14.3%) | 0 | -11.3% (-13.0%) | 12.7% (14.3%) | 0 / 0 | 12.7% (14.3%) | 10.4% (11.8%) |
| 2015–19 | 11.5% (13.5%) | 0 | -10.7% (-19.3%) | 11.5% (13.5%) | 0 / 0 | 11.3% (13.5%) | 9.4% (11.1%) |
| 2017–21 | 28.8% (20.2%) | 0 | -24.0% (-33.7%) | 28.8% (20.2%) | 0 / 0 | 16.2% (20.2%) | 24.2% (16.8%) |
| 2019–23 | 23.3% (13.5%) | 1,035 | -25.0% (-33.7%) | 23.3% (13.5%) | 389 / 645 | 10.9% (13.4%) | 19.4% (11.1%) |
| 2021–25 | 15.9% (16.2%) | 0 | -17.8% (-24.5%) | 15.9% (16.2%) | 0 / 0 | 15.3% (16.2%) | 13.1% (13.4%) |
| 2023–27 (to 2026-12-17) | 15.2% (15.2%) | 0 | -13.2% (-18.8%) | 15.2% (15.2%) | 0 / 0 | 10.4% (15.2%) | 12.6% (12.5%) |

Runs: 1 = 2% (300-1,000), extra deposit when short; 2 = 2% (300-1,000), Trend sold first, then an extra deposit.

## Over the periods

Each period weighs the same.

| Run | Mean IRR | Median IRR | Mean vs SPY (same deposits) | Periods ahead of SPY | Worst period | Worst fall |
|---|---|---|---|---|---|---|
| 2% (300-1,000), extra deposit when short | 16.8% | 15.2% | +1.8 pts | 2 of 7 | 10.4% | -25.0% |
| 2% (300-1,000), Trend sold first, then an extra deposit | 16.8% | 15.2% | +1.8 pts | 2 of 7 | 10.4% | -25.0% |
| Trend alone | 12.4% | 11.3% | -2.7 pts | 0 of 7 | 9.8% | -19.5% |
| 2% (300-1,000), extra deposit, after tax sold | 14.0% | 12.6% | +1.5 pts | 3 of 7 | 8.6% | -25.0% |

## Comeback in run 1

Buys and extra deposits by year of the period (buys / extra).

| Period | Put in (extra) | Value | Buys | Signals | Peak lots | Peak in Comeback | Peak share (cost) | Comeback IRR (SPY same days) | Comeback profit | By year |
|---|---|---|---|---|---|---|---|---|---|---|
| 2011–15 | 40,400 (0) | 53,920 | 4 | 12 | 4 | 1,200 | 10% | 42.3% (21.5%) | 1,299 | 11: 3 / 0, 12: 1 / 0 |
| 2013–17 | 40,400 (0) | 57,383 | 0 | 0 | 0 | 0 | 0% |  |  |  |
| 2015–19 | 40,400 (0) | 55,616 | 3 | 6 | 3 | 2,308 | 6% | 30.0% (24.9%) | 608 | 19: 3 / 0 |
| 2017–21 | 40,400 (0) | 88,758 | 38 | 167 | 38 | 21,024 | 73% | 70.2% (44.0%) | 34,625 | 19: 3 / 0, 20: 35 / 0 |
| 2019–23 | 41,435 (1,035) | 78,388 | 52 | 221 | 38 | 14,000 | 80% | 59.0% (29.3%) | 25,712 | 19: 3 / 0, 20: 35 / 645, 22: 11 / 0, 23: 3 / 389 |
| 2021–25 | 40,400 (0) | 62,737 | 19 | 65 | 14 | 4,847 | 22% | 25.3% (21.9%) | 3,550 | 22: 11 / 0, 23: 3 / 0, 25: 5 / 0 |
| 2023–27 | 33,200 (0) | 46,459 | 10 | 19 | 5 | 2,456 | 19% | 54.8% (18.7%) | 5,378 | 23: 5 / 0, 25: 5 / 0 |

