# STL2 in 4-year periods every 2 years

Made by `research/stl2/periods.py` (Yahoo prices to 2026-12-17, the committed dataset). Each period is a fresh account from 1 January: 5,000, then 600 a month. The rules are in the script's docstring. In USD, before tax unless noted. *SPY* is every deposit of that run (extra ones too) bought into SPY that day.

## Each period

| Period | Run 1: IRR (SPY) | Run 1: extra deposits | Run 1: largest fall (SPY) | Run 2: IRR (SPY) | Run 2: sold from Trend / extra | Trend alone: IRR (SPY) | Run 1 after tax, sold (SPY sold) |
|---|---|---|---|---|---|---|---|
| 2007–10 | 45.3% (19.4%) | 63,526 | -55.1% (-55.2%) | 45.3% (19.4%) | 0 / 63,526 | 10.6% (4.8%) | 37.2% (15.7%) |
| 2009–12 | 32.7% (18.6%) | 51,355 | -34.7% (-27.1%) | 32.7% (18.6%) | 0 / 51,355 | 10.7% (13.4%) | 26.5% (15.2%) |
| 2011–14 | 15.2% (17.3%) | 0 | -14.7% (-18.6%) | 15.2% (17.3%) | 0 / 0 | 14.3% (17.3%) | 12.5% (14.2%) |
| 2013–16 | 7.4% (11.3%) | 0 | -11.3% (-13.0%) | 7.4% (11.3%) | 0 / 0 | 7.4% (11.3%) | 6.1% (9.2%) |
| 2015–18 | 7.3% (6.6%) | 0 | -10.7% (-19.3%) | 7.3% (6.6%) | 0 / 0 | 7.3% (6.6%) | 6.0% (5.4%) |
| 2017–20 | 27.6% (16.8%) | 0 | -24.0% (-33.7%) | 27.6% (16.8%) | 0 / 0 | 13.8% (16.8%) | 22.8% (13.8%) |
| 2019–22 | 21.9% (8.3%) | 645 | -25.0% (-33.7%) | 21.9% (8.3%) | 0 / 645 | 4.8% (8.2%) | 18.1% (6.8%) |
| 2021–24 | 13.8% (15.4%) | 0 | -17.8% (-24.5%) | 13.8% (15.4%) | 0 / 0 | 13.2% (15.4%) | 11.4% (12.6%) |
| 2023–26 (to 2026-12-17) | 15.2% (15.2%) | 0 | -13.2% (-18.8%) | 15.2% (15.2%) | 0 / 0 | 10.4% (15.2%) | 12.6% (12.5%) |

Runs: 1 = 2% (300-1,000), extra deposit when short; 2 = 2% (300-1,000), Trend sold first, then an extra deposit.

## Over the periods

Each period weighs the same.

| Run | Mean IRR | Median IRR | Mean vs SPY (same deposits) | Periods ahead of SPY | Worst period | Worst fall |
|---|---|---|---|---|---|---|
| 2% (300-1,000), extra deposit when short | 20.7% | 15.2% | +6.4 pts | 5 of 9 | 7.3% | -55.1% |
| 2% (300-1,000), Trend sold first, then an extra deposit | 20.7% | 15.2% | +6.4 pts | 5 of 9 | 7.3% | -55.1% |
| Trend alone | 10.3% | 10.6% | -1.8 pts | 2 of 9 | 4.8% | -19.5% |
| 2% (300-1,000), extra deposit, after tax sold | 17.0% | 12.6% | +5.3 pts | 6 of 9 | 6.0% | -55.1% |

## Comeback in run 1

Buys and extra deposits by year of the period (buys / extra).

| Period | Put in (extra) | Value | Buys | Signals | Peak lots | Peak in Comeback | Peak share (cost) | Comeback IRR (SPY same days) | Comeback profit | By year |
|---|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 96,726 (63,526) | 218,178 | 129 | 726 | 129 | 82,240 | 96% | 56.6% (23.8%) | 115,753 | 08: 82 / 20,597, 09: 46 / 42,930, 10: 1 / 0 |
| 2009–12 | 84,555 (51,355) | 220,091 | 120 | 464 | 116 | 57,558 | 98% | 72.2% (31.8%) | 115,030 | 09: 115 / 51,355, 10: 1 / 0, 11: 3 / 0, 12: 1 / 0 |
| 2011–14 | 33,200 (0) | 46,658 | 4 | 12 | 4 | 1,200 | 10% | 42.3% (21.5%) | 1,299 | 11: 3 / 0, 12: 1 / 0 |
| 2013–16 | 33,200 (0) | 39,276 | 0 | 0 | 0 | 0 | 0% |  |  |  |
| 2015–18 | 33,200 (0) | 39,178 | 0 | 0 | 0 | 0 | 0% |  |  |  |
| 2017–20 | 33,200 (0) | 60,835 | 38 | 167 | 38 | 21,024 | 73% | 114.0% (62.6%) | 19,732 | 19: 3 / 0, 20: 35 / 0 |
| 2019–22 | 33,845 (645) | 55,040 | 49 | 213 | 38 | 11,400 | 80% | 62.9% (30.0%) | 21,742 | 19: 3 / 0, 20: 35 / 645, 22: 11 / 0 |
| 2021–24 | 33,200 (0) | 45,324 | 14 | 54 | 14 | 4,847 | 22% | 25.3% (21.0%) | 2,718 | 22: 11 / 0, 23: 3 / 0 |
| 2023–26 | 33,200 (0) | 46,459 | 10 | 19 | 5 | 2,456 | 19% | 54.8% (18.7%) | 5,378 | 23: 5 / 0, 25: 5 / 0 |

