# How solid is the list's edge over SPY?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-06 (21.9 years): 3,000 + 500 a month and 500 on each Nasdaq bear buy, the 45 leaders drawn every January, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in SPY (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | SPY | Excess |
|---|---|---|---|
| 2005 | +17.2% | +7.2% | +10.0% |
| 2006 | +19.9% | +13.6% | +6.3% |
| 2007 | +21.1% | +4.4% | +16.7% |
| 2008 | -41.2% | -34.3% | -6.9% |
| 2009 | +41.8% | +24.7% | +17.1% |
| 2010 | +25.1% | +14.3% | +10.8% |
| 2011 | -4.9% | +2.5% | -7.4% |
| 2012 | +19.1% | +17.1% | +2.0% |
| 2013 | +30.7% | +27.8% | +3.0% |
| 2014 | +12.4% | +14.5% | -2.1% |
| 2015 | +6.0% | -0.1% | +6.1% |
| 2016 | +18.9% | +14.5% | +4.5% |
| 2017 | +37.6% | +21.6% | +16.0% |
| 2018 | +2.1% | -5.1% | +7.3% |
| 2019 | +37.7% | +32.3% | +5.4% |
| 2020 | +40.6% | +15.6% | +24.9% |
| 2021 | +34.2% | +31.3% | +2.9% |
| 2022 | -32.2% | -19.0% | -13.2% |
| 2023 | +40.7% | +26.0% | +14.7% |
| 2024 | +45.5% | +25.3% | +20.2% |
| 2025 | +33.7% | +18.2% | +15.5% |
| 2026 | +8.0% | +7.4% | +0.5% |

## The edge

| Measure | Value |
|---|---|
| Put in | 142,000 |
| Account at the end: list / SPY | 1,527,870 / 696,135 |
| Profit: list / SPY | 1,385,870 / 554,135 |
| IRR: list / SPY | 18.15% / 12.56% |
| Time-weighted a year: list / SPY | 16.26% / 10.53% |
| Years the list beats SPY | 18 of 22 |
| Mean excess a year (arithmetic) | +7.01% |
| Median excess a year | +6.17% |
| Standard deviation of the yearly excess | 9.58% |
| Standard error of the mean / t-statistic | 2.04% / 3.43 |
| Bootstrap: chance the mean excess > 0 | 100.0% |
| Bootstrap 90% range of the mean excess | +3.73% to +10.33% |
| Beta to SPY (monthly) | 1.18 |
| Alpha a year (monthly regression) | +3.87% |
| Tracking error a year | 8.54% |
| Largest fall: list / SPY | -55.6% / -52.9% |
| Worst year: list / SPY | -41.2% / -34.3% |
| Trades / costs paid | 4,596 / 5,819 |
| IRR with no costs | 18.22% (costs take 0.08 points) |
| Profit with no costs | 1,402,770 |
