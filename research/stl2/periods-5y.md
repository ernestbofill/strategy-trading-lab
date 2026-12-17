# STL2 in 5-year periods every 2 years

Made by `research/stl2/periods.py` (Yahoo prices to 2026-12-17, the committed dataset). Each period is a fresh account from 1 January: 5,000, then 600 a month. The rules are in the script's docstring. In USD, before tax unless noted. *SPY* is every deposit of that run (extra ones too) bought into SPY that day.

## Each period

| Period | Run 1: IRR (SPY) | Run 1: extra deposits | Run 1: largest fall (SPY) | Run 2: IRR (SPY) | Run 2: sold from Trend / extra | Trend alone: IRR (SPY) | Run 1 after tax, sold (SPY sold) |
|---|---|---|---|---|---|---|---|
| 2011–15 | 10.5% (12.2%) | 0 | -15.0% (-18.6%) | 10.5% (12.2%) | 0 / 0 | 9.8% (12.2%) | 8.7% (10.0%) |
| 2013–17 | 12.7% (14.3%) | 0 | -11.3% (-13.0%) | 12.7% (14.3%) | 0 / 0 | 12.7% (14.3%) | 10.4% (11.8%) |
| 2015–19 | 11.6% (13.5%) | 0 | -10.7% (-19.3%) | 11.6% (13.5%) | 0 / 0 | 11.3% (13.5%) | 9.5% (11.1%) |
| 2017–21 | 33.7% (22.5%) | 10,345 | -26.7% (-33.7%) | 33.7% (22.5%) | 0 / 10,345 | 16.2% (20.2%) | 28.3% (18.7%) |
| 2019–23 | 25.7% (14.2%) | 4,952 | -26.3% (-33.7%) | 25.7% (14.2%) | 399 / 4,553 | 10.9% (13.4%) | 21.3% (11.7%) |
| 2021–25 | 16.2% (16.2%) | 0 | -18.3% (-24.5%) | 16.2% (16.2%) | 0 / 0 | 15.3% (16.2%) | 13.4% (13.4%) |
| 2023–27 (to 2026-12-17) | 17.2% (15.2%) | 0 | -13.2% (-18.8%) | 17.2% (15.2%) | 0 / 0 | 10.4% (15.2%) | 14.2% (12.5%) |

Runs: 1 = 3% (300-1,000), extra deposit when short; 2 = 3% (300-1,000), Trend sold first, then an extra deposit.

## Over the periods

Each period weighs the same.

| Run | Mean IRR | Median IRR | Mean vs SPY (same deposits) | Periods ahead of SPY | Worst period | Worst fall |
|---|---|---|---|---|---|---|
| 3% (300-1,000), extra deposit when short | 18.2% | 16.2% | +2.8 pts | 4 of 7 | 10.5% | -26.7% |
| 3% (300-1,000), Trend sold first, then an extra deposit | 18.2% | 16.2% | +2.8 pts | 4 of 7 | 10.5% | -26.7% |
| Trend alone | 12.4% | 11.3% | -2.7 pts | 0 of 7 | 9.8% | -19.5% |
| 3% (300-1,000), extra deposit, after tax sold | 15.1% | 13.4% | +2.4 pts | 4 of 7 | 8.7% | -26.7% |

## Comeback in run 1

Buys and extra deposits by year of the period (buys / extra).

| Period | Put in (extra) | Value | Buys | Signals | Peak lots | Peak in Comeback | Peak share (cost) | Comeback IRR (SPY same days) | Comeback profit | By year |
|---|---|---|---|---|---|---|---|---|---|---|
| 2011–15 | 40,400 (0) | 54,132 | 4 | 12 | 4 | 1,309 | 11% | 45.4% (21.6%) | 1,540 | 11: 3 / 0, 12: 1 / 0 |
| 2013–17 | 40,400 (0) | 57,383 | 0 | 0 | 0 | 0 | 0% |  |  |  |
| 2015–19 | 40,400 (0) | 55,714 | 3 | 6 | 3 | 3,000 | 8% | 30.8% (24.9%) | 811 | 19: 3 / 0 |
| 2017–21 | 50,745 (10,345) | 117,914 | 38 | 167 | 38 | 32,690 | 84% | 70.7% (43.9%) | 54,126 | 19: 3 / 0, 20: 35 / 10,345 |
| 2019–23 | 45,352 (4,952) | 92,649 | 52 | 221 | 38 | 15,305 | 84% | 62.7% (30.2%) | 33,922 | 19: 3 / 0, 20: 35 / 4,553, 22: 11 / 0, 23: 3 / 399 |
| 2021–25 | 40,400 (0) | 63,249 | 19 | 65 | 14 | 7,230 | 32% | 25.6% (21.6%) | 5,132 | 22: 11 / 0, 23: 3 / 0, 25: 5 / 0 |
| 2023–27 | 33,200 (0) | 48,445 | 10 | 19 | 5 | 3,684 | 19% | 59.1% (18.0%) | 7,444 | 23: 5 / 0, 25: 5 / 0 |

