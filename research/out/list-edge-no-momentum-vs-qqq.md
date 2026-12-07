# How solid is the list's edge over QQQ?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-07 (21.9 years): 3,000 + 500 a month and 500 on each Nasdaq bear buy, the leaders drawn every January without Momentum, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in QQQ (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | QQQ | Excess |
|---|---|---|---|
| 2005 | +18.2% | +4.9% | +13.2% |
| 2006 | +8.7% | +5.0% | +3.7% |
| 2007 | +25.0% | +16.9% | +8.0% |
| 2008 | -38.1% | -38.2% | +0.1% |
| 2009 | +44.1% | +50.4% | -6.3% |
| 2010 | +23.2% | +20.3% | +3.0% |
| 2011 | -4.0% | +3.8% | -7.8% |
| 2012 | +19.8% | +19.6% | +0.2% |
| 2013 | +29.0% | +31.4% | -2.4% |
| 2014 | +12.8% | +19.8% | -7.0% |
| 2015 | +6.4% | +7.4% | -1.1% |
| 2016 | +20.3% | +10.4% | +9.9% |
| 2017 | +39.8% | +33.8% | +6.0% |
| 2018 | +3.1% | -1.5% | +4.5% |
| 2019 | +38.9% | +40.7% | -1.8% |
| 2020 | +42.1% | +43.9% | -1.8% |
| 2021 | +34.2% | +30.5% | +3.7% |
| 2022 | -32.4% | -33.7% | +1.3% |
| 2023 | +41.6% | +53.3% | -11.6% |
| 2024 | +45.6% | +27.5% | +18.1% |
| 2025 | +36.8% | +20.8% | +16.0% |
| 2026 | +11.5% | +7.1% | +4.4% |

## The edge

| Measure | Value |
|---|---|
| Put in | 142,000 |
| Account at the end: list / QQQ | 1,731,462 / 1,275,706 |
| Profit: list / QQQ | 1,589,462 / 1,133,706 |
| IRR: list / QQQ | 19.02% / 16.87% |
| Time-weighted a year: list / QQQ | 16.89% / 14.50% |
| Years the list beats QQQ | 14 of 22 |
| Mean excess a year (arithmetic) | +2.38% |
| Median excess a year | +2.14% |
| Standard deviation of the yearly excess | 7.59% |
| Standard error of the mean / t-statistic | 1.62% / 1.47 |
| Bootstrap: chance the mean excess > 0 | 93.6% |
| Bootstrap 90% range of the mean excess | -0.20% to +4.99% |
| Beta to QQQ (monthly) | 1.02 |
| Alpha a year (monthly regression) | +1.99% |
| Tracking error a year | 5.91% |
| Largest fall: list / QQQ | -52.8% / -50.4% |
| Worst year: list / QQQ | -38.1% / -38.2% |
| Trades / costs paid | 3,496 / 4,664 |
| IRR with no costs | 19.08% (costs take 0.06 points) |
| Profit with no costs | 1,603,807 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). QQQ is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | QQQ |
|---|---|---|
| Tax paid during the 22 years | 124,684 | 0 |
| Tax due on the gains sold so far, not yet paid | 3,404 | 0 |
| Account, held, less that tax | 1,728,057 | 1,275,706 |
| IRR, held | 18.18% (untaxed 19.02%) | 16.87% |
| Gains still held at the end | 1,013,007 | 1,133,706 |
| Tax if sold at the end | 290,817 | 321,992 |
| Account after selling and tax | 1,440,645 | 953,714 |
| Profit after all tax (less the tax paid on the way) | 1,173,961 | 811,714 |
| IRR after all tax | 16.76% | 14.82% |

Tax by year (list; the last is the sale of everything): 2007: 9, 2008: 0, 2011: 316, 2013: 350, 2014: 927, 2015: 918, 2016: 664, 2017: 2,127, 2018: 1,392, 2019: 1,211, 2020: 2,813, 2021: 8,970, 2022: 6,684, 2023: 21,220, 2024: 10,607, 2025: 66,475, 2026: 290,817.
