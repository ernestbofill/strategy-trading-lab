# How solid is the list's edge over SPY?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-06 (21.9 years): 3,000 + 500 a month and 0 on each Nasdaq bear buy, the leaders drawn every January, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in SPY (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | SPY | Excess |
|---|---|---|---|
| 2005 | +17.2% | +7.2% | +10.0% |
| 2006 | +19.9% | +13.6% | +6.3% |
| 2007 | +21.1% | +4.4% | +16.7% |
| 2008 | -41.0% | -34.3% | -6.7% |
| 2009 | +45.4% | +24.7% | +20.6% |
| 2010 | +25.1% | +14.3% | +10.8% |
| 2011 | -4.9% | +2.5% | -7.3% |
| 2012 | +20.1% | +17.1% | +3.0% |
| 2013 | +29.6% | +27.8% | +1.8% |
| 2014 | +13.3% | +14.5% | -1.2% |
| 2015 | +4.7% | -0.1% | +4.8% |
| 2016 | +18.3% | +14.5% | +3.9% |
| 2017 | +37.1% | +21.6% | +15.4% |
| 2018 | +1.2% | -5.1% | +6.4% |
| 2019 | +38.0% | +32.3% | +5.7% |
| 2020 | +39.7% | +15.6% | +24.1% |
| 2021 | +34.8% | +31.3% | +3.5% |
| 2022 | -31.7% | -19.0% | -12.7% |
| 2023 | +41.2% | +26.0% | +15.2% |
| 2024 | +45.9% | +25.3% | +20.6% |
| 2025 | +33.7% | +18.2% | +15.5% |
| 2026 | +7.9% | +7.4% | +0.5% |

## The edge

| Measure | Value |
|---|---|
| Put in | 134,500 |
| Account at the end: list / SPY | 1,449,133 / 656,240 |
| Profit: list / SPY | 1,314,633 / 521,740 |
| IRR: list / SPY | 18.07% / 12.46% |
| Time-weighted a year: list / SPY | 16.38% / 10.53% |
| Years the list beats SPY | 18 of 22 |
| Mean excess a year (arithmetic) | +7.14% |
| Median excess a year | +5.99% |
| Standard deviation of the yearly excess | 9.64% |
| Standard error of the mean / t-statistic | 2.06% / 3.47 |
| Bootstrap: chance the mean excess > 0 | 100.0% |
| Bootstrap 90% range of the mean excess | +3.86% to +10.52% |
| Beta to SPY (monthly) | 1.18 |
| Alpha a year (monthly regression) | +3.97% |
| Tracking error a year | 8.48% |
| Largest fall: list / SPY | -55.3% / -52.9% |
| Worst year: list / SPY | -41.0% / -34.3% |
| Trades / costs paid | 4,420 / 5,580 |
| IRR with no costs | 18.21% (costs take 0.14 points) |
| Profit with no costs | 1,343,650 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). SPY is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | SPY |
|---|---|---|
| Tax paid during the 22 years | 104,730 | 0 |
| Tax due on the gains sold so far, not yet paid | 4,842 | 0 |
| Account, held, less that tax | 1,444,291 | 656,240 |
| IRR, held | 17.19% (untaxed 18.07%) | 12.46% |
| Gains still held at the end | 810,130 | 521,740 |
| Tax if sold at the end | 232,008 | 138,402 |
| Account after selling and tax | 1,217,125 | 517,838 |
| Profit after all tax (less the tax paid on the way) | 977,895 | 383,338 |
| IRR after all tax | 15.87% | 10.74% |

Tax by year (list; the last is the sale of everything): 2007: 43, 2008: 19, 2011: 11, 2012: 49, 2013: 697, 2014: 1,147, 2015: 1,394, 2016: 641, 2017: 2,027, 2018: 1,500, 2019: 906, 2020: 2,777, 2021: 8,288, 2022: 6,986, 2023: 15,779, 2024: 9,065, 2025: 53,402, 2026: 232,008.
