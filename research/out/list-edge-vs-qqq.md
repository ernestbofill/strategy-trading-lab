# How solid is the list's edge over QQQ?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-07 (21.9 years): 3,000 + 500 a month and 500 on each Nasdaq bear buy, the leaders drawn every January, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in QQQ (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | QQQ | Excess |
|---|---|---|---|
| 2005 | +17.2% | +4.9% | +12.3% |
| 2006 | +19.9% | +5.0% | +14.9% |
| 2007 | +21.1% | +16.9% | +4.2% |
| 2008 | -41.2% | -38.2% | -3.0% |
| 2009 | +41.8% | +50.4% | -8.6% |
| 2010 | +25.1% | +20.3% | +4.8% |
| 2011 | -4.9% | +3.8% | -8.7% |
| 2012 | +19.1% | +19.6% | -0.5% |
| 2013 | +30.7% | +31.4% | -0.7% |
| 2014 | +12.4% | +19.8% | -7.4% |
| 2015 | +6.0% | +7.4% | -1.5% |
| 2016 | +18.9% | +10.4% | +8.5% |
| 2017 | +37.6% | +33.8% | +3.8% |
| 2018 | +2.1% | -1.5% | +3.6% |
| 2019 | +37.7% | +40.7% | -3.0% |
| 2020 | +40.6% | +43.9% | -3.4% |
| 2021 | +34.2% | +30.5% | +3.7% |
| 2022 | -32.2% | -33.7% | +1.5% |
| 2023 | +40.7% | +53.3% | -12.6% |
| 2024 | +45.5% | +27.5% | +18.0% |
| 2025 | +33.7% | +20.8% | +12.9% |
| 2026 | +8.0% | +7.1% | +0.9% |

## The edge

| Measure | Value |
|---|---|
| Put in | 142,000 |
| Account at the end: list / QQQ | 1,527,870 / 1,275,706 |
| Profit: list / QQQ | 1,385,870 / 1,133,706 |
| IRR: list / QQQ | 18.14% / 16.87% |
| Time-weighted a year: list / QQQ | 16.26% / 14.50% |
| Years the list beats QQQ | 12 of 22 |
| Mean excess a year (arithmetic) | +1.81% |
| Median excess a year | +1.17% |
| Standard deviation of the yearly excess | 8.00% |
| Standard error of the mean / t-statistic | 1.71% / 1.06 |
| Bootstrap: chance the mean excess > 0 | 86.4% |
| Bootstrap 90% range of the mean excess | -0.90% to +4.56% |
| Beta to QQQ (monthly) | 1.02 |
| Alpha a year (monthly regression) | +1.54% |
| Tracking error a year | 6.20% |
| Largest fall: list / QQQ | -55.6% / -50.4% |
| Worst year: list / QQQ | -41.2% / -38.2% |
| Trades / costs paid | 4,596 / 5,819 |
| IRR with no costs | 18.22% (costs take 0.08 points) |
| Profit with no costs | 1,402,770 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). QQQ is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | QQQ |
|---|---|---|
| Tax paid during the 22 years | 112,239 | 0 |
| Tax due on the gains sold so far, not yet paid | 5,087 | 0 |
| Account, held, less that tax | 1,522,782 | 1,275,706 |
| IRR, held | 17.26% (untaxed 18.14%) | 16.87% |
| Gains still held at the end | 848,804 | 1,133,706 |
| Tax if sold at the end | 243,960 | 321,992 |
| Account after selling and tax | 1,283,909 | 953,714 |
| Profit after all tax (less the tax paid on the way) | 1,029,671 | 811,714 |
| IRR after all tax | 15.93% | 14.82% |

Tax by year (list; the last is the sale of everything): 2007: 43, 2008: 19, 2011: 60, 2012: 49, 2013: 599, 2014: 1,175, 2015: 1,250, 2016: 597, 2017: 2,026, 2018: 1,422, 2019: 1,288, 2020: 2,969, 2021: 7,770, 2022: 7,390, 2023: 18,514, 2024: 10,598, 2025: 56,470, 2026: 243,960.
