# How solid is the list's edge over QQQ?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-07 (21.9 years): 3,000 + 500 a month and 0 on each Nasdaq bear buy, the leaders drawn every January without Momentum, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in QQQ (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | QQQ | Excess |
|---|---|---|---|
| 2005 | +18.2% | +4.9% | +13.2% |
| 2006 | +8.7% | +5.0% | +3.7% |
| 2007 | +25.0% | +16.9% | +8.0% |
| 2008 | -38.0% | -38.2% | +0.2% |
| 2009 | +42.2% | +50.4% | -8.2% |
| 2010 | +25.1% | +20.3% | +4.8% |
| 2011 | -4.1% | +3.8% | -8.0% |
| 2012 | +20.3% | +19.6% | +0.8% |
| 2013 | +29.7% | +31.4% | -1.7% |
| 2014 | +13.0% | +19.8% | -6.8% |
| 2015 | +6.9% | +7.4% | -0.6% |
| 2016 | +20.2% | +10.4% | +9.8% |
| 2017 | +40.0% | +33.8% | +6.2% |
| 2018 | +3.1% | -1.5% | +4.6% |
| 2019 | +38.9% | +40.7% | -1.8% |
| 2020 | +42.3% | +43.9% | -1.6% |
| 2021 | +34.3% | +30.5% | +3.8% |
| 2022 | -32.7% | -33.7% | +0.9% |
| 2023 | +42.2% | +53.3% | -11.1% |
| 2024 | +46.2% | +27.5% | +18.8% |
| 2025 | +36.6% | +20.8% | +15.8% |
| 2026 | +11.1% | +7.1% | +4.0% |

## The edge

| Measure | Value |
|---|---|
| Put in | 134,500 |
| Account at the end: list / QQQ | 1,655,740 / 1,177,632 |
| Profit: list / QQQ | 1,521,240 / 1,043,132 |
| IRR: list / QQQ | 19.00% / 16.62% |
| Time-weighted a year: list / QQQ | 17.00% / 14.50% |
| Years the list beats QQQ | 14 of 22 |
| Mean excess a year (arithmetic) | +2.49% |
| Median excess a year | +2.31% |
| Standard deviation of the yearly excess | 7.68% |
| Standard error of the mean / t-statistic | 1.64% / 1.52 |
| Bootstrap: chance the mean excess > 0 | 94.2% |
| Bootstrap 90% range of the mean excess | -0.11% to +5.13% |
| Beta to QQQ (monthly) | 1.02 |
| Alpha a year (monthly regression) | +2.12% |
| Tracking error a year | 5.92% |
| Largest fall: list / QQQ | -52.6% / -50.4% |
| Worst year: list / QQQ | -38.0% / -38.2% |
| Trades / costs paid | 3,375 / 4,486 |
| IRR with no costs | 19.03% (costs take 0.03 points) |
| Profit with no costs | 1,528,553 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). QQQ is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | QQQ |
|---|---|---|
| Tax paid during the 22 years | 119,348 | 0 |
| Tax due on the gains sold so far, not yet paid | 3,088 | 0 |
| Account, held, less that tax | 1,652,651 | 1,177,632 |
| IRR, held | 18.17% (untaxed 19.00%) | 16.62% |
| Gains still held at the end | 968,975 | 1,043,132 |
| Tax if sold at the end | 277,156 | 294,820 |
| Account after selling and tax | 1,378,584 | 882,812 |
| Profit after all tax (less the tax paid on the way) | 1,124,736 | 748,312 |
| IRR after all tax | 16.77% | 14.58% |

Tax by year (list; the last is the sale of everything): 2007: 9, 2008: 0, 2011: 102, 2013: 249, 2014: 1,069, 2015: 837, 2016: 591, 2017: 2,126, 2018: 1,002, 2019: 1,122, 2020: 2,751, 2021: 8,080, 2022: 6,217, 2023: 20,945, 2024: 10,440, 2025: 63,809, 2026: 277,156.
