# Trend + Bear: further tests

From `research/trend_bear_tests.py`. 3,000 + 500 a month in each index's own currency, cash at 3% a year, 20% tax on the gains sold and the interest, paid each July; the account held at the end (only the tax paid on the way counts). 9 periods of 5 years from 1999 (one every 3 years, the last to today) and one account from 1999 to today. IRR: money-weighted, a year; the periods' average is a plain mean. Costs: 0.15% on QQQ and SPY, 0 on the DAX and the Nikkei. The Nikkei is a price index (no dividends): always in loses about 1.5% a year of dividends there.

## 1. The parts, on four indexes

*Trend only*: the trend rules with no bear state (out below the SMA 200 − 3% until it is 3% above). *Ahead*: periods with a higher IRR than always in.

### The headline measures

Average IRR over the 9 periods, before and after tax; profit, the 9 periods added (after tax: less the tax paid on the way); the worst calendar year and the largest fall in any period (time-weighted).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Trend only | 12.2% | 11.7% | 113,390 | 109,447 | -18% (2000) | -44% |
| QQQ | Trend + Bear | 12.2% | 11.7% | 113,869 | 109,557 | -35% (2001) | -69% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Trend only | 9.1% | 8.6% | 79,135 | 74,097 | -10% (2020) | -20% |
| DAX | Trend + Bear | 10.6% | 9.9% | 93,933 | 87,723 | -21% (2002) | -41% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Trend only | 10.0% | 9.6% | 89,560 | 86,191 | -16% (2022) | -21% |
| SPY | Trend + Bear | 10.9% | 10.4% | 98,971 | 95,381 | -16% (2022) | -28% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Trend only | 4.5% | 4.2% | 36,190 | 33,918 | -15% (2011) | -34% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.4% | 29,382 | 27,288 | -30% (2008) | -50% |

### More detail

| Index | Line | Average IRR | After tax | Profit, 9 periods | Ahead | Worst period | Worst year | Average largest fall | Trades a period / days invested |
|---|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | — | -4.6% | -42% (2008) | -40% | — |
| QQQ | Trend only | 12.2% | 11.7% | 113,390 | 3 of 9 | 5.0% | -18% (2000) | -24% | 49 / 74% |
| QQQ | Trend + Bear | 12.2% | 11.7% | 113,869 | 3 of 9 | 6.1% | -35% (2001) | -28% | 51 / 82% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | — | -6.1% | -44% (2002) | -44% | — |
| DAX | Trend only | 9.1% | 8.6% | 79,135 | 4 of 9 | 2.9% | -10% (2020) | -18% | 44 / 69% |
| DAX | Trend + Bear | 10.6% | 9.9% | 93,933 | 5 of 9 | 2.9% | -21% (2002) | -23% | 49 / 79% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | — | -0.6% | -37% (2008) | -35% | — |
| SPY | Trend only | 10.0% | 9.6% | 89,560 | 2 of 9 | 7.1% | -16% (2022) | -14% | 46 / 75% |
| SPY | Trend + Bear | 10.9% | 10.4% | 98,971 | 2 of 9 | 7.1% | -16% (2022) | -18% | 49 / 82% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | — | -6.5% | -42% (2008) | -40% | — |
| Nikkei 225 | Trend only | 4.5% | 4.2% | 36,190 | 2 of 9 | -2.6% | -15% (2011) | -24% | 40 / 59% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.4% | 29,382 | 2 of 9 | -3.0% | -30% (2008) | -29% | 42 / 66% |

### One account, 1999 to today

| Index | Line | Put in | Account | IRR | After tax | Tax paid | Largest fall | Worst year |
|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 170,500 | 1,857,941 | 14.1% | 14.1% | 0 | -83% | -42% (2008) |
| QQQ | Trend only | 170,500 | 1,156,865 | 11.5% | 10.1% | 160,642 | -44% | -18% (2000) |
| QQQ | Trend + Bear | 170,500 | 1,187,092 | 11.6% | 10.2% | 165,722 | -69% | -35% (2001) |
| DAX | Always in | 170,500 | 597,758 | 7.8% | 7.8% | 0 | -73% | -44% (2002) |
| DAX | Trend only | 170,500 | 663,409 | 8.4% | 7.3% | 54,419 | -20% | -9% (2018) |
| DAX | Trend + Bear | 170,500 | 923,508 | 10.3% | 8.8% | 88,774 | -41% | -21% (2002) |
| SPY | Always in | 170,500 | 1,002,000 | 10.7% | 10.7% | 0 | -55% | -37% (2008) |
| SPY | Trend only | 170,500 | 731,013 | 9.0% | 7.6% | 99,766 | -21% | -16% (2022) |
| SPY | Trend + Bear | 170,500 | 851,577 | 9.8% | 8.3% | 121,806 | -29% | -16% (2022) |
| Nikkei 225 | Always in | 170,500 | 666,512 | 8.5% | 8.5% | 0 | -66% | -42% (2008) |
| Nikkei 225 | Trend only | 170,500 | 367,006 | 5.0% | 4.3% | 22,061 | -34% | -14% (2011) |
| Nikkei 225 | Trend + Bear | 170,500 | 316,505 | 4.1% | 3.6% | 14,377 | -52% | -32% (2008) |

## 2. Robustness on QQQ and the DAX

Trend + Bear against always in, the average IRR of the 9 periods, one change at a time from the spec's values (SMA 200, buy and sell bands 3%, chase 20%, crash 25%, rebound 5%, 5 steps 10 days apart). *Edge*: points of IRR above always in (which only changes with the delay).

| Change | QQQ: IRR (edge) | QQQ: after tax | QQQ: average largest fall | DAX: IRR (edge) | DAX: after tax | DAX: average largest fall |
|---|---|---|---|---|---|---|
| The spec | 12.2% (-1.0%) | 11.7% | -28% | 10.6% (+3.2%) | 9.9% | -23% |
| Cash at 0% | 11.6% (-1.6%) | 11.1% | -29% | 9.9% (+2.5%) | 9.3% | -24% |
| Trades a day after the signal | 12.6% (-0.7%) | 11.9% | -26% | 10.0% (+2.7%) | 9.4% | -24% |
| SMA 150 | 12.1% (-1.1%) | 11.7% | -30% | 8.2% (+0.8%) | 7.5% | -25% |
| SMA 250 | 10.5% (-2.8%) | 10.2% | -31% | 8.1% (+0.8%) | 7.7% | -27% |
| Bands 1% | 11.9% (-1.3%) | 11.5% | -27% | 9.2% (+1.8%) | 8.5% | -24% |
| Bands 5% | 11.0% (-2.3%) | 10.5% | -29% | 10.6% (+3.2%) | 10.1% | -24% |
| Chase 10% | 12.0% (-1.2%) | 11.5% | -27% | 10.7% (+3.3%) | 10.0% | -23% |
| No chase limit | 12.2% (-1.0%) | 11.7% | -28% | 10.6% (+3.2%) | 9.9% | -23% |
| Crash 20% | 11.4% (-1.8%) | 10.9% | -31% | 10.1% (+2.7%) | 9.5% | -24% |
| Crash 30% | 12.2% (-1.1%) | 11.7% | -28% | 10.2% (+2.8%) | 9.5% | -23% |
| Rebound 3% | 12.2% (-1.1%) | 11.7% | -28% | 10.7% (+3.3%) | 10.0% | -23% |
| Rebound 10% | 12.5% (-0.7%) | 12.0% | -28% | 10.3% (+3.0%) | 9.7% | -23% |
| 3 steps | 12.0% (-1.2%) | 11.5% | -29% | 10.6% (+3.3%) | 9.9% | -24% |
| 10 steps | 12.8% (-0.5%) | 12.2% | -27% | 10.5% (+3.1%) | 9.9% | -23% |
| Steps 5 days apart | 12.0% (-1.3%) | 11.5% | -30% | 10.6% (+3.2%) | 9.9% | -24% |
| Steps 20 days apart | 12.5% (-0.8%) | 11.9% | -28% | 10.2% (+2.9%) | 9.7% | -24% |

## 3. The length of the SMA, and other period starts

The average IRR of Trend + Bear and its edge over always in. Left: the SMA (for the trend and the crash) from 150 to 250 days. Right: the 5-year periods started in 1999, 2000 or 2001 (one every 3 years each time).

| SMA | QQQ: IRR (edge) | DAX: IRR (edge) |
|---|---|---|
| SMA 150 | 12.1% (-1.1%) | 8.2% (+0.8%) |
| SMA 175 | 11.3% (-1.9%) | 10.5% (+3.2%) |
| SMA 190 | 11.9% (-1.3%) | 10.3% (+2.9%) |
| SMA 200 | 12.2% (-1.0%) | 10.6% (+3.2%) |
| SMA 210 | 11.2% (-2.1%) | 10.6% (+3.2%) |
| SMA 225 | 10.8% (-2.5%) | 9.7% (+2.3%) |
| SMA 250 | 10.5% (-2.8%) | 8.1% (+0.8%) |

| First period | QQQ: Trend + Bear against always in | DAX | SPY |
|---|---|---|---|
| 1999 | 12.2% against 13.3%, ahead 3 of 9 | 10.6% against 7.4%, ahead 5 of 9 | 10.9% against 10.1%, ahead 2 of 9 |
| 2000 | 11.5% against 13.3%, ahead 3 of 8 | 11.6% against 9.6%, ahead 4 of 8 | 10.3% against 10.9%, ahead 2 of 8 |
| 2001 | 11.2% against 13.4%, ahead 2 of 8 | 10.1% against 6.9%, ahead 4 of 8 | 9.9% against 9.4%, ahead 3 of 8 |

