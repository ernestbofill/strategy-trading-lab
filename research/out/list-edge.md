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

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). SPY is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | SPY |
|---|---|---|
| Tax paid during the 22 years | 112,239 | 0 |
| Tax due on the gains sold so far, not yet paid | 5,087 | 0 |
| Account, held, less that tax | 1,522,782 | 696,135 |
| IRR, held | 17.26% (untaxed 18.15%) | 12.56% |
| Gains still held at the end | 848,804 | 554,135 |
| Tax if sold at the end | 243,960 | 148,121 |
| Account after selling and tax | 1,283,909 | 548,015 |
| Profit after all tax (less the tax paid on the way) | 1,029,671 | 406,015 |
| IRR after all tax | 15.93% | 10.81% |

Tax by year (list; the last is the sale of everything): 2007: 43, 2008: 19, 2011: 60, 2012: 49, 2013: 599, 2014: 1,175, 2015: 1,250, 2016: 597, 2017: 2,026, 2018: 1,422, 2019: 1,288, 2020: 2,969, 2021: 7,770, 2022: 7,390, 2023: 18,514, 2024: 10,598, 2025: 56,470, 2026: 243,960.
