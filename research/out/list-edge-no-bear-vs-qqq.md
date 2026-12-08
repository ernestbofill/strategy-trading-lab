# How solid is the list's edge over QQQ?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-07 (21.9 years): 3,000 + 500 a month and 0 on each Nasdaq bear buy, the leaders drawn every January, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in QQQ (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | QQQ | Excess |
|---|---|---|---|
| 2005 | +17.2% | +4.9% | +12.3% |
| 2006 | +19.9% | +5.0% | +14.9% |
| 2007 | +21.1% | +16.9% | +4.2% |
| 2008 | -41.0% | -38.2% | -2.8% |
| 2009 | +45.4% | +50.4% | -5.1% |
| 2010 | +25.1% | +20.3% | +4.9% |
| 2011 | -4.9% | +3.8% | -8.7% |
| 2012 | +20.1% | +19.6% | +0.5% |
| 2013 | +29.6% | +31.4% | -1.8% |
| 2014 | +13.3% | +19.8% | -6.4% |
| 2015 | +4.7% | +7.4% | -2.8% |
| 2016 | +18.3% | +10.4% | +7.9% |
| 2017 | +37.1% | +33.8% | +3.3% |
| 2018 | +1.2% | -1.5% | +2.7% |
| 2019 | +38.0% | +40.7% | -2.7% |
| 2020 | +39.7% | +43.9% | -4.2% |
| 2021 | +34.8% | +30.5% | +4.3% |
| 2022 | -31.7% | -33.7% | +2.0% |
| 2023 | +41.2% | +53.3% | -12.1% |
| 2024 | +45.9% | +27.5% | +18.4% |
| 2025 | +33.7% | +20.8% | +12.9% |
| 2026 | +7.9% | +7.1% | +0.8% |

## The edge

| Measure | Value |
|---|---|
| Put in | 134,500 |
| Account at the end: list / QQQ | 1,449,133 / 1,177,632 |
| Profit: list / QQQ | 1,314,633 / 1,043,132 |
| IRR: list / QQQ | 18.07% / 16.62% |
| Time-weighted a year: list / QQQ | 16.37% / 14.50% |
| Years the list beats QQQ | 13 of 22 |
| Mean excess a year (arithmetic) | +1.94% |
| Median excess a year | +1.40% |
| Standard deviation of the yearly excess | 7.79% |
| Standard error of the mean / t-statistic | 1.66% / 1.17 |
| Bootstrap: chance the mean excess > 0 | 88.9% |
| Bootstrap 90% range of the mean excess | -0.70% to +4.62% |
| Beta to QQQ (monthly) | 1.02 |
| Alpha a year (monthly regression) | +1.63% |
| Tracking error a year | 6.12% |
| Largest fall: list / QQQ | -55.3% / -50.4% |
| Worst year: list / QQQ | -41.0% / -38.2% |
| Trades / costs paid | 4,420 / 5,580 |
| IRR with no costs | 18.21% (costs take 0.14 points) |
| Profit with no costs | 1,343,650 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). QQQ is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | QQQ |
|---|---|---|
| Tax paid during the 22 years | 104,730 | 0 |
| Tax due on the gains sold so far, not yet paid | 4,842 | 0 |
| Account, held, less that tax | 1,444,291 | 1,177,632 |
| IRR, held | 17.19% (untaxed 18.07%) | 16.62% |
| Gains still held at the end | 810,130 | 1,043,132 |
| Tax if sold at the end | 232,008 | 294,820 |
| Account after selling and tax | 1,217,125 | 882,812 |
| Profit after all tax (less the tax paid on the way) | 977,895 | 748,312 |
| IRR after all tax | 15.86% | 14.58% |

Tax by year (list; the last is the sale of everything): 2007: 43, 2008: 19, 2011: 11, 2012: 49, 2013: 697, 2014: 1,147, 2015: 1,394, 2016: 641, 2017: 2,027, 2018: 1,500, 2019: 906, 2020: 2,777, 2021: 8,288, 2022: 6,986, 2023: 15,779, 2024: 9,065, 2025: 53,402, 2026: 232,008.
