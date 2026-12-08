# Trend + Bear on QQQ and the DAX, with monthly deposits

From `research/trend_bear.py` (rules: `research/trend-bear.spec.md`). 3,000 at the start and 500 a month, in each index's own currency (QQQ in dollars, the DAX in euros, no conversion). Periods of 5 years from 1999, one every 3 years; the last runs to the last price. Costs 0.15% a buy or sale on QQQ, 0 on the DAX, for every line. Trades at the close; idle cash earns nothing. *Always in*: every deposit bought that day, never sold. *Trend + Bear*: the crash is 25% below the SMA 200; *Variant*: 25% below the highest close of the last 126 trading days. Tax: 20% of each year's net gains on sales (losses carried 4 years), paid every July from outside money (counted as money put in); at the end everything is sold and the gains still held are taxed. IRR: money-weighted, a year. Largest fall and worst year: time-weighted (deposits taken out).

## QQQ (USD)

### Without tax

| Period | Put in | Always in: profit / IRR | Trend + Bear: profit / IRR | Variant: crash from the 126-day high: profit / IRR |
|---|---|---|---|---|
| 1999–03 | 32,500 | -3,886 / -4.7% | 5,220 / 5.5% | -233 / -0.3% |
| 2002–06 | 32,500 | 8,787 / 8.9% | 4,955 / 5.2% | 3,588 / 3.9% |
| 2005–09 | 32,500 | 4,859 / 5.1% | 13,648 / 13.0% | 13,648 / 13.0% |
| 2008–12 | 32,500 | 13,726 / 13.0% | 5,633 / 5.9% | 5,633 / 5.9% |
| 2011–15 | 32,500 | 19,285 / 17.3% | 10,667 / 10.5% | 10,667 / 10.5% |
| 2014–18 | 32,500 | 12,159 / 11.8% | 9,283 / 9.3% | 9,283 / 9.3% |
| 2017–21 | 32,500 | 38,396 / 29.4% | 25,959 / 22.0% | 28,556 / 23.6% |
| 2020–24 | 32,500 | 21,490 / 18.9% | 24,116 / 20.7% | 25,895 / 21.9% |
| 2023–26 (to 2026-12-07) | 26,500 | 12,943 / 19.0% | 7,761 / 12.1% | 8,010 / 12.5% |

Profit, all periods added: Always in 127,759; Trend + Bear 107,243; Variant: crash from the 126-day high 105,047. Periods ahead of always in (IRR): Trend + Bear 3 of 9; Variant: crash from the 126-day high 3 of 9.

### With 20% tax

| Period | Always in: profit after tax / IRR | Trend + Bear: profit after tax / IRR | Variant: crash from the 126-day high: profit after tax / IRR | Trend + Bear: tax paid on the way | Variant: crash from the 126-day high: tax paid on the way |
|---|---|---|---|---|---|
| 1999–03 | -3,886 / -4.7% | 4,176 / 4.4% | -1,050 / -1.2% | 415 | 817 |
| 2002–06 | 7,029 / 7.2% | 3,964 / 4.2% | 2,871 / 3.1% | 819 | 552 |
| 2005–09 | 3,887 / 4.2% | 10,918 / 10.7% | 10,918 / 10.7% | 0 | 0 |
| 2008–12 | 10,981 / 10.8% | 4,507 / 4.7% | 4,507 / 4.7% | 576 | 576 |
| 2011–15 | 15,428 / 14.4% | 8,533 / 8.6% | 8,533 / 8.6% | 0 | 0 |
| 2014–18 | 9,727 / 9.7% | 7,427 / 7.6% | 7,427 / 7.6% | 193 | 193 |
| 2017–21 | 30,717 / 25.0% | 20,767 / 18.3% | 22,845 / 19.7% | 422 | 422 |
| 2020–24 | 17,192 / 15.8% | 19,293 / 17.2% | 20,716 / 18.2% | 656 | 721 |
| 2023–26 (to 2026-12-07) | 10,355 / 15.7% | 6,209 / 9.9% | 6,408 / 10.1% | 802 | 844 |

Profit after tax, all periods added: Always in 101,430; Trend + Bear 85,795; Variant: crash from the 126-day high 83,174. Periods ahead of always in (IRR after tax): Trend + Bear 3 of 9; Variant: crash from the 126-day high 3 of 9.

### Risk and activity

| Period | Always in: largest fall / worst year | Trend + Bear: largest fall / worst year | Variant: crash from the 126-day high: largest fall / worst year | Trend + Bear: trades / days invested | Variant: crash from the 126-day high: trades / days invested |
|---|---|---|---|---|---|
| 1999–03 | -83.0% / -37.4% (2002) | -70.0% / -35.5% (2001) | -76.8% / -34.6% (2000) | 41 / 78% | 40 / 85% |
| 2002–06 | -51.9% / -39.4% (2002) | -21.5% / -7.1% (2005) | -33.5% / -22.2% (2002) | 49 / 75% | 49 / 78% |
| 2005–09 | -53.4% / -41.7% (2008) | -33.8% / -18.5% (2008) | -33.8% / -18.5% (2008) | 51 / 77% | 51 / 77% |
| 2008–12 | -49.5% / -40.9% (2008) | -27.3% / -17.5% (2008) | -27.3% / -17.5% (2008) | 54 / 75% | 54 / 75% |
| 2011–15 | -16.1% / +1.7% (2011) | -15.8% / -8.9% (2011) | -15.8% / -8.9% (2011) | 59 / 88% | 59 / 88% |
| 2014–18 | -22.8% / -0.1% (2018) | -23.1% / -7.3% (2016) | -23.1% / -7.3% (2016) | 58 / 87% | 58 / 87% |
| 2017–21 | -28.6% / -0.2% (2018) | -27.9% / +6.5% (2018) | -27.1% / +6.5% (2018) | 57 / 91% | 60 / 92% |
| 2020–24 | -35.1% / -32.6% (2022) | -27.9% / -11.7% (2022) | -27.1% / -18.8% (2022) | 48 / 78% | 56 / 94% |
| 2023–26 (to 2026-12-07) | -22.8% / +5.2% (2026) | -14.9% / -2.2% (2026) | -14.9% / -2.2% (2026) | 45 / 90% | 47 / 92% |

## DAX (EUR)

### Without tax

| Period | Put in | Always in: profit / IRR | Trend + Bear: profit / IRR | Variant: crash from the 126-day high: profit / IRR |
|---|---|---|---|---|
| 1999–03 | 32,500 | -5,010 / -6.1% | 9,033 / 9.1% | 9,059 / 9.1% |
| 2002–06 | 32,500 | 18,352 / 16.7% | 15,085 / 14.2% | 15,085 / 14.2% |
| 2005–09 | 32,500 | 2,674 / 2.9% | 14,979 / 14.1% | 14,979 / 14.1% |
| 2008–12 | 32,500 | 7,650 / 7.8% | 12,652 / 12.2% | 14,320 / 13.6% |
| 2011–15 | 32,500 | 11,089 / 10.9% | 7,126 / 7.3% | 7,559 / 7.7% |
| 2014–18 | 32,500 | -736 / -0.8% | 1,348 / 1.5% | 1,348 / 1.5% |
| 2017–21 | 32,500 | 8,562 / 8.6% | 9,529 / 9.5% | 9,529 / 9.5% |
| 2020–24 | 32,500 | 11,939 / 11.6% | 10,289 / 10.2% | 10,289 / 10.2% |
| 2023–26 (to 2026-12-08) | 26,500 | 9,648 / 14.7% | 6,842 / 10.8% | 6,842 / 10.8% |

Profit, all periods added: Always in 64,169; Trend + Bear 86,883; Variant: crash from the 126-day high 89,009. Periods ahead of always in (IRR): Trend + Bear 5 of 9; Variant: crash from the 126-day high 5 of 9.

### With 20% tax

| Period | Always in: profit after tax / IRR | Trend + Bear: profit after tax / IRR | Variant: crash from the 126-day high: profit after tax / IRR | Trend + Bear: tax paid on the way | Variant: crash from the 126-day high: tax paid on the way |
|---|---|---|---|---|---|
| 1999–03 | -5,010 / -6.1% | 7,227 / 7.3% | 7,247 / 7.3% | 674 | 679 |
| 2002–06 | 14,682 / 13.9% | 12,068 / 11.7% | 12,068 / 11.7% | 285 | 285 |
| 2005–09 | 2,139 / 2.3% | 11,983 / 11.5% | 11,983 / 11.5% | 1,151 | 1,151 |
| 2008–12 | 6,120 / 6.4% | 10,122 / 10.0% | 11,456 / 11.1% | 1,120 | 1,120 |
| 2011–15 | 8,871 / 8.9% | 5,701 / 5.9% | 6,047 / 6.3% | 1,110 | 1,192 |
| 2014–18 | -736 / -0.8% | 1,078 / 1.2% | 1,078 / 1.2% | 0 | 0 |
| 2017–21 | 6,850 / 7.1% | 7,623 / 7.8% | 7,623 / 7.8% | 357 | 357 |
| 2020–24 | 9,551 / 9.5% | 8,231 / 8.3% | 8,231 / 8.3% | 589 | 589 |
| 2023–26 (to 2026-12-08) | 7,718 / 12.0% | 5,474 / 8.8% | 5,474 / 8.8% | 16 | 16 |

Profit after tax, all periods added: Always in 50,186; Trend + Bear 69,506; Variant: crash from the 126-day high 71,207. Periods ahead of always in (IRR after tax): Trend + Bear 5 of 9; Variant: crash from the 126-day high 5 of 9.

### Risk and activity

| Period | Always in: largest fall / worst year | Trend + Bear: largest fall / worst year | Variant: crash from the 126-day high: largest fall / worst year | Trend + Bear: trades / days invested | Variant: crash from the 126-day high: trades / days invested |
|---|---|---|---|---|---|
| 1999–03 | -72.7% / -43.9% (2002) | -41.3% / -21.3% (2002) | -41.3% / -21.3% (2002) | 39 / 70% | 40 / 70% |
| 2002–06 | -59.7% / -44.0% (2002) | -36.3% / -17.8% (2002) | -36.3% / -17.8% (2002) | 56 / 88% | 56 / 88% |
| 2005–09 | -54.8% / -40.4% (2008) | -28.5% / -6.4% (2008) | -28.5% / -6.4% (2008) | 52 / 84% | 52 / 84% |
| 2008–12 | -53.9% / -39.5% (2008) | -25.6% / -5.2% (2008) | -25.6% / -5.2% (2008) | 50 / 81% | 50 / 83% |
| 2011–15 | -32.6% / -15.6% (2011) | -17.8% / -4.7% (2014) | -17.8% / -4.7% (2014) | 55 / 82% | 55 / 84% |
| 2014–18 | -29.3% / -18.3% (2018) | -17.1% / -11.1% (2018) | -17.1% / -11.1% (2018) | 40 / 59% | 40 / 59% |
| 2017–21 | -38.8% / -18.3% (2018) | -19.9% / -10.9% (2018) | -19.9% / -10.9% (2018) | 52 / 77% | 52 / 77% |
| 2020–24 | -38.8% / -12.3% (2022) | -14.1% / -7.0% (2022) | -14.1% / -7.0% (2022) | 54 / 79% | 54 / 79% |
| 2023–26 (to 2026-12-08) | -16.0% / +5.9% (2026) | -16.0% / -0.5% (2026) | -16.0% / -0.5% (2026) | 46 / 92% | 46 / 92% |

