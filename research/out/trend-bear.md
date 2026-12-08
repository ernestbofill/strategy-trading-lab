# Trend + Bear on QQQ and the DAX, with monthly deposits

From `research/trend_bear.py` (rules: `research/trend-bear.spec.md`). 3,000 at the start and 500 a month, each index in its own currency (QQQ in dollars, the DAX in euros, no conversion). Periods of 5 years from 1999, one every 3 years; the last runs to the last price. Costs 0.15% a buy or sale on QQQ, 0 on the DAX, for both lines. Trades at the close; idle cash earns 3% a year. *Always in*: every deposit bought that day, never sold. *Trend + Bear*: the crash is 25% below the SMA 200. The account is held at the end, not sold. Tax: 20% of the net gains on sales and the interest of each year (losses carried 4 years), paid every July from outside money (counted as money put in); only the tax paid on the way counts, none on the gains still held. IRR: money-weighted, a year. Largest fall and worst year: time-weighted (deposits taken out).

## QQQ (USD)

### Without tax

| Period | Put in | Always in: profit / IRR | Trend + Bear: profit / IRR |
|---|---|---|---|
| 1999–03 | 32,500 | -3,843 / -4.6% | 6,032 / 6.3% |
| 2002–06 | 32,500 | 8,849 / 8.9% | 5,853 / 6.1% |
| 2005–09 | 32,500 | 4,915 / 5.2% | 14,720 / 13.9% |
| 2008–12 | 32,500 | 13,796 / 13.1% | 6,373 / 6.6% |
| 2011–15 | 32,500 | 19,363 / 17.4% | 11,146 / 10.9% |
| 2014–18 | 32,500 | 12,226 / 11.8% | 9,796 / 9.7% |
| 2017–21 | 32,500 | 38,502 / 29.5% | 26,541 / 22.3% |
| 2020–24 | 32,500 | 21,571 / 19.0% | 25,374 / 21.6% |
| 2023–26 (to 2026-12-07) | 26,500 | 13,003 / 19.0% | 8,034 / 12.5% |

Profit, all periods added: Always in 128,381; Trend + Bear 113,869. Periods ahead of always in (IRR): Trend + Bear 3 of 9. Average IRR over the periods: Always in 13.3%; Trend + Bear 12.2%.

### With 20% tax

| Period | Always in: profit after tax / IRR | Trend + Bear: profit after tax / IRR | Trend + Bear: tax paid on the way |
|---|---|---|---|
| 1999–03 | -3,843 / -4.6% | 5,573 / 5.8% | 458 |
| 2002–06 | 8,849 / 8.9% | 4,966 / 5.2% | 887 |
| 2005–09 | 4,915 / 5.2% | 14,720 / 13.9% | 0 |
| 2008–12 | 13,796 / 13.1% | 5,693 / 5.9% | 681 |
| 2011–15 | 19,363 / 17.4% | 11,146 / 10.9% | 0 |
| 2014–18 | 12,226 / 11.8% | 9,589 / 9.5% | 207 |
| 2017–21 | 38,502 / 29.5% | 26,080 / 21.8% | 461 |
| 2020–24 | 21,571 / 19.0% | 24,582 / 20.9% | 792 |
| 2023–26 (to 2026-12-07) | 13,003 / 19.0% | 7,208 / 11.3% | 826 |

Profit after tax, all periods added: Always in 128,381; Trend + Bear 109,557. Periods ahead of always in (IRR after tax): Trend + Bear 3 of 9. Average IRR after tax over the periods: Always in 13.3%; Trend + Bear 11.7%.

### Risk and activity

| Period | Always in: largest fall / worst year | Trend + Bear: largest fall / worst year | Trend + Bear: trades / days invested |
|---|---|---|---|
| 1999–03 | -83.0% / -37.4% (2002) | -69.1% / -35.1% (2001) | 41 / 78% |
| 2002–06 | -51.9% / -39.4% (2002) | -20.3% / -6.8% (2005) | 49 / 75% |
| 2005–09 | -53.4% / -41.7% (2008) | -32.4% / -16.8% (2008) | 51 / 77% |
| 2008–12 | -49.5% / -40.9% (2008) | -25.7% / -15.6% (2008) | 54 / 75% |
| 2011–15 | -16.1% / +1.7% (2011) | -15.2% / -8.1% (2011) | 59 / 88% |
| 2014–18 | -22.8% / -0.1% (2018) | -22.0% / -6.5% (2016) | 58 / 87% |
| 2017–21 | -28.6% / -0.2% (2018) | -27.7% / +7.1% (2018) | 57 / 91% |
| 2020–24 | -35.1% / -32.6% (2022) | -27.7% / -9.3% (2022) | 48 / 78% |
| 2023–26 (to 2026-12-07) | -22.8% / +5.2% (2026) | -14.9% / -1.8% (2026) | 45 / 90% |

## DAX (EUR)

### Without tax

| Period | Put in | Always in: profit / IRR | Trend + Bear: profit / IRR |
|---|---|---|---|
| 1999–03 | 32,500 | -5,010 / -6.1% | 10,188 / 10.1% |
| 2002–06 | 32,500 | 18,352 / 16.7% | 15,588 / 14.6% |
| 2005–09 | 32,500 | 2,674 / 2.9% | 15,932 / 14.8% |
| 2008–12 | 32,500 | 7,650 / 7.8% | 13,222 / 12.7% |
| 2011–15 | 32,500 | 11,089 / 10.9% | 7,950 / 8.1% |
| 2014–18 | 32,500 | -736 / -0.8% | 2,666 / 2.9% |
| 2017–21 | 32,500 | 8,562 / 8.6% | 10,257 / 10.1% |
| 2020–24 | 32,500 | 11,939 / 11.6% | 11,093 / 10.9% |
| 2023–26 (to 2026-12-08) | 26,500 | 9,648 / 14.7% | 7,037 / 11.1% |

Profit, all periods added: Always in 64,169; Trend + Bear 93,933. Periods ahead of always in (IRR): Trend + Bear 5 of 9. Average IRR over the periods: Always in 7.4%; Trend + Bear 10.6%.

### With 20% tax

| Period | Always in: profit after tax / IRR | Trend + Bear: profit after tax / IRR | Trend + Bear: tax paid on the way |
|---|---|---|---|
| 1999–03 | -5,010 / -6.1% | 9,320 / 9.2% | 868 |
| 2002–06 | 18,352 / 16.7% | 15,245 / 14.2% | 343 |
| 2005–09 | 2,674 / 2.9% | 14,634 / 13.7% | 1,299 |
| 2008–12 | 7,650 / 7.8% | 12,023 / 11.6% | 1,198 |
| 2011–15 | 11,089 / 10.9% | 6,764 / 6.9% | 1,186 |
| 2014–18 | -736 / -0.8% | 2,565 / 2.8% | 102 |
| 2017–21 | 8,562 / 8.6% | 9,785 / 9.7% | 472 |
| 2020–24 | 11,939 / 11.6% | 10,373 / 10.2% | 720 |
| 2023–26 (to 2026-12-08) | 9,648 / 14.7% | 7,014 / 11.0% | 23 |

Profit after tax, all periods added: Always in 64,169; Trend + Bear 87,723. Periods ahead of always in (IRR after tax): Trend + Bear 5 of 9. Average IRR after tax over the periods: Always in 7.4%; Trend + Bear 9.9%.

### Risk and activity

| Period | Always in: largest fall / worst year | Trend + Bear: largest fall / worst year | Trend + Bear: trades / days invested |
|---|---|---|---|
| 1999–03 | -72.7% / -43.9% (2002) | -40.8% / -20.6% (2002) | 39 / 70% |
| 2002–06 | -59.7% / -44.0% (2002) | -35.6% / -16.8% (2002) | 56 / 88% |
| 2005–09 | -54.8% / -40.4% (2008) | -26.7% / -4.2% (2008) | 52 / 84% |
| 2008–12 | -53.9% / -39.5% (2008) | -24.9% / -2.9% (2008) | 50 / 81% |
| 2011–15 | -32.6% / -15.6% (2011) | -17.6% / -3.8% (2014) | 55 / 82% |
| 2014–18 | -29.3% / -18.3% (2018) | -15.7% / -9.0% (2018) | 40 / 59% |
| 2017–21 | -38.8% / -18.3% (2018) | -17.3% / -8.8% (2018) | 52 / 77% |
| 2020–24 | -38.8% / -12.3% (2022) | -14.0% / -4.8% (2022) | 54 / 79% |
| 2023–26 (to 2026-12-08) | -16.0% / +5.9% (2026) | -16.0% / -0.0% (2026) | 46 / 92% |

