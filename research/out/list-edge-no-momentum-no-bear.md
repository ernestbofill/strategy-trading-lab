# How solid is the list's edge over SPY?

From `research/list_edge.py`: the chosen setting as one account from 2005-01-01 to 2026-12-06 (21.9 years): 3,000 + 500 a month and 0 on each Nasdaq bear buy, the leaders drawn every January without Momentum, a stock off two draws in a row sold, trades of at least 200 in turn at 1 + 0.05%. Against the same deposits in SPY (no cost). Returns time-weighted (deposits taken out), month-start values; full calendar years only.

## Each year

| Year | List | SPY | Excess |
|---|---|---|---|
| 2005 | +18.2% | +7.2% | +11.0% |
| 2006 | +8.7% | +13.6% | -5.0% |
| 2007 | +25.0% | +4.4% | +20.6% |
| 2008 | -38.0% | -34.3% | -3.7% |
| 2009 | +42.2% | +24.7% | +17.5% |
| 2010 | +25.1% | +14.3% | +10.8% |
| 2011 | -4.1% | +2.5% | -6.6% |
| 2012 | +20.3% | +17.1% | +3.2% |
| 2013 | +29.7% | +27.8% | +1.9% |
| 2014 | +13.0% | +14.5% | -1.5% |
| 2015 | +6.9% | -0.1% | +7.0% |
| 2016 | +20.2% | +14.5% | +5.7% |
| 2017 | +40.0% | +21.6% | +18.4% |
| 2018 | +3.1% | -5.1% | +8.3% |
| 2019 | +38.9% | +32.3% | +6.6% |
| 2020 | +42.3% | +15.6% | +26.7% |
| 2021 | +34.3% | +31.3% | +3.1% |
| 2022 | -32.7% | -19.0% | -13.8% |
| 2023 | +42.2% | +26.0% | +16.2% |
| 2024 | +46.2% | +25.3% | +21.0% |
| 2025 | +36.6% | +18.2% | +18.3% |
| 2026 | +11.1% | +7.4% | +3.7% |

## The edge

| Measure | Value |
|---|---|
| Put in | 134,500 |
| Account at the end: list / SPY | 1,655,740 / 656,240 |
| Profit: list / SPY | 1,521,240 / 521,740 |
| IRR: list / SPY | 19.00% / 12.46% |
| Time-weighted a year: list / SPY | 17.00% / 10.53% |
| Years the list beats SPY | 17 of 22 |
| Mean excess a year (arithmetic) | +7.69% |
| Median excess a year | +6.78% |
| Standard deviation of the yearly excess | 10.35% |
| Standard error of the mean / t-statistic | 2.21% / 3.49 |
| Bootstrap: chance the mean excess > 0 | 100.0% |
| Bootstrap 90% range of the mean excess | +4.17% to +11.29% |
| Beta to SPY (monthly) | 1.17 |
| Alpha a year (monthly regression) | +4.60% |
| Tracking error a year | 8.77% |
| Largest fall: list / SPY | -52.6% / -52.9% |
| Worst year: list / SPY | -38.0% / -34.3% |
| Trades / costs paid | 3,375 / 4,486 |
| IRR with no costs | 19.03% (costs take 0.03 points) |
| Profit with no costs | 1,528,553 |

## With Spanish tax on the gains sold

Each year's gains less losses from the stocks sold, after losses carried from the 4 years before, taxed at Spain's savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; 2025–2026, taken for every year) and paid in full on 1 July of the next year from outside money (the deposits stay invested; the tax counts as money put in that earns nothing). SPY is never sold, so it pays nothing until the end. *Sold at the end*: everything sold on the last day, all gains still held taxed in that one year. Dividends left out for both (the prices include them untaxed). Euros and dollars taken as equal.

| Measure | List | SPY |
|---|---|---|
| Tax paid during the 22 years | 119,348 | 0 |
| Tax due on the gains sold so far, not yet paid | 3,088 | 0 |
| Account, held, less that tax | 1,652,651 | 656,240 |
| IRR, held | 18.18% (untaxed 19.00%) | 12.46% |
| Gains still held at the end | 968,975 | 521,740 |
| Tax if sold at the end | 277,156 | 138,402 |
| Account after selling and tax | 1,378,584 | 517,838 |
| Profit after all tax (less the tax paid on the way) | 1,124,736 | 383,338 |
| IRR after all tax | 16.77% | 10.74% |

Tax by year (list; the last is the sale of everything): 2007: 9, 2008: 0, 2011: 102, 2013: 249, 2014: 1,069, 2015: 837, 2016: 591, 2017: 2,126, 2018: 1,002, 2019: 1,122, 2020: 2,751, 2021: 8,080, 2022: 6,217, 2023: 20,945, 2024: 10,440, 2025: 63,809, 2026: 277,156.
