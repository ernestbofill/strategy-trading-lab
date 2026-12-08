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
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | -35% (2001) | -72% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Trend only | 9.1% | 8.6% | 79,135 | 74,097 | -10% (2020) | -20% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | -21% (2002) | -43% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Trend only | 10.0% | 9.6% | 89,560 | 86,191 | -16% (2022) | -21% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | -16% (2022) | -29% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Trend only | 4.5% | 4.2% | 36,190 | 33,918 | -15% (2011) | -34% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 27,142 | -34% (2008) | -54% |

### More detail

| Index | Line | Average IRR | After tax | Profit, 9 periods | Ahead | Worst period | Worst year | Average largest fall | Trades a period / days invested |
|---|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | — | -4.6% | -42% (2008) | -40% | — |
| QQQ | Trend only | 12.2% | 11.7% | 113,390 | 3 of 9 | 5.0% | -18% (2000) | -24% | 49 / 74% |
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 3 of 9 | 6.3% | -35% (2001) | -29% | 55 / 82% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | — | -6.1% | -44% (2002) | -44% | — |
| DAX | Trend only | 9.1% | 8.6% | 79,135 | 4 of 9 | 2.9% | -10% (2020) | -18% | 44 / 69% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 5 of 9 | 2.9% | -21% (2002) | -24% | 53 / 79% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | — | -0.6% | -37% (2008) | -35% | — |
| SPY | Trend only | 10.0% | 9.6% | 89,560 | 2 of 9 | 7.1% | -16% (2022) | -14% | 46 / 75% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 2 of 9 | 7.1% | -16% (2022) | -18% | 52 / 82% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | — | -6.5% | -42% (2008) | -40% | — |
| Nikkei 225 | Trend only | 4.5% | 4.2% | 36,190 | 2 of 9 | -2.6% | -15% (2011) | -24% | 40 / 59% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 2 of 9 | -3.3% | -34% (2008) | -31% | 45 / 66% |

### One account, 1999 to today

| Index | Line | Put in | Account | IRR | After tax | Tax paid | Largest fall | Worst year |
|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 170,500 | 1,857,941 | 14.1% | 14.1% | 0 | -83% | -42% (2008) |
| QQQ | Trend only | 170,500 | 1,156,865 | 11.5% | 10.1% | 160,642 | -44% | -18% (2000) |
| QQQ | Trend + Bear | 170,500 | 1,195,088 | 11.7% | 10.3% | 167,065 | -72% | -35% (2001) |
| DAX | Always in | 170,500 | 597,758 | 7.8% | 7.8% | 0 | -73% | -44% (2002) |
| DAX | Trend only | 170,500 | 663,409 | 8.4% | 7.3% | 54,419 | -20% | -9% (2018) |
| DAX | Trend + Bear | 170,500 | 930,063 | 10.3% | 8.9% | 89,640 | -43% | -21% (2002) |
| SPY | Always in | 170,500 | 1,002,000 | 10.7% | 10.7% | 0 | -55% | -37% (2008) |
| SPY | Trend only | 170,500 | 731,013 | 9.0% | 7.6% | 99,766 | -21% | -16% (2022) |
| SPY | Trend + Bear | 170,500 | 854,964 | 9.8% | 8.3% | 122,425 | -29% | -16% (2022) |
| Nikkei 225 | Always in | 170,500 | 666,512 | 8.5% | 8.5% | 0 | -66% | -42% (2008) |
| Nikkei 225 | Trend only | 170,500 | 367,006 | 5.0% | 4.3% | 22,061 | -34% | -14% (2011) |
| Nikkei 225 | Trend + Bear | 170,500 | 316,587 | 4.1% | 3.6% | 14,390 | -54% | -33% (2008) |

## 2. Robustness on QQQ and the DAX

Trend + Bear against always in, the average IRR of the 9 periods, one change at a time from the spec's values (SMA 200, buy and sell bands 3%, chase 20%, crash 25%, rebound 5%, 5 steps 10 days apart). *Edge*: points of IRR above always in (which only changes with the delay).

| Change | QQQ: IRR (edge) | QQQ: after tax | QQQ: average largest fall | DAX: IRR (edge) | DAX: after tax | DAX: average largest fall |
|---|---|---|---|---|---|---|
| The spec | 12.4% (-0.9%) | 11.8% | -29% | 10.8% (+3.4%) | 10.1% | -24% |
| Cash at 0% | 11.8% (-1.5%) | 11.3% | -30% | 10.1% (+2.7%) | 9.5% | -25% |
| Trades a day after the signal | 12.7% (-0.5%) | 12.1% | -27% | 10.2% (+2.8%) | 9.6% | -26% |
| SMA 150 | 12.3% (-1.0%) | 11.8% | -30% | 8.3% (+0.9%) | 7.6% | -26% |
| SMA 250 | 10.3% (-3.0%) | 9.9% | -34% | 8.0% (+0.7%) | 7.6% | -31% |
| Bands 1% | 12.1% (-1.1%) | 11.7% | -28% | 9.4% (+2.0%) | 8.6% | -26% |
| Bands 5% | 10.6% (-2.7%) | 10.1% | -32% | 10.8% (+3.5%) | 10.3% | -25% |
| Chase 10% | 12.2% (-1.1%) | 11.7% | -28% | 10.9% (+3.5%) | 10.2% | -24% |
| No chase limit | 12.4% (-0.9%) | 11.8% | -29% | 10.8% (+3.4%) | 10.1% | -24% |
| Crash 20% | 11.6% (-1.7%) | 11.1% | -31% | 10.3% (+3.0%) | 9.7% | -26% |
| Crash 30% | 12.4% (-0.9%) | 11.8% | -29% | 10.4% (+3.0%) | 9.7% | -24% |
| Rebound 3% | 12.4% (-0.9%) | 11.8% | -29% | 10.9% (+3.5%) | 10.2% | -24% |
| Rebound 10% | 12.7% (-0.6%) | 12.1% | -28% | 10.6% (+3.2%) | 9.9% | -25% |
| 3 steps | 12.2% (-1.0%) | 11.7% | -30% | 10.9% (+3.5%) | 10.2% | -26% |
| 10 steps | 12.9% (-0.4%) | 12.3% | -28% | 10.6% (+3.3%) | 10.0% | -23% |
| Steps 5 days apart | 12.2% (-1.1%) | 11.6% | -30% | 10.8% (+3.5%) | 10.1% | -26% |
| Steps 20 days apart | 12.6% (-0.7%) | 12.0% | -29% | 10.4% (+3.0%) | 9.8% | -24% |

## 3. The length of the SMA, and other period starts

The average IRR of Trend + Bear and its edge over always in. Left: the SMA (for the trend and the crash) from 150 to 250 days. Right: the 5-year periods started in 1999, 2000 or 2001 (one every 3 years each time).

| SMA | QQQ: IRR (edge) | DAX: IRR (edge) |
|---|---|---|
| SMA 150 | 12.3% (-1.0%) | 8.3% (+0.9%) |
| SMA 175 | 11.5% (-1.7%) | 10.7% (+3.3%) |
| SMA 190 | 12.1% (-1.1%) | 10.5% (+3.1%) |
| SMA 200 | 12.4% (-0.9%) | 10.8% (+3.4%) |
| SMA 210 | 10.8% (-2.4%) | 10.8% (+3.4%) |
| SMA 225 | 10.5% (-2.8%) | 9.9% (+2.6%) |
| SMA 250 | 10.3% (-3.0%) | 8.0% (+0.7%) |

| First period | QQQ: Trend + Bear against always in | DAX | SPY |
|---|---|---|---|
| 1999 | 12.4% against 13.3%, ahead 3 of 9 | 10.8% against 7.4%, ahead 5 of 9 | 11.0% against 10.1%, ahead 2 of 9 |
| 2000 | 11.6% against 13.3%, ahead 3 of 8 | 11.8% against 9.6%, ahead 4 of 8 | 10.4% against 10.9%, ahead 2 of 8 |
| 2001 | 11.4% against 13.4%, ahead 3 of 8 | 10.2% against 6.9%, ahead 4 of 8 | 9.9% against 9.4%, ahead 3 of 8 |

## 4. Variants: a broken rebound pauses the steps

In the spec, once the first rebound has started the steps go on every 10 days whatever the price. *Pause*: a close below the crash low pauses them; a new 5% rebound from the new low buys the next step at once and restarts the 10 days. *Pause, 10 days apart*: the same, but the step after a new rebound also waits until 10 trading days after the last one. The count is kept (3 left stay 3). Same measures as section 1; the one account from 1999 below.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | -35% (2001) | -72% |
| QQQ | Variant: pause | 12.2% | 11.6% | 113,349 | 108,966 | -37% (2001) | -72% |
| QQQ | Variant: pause, 10 days apart | 12.3% | 11.8% | 114,775 | 110,358 | -35% (2001) | -72% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | -21% (2002) | -43% |
| DAX | Variant: pause | 10.7% | 10.1% | 95,552 | 89,146 | -21% (2002) | -43% |
| DAX | Variant: pause, 10 days apart | 10.7% | 10.0% | 95,080 | 88,691 | -21% (2002) | -43% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | -16% (2022) | -29% |
| SPY | Variant: pause | 11.0% | 10.5% | 100,059 | 96,357 | -16% (2022) | -30% |
| SPY | Variant: pause, 10 days apart | 10.9% | 10.5% | 99,362 | 95,690 | -16% (2022) | -31% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 27,142 | -34% (2008) | -54% |
| Nikkei 225 | Variant: pause | 3.6% | 3.3% | 29,342 | 27,227 | -34% (2008) | -54% |
| Nikkei 225 | Variant: pause, 10 days apart | 3.6% | 3.3% | 29,241 | 27,142 | -34% (2008) | -54% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | Trend + Bear | 11.7% | 10.3% | 1,024,588 | 857,523 | -35% (2001) | -72% |
| QQQ | Variant: pause | 11.5% | 10.1% | 994,154 | 832,203 | -37% (2001) | -72% |
| QQQ | Variant: pause, 10 days apart | 11.6% | 10.2% | 1,013,482 | 848,283 | -35% (2001) | -72% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | Trend + Bear | 10.3% | 8.9% | 759,563 | 669,923 | -21% (2002) | -43% |
| DAX | Variant: pause | 10.3% | 8.8% | 751,355 | 662,799 | -21% (2002) | -43% |
| DAX | Variant: pause, 10 days apart | 10.2% | 8.8% | 747,311 | 659,290 | -21% (2002) | -43% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | Trend + Bear | 9.8% | 8.3% | 684,464 | 562,038 | -16% (2022) | -29% |
| SPY | Variant: pause | 9.8% | 8.3% | 681,788 | 559,852 | -16% (2022) | -30% |
| SPY | Variant: pause, 10 days apart | 9.8% | 8.3% | 673,879 | 553,388 | -16% (2022) | -31% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | Trend + Bear | 4.1% | 3.6% | 146,087 | 131,697 | -33% (2008) | -54% |
| Nikkei 225 | Variant: pause | 4.1% | 3.6% | 146,087 | 131,697 | -33% (2008) | -54% |
| Nikkei 225 | Variant: pause, 10 days apart | 4.1% | 3.6% | 146,087 | 131,697 | -33% (2008) | -54% |

## 5. Against a fixed mix of 70% stock and 30% cash

*70/30*: 70% of each deposit bought, 30% kept as cash at 3%; on the first trading day of each year the account is brought back to 70% stock (a sale is taxed). No signals. Same measures as section 1; the one account from 1999 below.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | 70/30 | 10.8% | 10.6% | 98,019 | 96,525 | -29% (2008) | -68% |
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | -35% (2001) | -72% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | 70/30 | 6.4% | 6.3% | 54,022 | 52,868 | -31% (2002) | -58% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | -21% (2002) | -43% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | 70/30 | 8.3% | 8.1% | 71,216 | 70,029 | -26% (2008) | -41% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | -16% (2022) | -29% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | 70/30 | 6.7% | 6.5% | 56,085 | 54,962 | -30% (2008) | -49% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 27,142 | -34% (2008) | -54% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | 70/30 | 11.4% | 11.0% | 963,926 | 915,393 | -29% (2008) | -68% |
| QQQ | Trend + Bear | 11.7% | 10.3% | 1,024,588 | 857,523 | -35% (2001) | -72% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | 70/30 | 6.7% | 6.4% | 321,505 | 307,846 | -31% (2002) | -58% |
| DAX | Trend + Bear | 10.3% | 8.9% | 759,563 | 669,923 | -21% (2002) | -43% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | 70/30 | 8.7% | 8.4% | 530,334 | 506,660 | -25% (2008) | -41% |
| SPY | Trend + Bear | 9.8% | 8.3% | 684,464 | 562,038 | -16% (2022) | -29% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | 70/30 | 7.2% | 7.0% | 364,087 | 351,912 | -29% (2008) | -49% |
| Nikkei 225 | Trend + Bear | 4.1% | 3.6% | 146,087 | 131,697 | -33% (2008) | -54% |

## 6. Variant: two crash legs

*Two legs*: the first leg's 5 steps invest 50% of the cash held at its first step; the rest, and the deposits during the bear, wait. A second leg starts when the close is 25% (or 20%, 15%) below the close that set off the crash: leg 1's steps still to buy are dropped, and after a new 5% rebound from the new low 5 steps invest all the cash (cash / steps left), with deposits after them bought on arrival. Without a second leg the cash waits for the end of the bear, when the trend rules buy it. Same measures as section 1; the one account from 1999 below.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | -35% (2001) | -72% |
| QQQ | Two legs, second at 25% | 12.2% | 11.7% | 113,772 | 109,671 | -21% (2000) | -64% |
| QQQ | Two legs, second at 20% | 12.8% | 12.3% | 119,858 | 115,420 | -21% (2000) | -64% |
| QQQ | Two legs, second at 15% | 12.8% | 12.2% | 119,620 | 115,018 | -33% (2001) | -70% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | -21% (2002) | -43% |
| DAX | Two legs, second at 25% | 9.8% | 9.3% | 86,226 | 80,994 | -17% (2002) | -39% |
| DAX | Two legs, second at 20% | 10.4% | 9.8% | 92,507 | 86,929 | -17% (2002) | -39% |
| DAX | Two legs, second at 15% | 10.2% | 9.6% | 90,655 | 85,151 | -17% (2002) | -39% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | -16% (2022) | -29% |
| SPY | Two legs, second at 25% | 10.9% | 10.4% | 98,747 | 95,023 | -16% (2022) | -21% |
| SPY | Two legs, second at 20% | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% |
| SPY | Two legs, second at 15% | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 27,142 | -34% (2008) | -54% |
| Nikkei 225 | Two legs, second at 25% | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |
| Nikkei 225 | Two legs, second at 20% | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |
| Nikkei 225 | Two legs, second at 15% | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | Trend + Bear | 11.7% | 10.3% | 1,024,588 | 857,523 | -35% (2001) | -72% |
| QQQ | Two legs, second at 25% | 11.6% | 10.2% | 1,006,955 | 842,853 | -21% (2000) | -64% |
| QQQ | Two legs, second at 20% | 11.9% | 10.4% | 1,079,402 | 903,125 | -21% (2000) | -64% |
| QQQ | Two legs, second at 15% | 11.9% | 10.4% | 1,067,078 | 892,872 | -33% (2001) | -70% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | Trend + Bear | 10.3% | 8.9% | 759,563 | 669,923 | -21% (2002) | -43% |
| DAX | Two legs, second at 25% | 9.4% | 8.1% | 615,511 | 544,898 | -17% (2002) | -39% |
| DAX | Two legs, second at 20% | 9.7% | 8.4% | 668,415 | 590,814 | -17% (2002) | -39% |
| DAX | Two legs, second at 15% | 9.6% | 8.2% | 647,831 | 572,949 | -17% (2002) | -39% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | Trend + Bear | 9.8% | 8.3% | 684,464 | 562,038 | -16% (2022) | -29% |
| SPY | Two legs, second at 25% | 9.7% | 8.1% | 660,431 | 542,399 | -16% (2022) | -21% |
| SPY | Two legs, second at 20% | 9.6% | 8.1% | 647,817 | 532,091 | -16% (2022) | -27% |
| SPY | Two legs, second at 15% | 9.6% | 8.1% | 647,817 | 532,091 | -16% (2022) | -27% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | Trend + Bear | 4.1% | 3.6% | 146,087 | 131,697 | -33% (2008) | -54% |
| Nikkei 225 | Two legs, second at 25% | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Two legs, second at 20% | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Two legs, second at 15% | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |

Crashes, second legs (at 15%) and bear ends since 1999:

| Index | Day | Event |
|---|---|---|
| QQQ | 2000-11-22 | crash |
| QQQ | 2000-12-20 | second leg |
| QQQ | 2001-12-05 | bear ends |
| QQQ | 2002-06-21 | crash |
| QQQ | 2002-08-05 | second leg |
| QQQ | 2003-03-13 | bear ends |
| QQQ | 2008-10-07 | crash |
| QQQ | 2008-11-19 | second leg |
| QQQ | 2009-05-04 | bear ends |
| DAX | 2001-09-11 | crash |
| DAX | 2002-03-08 | bear ends |
| DAX | 2002-07-23 | crash |
| DAX | 2002-09-23 | second leg |
| DAX | 2003-06-02 | bear ends |
| DAX | 2008-10-09 | crash |
| DAX | 2008-11-21 | second leg |
| DAX | 2009-06-01 | bear ends |
| DAX | 2011-09-06 | crash |
| DAX | 2012-02-01 | bear ends |
| DAX | 2020-03-12 | crash |
| DAX | 2020-06-03 | bear ends |
| SPY | 2002-07-23 | crash |
| SPY | 2003-04-22 | bear ends |
| SPY | 2008-10-08 | crash |
| SPY | 2008-11-19 | second leg |
| SPY | 2009-06-01 | bear ends |
| SPY | 2020-03-23 | crash |
| SPY | 2020-06-02 | bear ends |
| Nikkei 225 | 2001-09-12 | crash |
| Nikkei 225 | 2002-03-07 | bear ends |
| Nikkei 225 | 2008-03-17 | crash |
| Nikkei 225 | 2008-10-08 | second leg |
| Nikkei 225 | 2009-06-01 | bear ends |

