# How solid is the list's edge over SPY?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-06 (21.9 years): 3,000 + 500 a month and 500 on each Nasdaq bear buy, the leaders drawn every January without Momentum, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in SPY (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | SPY | Excess |
|---|---|---|---|
| 2005 | +18.2% | +7.2% | +11.0% |
| 2006 | +8.7% | +13.6% | -5.0% |
| 2007 | +25.0% | +4.4% | +20.6% |
| 2008 | -38.1% | -34.3% | -3.8% |
| 2009 | +44.1% | +24.7% | +19.4% |
| 2010 | +23.2% | +14.3% | +8.9% |
| 2011 | -4.0% | +2.5% | -6.4% |
| 2012 | +19.8% | +17.1% | +2.7% |
| 2013 | +29.0% | +27.8% | +1.2% |
| 2014 | +12.8% | +14.5% | -1.7% |
| 2015 | +6.4% | -0.1% | +6.5% |
| 2016 | +20.3% | +14.5% | +5.8% |
| 2017 | +39.8% | +21.6% | +18.1% |
| 2018 | +3.1% | -5.1% | +8.2% |
| 2019 | +38.9% | +32.3% | +6.6% |
| 2020 | +42.1% | +15.6% | +26.4% |
| 2021 | +34.2% | +31.3% | +3.0% |
| 2022 | -32.4% | -19.0% | -13.4% |
| 2023 | +41.6% | +26.0% | +15.6% |
| 2024 | +45.6% | +25.3% | +20.3% |
| 2025 | +36.8% | +18.2% | +18.6% |
| 2026 | +11.5% | +7.4% | +4.1% |

## The edge

| Measure | Value |
|---|---|
| Put in | 142,000 |
| Account at the end: list / SPY | 1,731,462 / 696,135 |
| Profit: list / SPY | 1,589,462 / 554,135 |
| IRR: list / SPY | 19.02% / 12.56% |
| Time-weighted a year: list / SPY | 16.89% / 10.53% |
| Years the list beats SPY | 17 of 22 |
| Mean excess a year (arithmetic) | +7.58% |
| Median excess a year | +6.56% |
| Standard deviation of the yearly excess | 10.35% |
| Standard error of the mean / t-statistic | 2.21% / 3.44 |
| Bootstrap: chance the mean excess > 0 | 100.0% |
| Bootstrap 90% range of the mean excess | +4.06% to +11.17% |
| Beta to SPY (monthly) | 1.18 |
| Alpha a year (monthly regression) | +4.46% |
| Tracking error a year | 8.73% |
| Largest fall: list / SPY | -52.8% / -52.9% |
| Worst year: list / SPY | -38.1% / -34.3% |
| Trades / costs paid | 3,496 / 4,664 |
| IRR with no costs | 19.08% (costs take 0.06 points) |
| Profit with no costs | 1,603,807 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). SPY is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | SPY |
|---|---|---|
| Tax paid during the 22 years | 124,684 | 0 |
| Tax due on the gains sold so far, not yet paid | 3,404 | 0 |
| Account, held, less that tax | 1,728,057 | 696,135 |
| IRR, held | 18.18% (untaxed 19.02%) | 12.56% |
| Gains still held at the end | 1,013,007 | 554,135 |
| Tax if sold at the end | 290,817 | 148,121 |
| Account after selling and tax | 1,440,645 | 548,015 |
| Profit after all tax (less the tax paid on the way) | 1,173,961 | 406,015 |
| IRR after all tax | 16.77% | 10.81% |

Tax by year (list; the last is the sale of everything): 2007: 9, 2008: 0, 2011: 316, 2013: 350, 2014: 927, 2015: 918, 2016: 664, 2017: 2,127, 2018: 1,392, 2019: 1,211, 2020: 2,813, 2021: 8,970, 2022: 6,684, 2023: 21,220, 2024: 10,607, 2025: 66,475, 2026: 290,817.
