# Trend + Bear: further tests

From `research/trend_bear_tests.py`. 3,000 + 500 a month in each index's own currency, cash at 3% a year, 20% tax on the gains sold and the interest, paid each July; the account held at the end (only the tax paid on the way counts). 9 periods of 5 years from 1999 (one every 3 years, the last to today) and one account from 1999 to today. IRR: money-weighted, a year; the periods' average is a plain mean. Costs: 0.15% on QQQ and SPY, 0 on the DAX and the Nikkei. The Nikkei is a price index (no dividends): always in loses about 1.5% a year of dividends there.

## 1. The parts, on four indexes

*Trend + Bear*: the spec, with the price ladder (5 even steps from 25% to 50% below the crash day's SMA 200). *Trend only*: the trend rules with no bear state (out below the SMA 200 − 3% until it is 3% above). *Ahead*: periods with a higher IRR than always in.

### The headline measures

Average IRR over the 9 periods, before and after tax; profit, the 9 periods added (after tax: less the tax paid on the way); the worst calendar year and the largest fall in any period (time-weighted).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Trend only | 12.2% | 11.7% | 113,390 | 109,447 | -18% (2000) | -44% |
| QQQ | Trend + Bear | 12.5% | 12.0% | 116,979 | 112,672 | -27% (2001) | -67% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Trend only | 9.1% | 8.6% | 79,135 | 74,097 | -10% (2020) | -20% |
| DAX | Trend + Bear | 11.2% | 10.6% | 101,627 | 95,491 | -11% (2002) | -31% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Trend only | 10.0% | 9.6% | 89,560 | 86,191 | -16% (2022) | -21% |
| SPY | Trend + Bear | 11.0% | 10.5% | 99,843 | 96,084 | -16% (2022) | -21% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Trend only | 4.5% | 4.2% | 36,190 | 33,918 | -15% (2011) | -34% |
| Nikkei 225 | Trend + Bear | 4.9% | 4.6% | 39,654 | 37,220 | -15% (2011) | -34% |

### More detail

| Index | Line | Average IRR | After tax | Profit, 9 periods | Ahead | Worst period | Worst year | Average largest fall | Trades a period / days invested |
|---|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | — | -4.6% | -42% (2008) | -40% | — |
| QQQ | Trend only | 12.2% | 11.7% | 113,390 | 3 of 9 | 5.0% | -18% (2000) | -24% | 49 / 74% |
| QQQ | Trend + Bear | 12.5% | 12.0% | 116,979 | 3 of 9 | 6.1% | -27% (2001) | -27% | 52 / 82% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | — | -6.1% | -44% (2002) | -44% | — |
| DAX | Trend only | 9.1% | 8.6% | 79,135 | 4 of 9 | 2.9% | -10% (2020) | -18% | 44 / 69% |
| DAX | Trend + Bear | 11.2% | 10.6% | 101,627 | 5 of 9 | 2.9% | -11% (2002) | -20% | 47 / 79% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | — | -0.6% | -37% (2008) | -35% | — |
| SPY | Trend only | 10.0% | 9.6% | 89,560 | 2 of 9 | 7.1% | -16% (2022) | -14% | 46 / 75% |
| SPY | Trend + Bear | 11.0% | 10.5% | 99,843 | 3 of 9 | 7.1% | -16% (2022) | -15% | 47 / 82% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | — | -6.5% | -42% (2008) | -40% | — |
| Nikkei 225 | Trend only | 4.5% | 4.2% | 36,190 | 2 of 9 | -2.6% | -15% (2011) | -24% | 40 / 59% |
| Nikkei 225 | Trend + Bear | 4.9% | 4.6% | 39,654 | 2 of 9 | -2.6% | -15% (2011) | -25% | 43 / 66% |

### One account, 1999 to today

| Index | Line | Put in | Account | IRR | After tax | Tax paid | Largest fall | Worst year |
|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 170,500 | 1,857,941 | 14.1% | 14.1% | 0 | -83% | -42% (2008) |
| QQQ | Trend only | 170,500 | 1,156,865 | 11.5% | 10.1% | 160,642 | -44% | -18% (2000) |
| QQQ | Trend + Bear | 170,500 | 1,226,244 | 11.8% | 10.4% | 172,301 | -67% | -27% (2001) |
| DAX | Always in | 170,500 | 597,758 | 7.8% | 7.8% | 0 | -73% | -44% (2002) |
| DAX | Trend only | 170,500 | 663,409 | 8.4% | 7.3% | 54,419 | -20% | -9% (2018) |
| DAX | Trend + Bear | 170,500 | 919,352 | 10.2% | 8.7% | 88,225 | -31% | -11% (2002) |
| SPY | Always in | 170,500 | 1,002,000 | 10.7% | 10.7% | 0 | -55% | -37% (2008) |
| SPY | Trend only | 170,500 | 731,013 | 9.0% | 7.6% | 99,766 | -21% | -16% (2022) |
| SPY | Trend + Bear | 170,500 | 844,269 | 9.8% | 8.2% | 120,470 | -21% | -16% (2022) |
| Nikkei 225 | Always in | 170,500 | 666,512 | 8.5% | 8.5% | 0 | -66% | -42% (2008) |
| Nikkei 225 | Trend only | 170,500 | 367,006 | 5.0% | 4.3% | 22,061 | -34% | -14% (2011) |
| Nikkei 225 | Trend + Bear | 170,500 | 375,983 | 5.1% | 4.4% | 23,427 | -34% | -14% (2011) |

## 2. Robustness on QQQ and the DAX

Trend + Bear against always in, the average IRR of the 9 periods, one change at a time from the spec's values (SMA 200, buy and sell bands 3%, chase 20%, crash 25%, the ladder 25% to 50% below the crash day's SMA). *Edge*: points of IRR above always in (which only changes with the delay).

| Change | QQQ: IRR (edge) | QQQ: after tax | QQQ: average largest fall | DAX: IRR (edge) | DAX: after tax | DAX: average largest fall |
|---|---|---|---|---|---|---|
| The spec | 12.5% (-0.7%) | 12.0% | -27% | 11.2% (+3.8%) | 10.6% | -20% |
| Cash at 0% | 11.9% (-1.4%) | 11.4% | -28% | 10.4% (+3.1%) | 9.9% | -20% |
| Trades a day after the signal | 12.7% (-0.5%) | 12.1% | -25% | 10.6% (+3.2%) | 10.0% | -21% |
| SMA 150 | 12.5% (-0.8%) | 12.0% | -28% | 8.9% (+1.5%) | 8.2% | -21% |
| SMA 250 | 10.2% (-3.0%) | 9.9% | -33% | 8.6% (+1.2%) | 8.2% | -25% |
| Bands 1% | 12.1% (-1.1%) | 11.7% | -26% | 9.9% (+2.5%) | 9.2% | -21% |
| Bands 5% | 10.7% (-2.5%) | 10.3% | -31% | 11.1% (+3.7%) | 10.5% | -20% |
| Chase 10% | 12.3% (-0.9%) | 11.8% | -26% | 11.3% (+3.9%) | 10.6% | -19% |
| No chase limit | 12.5% (-0.7%) | 12.0% | -27% | 11.2% (+3.8%) | 10.6% | -20% |
| Crash 20% | 12.6% (-0.7%) | 12.1% | -27% | 11.4% (+4.0%) | 10.7% | -20% |
| Crash 30% | 12.4% (-0.9%) | 11.9% | -26% | 11.2% (+3.9%) | 10.6% | -19% |
| Two legs (the spec before 2026-12-10) | 12.8% (-0.5%) | 12.3% | -27% | 10.4% (+3.0%) | 9.8% | -22% |

## 3. The length of the SMA, and other period starts

The average IRR of Trend + Bear and its edge over always in. Left: the SMA (for the trend and the crash) from 150 to 250 days. Right: the 5-year periods started in 1999, 2000 or 2001 (one every 3 years each time).

| SMA | QQQ: IRR (edge) | DAX: IRR (edge) |
|---|---|---|
| SMA 150 | 12.5% (-0.8%) | 8.9% (+1.5%) |
| SMA 175 | 11.6% (-1.7%) | 11.3% (+4.0%) |
| SMA 190 | 11.9% (-1.4%) | 11.0% (+3.6%) |
| SMA 200 | 12.5% (-0.7%) | 11.2% (+3.8%) |
| SMA 210 | 11.0% (-2.3%) | 11.4% (+4.1%) |
| SMA 225 | 10.6% (-2.7%) | 10.6% (+3.2%) |
| SMA 250 | 10.2% (-3.0%) | 8.6% (+1.2%) |

| First period | QQQ: Trend + Bear against always in | DAX | SPY |
|---|---|---|---|
| 1999 | 12.5% against 13.3%, ahead 3 of 9 | 11.2% against 7.4%, ahead 5 of 9 | 11.0% against 10.1%, ahead 3 of 9 |
| 2000 | 11.6% against 13.3%, ahead 3 of 8 | 11.9% against 9.6%, ahead 3 of 8 | 10.3% against 10.9%, ahead 2 of 8 |
| 2001 | 11.5% against 13.4%, ahead 3 of 8 | 10.3% against 6.9%, ahead 3 of 8 | 9.8% against 9.4%, ahead 3 of 8 |

## 4. Variants: a broken rebound pauses the steps (two legs)

On the two legs (the spec before 2026-12-10; the ladder has no rebound). There, once the first rebound has started the steps go on every 10 days whatever the price. *Pause*: a close below the crash low pauses them; a new 5% rebound from the new low buys the next step at once and restarts the 10 days. *Pause, 10 days apart*: the same, but the step after a new rebound also waits until 10 trading days after the last one. The count is kept (3 left stay 3). Same measures as section 1; the one account from 1999 below.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Two legs | 12.8% | 12.3% | 119,858 | 115,420 | -21% (2000) | -64% |
| QQQ | Variant: pause | 12.7% | 12.1% | 118,599 | 114,208 | -22% (2000) | -64% |
| QQQ | Variant: pause, 10 days apart | 12.7% | 12.2% | 118,933 | 114,511 | -23% (2001) | -65% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Two legs | 10.4% | 9.8% | 92,507 | 86,929 | -17% (2002) | -39% |
| DAX | Variant: pause | 10.5% | 9.9% | 93,884 | 88,233 | -16% (2002) | -39% |
| DAX | Variant: pause, 10 days apart | 10.3% | 9.8% | 91,959 | 86,403 | -17% (2002) | -39% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Two legs | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% |
| SPY | Variant: pause | 10.8% | 10.3% | 97,284 | 93,619 | -16% (2022) | -28% |
| SPY | Variant: pause, 10 days apart | 10.8% | 10.3% | 97,284 | 93,619 | -16% (2022) | -28% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Two legs | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |
| Nikkei 225 | Variant: pause | 4.6% | 4.3% | 36,773 | 34,413 | -15% (2011) | -38% |
| Nikkei 225 | Variant: pause, 10 days apart | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | Two legs | 11.9% | 10.4% | 1,079,402 | 903,125 | -21% (2000) | -64% |
| QQQ | Variant: pause | 11.8% | 10.4% | 1,061,693 | 888,392 | -22% (2000) | -64% |
| QQQ | Variant: pause, 10 days apart | 11.9% | 10.4% | 1,067,075 | 892,870 | -23% (2001) | -65% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | Two legs | 9.7% | 8.4% | 668,415 | 590,814 | -17% (2002) | -39% |
| DAX | Variant: pause | 9.8% | 8.4% | 678,401 | 599,481 | -16% (2002) | -39% |
| DAX | Variant: pause, 10 days apart | 9.7% | 8.3% | 663,285 | 586,362 | -17% (2002) | -39% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | Two legs | 9.6% | 8.1% | 647,817 | 532,091 | -16% (2022) | -27% |
| SPY | Variant: pause | 9.6% | 8.1% | 643,624 | 528,664 | -16% (2022) | -28% |
| SPY | Variant: pause, 10 days apart | 9.6% | 8.1% | 643,624 | 528,664 | -16% (2022) | -28% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | Two legs | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Variant: pause | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Variant: pause, 10 days apart | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |

## 5. Against a fixed mix of 70% stock and 30% cash

*70/30*: 70% of each deposit bought, 30% kept as cash at 3%; on the first trading day of each year the account is brought back to 70% stock (a sale is taxed). No signals. Same measures as section 1; the one account from 1999 below.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | 70/30 | 10.8% | 10.6% | 98,019 | 96,525 | -29% (2008) | -68% |
| QQQ | Trend + Bear | 12.5% | 12.0% | 116,979 | 112,672 | -27% (2001) | -67% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | 70/30 | 6.4% | 6.3% | 54,022 | 52,868 | -31% (2002) | -58% |
| DAX | Trend + Bear | 11.2% | 10.6% | 101,627 | 95,491 | -11% (2002) | -31% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | 70/30 | 8.3% | 8.1% | 71,216 | 70,029 | -26% (2008) | -41% |
| SPY | Trend + Bear | 11.0% | 10.5% | 99,843 | 96,084 | -16% (2022) | -21% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | 70/30 | 6.7% | 6.5% | 56,085 | 54,962 | -30% (2008) | -49% |
| Nikkei 225 | Trend + Bear | 4.9% | 4.6% | 39,654 | 37,220 | -15% (2011) | -34% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | 70/30 | 11.4% | 11.0% | 963,926 | 915,393 | -29% (2008) | -68% |
| QQQ | Trend + Bear | 11.8% | 10.4% | 1,055,744 | 883,443 | -27% (2001) | -67% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | 70/30 | 6.7% | 6.4% | 321,505 | 307,846 | -31% (2002) | -58% |
| DAX | Trend + Bear | 10.2% | 8.7% | 748,852 | 660,627 | -11% (2002) | -31% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | 70/30 | 8.7% | 8.4% | 530,334 | 506,660 | -25% (2008) | -41% |
| SPY | Trend + Bear | 9.8% | 8.2% | 673,769 | 553,298 | -16% (2022) | -21% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | 70/30 | 7.2% | 7.0% | 364,087 | 351,912 | -29% (2008) | -49% |
| Nikkei 225 | Trend + Bear | 5.1% | 4.4% | 205,483 | 182,055 | -14% (2011) | -34% |

## 6. Two crash legs, and the bar for the second

The two legs (the spec from 2026-12-08 to 2026-12-10): the first leg's 5 steps invest 50% of the cash held at its first step; the rest, and the deposits during the bear, wait. A second leg starts when the close is 20% below the close that set off the crash: leg 1's steps still to buy are dropped, and after a new 5% rebound from the new low 5 steps invest all the cash (cash / steps left), with deposits after them bought on arrival. Without a second leg the cash waits for the end of the bear, when the trend rules buy it. Against: one leg (all the cash in 5 steps, the spec before 2026-12-08) and a second leg at 25% or 15%. Same measures as section 1; the one account from 1999 below.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | One leg (the spec before) | 12.4% | 11.8% | 115,491 | 111,046 | -35% (2001) | -72% |
| QQQ | Second leg at 25% | 12.2% | 11.7% | 113,772 | 109,671 | -21% (2000) | -64% |
| QQQ | Two legs (second leg at 20%) | 12.8% | 12.3% | 119,858 | 115,420 | -21% (2000) | -64% |
| QQQ | Second leg at 15% | 12.8% | 12.2% | 119,620 | 115,018 | -33% (2001) | -70% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | One leg (the spec before) | 10.8% | 10.1% | 96,252 | 89,818 | -21% (2002) | -43% |
| DAX | Second leg at 25% | 9.8% | 9.3% | 86,226 | 80,994 | -17% (2002) | -39% |
| DAX | Two legs (second leg at 20%) | 10.4% | 9.8% | 92,507 | 86,929 | -17% (2002) | -39% |
| DAX | Second leg at 15% | 10.2% | 9.6% | 90,655 | 85,151 | -17% (2002) | -39% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | One leg (the spec before) | 11.0% | 10.6% | 100,275 | 96,565 | -16% (2022) | -29% |
| SPY | Second leg at 25% | 10.9% | 10.4% | 98,747 | 95,023 | -16% (2022) | -21% |
| SPY | Two legs (second leg at 20%) | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% |
| SPY | Second leg at 15% | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | One leg (the spec before) | 3.6% | 3.3% | 29,241 | 27,142 | -34% (2008) | -54% |
| Nikkei 225 | Second leg at 25% | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |
| Nikkei 225 | Two legs (second leg at 20%) | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |
| Nikkei 225 | Second leg at 15% | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | One leg (the spec before) | 11.7% | 10.3% | 1,024,588 | 857,523 | -35% (2001) | -72% |
| QQQ | Second leg at 25% | 11.6% | 10.2% | 1,006,955 | 842,853 | -21% (2000) | -64% |
| QQQ | Two legs (second leg at 20%) | 11.9% | 10.4% | 1,079,402 | 903,125 | -21% (2000) | -64% |
| QQQ | Second leg at 15% | 11.9% | 10.4% | 1,067,078 | 892,872 | -33% (2001) | -70% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | One leg (the spec before) | 10.3% | 8.9% | 759,563 | 669,923 | -21% (2002) | -43% |
| DAX | Second leg at 25% | 9.4% | 8.1% | 615,511 | 544,898 | -17% (2002) | -39% |
| DAX | Two legs (second leg at 20%) | 9.7% | 8.4% | 668,415 | 590,814 | -17% (2002) | -39% |
| DAX | Second leg at 15% | 9.6% | 8.2% | 647,831 | 572,949 | -17% (2002) | -39% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | One leg (the spec before) | 9.8% | 8.3% | 684,464 | 562,038 | -16% (2022) | -29% |
| SPY | Second leg at 25% | 9.7% | 8.1% | 660,431 | 542,399 | -16% (2022) | -21% |
| SPY | Two legs (second leg at 20%) | 9.6% | 8.1% | 647,817 | 532,091 | -16% (2022) | -27% |
| SPY | Second leg at 15% | 9.6% | 8.1% | 647,817 | 532,091 | -16% (2022) | -27% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | One leg (the spec before) | 4.1% | 3.6% | 146,087 | 131,697 | -33% (2008) | -54% |
| Nikkei 225 | Second leg at 25% | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Two legs (second leg at 20%) | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Second leg at 15% | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |

Crashes, second legs (at 20%) and bear ends since 1999:

| Index | Day | Event |
|---|---|---|
| QQQ | 2000-11-22 | crash |
| QQQ | 2001-02-20 | second leg |
| QQQ | 2001-12-05 | bear ends |
| QQQ | 2002-06-21 | crash |
| QQQ | 2002-10-04 | second leg |
| QQQ | 2003-03-13 | bear ends |
| QQQ | 2008-10-07 | crash |
| QQQ | 2008-11-20 | second leg |
| QQQ | 2009-05-04 | bear ends |
| DAX | 2001-09-11 | crash |
| DAX | 2002-03-08 | bear ends |
| DAX | 2002-07-23 | crash |
| DAX | 2002-09-30 | second leg |
| DAX | 2003-06-02 | bear ends |
| DAX | 2008-10-09 | crash |
| DAX | 2009-02-24 | second leg |
| DAX | 2009-06-01 | bear ends |
| DAX | 2011-09-06 | crash |
| DAX | 2012-02-01 | bear ends |
| DAX | 2020-03-12 | crash |
| DAX | 2020-06-03 | bear ends |
| SPY | 2002-07-23 | crash |
| SPY | 2003-04-22 | bear ends |
| SPY | 2008-10-08 | crash |
| SPY | 2008-11-20 | second leg |
| SPY | 2009-06-01 | bear ends |
| SPY | 2020-03-23 | crash |
| SPY | 2020-06-02 | bear ends |
| Nikkei 225 | 2001-09-12 | crash |
| Nikkei 225 | 2002-03-07 | bear ends |
| Nikkei 225 | 2008-03-17 | crash |
| Nikkei 225 | 2008-10-08 | second leg |
| Nikkei 225 | 2009-06-01 | bear ends |

## 7. The KOSPI, from 2007

The KOSPI (^KS11, South Korea, a price index: always in misses its dividends, about 1.5–2% a year), in won units, cost 0. 5-year periods from 2007, one every 3 years (the last to today), and one account from 2007. Same measures as section 1.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| KOSPI | Always in | 8.2% | 8.2% | 51,923 | 51,923 | -41% (2008) | -55% |
| KOSPI | Trend only | 7.4% | 7.0% | 49,187 | 46,783 | -14% (2012) | -37% |
| KOSPI | Trend + Bear | 8.6% | 8.1% | 57,406 | 54,343 | -14% (2012) | -37% |
| KOSPI | Two legs (before 2026-12-10) | 8.8% | 8.3% | 58,915 | 55,456 | -14% (2012) | -37% |
| KOSPI | 70/30 | 7.1% | 7.0% | 43,301 | 42,553 | -29% (2008) | -40% |

Each period:

| Period | Always in: IRR | Largest fall | Worst year | Trend + Bear: IRR (after tax) | Largest fall | Worst year |
|---|---|---|---|---|---|---|
| 2007–11 | 4.5% | -55% | -41% (2008) | 9.5% (8.6%) | -27% | -11% (2008) |
| 2010–14 | 0.3% | -26% | -11% (2011) | -7.0% (-7.1%) | -35% | -14% (2012) |
| 2013–17 | 7.0% | -16% | -5% (2014) | 4.5% (4.5%) | -21% | -9% (2014) |
| 2016–20 | 10.9% | -44% | -17% (2018) | 13.8% (13.3%) | -12% | -2% (2018) |
| 2019–23 | 4.0% | -36% | -25% (2022) | 7.0% (5.5%) | -12% | +0% (2023) |
| 2022–26 | 22.4% | -48% | -25% (2022) | 23.7% (23.7%) | -37% | -13% (2024) |

One account, 2007 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | 187,666 | -41% (2008) | -55% |
| KOSPI | Trend only | 8.7% | 8.2% | 197,708 | 188,277 | -14% (2012) | -39% |
| KOSPI | Trend + Bear | 9.5% | 9.0% | 232,679 | 220,335 | -14% (2012) | -39% |
| KOSPI | Two legs (before 2026-12-10) | 9.6% | 9.0% | 234,113 | 221,130 | -14% (2012) | -39% |
| KOSPI | 70/30 | 7.4% | 7.2% | 152,817 | 149,235 | -29% (2008) | -40% |

## 8. With the costs of eToro's ETFs

Each index as the ETF Ernest would buy on eToro, with its TER and spread. *TER* is taken from the units held, by calendar day; QQQ's and SPY's adjusted closes already carry their own fees (0.20% and 0.0945%), so only the difference is added (CSPX.L's 0.07% is below SPY's: none). *Spread*: the spec's margin over eToro's spread, paid on each buy and sale; eToro's live spreads on 8 December 2026 at midday were lower (CNDX.L 0.03%, CSPX.L 0.02%, CG1.PA 0.02%, FLXK.L 0.13%). The KOSPI stands in for FTSE Korea. *Before*: the costs of the sections above.

| Index | ETF | TER | Fee added | Spread a trade | From |
|---|---|---|---|---|---|
| QQQ | CNDX.L | 0.30% | 0.10% | 0.08% | 1999 |
| SPY | CSPX.L | 0.07% | 0.00% | 0.06% | 1999 |
| DAX | CG1.PA | 0.10% | 0.10% | 0.12% | 1999 |
| KOSPI | FLXK.L | 0.09% | 0.09% | 0.15% | 2007 |

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ (CNDX.L) | Always in, before | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ (CNDX.L) | Always in | 13.2% | 13.2% | 127,454 | 127,454 | -42% (2008) | -83% |
| QQQ (CNDX.L) | Trend + Bear, before | 12.5% | 12.0% | 116,979 | 112,672 | -27% (2001) | -67% |
| QQQ (CNDX.L) | Trend + Bear | 12.6% | 12.0% | 117,391 | 113,049 | -27% (2001) | -67% |
| SPY (CSPX.L) | Always in, before | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY (CSPX.L) | Always in | 10.1% | 10.1% | 91,031 | 91,031 | -37% (2008) | -55% |
| SPY (CSPX.L) | Trend + Bear, before | 11.0% | 10.5% | 99,843 | 96,084 | -16% (2022) | -21% |
| SPY (CSPX.L) | Trend + Bear | 11.1% | 10.6% | 100,963 | 97,131 | -16% (2022) | -20% |
| DAX (CG1.PA) | Always in, before | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX (CG1.PA) | Always in | 7.2% | 7.2% | 62,774 | 62,774 | -44% (2002) | -73% |
| DAX (CG1.PA) | Trend + Bear, before | 11.2% | 10.6% | 101,627 | 95,491 | -11% (2002) | -31% |
| DAX (CG1.PA) | Trend + Bear | 10.9% | 10.3% | 98,815 | 92,914 | -11% (2002) | -31% |
| KOSPI (FLXK.L) | Always in, before | 8.2% | 8.2% | 51,923 | 51,923 | -41% (2008) | -55% |
| KOSPI (FLXK.L) | Always in | 8.0% | 8.0% | 50,923 | 50,923 | -41% (2008) | -55% |
| KOSPI (FLXK.L) | Trend + Bear, before | 8.6% | 8.1% | 57,406 | 54,343 | -14% (2012) | -37% |
| KOSPI (FLXK.L) | Trend + Bear | 8.3% | 7.8% | 55,169 | 52,206 | -14% (2012) | -37% |

One account, from the first year to today (spread paid in the last column; the TER is in the returns):

| Index | Line | IRR | After tax | Profit | After tax | Spread paid | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ (CNDX.L) | Always in, before | 14.1% | 14.1% | 1,687,441 | 1,687,441 | 256 | -83% |
| QQQ (CNDX.L) | Always in | 14.0% | 14.0% | 1,653,270 | 1,653,270 | 136 | -83% |
| QQQ (CNDX.L) | Trend + Bear, before | 11.8% | 10.4% | 1,055,744 | 883,443 | 17,578 | -67% |
| QQQ (CNDX.L) | Trend + Bear | 11.9% | 10.4% | 1,063,365 | 890,066 | 9,421 | -67% |
| SPY (CSPX.L) | Always in, before | 10.7% | 10.7% | 831,500 | 831,500 | 256 | -55% |
| SPY (CSPX.L) | Always in | 10.7% | 10.7% | 832,403 | 832,403 | 102 | -55% |
| SPY (CSPX.L) | Trend + Bear, before | 9.8% | 8.2% | 673,769 | 553,298 | 14,449 | -21% |
| SPY (CSPX.L) | Trend + Bear | 9.9% | 8.3% | 691,100 | 568,026 | 5,859 | -21% |
| DAX (CG1.PA) | Always in, before | 7.8% | 7.8% | 427,258 | 427,258 | 0 | -73% |
| DAX (CG1.PA) | Always in | 7.7% | 7.7% | 416,045 | 416,045 | 205 | -73% |
| DAX (CG1.PA) | Trend + Bear, before | 10.2% | 8.7% | 748,852 | 660,627 | 0 | -31% |
| DAX (CG1.PA) | Trend + Bear | 10.0% | 8.5% | 707,176 | 623,708 | 11,733 | -31% |
| KOSPI (FLXK.L) | Always in, before | 8.4% | 8.4% | 187,666 | 187,666 | 0 | -55% |
| KOSPI (FLXK.L) | Always in | 8.3% | 8.3% | 183,997 | 183,997 | 184 | -55% |
| KOSPI (FLXK.L) | Trend + Bear, before | 9.5% | 9.0% | 232,679 | 220,335 | 0 | -39% |
| KOSPI (FLXK.L) | Trend + Bear | 9.2% | 8.7% | 220,882 | 209,162 | 3,995 | -41% |

## 9. A third leg, with 1,000 more (two legs)

The two legs (the spec before 2026-12-10), plus a third leg: when the close is 20% below the close that started the second leg, leg 2's steps still to buy are dropped, 1,000 of outside money is added that day, and after a new 5% rebound from the new low 5 steps invest all the cash; deposits after them are bought on arrival. Nothing is held back for it. The 1,000 counts as money put in (in the IRR and the profit) and is left out of the worst year and the largest fall. No TER or spread: the costs of section 1. QQQ, the DAX, SPY and the Nikkei from 1999, the KOSPI from 2007 (cost 0). The bars, as a/b/c: the crash a% below the SMA 200, the second leg b% below the close that set off the crash, the third leg c% below the close that started the second leg.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall | Periods with a third leg, extra put in |
|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |  |
| QQQ | Two legs, 25/20 | 12.8% | 12.3% | 119,858 | 115,420 | -21% (2000) | -64% | 0 of 9, 0 |
| QQQ | Third leg, 25/20/20 | 12.8% | 12.2% | 119,621 | 115,182 | -23% (2001) | -65% | 1 of 9, 1,000 |
| QQQ | Third leg, 20/15/10 | 12.2% | 11.7% | 115,298 | 110,752 | -33% (2001) | -72% | 4 of 9, 5,000 |
| QQQ | Third leg, 25/10/10 | 12.8% | 12.2% | 120,822 | 116,129 | -30% (2001) | -68% | 4 of 9, 5,000 |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |  |
| DAX | Two legs, 25/20 | 10.4% | 9.8% | 92,507 | 86,929 | -17% (2002) | -39% | 0 of 9, 0 |
| DAX | Third leg, 25/20/20 | 10.4% | 9.9% | 93,901 | 88,258 | -17% (2002) | -39% | 2 of 9, 2,000 |
| DAX | Third leg, 20/15/10 | 10.2% | 9.6% | 91,944 | 86,365 | -15% (2002) | -42% | 4 of 9, 5,000 |
| DAX | Third leg, 25/10/10 | 10.3% | 9.7% | 93,380 | 87,485 | -16% (2002) | -39% | 4 of 9, 4,000 |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |  |
| SPY | Two legs, 25/20 | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% | 0 of 9, 0 |
| SPY | Third leg, 25/20/20 | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% | 0 of 9, 0 |
| SPY | Third leg, 20/15/10 | 10.5% | 10.1% | 95,368 | 91,767 | -16% (2022) | -29% | 2 of 9, 2,000 |
| SPY | Third leg, 25/10/10 | 10.7% | 10.3% | 97,674 | 93,955 | -16% (2022) | -29% | 2 of 9, 2,000 |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |  |
| Nikkei 225 | Two legs, 25/20 | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% | 0 of 9, 0 |
| Nikkei 225 | Third leg, 25/20/20 | 4.6% | 4.3% | 36,902 | 34,511 | -15% (2011) | -39% | 2 of 9, 2,000 |
| Nikkei 225 | Third leg, 20/15/10 | 4.8% | 4.6% | 39,082 | 36,651 | -15% (2011) | -38% | 2 of 9, 2,000 |
| Nikkei 225 | Third leg, 25/10/10 | 4.6% | 4.3% | 37,059 | 34,662 | -15% (2011) | -38% | 2 of 9, 2,000 |
| KOSPI | Always in | 8.2% | 8.2% | 51,923 | 51,923 | -41% (2008) | -55% |  |
| KOSPI | Two legs, 25/20 | 8.8% | 8.3% | 58,915 | 55,456 | -14% (2012) | -37% | 0 of 6, 0 |
| KOSPI | Third leg, 25/20/20 | 8.8% | 8.3% | 58,915 | 55,456 | -14% (2012) | -37% | 0 of 6, 0 |
| KOSPI | Third leg, 20/15/10 | 8.9% | 8.3% | 59,954 | 56,401 | -14% (2012) | -37% | 1 of 6, 1,000 |
| KOSPI | Third leg, 25/10/10 | 8.9% | 8.3% | 59,608 | 56,055 | -14% (2012) | -37% | 1 of 6, 1,000 |

One account, from the first year to today:

| Index | Line | Put in | IRR | After tax | Profit | After tax | Largest fall | Extra put in |
|---|---|---|---|---|---|---|---|---|
| QQQ | Always in | 170,500 | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -83% |  |
| QQQ | Two legs, 25/20 | 170,500 | 11.9% | 10.4% | 1,079,402 | 903,125 | -64% | 0 |
| QQQ | Third leg, 25/20/20 | 171,500 | 11.9% | 10.4% | 1,087,004 | 909,481 | -65% | 1,000 |
| QQQ | Third leg, 20/15/10 | 173,500 | 11.6% | 10.2% | 1,033,061 | 864,667 | -72% | 3,000 |
| QQQ | Third leg, 25/10/10 | 173,500 | 11.8% | 10.3% | 1,091,473 | 913,263 | -68% | 3,000 |
| DAX | Always in | 170,500 | 7.8% | 7.8% | 427,258 | 427,258 | -73% |  |
| DAX | Two legs, 25/20 | 170,500 | 9.7% | 8.4% | 668,415 | 590,814 | -39% | 0 |
| DAX | Third leg, 25/20/20 | 171,500 | 9.8% | 8.4% | 679,742 | 600,713 | -39% | 1,000 |
| DAX | Third leg, 20/15/10 | 173,500 | 9.6% | 8.2% | 665,972 | 588,898 | -42% | 3,000 |
| DAX | Third leg, 25/10/10 | 172,500 | 9.6% | 8.3% | 664,980 | 587,969 | -39% | 2,000 |
| SPY | Always in | 170,500 | 10.7% | 10.7% | 831,500 | 831,500 | -55% |  |
| SPY | Two legs, 25/20 | 170,500 | 9.6% | 8.1% | 647,817 | 532,091 | -27% | 0 |
| SPY | Third leg, 25/20/20 | 170,500 | 9.6% | 8.1% | 647,817 | 532,091 | -27% | 0 |
| SPY | Third leg, 20/15/10 | 171,500 | 9.4% | 8.0% | 627,593 | 515,581 | -29% | 1,000 |
| SPY | Third leg, 25/10/10 | 171,500 | 9.5% | 8.0% | 643,449 | 528,539 | -29% | 1,000 |
| Nikkei 225 | Always in | 170,500 | 8.5% | 8.5% | 496,012 | 496,012 | -66% |  |
| Nikkei 225 | Two legs, 25/20 | 170,500 | 4.8% | 4.2% | 185,209 | 164,866 | -40% | 0 |
| Nikkei 225 | Third leg, 25/20/20 | 171,500 | 4.8% | 4.2% | 186,023 | 165,604 | -40% | 1,000 |
| Nikkei 225 | Third leg, 20/15/10 | 171,500 | 5.2% | 4.5% | 211,673 | 187,351 | -39% | 1,000 |
| Nikkei 225 | Third leg, 25/10/10 | 171,500 | 4.8% | 4.2% | 186,812 | 166,274 | -40% | 1,000 |
| KOSPI | Always in | 122,500 | 8.4% | 8.4% | 187,666 | 187,666 | -55% |  |
| KOSPI | Two legs, 25/20 | 122,500 | 9.6% | 9.0% | 234,113 | 221,130 | -39% | 0 |
| KOSPI | Third leg, 25/20/20 | 122,500 | 9.6% | 9.0% | 234,113 | 221,130 | -39% | 0 |
| KOSPI | Third leg, 20/15/10 | 123,500 | 9.6% | 9.0% | 239,691 | 226,408 | -39% | 1,000 |
| KOSPI | Third leg, 25/10/10 | 123,500 | 9.5% | 8.9% | 237,581 | 224,298 | -39% | 1,000 |

Crashes, legs and bear ends in the one account, with the third leg:

| Index | Day | Event | Close |
|---|---|---|---|
| QQQ | 2000-11-22 | crash | 56.08 |
| QQQ | 2001-02-20 | second leg | 44.60 |
| QQQ | 2001-03-12 | third leg | 35.61 |
| QQQ | 2001-12-05 | bear ends | 36.07 |
| QQQ | 2002-06-21 | crash | 21.73 |
| QQQ | 2002-10-04 | second leg | 17.13 |
| QQQ | 2003-03-13 | bear ends | 21.57 |
| QQQ | 2008-10-07 | crash | 28.08 |
| QQQ | 2008-11-20 | second leg | 21.98 |
| QQQ | 2009-05-04 | bear ends | 30.24 |
| DAX | 2001-09-11 | crash | 4,273.53 |
| DAX | 2002-03-08 | bear ends | 5,359.55 |
| DAX | 2002-07-23 | crash | 3,515.83 |
| DAX | 2002-09-30 | second leg | 2,769.03 |
| DAX | 2003-03-12 | third leg | 2,202.96 |
| DAX | 2003-06-02 | bear ends | 3,064.56 |
| DAX | 2008-10-09 | crash | 4,887.00 |
| DAX | 2009-02-24 | second leg | 3,895.75 |
| DAX | 2009-06-01 | bear ends | 5,142.56 |
| DAX | 2011-09-06 | crash | 5,193.97 |
| DAX | 2012-02-01 | bear ends | 6,616.64 |
| DAX | 2020-03-12 | crash | 9,161.13 |
| DAX | 2020-06-03 | bear ends | 12,487.36 |
| SPY | 2002-07-23 | crash | 51.47 |
| SPY | 2003-04-22 | bear ends | 59.60 |
| SPY | 2008-10-08 | crash | 70.38 |
| SPY | 2008-11-20 | second leg | 54.46 |
| SPY | 2009-06-01 | bear ends | 69.45 |
| SPY | 2020-03-23 | crash | 203.91 |
| SPY | 2020-06-02 | bear ends | 281.77 |
| Nikkei 225 | 2001-09-12 | crash | 9,610.10 |
| Nikkei 225 | 2002-03-07 | bear ends | 11,648.34 |
| Nikkei 225 | 2008-03-17 | crash | 11,787.51 |
| Nikkei 225 | 2008-10-08 | second leg | 9,203.32 |
| Nikkei 225 | 2008-10-27 | third leg | 7,162.90 |
| Nikkei 225 | 2009-06-01 | bear ends | 9,677.75 |
| KOSPI | 2008-10-10 | crash | 1,241.47 |
| KOSPI | 2008-10-24 | second leg | 938.75 |
| KOSPI | 2009-04-10 | bear ends | 1,336.04 |
| KOSPI | 2020-03-19 | crash | 1,457.64 |
| KOSPI | 2020-06-03 | bear ends | 2,147.00 |
| KOSPI | 2026-11-20 | crash | 4,869.96 |

## 10. The end of the bear: the SMA of today or of the crash

The spec ends the bear when the close is more than 3% above the SMA 200 of that day, which has fallen during the bear. *Crash's SMA*: more than 3% above the SMA 200 of the day the crash was detected, a higher bar, so the bear lasts longer (no sales, steps and deposits as in the bear). Then the trend rules take over, with the SMA of the day: the cash is bought unless the close is more than 20% above it. Same measures as section 1.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Trend + Bear (today's SMA) | 12.5% | 12.0% | 116,979 | 112,672 | -27% (2001) | -67% |
| QQQ | Crash's SMA | 11.2% | 10.8% | 104,911 | 102,018 | -42% (2008) | -76% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Trend + Bear (today's SMA) | 11.2% | 10.6% | 101,627 | 95,491 | -11% (2002) | -31% |
| DAX | Crash's SMA | 10.1% | 9.6% | 89,905 | 85,629 | -23% (2002) | -43% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Trend + Bear (today's SMA) | 11.0% | 10.5% | 99,843 | 96,084 | -16% (2022) | -21% |
| SPY | Crash's SMA | 9.8% | 9.4% | 88,083 | 85,014 | -16% (2022) | -21% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Trend + Bear (today's SMA) | 4.9% | 4.6% | 39,654 | 37,220 | -15% (2011) | -34% |
| Nikkei 225 | Crash's SMA | 6.1% | 6.1% | 58,405 | 58,185 | -42% (2008) | -63% |
| KOSPI | Always in | 8.2% | 8.2% | 51,923 | 51,923 | -41% (2008) | -55% |
| KOSPI | Trend + Bear (today's SMA) | 8.6% | 8.1% | 57,406 | 54,343 | -14% (2012) | -37% |
| KOSPI | Crash's SMA | 8.3% | 7.8% | 55,382 | 52,670 | -14% (2012) | -37% |

One account, from the first year to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | Trend + Bear (today's SMA) | 11.8% | 10.4% | 1,055,744 | 883,443 | -27% (2001) | -67% |
| QQQ | Crash's SMA | 12.0% | 10.6% | 1,097,710 | 918,356 | -42% (2008) | -76% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | Trend + Bear (today's SMA) | 10.2% | 8.7% | 748,852 | 660,627 | -11% (2002) | -31% |
| DAX | Crash's SMA | 10.1% | 8.6% | 721,737 | 637,093 | -23% (2002) | -43% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | Trend + Bear (today's SMA) | 9.8% | 8.2% | 673,769 | 553,298 | -16% (2022) | -21% |
| SPY | Crash's SMA | 9.5% | 8.0% | 629,144 | 516,832 | -16% (2022) | -21% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | Trend + Bear (today's SMA) | 5.1% | 4.4% | 205,483 | 182,055 | -14% (2011) | -34% |
| Nikkei 225 | Crash's SMA | 6.4% | 6.0% | 297,532 | 264,464 | -42% (2008) | -66% |
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | 187,666 | -41% (2008) | -55% |
| KOSPI | Trend + Bear (today's SMA) | 9.5% | 9.0% | 232,679 | 220,335 | -14% (2012) | -39% |
| KOSPI | Crash's SMA | 9.4% | 8.9% | 227,264 | 215,518 | -14% (2012) | -39% |

Each bear in the one account with each end (the close in brackets). A crash comes only from the trend state, so a bear that lasts longer can skip later crashes:

| Index | Bear ends 3% above | Crash | Ends | Years |
|---|---|---|---|---|
| QQQ | today's SMA | 2000-11-22 (56.08) | 2001-12-05 (36.07) | 1.0 |
| QQQ | today's SMA | 2002-06-21 (21.73) | 2003-03-13 (21.57) | 0.7 |
| QQQ | today's SMA | 2008-10-07 (28.08) | 2009-05-04 (30.24) | 0.6 |
| QQQ | crash's SMA | 2000-11-22 (56.08) | 2014-02-12 (80.41) | 13.2 |
| DAX | today's SMA | 2001-09-11 (4,273.53) | 2002-03-08 (5,359.55) | 0.5 |
| DAX | today's SMA | 2002-07-23 (3,515.83) | 2003-06-02 (3,064.56) | 0.9 |
| DAX | today's SMA | 2008-10-09 (4,887.00) | 2009-06-01 (5,142.56) | 0.6 |
| DAX | today's SMA | 2011-09-06 (5,193.97) | 2012-02-01 (6,616.64) | 0.4 |
| DAX | today's SMA | 2020-03-12 (9,161.13) | 2020-06-03 (12,487.36) | 0.2 |
| DAX | crash's SMA | 2001-09-11 (4,273.53) | 2006-10-23 (6,242.91) | 5.1 |
| DAX | crash's SMA | 2008-10-09 (4,887.00) | 2010-11-25 (6,879.66) | 2.1 |
| DAX | crash's SMA | 2011-09-06 (5,193.97) | 2012-09-07 (7,214.50) | 1.0 |
| DAX | crash's SMA | 2020-03-12 (9,161.13) | 2020-07-20 (13,046.92) | 0.4 |
| SPY | today's SMA | 2002-07-23 (51.47) | 2003-04-22 (59.60) | 0.7 |
| SPY | today's SMA | 2008-10-08 (70.38) | 2009-06-01 (69.45) | 0.6 |
| SPY | today's SMA | 2020-03-23 (203.91) | 2020-06-02 (281.77) | 0.2 |
| SPY | crash's SMA | 2002-07-23 (51.47) | 2003-12-22 (72.42) | 1.4 |
| SPY | crash's SMA | 2008-10-08 (70.38) | 2011-01-12 (97.60) | 2.3 |
| SPY | crash's SMA | 2020-03-23 (203.91) | 2020-06-03 (285.52) | 0.2 |
| Nikkei 225 | today's SMA | 2001-09-12 (9,610.10) | 2002-03-07 (11,648.34) | 0.5 |
| Nikkei 225 | today's SMA | 2008-03-17 (11,787.51) | 2009-06-01 (9,677.75) | 1.2 |
| KOSPI | today's SMA | 2008-10-10 (1,241.47) | 2009-04-10 (1,336.04) | 0.5 |
| KOSPI | today's SMA | 2020-03-19 (1,457.64) | 2020-06-03 (2,147.00) | 0.2 |
| KOSPI | today's SMA | 2026-11-20 (4,869.96) | not yet | 0.0 |
| KOSPI | crash's SMA | 2008-10-10 (1,241.47) | 2009-09-22 (1,718.88) | 1.0 |
| KOSPI | crash's SMA | 2020-03-19 (1,457.64) | 2020-06-03 (2,147.00) | 0.2 |
| KOSPI | crash's SMA | 2026-11-20 (4,869.96) | not yet | 0.0 |

## 11. Deposits after a leg's 5 steps (two legs)

The two legs (the spec before 2026-12-10): after the first leg's 5 steps, each deposit waits for a second leg or the bear's end; after the second leg's, each is bought the day it arrives. *Bought after either leg*: after leg 1's steps each deposit is bought on arrival too (the half held back still waits). *Wait after either leg*: no deposit is bought after the steps; they wait for the bear's end. Same measures as section 1.

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | -42% (2008) | -83% |
| QQQ | Two legs (bought after leg 2) | 12.8% | 12.3% | 119,858 | 115,420 | -21% (2000) | -64% |
| QQQ | Bought after either leg | 12.8% | 12.3% | 119,947 | 115,479 | -22% (2001) | -64% |
| QQQ | Wait after either leg | 12.7% | 12.1% | 118,328 | 113,983 | -22% (2001) | -62% |
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | -44% (2002) | -73% |
| DAX | Two legs (bought after leg 2) | 10.4% | 9.8% | 92,507 | 86,929 | -17% (2002) | -39% |
| DAX | Bought after either leg | 10.4% | 9.8% | 92,690 | 87,103 | -16% (2002) | -39% |
| DAX | Wait after either leg | 10.3% | 9.7% | 91,820 | 86,296 | -17% (2002) | -38% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | -37% (2008) | -55% |
| SPY | Two legs (bought after leg 2) | 10.8% | 10.3% | 97,671 | 93,989 | -16% (2022) | -27% |
| SPY | Bought after either leg | 10.8% | 10.4% | 98,008 | 94,298 | -16% (2022) | -27% |
| SPY | Wait after either leg | 10.7% | 10.3% | 96,722 | 93,131 | -16% (2022) | -27% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | -42% (2008) | -63% |
| Nikkei 225 | Two legs (bought after leg 2) | 4.6% | 4.3% | 36,747 | 34,391 | -15% (2011) | -38% |
| Nikkei 225 | Bought after either leg | 4.3% | 4.1% | 34,974 | 32,832 | -17% (2008) | -41% |
| Nikkei 225 | Wait after either leg | 4.5% | 4.2% | 35,905 | 33,637 | -15% (2011) | -38% |
| KOSPI | Always in | 8.2% | 8.2% | 51,923 | 51,923 | -41% (2008) | -55% |
| KOSPI | Two legs (bought after leg 2) | 8.8% | 8.3% | 58,915 | 55,456 | -14% (2012) | -37% |
| KOSPI | Bought after either leg | 8.8% | 8.3% | 58,970 | 55,505 | -14% (2012) | -37% |
| KOSPI | Wait after either leg | 8.8% | 8.2% | 58,445 | 55,067 | -14% (2012) | -37% |

One account, from the first year to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | -42% (2008) | -83% |
| QQQ | Two legs (bought after leg 2) | 11.9% | 10.4% | 1,079,402 | 903,125 | -21% (2000) | -64% |
| QQQ | Bought after either leg | 11.9% | 10.4% | 1,078,663 | 902,510 | -22% (2001) | -64% |
| QQQ | Wait after either leg | 11.9% | 10.4% | 1,069,659 | 895,019 | -22% (2001) | -62% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | -44% (2002) | -73% |
| DAX | Two legs (bought after leg 2) | 9.7% | 8.4% | 668,415 | 590,814 | -17% (2002) | -39% |
| DAX | Bought after either leg | 9.7% | 8.4% | 669,310 | 591,591 | -16% (2002) | -39% |
| DAX | Wait after either leg | 9.7% | 8.3% | 665,920 | 588,649 | -17% (2002) | -38% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | -37% (2008) | -55% |
| SPY | Two legs (bought after leg 2) | 9.6% | 8.1% | 647,817 | 532,091 | -16% (2022) | -27% |
| SPY | Bought after either leg | 9.6% | 8.1% | 648,960 | 533,025 | -16% (2022) | -27% |
| SPY | Wait after either leg | 9.6% | 8.1% | 645,776 | 530,423 | -16% (2022) | -27% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | Two legs (bought after leg 2) | 4.8% | 4.2% | 185,209 | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | Bought after either leg | 4.8% | 4.2% | 183,608 | 163,509 | -14% (2011) | -40% |
| Nikkei 225 | Wait after either leg | 4.8% | 4.2% | 184,260 | 164,062 | -14% (2011) | -39% |
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | 187,666 | -41% (2008) | -55% |
| KOSPI | Two legs (bought after leg 2) | 9.6% | 9.0% | 234,113 | 221,130 | -14% (2012) | -39% |
| KOSPI | Bought after either leg | 9.6% | 9.0% | 234,172 | 221,182 | -14% (2012) | -39% |
| KOSPI | Wait after either leg | 9.5% | 8.9% | 232,873 | 220,028 | -14% (2012) | -39% |

## 12. Out of sample: indexes the rules were not tuned on

The spec's rules, unchanged, on four markets they were never tuned on, against the same deposits always in the same fund. iShares' MSCI country funds for the UK (EWU), France (EWQ) and Sweden (EWD, for the Nordics; Yahoo's Nordic indexes stop in 2015), in dollars from 1999; iShares STOXX Europe 600 Technology (EXV3.DE) for European tech, in euros from 2009, as it starts in 2008. Their prices include dividends and the fund fee. Costs 0.1% a trade. Same measures as section 1; *Ahead*: periods where Trend + Bear has the higher IRR.

| Fund | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall | Ahead |
|---|---|---|---|---|---|---|---|---|
| UK (EWU) | Always in | 6.2% | 6.2% | 51,978 | 51,978 | -46% (2008) | -64% |  |
| UK (EWU) | Trend only | 6.3% | 6.1% | 56,678 | 54,827 | -16% (2000) | -29% | 6 of 9 |
| UK (EWU) | Trend + Bear | 7.4% | 7.1% | 67,434 | 65,078 | -16% (2000) | -37% | 6 of 9 |
| France (EWQ) | Always in | 6.5% | 6.5% | 58,295 | 58,295 | -42% (2008) | -61% |  |
| France (EWQ) | Trend only | 6.0% | 5.7% | 60,397 | 57,298 | -16% (2016) | -38% | 3 of 9 |
| France (EWQ) | Trend + Bear | 7.7% | 7.2% | 77,186 | 73,438 | -16% (2016) | -39% | 5 of 9 |
| Sweden (EWD) | Always in | 9.4% | 9.4% | 90,034 | 90,034 | -47% (2008) | -74% |  |
| Sweden (EWD) | Trend only | 6.9% | 6.6% | 66,648 | 64,220 | -25% (2016) | -40% | 3 of 9 |
| Sweden (EWD) | Trend + Bear | 8.8% | 8.5% | 87,807 | 84,779 | -25% (2016) | -47% | 3 of 9 |
| Europe tech (EXV3.DE) | Always in | 10.2% | 10.2% | 52,664 | 52,664 | -28% (2022) | -40% |  |
| Europe tech (EXV3.DE) | Trend only | 4.5% | 4.1% | 22,395 | 20,333 | -18% (2025) | -32% | 0 of 5 |
| Europe tech (EXV3.DE) | Trend + Bear | 5.3% | 4.7% | 26,160 | 23,784 | -18% (2025) | -32% | 1 of 5 |

One account, from the first year to today:

| Fund | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| UK (EWU) | Always in | 5.9% | 5.9% | 258,048 | 258,048 | -46% (2008) | -64% |
| UK (EWU) | Trend only | 3.9% | 3.3% | 136,790 | 118,026 | -16% (2000) | -29% |
| UK (EWU) | Trend + Bear | 5.0% | 4.1% | 195,457 | 167,214 | -16% (2000) | -37% |
| France (EWQ) | Always in | 6.1% | 6.1% | 271,337 | 271,337 | -42% (2008) | -61% |
| France (EWQ) | Trend only | 3.5% | 2.5% | 117,794 | 84,689 | -16% (2016) | -38% |
| France (EWQ) | Trend + Bear | 5.0% | 3.7% | 196,248 | 147,118 | -16% (2016) | -40% |
| Sweden (EWD) | Always in | 8.1% | 8.1% | 459,526 | 459,526 | -47% (2008) | -74% |
| Sweden (EWD) | Trend only | 3.5% | 2.6% | 117,207 | 90,760 | -25% (2016) | -51% |
| Sweden (EWD) | Trend + Bear | 5.2% | 3.9% | 209,883 | 164,925 | -25% (2016) | -47% |
| Europe tech (EXV3.DE) | Always in | 10.7% | 10.7% | 214,339 | 214,339 | -28% (2022) | -40% |
| Europe tech (EXV3.DE) | Trend only | 3.7% | 2.4% | 46,107 | 30,320 | -18% (2025) | -33% |
| Europe tech (EXV3.DE) | Trend + Bear | 4.6% | 3.2% | 61,583 | 42,026 | -18% (2025) | -33% |

## 13. Out of sample: emerging markets and Israel

The spec's rules on five more markets, against the same deposits always in the same fund: iShares' or WisdomTree's dollar funds for China (FXI, from 2006), Brazil (EWZ, from 2002), India (EPI, from 2010), Israel (EIS, from 2010) and Turkey (TUR, from 2010). Each test starts the January after the fund has 200 days of prices. Dividends and the fund fee are in the prices; costs 0.1% a trade. Same measures as section 12.

| Fund | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall | Ahead |
|---|---|---|---|---|---|---|---|---|
| China (FXI) | Always in | 3.1% | 3.1% | 20,493 | 20,493 | -48% (2008) | -73% |  |
| China (FXI) | Trend only | 2.7% | 2.1% | 17,494 | 14,053 | -30% (2023) | -44% | 3 of 6 |
| China (FXI) | Trend + Bear | 5.2% | 4.6% | 33,249 | 29,735 | -25% (2023) | -53% | 4 of 6 |
| Brazil (EWZ) | Always in | 6.4% | 6.4% | 97,080 | 97,080 | -55% (2008) | -73% |  |
| Brazil (EWZ) | Trend only | 9.6% | 8.9% | 110,937 | 103,287 | -28% (2022) | -50% | 5 of 8 |
| Brazil (EWZ) | Trend + Bear | 10.7% | 9.9% | 126,558 | 117,645 | -27% (2022) | -55% | 5 of 8 |
| India (EPI) | Always in | 9.7% | 9.7% | 50,350 | 50,350 | -40% (2011) | -53% |  |
| India (EPI) | Trend only | 5.1% | 4.6% | 25,321 | 23,162 | -18% (2013) | -49% | 0 of 5 |
| India (EPI) | Trend + Bear | 7.7% | 7.1% | 39,938 | 37,051 | -18% (2011) | -43% | 1 of 5 |
| Israel (EIS) | Always in | 7.0% | 7.0% | 36,332 | 36,332 | -33% (2011) | -42% |  |
| Israel (EIS) | Trend only | 3.9% | 3.8% | 22,058 | 21,780 | -17% (2022) | -33% | 2 of 5 |
| Israel (EIS) | Trend + Bear | 4.5% | 4.4% | 24,770 | 24,349 | -17% (2022) | -29% | 2 of 5 |
| Turkey (TUR) | Always in | 2.8% | 2.8% | 14,785 | 14,785 | -41% (2018) | -59% |  |
| Turkey (TUR) | Trend only | -2.3% | -2.4% | -9,323 | -9,895 | -25% (2023) | -46% | 1 of 5 |
| Turkey (TUR) | Trend + Bear | 0.3% | 0.1% | 2,024 | 1,263 | -25% (2023) | -42% | 2 of 5 |

One account, from the first year to today:

| Fund | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| China (FXI) | Always in | 1.1% | 1.1% | 16,664 | 16,664 | -48% (2008) | -73% |
| China (FXI) | Trend only | 2.6% | 2.1% | 42,077 | 34,710 | -30% (2023) | -46% |
| China (FXI) | Trend + Bear | 4.6% | 4.0% | 87,161 | 77,364 | -24% (2023) | -53% |
| Brazil (EWZ) | Always in | 5.3% | 5.3% | 161,069 | 161,069 | -54% (2008) | -77% |
| Brazil (EWZ) | Trend only | 5.1% | 3.3% | 153,261 | 110,775 | -27% (2022) | -50% |
| Brazil (EWZ) | Trend + Bear | 7.1% | 4.8% | 256,757 | 194,055 | -27% (2022) | -60% |
| India (EPI) | Always in | 7.3% | 7.3% | 101,354 | 101,354 | -40% (2011) | -53% |
| India (EPI) | Trend only | 4.5% | 3.5% | 51,770 | 39,815 | -17% (2011) | -49% |
| India (EPI) | Trend + Bear | 6.3% | 5.1% | 82,356 | 64,453 | -18% (2011) | -43% |
| Israel (EIS) | Always in | 9.1% | 9.1% | 139,618 | 139,618 | -33% (2011) | -42% |
| Israel (EIS) | Trend only | 7.0% | 7.0% | 94,897 | 94,545 | -16% (2022) | -37% |
| Israel (EIS) | Trend + Bear | 7.5% | 7.4% | 103,845 | 102,930 | -16% (2022) | -33% |
| Turkey (TUR) | Always in | 0.1% | 0.1% | 831 | 831 | -41% (2018) | -72% |
| Turkey (TUR) | Trend only | -3.0% | -3.0% | -23,038 | -23,733 | -25% (2023) | -62% |
| Turkey (TUR) | Trend + Bear | -1.1% | -1.5% | -9,185 | -12,744 | -25% (2023) | -47% |

## 14. One leg at a 30%, 35% or 40% crash

The two legs (the spec before 2026-12-10: a crash 25% below the SMA 200, two legs: 50% of the cash, then all of it 20% below the crash point) against one leg: all the cash in the 5 steps, and each deposit after them bought on arrival, with the crash at 25%, 30%, 35% or 40% below the SMA 200. *Crashes*: closes that cross the crash line after a close above the SMA 200, from the first year. QQQ, the DAX, SPY and the Nikkei from 1999 (section 1 costs), the KOSPI from 2007 (cost 0), and sections 12 and 13's funds (0.1% a trade). *Ahead of the spec*: periods with a higher IRR than Trend + Bear.

| Market | Line | Crashes | Average IRR | After tax | Worst year | Largest fall | Ahead of the spec |
|---|---|---|---|---|---|---|---|
| QQQ | Always in |  | 13.3% | 13.3% | -42% (2008) | -83% |  |
| QQQ | Trend + Bear (two legs) | 3 | 12.8% | 12.3% | -21% (2000) | -64% |  |
| QQQ | One leg at 25% | 3 | 12.4% | 11.8% | -35% (2001) | -72% | 1 of 9 |
| QQQ | One leg at 30% | 3 | 12.4% | 11.8% | -37% (2001) | -71% | 1 of 9 |
| QQQ | One leg at 35% | 3 | 12.8% | 12.2% | -33% (2001) | -69% | 3 of 9 |
| QQQ | One leg at 40% | 2 | 13.1% | 12.5% | -18% (2000) | -57% | 3 of 9 |
| DAX | Always in |  | 7.4% | 7.4% | -44% (2002) | -73% |  |
| DAX | Trend + Bear (two legs) | 5 | 10.4% | 9.8% | -17% (2002) | -39% |  |
| DAX | One leg at 25% | 5 | 10.8% | 10.1% | -21% (2002) | -43% | 4 of 9 |
| DAX | One leg at 30% | 4 | 10.4% | 9.7% | -17% (2002) | -41% | 3 of 9 |
| DAX | One leg at 35% | 2 | 9.5% | 8.9% | -10% (2020) | -35% | 2 of 9 |
| DAX | One leg at 40% | 1 | 9.1% | 8.5% | -13% (2002) | -40% | 2 of 9 |
| SPY | Always in |  | 10.1% | 10.1% | -37% (2008) | -55% |  |
| SPY | Trend + Bear (two legs) | 3 | 10.8% | 10.3% | -16% (2022) | -27% |  |
| SPY | One leg at 25% | 3 | 11.0% | 10.6% | -16% (2022) | -29% | 4 of 9 |
| SPY | One leg at 30% | 1 | 10.4% | 9.9% | -16% (2022) | -29% | 0 of 9 |
| SPY | One leg at 35% | 1 | 10.6% | 10.2% | -16% (2022) | -26% | 2 of 9 |
| SPY | One leg at 40% | 0 | 10.0% | 9.6% | -16% (2022) | -21% | 0 of 9 |
| Nikkei 225 | Always in |  | 7.8% | 7.8% | -42% (2008) | -63% |  |
| Nikkei 225 | Trend + Bear (two legs) | 2 | 4.6% | 4.3% | -15% (2011) | -38% |  |
| Nikkei 225 | One leg at 25% | 2 | 3.6% | 3.3% | -34% (2008) | -54% | 2 of 9 |
| Nikkei 225 | One leg at 30% | 1 | 5.1% | 4.8% | -15% (2011) | -34% | 2 of 9 |
| Nikkei 225 | One leg at 35% | 1 | 5.1% | 4.8% | -15% (2011) | -34% | 2 of 9 |
| Nikkei 225 | One leg at 40% | 1 | 5.2% | 4.9% | -15% (2011) | -34% | 2 of 9 |
| KOSPI | Always in |  | 8.2% | 8.2% | -41% (2008) | -55% |  |
| KOSPI | Trend + Bear (two legs) | 3 | 8.8% | 8.3% | -14% (2012) | -37% |  |
| KOSPI | One leg at 25% | 3 | 9.5% | 8.9% | -14% (2012) | -37% | 3 of 6 |
| KOSPI | One leg at 30% | 1 | 8.2% | 7.7% | -14% (2012) | -37% | 1 of 6 |
| KOSPI | One leg at 35% | 1 | 8.2% | 7.7% | -14% (2012) | -37% | 1 of 6 |
| KOSPI | One leg at 40% | 1 | 8.2% | 7.7% | -14% (2012) | -37% | 1 of 6 |
| UK | Always in |  | 6.2% | 6.2% | -46% (2008) | -64% |  |
| UK | Trend + Bear (two legs) | 2 | 6.9% | 6.7% | -16% (2000) | -38% |  |
| UK | One leg at 25% | 2 | 7.0% | 6.8% | -16% (2000) | -41% | 2 of 9 |
| UK | One leg at 30% | 2 | 7.4% | 7.1% | -16% (2000) | -36% | 4 of 9 |
| UK | One leg at 35% | 2 | 7.4% | 7.1% | -16% (2000) | -36% | 4 of 9 |
| UK | One leg at 40% | 1 | 6.9% | 6.6% | -16% (2000) | -35% | 2 of 9 |
| France | Always in |  | 6.5% | 6.5% | -42% (2008) | -61% |  |
| France | Trend + Bear (two legs) | 5 | 7.3% | 6.9% | -16% (2016) | -42% |  |
| France | One leg at 25% | 5 | 8.4% | 7.9% | -16% (2016) | -41% | 7 of 9 |
| France | One leg at 30% | 2 | 7.5% | 7.0% | -16% (2016) | -41% | 3 of 9 |
| France | One leg at 35% | 1 | 6.6% | 6.2% | -16% (2016) | -41% | 1 of 9 |
| France | One leg at 40% | 1 | 6.5% | 6.1% | -16% (2016) | -42% | 1 of 9 |
| Sweden | Always in |  | 9.4% | 9.4% | -47% (2008) | -74% |  |
| Sweden | Trend + Bear (two legs) | 6 | 8.2% | 7.9% | -25% (2016) | -52% |  |
| Sweden | One leg at 25% | 6 | 8.3% | 7.9% | -25% (2016) | -60% | 5 of 9 |
| Sweden | One leg at 30% | 3 | 7.9% | 7.6% | -25% (2016) | -58% | 3 of 9 |
| Sweden | One leg at 35% | 3 | 8.4% | 8.0% | -25% (2016) | -48% | 4 of 9 |
| Sweden | One leg at 40% | 1 | 8.1% | 7.7% | -25% (2016) | -41% | 3 of 9 |
| Europe tech | Always in |  | 10.2% | 10.2% | -28% (2022) | -40% |  |
| Europe tech | Trend + Bear (two legs) | 2 | 5.0% | 4.6% | -18% (2025) | -32% |  |
| Europe tech | One leg at 25% | 2 | 5.8% | 5.2% | -18% (2025) | -32% | 3 of 5 |
| Europe tech | One leg at 30% | 0 | 4.7% | 4.2% | -18% (2025) | -32% | 1 of 5 |
| Europe tech | One leg at 35% | 0 | 4.7% | 4.2% | -18% (2025) | -32% | 1 of 5 |
| Europe tech | One leg at 40% | 0 | 4.5% | 4.1% | -18% (2025) | -32% | 0 of 5 |
| China | Always in |  | 3.1% | 3.1% | -48% (2008) | -73% |  |
| China | Trend + Bear (two legs) | 4 | 5.2% | 4.6% | -23% (2023) | -41% |  |
| China | One leg at 25% | 4 | 4.5% | 3.9% | -23% (2023) | -51% | 3 of 6 |
| China | One leg at 30% | 2 | 3.1% | 2.5% | -23% (2023) | -51% | 0 of 6 |
| China | One leg at 35% | 1 | 3.5% | 2.9% | -30% (2023) | -51% | 0 of 6 |
| China | One leg at 40% | 1 | 4.2% | 3.6% | -30% (2023) | -44% | 1 of 6 |
| Brazil | Always in |  | 6.4% | 6.4% | -55% (2008) | -73% |  |
| Brazil | Trend + Bear (two legs) | 5 | 11.8% | 10.9% | -27% (2022) | -50% |  |
| Brazil | One leg at 25% | 5 | 10.1% | 9.3% | -40% (2015) | -62% | 1 of 8 |
| Brazil | One leg at 30% | 4 | 9.5% | 8.7% | -37% (2015) | -61% | 0 of 8 |
| Brazil | One leg at 35% | 4 | 13.0% | 12.1% | -27% (2022) | -50% | 4 of 8 |
| Brazil | One leg at 40% | 3 | 13.2% | 12.4% | -27% (2022) | -50% | 4 of 8 |
| India | Always in |  | 9.7% | 9.7% | -40% (2011) | -53% |  |
| India | Trend + Bear (two legs) | 3 | 6.9% | 6.3% | -18% (2011) | -41% |  |
| India | One leg at 25% | 3 | 8.8% | 8.2% | -19% (2011) | -32% | 4 of 5 |
| India | One leg at 30% | 1 | 7.4% | 6.9% | -18% (2013) | -49% | 2 of 5 |
| India | One leg at 35% | 1 | 7.7% | 7.1% | -18% (2013) | -49% | 2 of 5 |
| India | One leg at 40% | 1 | 7.7% | 7.1% | -18% (2013) | -49% | 2 of 5 |
| Israel | Always in |  | 7.0% | 7.0% | -33% (2011) | -42% |  |
| Israel | Trend + Bear (two legs) | 2 | 4.6% | 4.5% | -17% (2022) | -28% |  |
| Israel | One leg at 25% | 2 | 5.5% | 5.3% | -17% (2022) | -27% | 3 of 5 |
| Israel | One leg at 30% | 1 | 5.6% | 5.4% | -17% (2022) | -27% | 2 of 5 |
| Israel | One leg at 35% | 0 | 3.9% | 3.8% | -17% (2022) | -33% | 0 of 5 |
| Israel | One leg at 40% | 0 | 3.9% | 3.8% | -17% (2022) | -33% | 0 of 5 |
| Turkey | Always in |  | 2.8% | 2.8% | -41% (2018) | -59% |  |
| Turkey | Trend + Bear (two legs) | 5 | -0.9% | -1.1% | -25% (2023) | -47% |  |
| Turkey | One leg at 25% | 5 | -0.3% | -0.5% | -29% (2011) | -47% | 4 of 5 |
| Turkey | One leg at 30% | 2 | -1.1% | -1.3% | -29% (2011) | -46% | 1 of 5 |
| Turkey | One leg at 35% | 1 | -1.2% | -1.3% | -25% (2023) | -46% | 1 of 5 |
| Turkey | One leg at 40% | 1 | -1.2% | -1.3% | -25% (2023) | -46% | 1 of 5 |

One account, from the first year to today:

| Market | Line | IRR | After tax | Profit after tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | -42% (2008) | -83% |
| QQQ | Trend + Bear (two legs) | 11.9% | 10.4% | 903,125 | -21% (2000) | -64% |
| QQQ | One leg at 25% | 11.7% | 10.3% | 857,523 | -35% (2001) | -72% |
| QQQ | One leg at 30% | 11.7% | 10.3% | 859,248 | -37% (2001) | -71% |
| QQQ | One leg at 35% | 11.9% | 10.4% | 894,286 | -33% (2001) | -69% |
| QQQ | One leg at 40% | 12.1% | 10.6% | 938,234 | -18% (2000) | -57% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | -44% (2002) | -73% |
| DAX | Trend + Bear (two legs) | 9.7% | 8.4% | 590,814 | -17% (2002) | -39% |
| DAX | One leg at 25% | 10.3% | 8.9% | 669,923 | -21% (2002) | -43% |
| DAX | One leg at 30% | 9.9% | 8.5% | 605,001 | -17% (2002) | -41% |
| DAX | One leg at 35% | 8.7% | 7.4% | 462,102 | -9% (2018) | -35% |
| DAX | One leg at 40% | 8.4% | 7.2% | 435,151 | -13% (2002) | -40% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | -37% (2008) | -55% |
| SPY | Trend + Bear (two legs) | 9.6% | 8.1% | 532,091 | -16% (2022) | -27% |
| SPY | One leg at 25% | 9.8% | 8.3% | 562,038 | -16% (2022) | -29% |
| SPY | One leg at 30% | 9.2% | 7.7% | 481,770 | -16% (2022) | -29% |
| SPY | One leg at 35% | 9.3% | 7.8% | 500,368 | -16% (2022) | -26% |
| SPY | One leg at 40% | 9.0% | 7.6% | 460,747 | -16% (2022) | -21% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | -42% (2008) | -66% |
| Nikkei 225 | Trend + Bear (two legs) | 4.8% | 4.2% | 164,866 | -14% (2011) | -40% |
| Nikkei 225 | One leg at 25% | 4.1% | 3.6% | 131,697 | -33% (2008) | -54% |
| Nikkei 225 | One leg at 30% | 5.3% | 4.6% | 194,231 | -14% (2011) | -34% |
| Nikkei 225 | One leg at 35% | 5.3% | 4.6% | 194,231 | -14% (2011) | -34% |
| Nikkei 225 | One leg at 40% | 5.4% | 4.7% | 197,067 | -14% (2011) | -34% |
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | -41% (2008) | -55% |
| KOSPI | Trend + Bear (two legs) | 9.6% | 9.0% | 221,130 | -14% (2012) | -39% |
| KOSPI | One leg at 25% | 10.1% | 9.5% | 244,320 | -14% (2012) | -39% |
| KOSPI | One leg at 30% | 9.0% | 8.4% | 199,266 | -14% (2012) | -39% |
| KOSPI | One leg at 35% | 9.0% | 8.4% | 199,266 | -14% (2012) | -39% |
| KOSPI | One leg at 40% | 9.0% | 8.4% | 199,266 | -14% (2012) | -39% |
| UK | Always in | 5.9% | 5.9% | 258,048 | -46% (2008) | -64% |
| UK | Trend + Bear (two legs) | 4.4% | 3.7% | 142,557 | -16% (2000) | -38% |
| UK | One leg at 25% | 4.6% | 3.9% | 150,548 | -16% (2000) | -41% |
| UK | One leg at 30% | 4.9% | 4.1% | 164,278 | -16% (2000) | -36% |
| UK | One leg at 35% | 4.9% | 4.1% | 164,278 | -16% (2000) | -36% |
| UK | One leg at 40% | 4.2% | 3.5% | 132,636 | -16% (2000) | -35% |
| France | Always in | 6.1% | 6.1% | 271,337 | -42% (2008) | -61% |
| France | Trend + Bear (two legs) | 4.7% | 3.4% | 132,035 | -16% (2016) | -42% |
| France | One leg at 25% | 5.6% | 4.2% | 181,248 | -16% (2016) | -41% |
| France | One leg at 30% | 5.1% | 3.8% | 155,690 | -16% (2016) | -41% |
| France | One leg at 35% | 3.8% | 2.7% | 97,983 | -16% (2016) | -41% |
| France | One leg at 40% | 3.8% | 2.7% | 96,777 | -16% (2016) | -42% |
| Sweden | Always in | 8.1% | 8.1% | 459,526 | -47% (2008) | -74% |
| Sweden | Trend + Bear (two legs) | 4.5% | 3.4% | 132,998 | -25% (2016) | -52% |
| Sweden | One leg at 25% | 4.5% | 3.4% | 132,774 | -25% (2016) | -60% |
| Sweden | One leg at 30% | 4.1% | 3.1% | 116,387 | -25% (2016) | -58% |
| Sweden | One leg at 35% | 4.4% | 3.2% | 127,428 | -25% (2016) | -51% |
| Sweden | One leg at 40% | 4.3% | 3.2% | 122,862 | -25% (2016) | -51% |
| Europe tech | Always in | 10.7% | 10.7% | 214,339 | -28% (2022) | -40% |
| Europe tech | Trend + Bear (two legs) | 4.4% | 3.0% | 39,354 | -18% (2025) | -33% |
| Europe tech | One leg at 25% | 5.2% | 3.6% | 49,787 | -18% (2025) | -33% |
| Europe tech | One leg at 30% | 3.8% | 2.5% | 31,855 | -18% (2025) | -33% |
| Europe tech | One leg at 35% | 3.8% | 2.5% | 31,855 | -18% (2025) | -33% |
| Europe tech | One leg at 40% | 3.7% | 2.4% | 30,320 | -18% (2025) | -33% |
| China | Always in | 1.1% | 1.1% | 16,664 | -48% (2008) | -73% |
| China | Trend + Bear (two legs) | 4.4% | 3.8% | 72,513 | -23% (2023) | -42% |
| China | One leg at 25% | 3.9% | 3.2% | 58,987 | -23% (2023) | -51% |
| China | One leg at 30% | 2.9% | 2.3% | 40,290 | -23% (2023) | -51% |
| China | One leg at 35% | 2.8% | 2.3% | 38,696 | -30% (2023) | -51% |
| China | One leg at 40% | 3.2% | 2.5% | 43,964 | -30% (2023) | -46% |
| Brazil | Always in | 5.3% | 5.3% | 161,069 | -54% (2008) | -77% |
| Brazil | Trend + Bear (two legs) | 7.7% | 5.1% | 227,650 | -27% (2022) | -61% |
| Brazil | One leg at 25% | 6.3% | 4.0% | 154,462 | -40% (2015) | -67% |
| Brazil | One leg at 30% | 5.8% | 3.5% | 130,167 | -37% (2015) | -70% |
| Brazil | One leg at 35% | 8.8% | 5.9% | 289,193 | -27% (2022) | -50% |
| Brazil | One leg at 40% | 8.4% | 5.5% | 260,073 | -27% (2022) | -50% |
| India | Always in | 7.3% | 7.3% | 101,354 | -40% (2011) | -53% |
| India | Trend + Bear (two legs) | 5.7% | 4.6% | 55,357 | -18% (2011) | -41% |
| India | One leg at 25% | 6.9% | 5.6% | 72,669 | -19% (2011) | -32% |
| India | One leg at 30% | 6.3% | 5.0% | 62,918 | -17% (2011) | -49% |
| India | One leg at 35% | 6.4% | 5.2% | 65,334 | -17% (2011) | -49% |
| India | One leg at 40% | 6.4% | 5.2% | 65,334 | -17% (2011) | -49% |
| Israel | Always in | 9.1% | 9.1% | 139,618 | -33% (2011) | -42% |
| Israel | Trend + Bear (two legs) | 7.6% | 7.5% | 105,173 | -16% (2022) | -32% |
| Israel | One leg at 25% | 8.2% | 8.0% | 116,748 | -16% (2022) | -31% |
| Israel | One leg at 30% | 8.3% | 8.1% | 118,549 | -16% (2022) | -31% |
| Israel | One leg at 35% | 7.0% | 7.0% | 94,545 | -16% (2022) | -37% |
| Israel | One leg at 40% | 7.0% | 7.0% | 94,545 | -16% (2022) | -37% |
| Turkey | Always in | 0.1% | 0.1% | 831 | -41% (2018) | -72% |
| Turkey | Trend + Bear (two legs) | -1.5% | -1.9% | -15,669 | -25% (2023) | -52% |
| Turkey | One leg at 25% | -1.3% | -1.7% | -14,480 | -29% (2011) | -56% |
| Turkey | One leg at 30% | -1.8% | -2.1% | -17,656 | -29% (2011) | -54% |
| Turkey | One leg at 35% | -1.6% | -2.0% | -16,332 | -25% (2023) | -52% |
| Turkey | One leg at 40% | -1.6% | -2.0% | -16,332 | -25% (2023) | -52% |

## 15. A price ladder instead of the legs

The bear buys one step at each of 25%, 35%, 40%, 45% and 50% (*Ladder 25-45*: 25%, 30%, 35%, 40% and 45%) below the SMA 200 of the crash's first day, at the close that reaches it (several on one day if the price gaps), with no rebound and no days between steps. *Equal*: each step buys the cash divided by the steps left. *Rising*: weights 1, 2, 3, 4 and 5, each step buying cash × its weight / the weights left. Deposits after the 5th step wait for the bear's end (*deposits bought*: bought the day they arrive); steps not reached are dropped there. Same markets and costs as section 14. *Steps*: ladder steps bought in the one account.

| Market | Line | Average IRR | After tax | Worst year | Largest fall | Ahead of the spec |
|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | -42% (2008) | -83% |  |
| QQQ | Trend + Bear (two legs) | 12.8% | 12.3% | -21% (2000) | -64% |  |
| QQQ | Ladder, equal | 12.4% | 11.9% | -26% (2001) | -63% | 1 of 9 |
| QQQ | Ladder 25-45, equal | 12.4% | 11.9% | -30% (2001) | -64% | 1 of 9 |
| QQQ | Ladder, equal, deposits bought | 12.5% | 11.9% | -25% (2001) | -66% | 1 of 9 |
| QQQ | Ladder 25-45, equal, deposits bought | 12.5% | 11.9% | -29% (2001) | -68% | 1 of 9 |
| QQQ | Ladder, rising | 12.4% | 11.9% | -23% (2001) | -61% | 2 of 9 |
| DAX | Always in | 7.4% | 7.4% | -44% (2002) | -73% |  |
| DAX | Trend + Bear (two legs) | 10.4% | 9.8% | -17% (2002) | -39% |  |
| DAX | Ladder, equal | 10.7% | 10.1% | -9% (2018) | -30% | 2 of 9 |
| DAX | Ladder 25-45, equal | 10.8% | 10.2% | -11% (2002) | -33% | 4 of 9 |
| DAX | Ladder, equal, deposits bought | 10.8% | 10.2% | -9% (2018) | -30% | 2 of 9 |
| DAX | Ladder 25-45, equal, deposits bought | 10.8% | 10.2% | -12% (2002) | -35% | 4 of 9 |
| DAX | Ladder, rising | 10.5% | 9.9% | -9% (2018) | -26% | 2 of 9 |
| SPY | Always in | 10.1% | 10.1% | -37% (2008) | -55% |  |
| SPY | Trend + Bear (two legs) | 10.8% | 10.3% | -16% (2022) | -27% |  |
| SPY | Ladder, equal | 11.1% | 10.7% | -16% (2022) | -21% | 6 of 9 |
| SPY | Ladder 25-45, equal | 11.3% | 10.8% | -16% (2022) | -22% | 6 of 9 |
| SPY | Ladder, equal, deposits bought | 11.1% | 10.7% | -16% (2022) | -21% | 6 of 9 |
| SPY | Ladder 25-45, equal, deposits bought | 11.3% | 10.8% | -16% (2022) | -22% | 6 of 9 |
| SPY | Ladder, rising | 10.9% | 10.5% | -16% (2022) | -21% | 2 of 9 |
| Nikkei 225 | Always in | 7.8% | 7.8% | -42% (2008) | -63% |  |
| Nikkei 225 | Trend + Bear (two legs) | 4.6% | 4.3% | -15% (2011) | -38% |  |
| Nikkei 225 | Ladder, equal | 4.8% | 4.5% | -15% (2011) | -34% | 1 of 9 |
| Nikkei 225 | Ladder 25-45, equal | 4.4% | 4.2% | -15% (2011) | -36% | 1 of 9 |
| Nikkei 225 | Ladder, equal, deposits bought | 4.9% | 4.6% | -15% (2011) | -34% | 2 of 9 |
| Nikkei 225 | Ladder 25-45, equal, deposits bought | 4.6% | 4.3% | -15% (2011) | -37% | 1 of 9 |
| Nikkei 225 | Ladder, rising | 5.0% | 4.7% | -15% (2011) | -34% | 2 of 9 |
| KOSPI | Always in | 8.2% | 8.2% | -41% (2008) | -55% |  |
| KOSPI | Trend + Bear (two legs) | 8.8% | 8.3% | -14% (2012) | -37% |  |
| KOSPI | Ladder, equal | 8.6% | 8.1% | -14% (2012) | -37% | 3 of 6 |
| KOSPI | Ladder 25-45, equal | 8.7% | 8.2% | -14% (2012) | -37% | 3 of 6 |
| KOSPI | Ladder, equal, deposits bought | 8.6% | 8.1% | -14% (2012) | -37% | 3 of 6 |
| KOSPI | Ladder 25-45, equal, deposits bought | 8.7% | 8.2% | -14% (2012) | -37% | 3 of 6 |
| KOSPI | Ladder, rising | 8.0% | 7.6% | -14% (2012) | -37% | 0 of 6 |
| UK | Always in | 6.2% | 6.2% | -46% (2008) | -64% |  |
| UK | Trend + Bear (two legs) | 6.9% | 6.7% | -16% (2000) | -38% |  |
| UK | Ladder, equal | 7.3% | 7.0% | -16% (2000) | -34% | 4 of 9 |
| UK | Ladder 25-45, equal | 7.0% | 6.7% | -16% (2000) | -38% | 2 of 9 |
| UK | Ladder, equal, deposits bought | 7.3% | 7.1% | -16% (2000) | -34% | 4 of 9 |
| UK | Ladder 25-45, equal, deposits bought | 7.1% | 6.9% | -16% (2000) | -39% | 2 of 9 |
| UK | Ladder, rising | 7.4% | 7.1% | -16% (2000) | -30% | 2 of 9 |
| France | Always in | 6.5% | 6.5% | -42% (2008) | -61% |  |
| France | Trend + Bear (two legs) | 7.3% | 6.9% | -16% (2016) | -42% |  |
| France | Ladder, equal | 7.4% | 7.0% | -16% (2016) | -38% | 3 of 9 |
| France | Ladder 25-45, equal | 7.2% | 6.8% | -16% (2016) | -42% | 3 of 9 |
| France | Ladder, equal, deposits bought | 7.5% | 7.1% | -16% (2016) | -38% | 3 of 9 |
| France | Ladder 25-45, equal, deposits bought | 7.3% | 6.9% | -16% (2016) | -43% | 3 of 9 |
| France | Ladder, rising | 7.3% | 6.8% | -16% (2016) | -38% | 2 of 9 |
| Sweden | Always in | 9.4% | 9.4% | -47% (2008) | -74% |  |
| Sweden | Trend + Bear (two legs) | 8.2% | 7.9% | -25% (2016) | -52% |  |
| Sweden | Ladder, equal | 8.7% | 8.4% | -25% (2016) | -45% | 3 of 9 |
| Sweden | Ladder 25-45, equal | 8.4% | 8.1% | -25% (2016) | -48% | 3 of 9 |
| Sweden | Ladder, equal, deposits bought | 9.0% | 8.7% | -25% (2016) | -46% | 3 of 9 |
| Sweden | Ladder 25-45, equal, deposits bought | 8.7% | 8.4% | -25% (2016) | -49% | 3 of 9 |
| Sweden | Ladder, rising | 8.7% | 8.3% | -25% (2016) | -42% | 3 of 9 |
| Europe tech | Always in | 10.2% | 10.2% | -28% (2022) | -40% |  |
| Europe tech | Trend + Bear (two legs) | 5.0% | 4.6% | -18% (2025) | -32% |  |
| Europe tech | Ladder, equal | 5.3% | 4.8% | -18% (2025) | -32% | 3 of 5 |
| Europe tech | Ladder 25-45, equal | 5.4% | 4.8% | -18% (2025) | -32% | 3 of 5 |
| Europe tech | Ladder, equal, deposits bought | 5.3% | 4.8% | -18% (2025) | -32% | 3 of 5 |
| Europe tech | Ladder 25-45, equal, deposits bought | 5.4% | 4.8% | -18% (2025) | -32% | 3 of 5 |
| Europe tech | Ladder, rising | 4.9% | 4.4% | -18% (2025) | -32% | 1 of 5 |
| China | Always in | 3.1% | 3.1% | -48% (2008) | -73% |  |
| China | Trend + Bear (two legs) | 5.2% | 4.6% | -23% (2023) | -41% |  |
| China | Ladder, equal | 5.2% | 4.6% | -25% (2023) | -53% | 2 of 6 |
| China | Ladder 25-45, equal | 5.0% | 4.5% | -23% (2023) | -55% | 2 of 6 |
| China | Ladder, equal, deposits bought | 5.4% | 4.8% | -25% (2023) | -53% | 2 of 6 |
| China | Ladder 25-45, equal, deposits bought | 5.3% | 4.7% | -23% (2023) | -55% | 2 of 6 |
| China | Ladder, rising | 5.3% | 4.7% | -25% (2023) | -50% | 2 of 6 |
| Brazil | Always in | 6.4% | 6.4% | -55% (2008) | -73% |  |
| Brazil | Trend + Bear (two legs) | 11.8% | 10.9% | -27% (2022) | -50% |  |
| Brazil | Ladder, equal | 10.4% | 9.6% | -27% (2022) | -54% | 3 of 8 |
| Brazil | Ladder 25-45, equal | 9.1% | 8.4% | -27% (2022) | -57% | 0 of 8 |
| Brazil | Ladder, equal, deposits bought | 10.9% | 10.1% | -27% (2022) | -54% | 5 of 8 |
| Brazil | Ladder 25-45, equal, deposits bought | 9.7% | 8.9% | -27% (2022) | -57% | 1 of 8 |
| Brazil | Ladder, rising | 11.2% | 10.4% | -27% (2022) | -50% | 4 of 8 |
| India | Always in | 9.7% | 9.7% | -40% (2011) | -53% |  |
| India | Trend + Bear (two legs) | 6.9% | 6.3% | -18% (2011) | -41% |  |
| India | Ladder, equal | 7.7% | 7.2% | -18% (2011) | -43% | 3 of 5 |
| India | Ladder 25-45, equal | 8.2% | 7.6% | -18% (2011) | -43% | 3 of 5 |
| India | Ladder, equal, deposits bought | 7.7% | 7.2% | -18% (2011) | -43% | 3 of 5 |
| India | Ladder 25-45, equal, deposits bought | 8.2% | 7.6% | -18% (2011) | -43% | 3 of 5 |
| India | Ladder, rising | 6.8% | 6.3% | -17% (2011) | -47% | 2 of 5 |
| Israel | Always in | 7.0% | 7.0% | -33% (2011) | -42% |  |
| Israel | Trend + Bear (two legs) | 4.6% | 4.5% | -17% (2022) | -28% |  |
| Israel | Ladder, equal | 4.5% | 4.4% | -17% (2022) | -29% | 1 of 5 |
| Israel | Ladder 25-45, equal | 5.3% | 5.2% | -17% (2022) | -27% | 3 of 5 |
| Israel | Ladder, equal, deposits bought | 4.5% | 4.4% | -17% (2022) | -29% | 1 of 5 |
| Israel | Ladder 25-45, equal, deposits bought | 5.3% | 5.2% | -17% (2022) | -27% | 3 of 5 |
| Israel | Ladder, rising | 4.1% | 4.0% | -17% (2022) | -32% | 0 of 5 |
| Turkey | Always in | 2.8% | 2.8% | -41% (2018) | -59% |  |
| Turkey | Trend + Bear (two legs) | -0.9% | -1.1% | -25% (2023) | -47% |  |
| Turkey | Ladder, equal | -0.1% | -0.3% | -25% (2023) | -42% | 2 of 5 |
| Turkey | Ladder 25-45, equal | 0.0% | -0.2% | -25% (2023) | -42% | 3 of 5 |
| Turkey | Ladder, equal, deposits bought | 0.0% | -0.2% | -25% (2023) | -42% | 2 of 5 |
| Turkey | Ladder 25-45, equal, deposits bought | 0.1% | -0.1% | -25% (2023) | -42% | 3 of 5 |
| Turkey | Ladder, rising | -0.5% | -0.7% | -25% (2023) | -43% | 2 of 5 |

One account, from the first year to today:

| Market | Line | IRR | After tax | Profit after tax | Largest fall | Steps |
|---|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | -83% |  |
| QQQ | Trend + Bear (two legs) | 11.9% | 10.4% | 903,125 | -64% |  |
| QQQ | Ladder, equal | 11.7% | 10.3% | 860,896 | -63% | 11 |
| QQQ | Ladder 25-45, equal | 11.7% | 10.3% | 864,046 | -64% | 13 |
| QQQ | Ladder, equal, deposits bought | 11.7% | 10.3% | 865,728 | -66% | 11 |
| QQQ | Ladder 25-45, equal, deposits bought | 11.7% | 10.3% | 868,136 | -68% | 13 |
| QQQ | Ladder, rising | 11.7% | 10.2% | 858,341 | -61% | 11 |
| DAX | Always in | 7.8% | 7.8% | 427,258 | -73% |  |
| DAX | Trend + Bear (two legs) | 9.7% | 8.4% | 590,814 | -39% |  |
| DAX | Ladder, equal | 9.7% | 8.3% | 585,902 | -30% | 12 |
| DAX | Ladder 25-45, equal | 10.1% | 8.6% | 634,403 | -33% | 15 |
| DAX | Ladder, equal, deposits bought | 9.7% | 8.3% | 587,134 | -30% | 12 |
| DAX | Ladder 25-45, equal, deposits bought | 10.1% | 8.6% | 636,340 | -35% | 15 |
| DAX | Ladder, rising | 9.3% | 7.9% | 535,641 | -26% | 12 |
| SPY | Always in | 10.7% | 10.7% | 831,500 | -55% |  |
| SPY | Trend + Bear (two legs) | 9.6% | 8.1% | 532,091 | -27% |  |
| SPY | Ladder, equal | 9.9% | 8.3% | 565,875 | -21% | 6 |
| SPY | Ladder 25-45, equal | 9.9% | 8.3% | 571,053 | -22% | 7 |
| SPY | Ladder, equal, deposits bought | 9.9% | 8.3% | 565,875 | -21% | 6 |
| SPY | Ladder 25-45, equal, deposits bought | 9.9% | 8.3% | 571,607 | -22% | 7 |
| SPY | Ladder, rising | 9.7% | 8.1% | 538,703 | -21% | 6 |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | -66% |  |
| Nikkei 225 | Trend + Bear (two legs) | 4.8% | 4.2% | 164,866 | -40% |  |
| Nikkei 225 | Ladder, equal | 5.1% | 4.4% | 182,014 | -34% | 6 |
| Nikkei 225 | Ladder 25-45, equal | 4.9% | 4.3% | 169,585 | -36% | 6 |
| Nikkei 225 | Ladder, equal, deposits bought | 5.1% | 4.5% | 182,995 | -34% | 6 |
| Nikkei 225 | Ladder 25-45, equal, deposits bought | 4.9% | 4.3% | 170,566 | -37% | 6 |
| Nikkei 225 | Ladder, rising | 5.3% | 4.6% | 192,251 | -34% | 6 |
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | -55% |  |
| KOSPI | Trend + Bear (two legs) | 9.6% | 9.0% | 221,130 | -39% |  |
| KOSPI | Ladder, equal | 9.5% | 9.0% | 221,169 | -39% | 5 |
| KOSPI | Ladder 25-45, equal | 9.6% | 9.0% | 222,600 | -39% | 6 |
| KOSPI | Ladder, equal, deposits bought | 9.5% | 9.0% | 221,169 | -39% | 5 |
| KOSPI | Ladder 25-45, equal, deposits bought | 9.6% | 9.0% | 222,600 | -39% | 6 |
| KOSPI | Ladder, rising | 9.0% | 8.5% | 201,921 | -39% | 5 |
| UK | Always in | 5.9% | 5.9% | 258,048 | -64% |  |
| UK | Trend + Bear (two legs) | 4.4% | 3.7% | 142,557 | -38% |  |
| UK | Ladder, equal | 4.8% | 4.0% | 157,628 | -35% | 7 |
| UK | Ladder 25-45, equal | 4.8% | 4.0% | 157,992 | -39% | 8 |
| UK | Ladder, equal, deposits bought | 4.8% | 4.0% | 158,204 | -35% | 7 |
| UK | Ladder 25-45, equal, deposits bought | 4.8% | 4.0% | 159,023 | -39% | 8 |
| UK | Ladder, rising | 4.8% | 3.9% | 157,355 | -30% | 7 |
| France | Always in | 6.1% | 6.1% | 271,337 | -61% |  |
| France | Trend + Bear (two legs) | 4.7% | 3.4% | 132,035 | -42% |  |
| France | Ladder, equal | 4.6% | 3.3% | 129,822 | -39% | 9 |
| France | Ladder 25-45, equal | 4.8% | 3.5% | 137,035 | -43% | 10 |
| France | Ladder, equal, deposits bought | 4.6% | 3.4% | 130,304 | -39% | 9 |
| France | Ladder 25-45, equal, deposits bought | 4.8% | 3.5% | 137,904 | -43% | 10 |
| France | Ladder, rising | 4.4% | 3.2% | 120,930 | -38% | 9 |
| Sweden | Always in | 8.1% | 8.1% | 459,526 | -74% |  |
| Sweden | Trend + Bear (two legs) | 4.5% | 3.4% | 132,998 | -52% |  |
| Sweden | Ladder, equal | 5.1% | 3.8% | 161,374 | -47% | 17 |
| Sweden | Ladder 25-45, equal | 4.9% | 3.7% | 152,320 | -49% | 19 |
| Sweden | Ladder, equal, deposits bought | 5.2% | 3.9% | 163,996 | -47% | 17 |
| Sweden | Ladder 25-45, equal, deposits bought | 5.0% | 3.8% | 155,511 | -49% | 19 |
| Sweden | Ladder, rising | 4.9% | 3.6% | 149,637 | -49% | 17 |
| Europe tech | Always in | 10.7% | 10.7% | 214,339 | -40% |  |
| Europe tech | Trend + Bear (two legs) | 4.4% | 3.0% | 39,354 | -33% |  |
| Europe tech | Ladder, equal | 4.6% | 3.2% | 42,281 | -33% | 6 |
| Europe tech | Ladder 25-45, equal | 4.7% | 3.2% | 42,736 | -33% | 7 |
| Europe tech | Ladder, equal, deposits bought | 4.6% | 3.2% | 42,281 | -33% | 6 |
| Europe tech | Ladder 25-45, equal, deposits bought | 4.7% | 3.2% | 42,964 | -33% | 7 |
| Europe tech | Ladder, rising | 4.1% | 2.7% | 34,951 | -33% | 6 |
| China | Always in | 1.1% | 1.1% | 16,664 | -73% |  |
| China | Trend + Bear (two legs) | 4.4% | 3.8% | 72,513 | -42% |  |
| China | Ladder, equal | 4.7% | 4.1% | 80,261 | -53% | 11 |
| China | Ladder 25-45, equal | 4.8% | 4.2% | 82,393 | -55% | 12 |
| China | Ladder, equal, deposits bought | 4.7% | 4.1% | 81,372 | -53% | 11 |
| China | Ladder 25-45, equal, deposits bought | 4.8% | 4.2% | 83,893 | -55% | 12 |
| China | Ladder, rising | 4.6% | 4.0% | 78,609 | -50% | 11 |
| Brazil | Always in | 5.3% | 5.3% | 161,069 | -77% |  |
| Brazil | Trend + Bear (two legs) | 7.7% | 5.1% | 227,650 | -61% |  |
| Brazil | Ladder, equal | 7.2% | 4.8% | 198,951 | -59% | 21 |
| Brazil | Ladder 25-45, equal | 6.0% | 4.0% | 146,689 | -62% | 21 |
| Brazil | Ladder, equal, deposits bought | 7.3% | 4.9% | 204,479 | -59% | 21 |
| Brazil | Ladder 25-45, equal, deposits bought | 6.1% | 4.1% | 151,475 | -62% | 21 |
| Brazil | Ladder, rising | 8.0% | 5.4% | 241,237 | -58% | 21 |
| India | Always in | 7.3% | 7.3% | 101,354 | -53% |  |
| India | Trend + Bear (two legs) | 5.7% | 4.6% | 55,357 | -41% |  |
| India | Ladder, equal | 6.4% | 5.2% | 65,192 | -43% | 5 |
| India | Ladder 25-45, equal | 6.8% | 5.5% | 70,732 | -43% | 6 |
| India | Ladder, equal, deposits bought | 6.4% | 5.2% | 65,192 | -43% | 5 |
| India | Ladder 25-45, equal, deposits bought | 6.8% | 5.5% | 70,732 | -43% | 6 |
| India | Ladder, rising | 5.8% | 4.6% | 56,766 | -47% | 5 |
| Israel | Always in | 9.1% | 9.1% | 139,618 | -42% |  |
| Israel | Trend + Bear (two legs) | 7.6% | 7.5% | 105,173 | -32% |  |
| Israel | Ladder, equal | 7.5% | 7.4% | 102,930 | -33% | 2 |
| Israel | Ladder 25-45, equal | 8.1% | 7.9% | 114,515 | -31% | 4 |
| Israel | Ladder, equal, deposits bought | 7.5% | 7.4% | 102,930 | -33% | 2 |
| Israel | Ladder 25-45, equal, deposits bought | 8.1% | 7.9% | 114,515 | -31% | 4 |
| Israel | Ladder, rising | 7.2% | 7.1% | 97,505 | -36% | 2 |
| Turkey | Always in | 0.1% | 0.1% | 831 | -72% |  |
| Turkey | Trend + Bear (two legs) | -1.5% | -1.9% | -15,669 | -52% |  |
| Turkey | Ladder, equal | -1.1% | -1.6% | -13,362 | -47% | 11 |
| Turkey | Ladder 25-45, equal | -1.4% | -1.8% | -14,916 | -50% | 13 |
| Turkey | Ladder, equal, deposits bought | -1.1% | -1.5% | -13,072 | -47% | 11 |
| Turkey | Ladder 25-45, equal, deposits bought | -1.4% | -1.7% | -14,626 | -50% | 13 |
| Turkey | Ladder, rising | -1.2% | -1.6% | -13,610 | -47% | 11 |

## 16. The ladder measured from the 52-week high

The spec's ladder (25%, 35%, 40%, 45% and 50% below the crash day's SMA 200, deposits after the 5th step bought) against the same ladder measured from the highest close of the 252 days up to the crash day, at 25–50% and at 35–60% (35%, 45%, 50%, 55% and 60%). The crash (25% below the SMA 200) and the bear's end are unchanged. Same markets and costs as section 14.

| Market | Line | Average IRR | After tax | Worst year | Largest fall | Ahead of the spec |
|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | -42% (2008) | -83% |  |
| QQQ | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 12.5% | 11.9% | -25% (2001) | -66% |  |
| QQQ | From the high, 25-50 | 12.3% | 11.7% | -34% (2001) | -71% | 2 of 9 |
| QQQ | From the high, 35-60 | 12.5% | 11.9% | -28% (2001) | -67% | 1 of 9 |
| DAX | Always in | 7.4% | 7.4% | -44% (2002) | -73% |  |
| DAX | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 10.8% | 10.2% | -9% (2018) | -30% |  |
| DAX | From the high, 25-50 | 10.8% | 10.1% | -17% (2002) | -40% | 4 of 9 |
| DAX | From the high, 35-60 | 10.7% | 10.1% | -9% (2018) | -28% | 4 of 9 |
| SPY | Always in | 10.1% | 10.1% | -37% (2008) | -55% |  |
| SPY | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 11.1% | 10.7% | -16% (2022) | -21% |  |
| SPY | From the high, 25-50 | 11.0% | 10.6% | -16% (2022) | -28% | 2 of 9 |
| SPY | From the high, 35-60 | 10.9% | 10.5% | -16% (2022) | -21% | 4 of 9 |
| Nikkei 225 | Always in | 7.8% | 7.8% | -42% (2008) | -63% |  |
| Nikkei 225 | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 4.9% | 4.6% | -15% (2011) | -34% |  |
| Nikkei 225 | From the high, 25-50 | 4.7% | 4.4% | -15% (2011) | -38% | 2 of 9 |
| Nikkei 225 | From the high, 35-60 | 5.2% | 4.9% | -15% (2011) | -34% | 2 of 9 |
| KOSPI | Always in | 8.2% | 8.2% | -41% (2008) | -55% |  |
| KOSPI | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 8.6% | 8.1% | -14% (2012) | -37% |  |
| KOSPI | From the high, 25-50 | 9.8% | 9.2% | -14% (2008) | -37% | 4 of 6 |
| KOSPI | From the high, 35-60 | 8.7% | 8.2% | -14% (2012) | -37% | 1 of 6 |
| UK | Always in | 6.2% | 6.2% | -46% (2008) | -64% |  |
| UK | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 7.3% | 7.1% | -16% (2000) | -34% |  |
| UK | From the high, 25-50 | 6.7% | 6.5% | -16% (2000) | -45% | 2 of 9 |
| UK | From the high, 35-60 | 7.3% | 7.0% | -16% (2000) | -34% | 2 of 9 |
| France | Always in | 6.5% | 6.5% | -42% (2008) | -61% |  |
| France | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 7.5% | 7.1% | -16% (2016) | -38% |  |
| France | From the high, 25-50 | 7.6% | 7.2% | -16% (2016) | -46% | 5 of 9 |
| France | From the high, 35-60 | 7.8% | 7.4% | -16% (2016) | -38% | 6 of 9 |
| Sweden | Always in | 9.4% | 9.4% | -47% (2008) | -74% |  |
| Sweden | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 9.0% | 8.7% | -25% (2016) | -46% |  |
| Sweden | From the high, 25-50 | 8.3% | 7.9% | -25% (2008) | -55% | 3 of 9 |
| Sweden | From the high, 35-60 | 8.5% | 8.1% | -25% (2016) | -49% | 1 of 9 |
| Europe tech | Always in | 10.2% | 10.2% | -28% (2022) | -40% |  |
| Europe tech | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 5.3% | 4.8% | -18% (2025) | -32% |  |
| Europe tech | From the high, 25-50 | 6.4% | 5.8% | -18% (2025) | -32% | 3 of 5 |
| Europe tech | From the high, 35-60 | 5.3% | 4.8% | -18% (2025) | -32% | 0 of 5 |
| China | Always in | 3.1% | 3.1% | -48% (2008) | -73% |  |
| China | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 5.4% | 4.8% | -25% (2023) | -53% |  |
| China | From the high, 25-50 | 4.7% | 4.1% | -28% (2008) | -62% | 3 of 6 |
| China | From the high, 35-60 | 4.7% | 4.2% | -25% (2023) | -59% | 2 of 6 |
| Brazil | Always in | 6.4% | 6.4% | -55% (2008) | -73% |  |
| Brazil | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 10.9% | 10.1% | -27% (2022) | -54% |  |
| Brazil | From the high, 25-50 | 8.8% | 8.1% | -34% (2008) | -61% | 1 of 8 |
| Brazil | From the high, 35-60 | 10.8% | 10.0% | -27% (2022) | -55% | 4 of 8 |
| India | Always in | 9.7% | 9.7% | -40% (2011) | -53% |  |
| India | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 7.7% | 7.2% | -18% (2011) | -43% |  |
| India | From the high, 25-50 | 8.5% | 7.9% | -18% (2011) | -37% | 3 of 5 |
| India | From the high, 35-60 | 6.7% | 6.2% | -18% (2013) | -46% | 0 of 5 |
| Israel | Always in | 7.0% | 7.0% | -33% (2011) | -42% |  |
| Israel | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 4.5% | 4.4% | -17% (2022) | -29% |  |
| Israel | From the high, 25-50 | 5.3% | 5.1% | -17% (2022) | -27% | 3 of 5 |
| Israel | From the high, 35-60 | 4.7% | 4.6% | -17% (2022) | -28% | 3 of 5 |
| Turkey | Always in | 2.8% | 2.8% | -41% (2018) | -59% |  |
| Turkey | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 0.0% | -0.2% | -25% (2023) | -42% |  |
| Turkey | From the high, 25-50 | 0.8% | 0.5% | -25% (2023) | -45% | 3 of 5 |
| Turkey | From the high, 35-60 | -0.3% | -0.5% | -25% (2023) | -42% | 0 of 5 |

One account, from the first year to today:

| Market | Line | IRR | After tax | Profit after tax | Largest fall |
|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | -83% |
| QQQ | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 11.7% | 10.3% | 865,728 | -66% |
| QQQ | From the high, 25-50 | 11.6% | 10.2% | 846,333 | -71% |
| QQQ | From the high, 35-60 | 11.7% | 10.3% | 863,504 | -67% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | -73% |
| DAX | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 9.7% | 8.3% | 587,134 | -30% |
| DAX | From the high, 25-50 | 10.0% | 8.6% | 626,635 | -40% |
| DAX | From the high, 35-60 | 9.6% | 8.2% | 569,987 | -28% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | -55% |
| SPY | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 9.9% | 8.3% | 565,875 | -21% |
| SPY | From the high, 25-50 | 9.7% | 8.2% | 546,255 | -28% |
| SPY | From the high, 35-60 | 9.6% | 8.0% | 525,668 | -21% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | -66% |
| Nikkei 225 | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 5.1% | 4.5% | 182,995 | -34% |
| Nikkei 225 | From the high, 25-50 | 4.9% | 4.3% | 170,447 | -39% |
| Nikkei 225 | From the high, 35-60 | 5.4% | 4.6% | 196,006 | -34% |
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | -55% |
| KOSPI | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 9.5% | 9.0% | 221,169 | -39% |
| KOSPI | From the high, 25-50 | 10.6% | 9.9% | 265,573 | -39% |
| KOSPI | From the high, 35-60 | 9.7% | 9.1% | 226,781 | -39% |
| UK | Always in | 5.9% | 5.9% | 258,048 | -64% |
| UK | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 4.8% | 4.0% | 158,204 | -35% |
| UK | From the high, 25-50 | 4.5% | 3.8% | 144,701 | -45% |
| UK | From the high, 35-60 | 4.6% | 3.8% | 147,558 | -35% |
| France | Always in | 6.1% | 6.1% | 271,337 | -61% |
| France | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 4.6% | 3.4% | 130,304 | -39% |
| France | From the high, 25-50 | 4.9% | 3.6% | 142,984 | -46% |
| France | From the high, 35-60 | 4.9% | 3.5% | 140,862 | -38% |
| Sweden | Always in | 8.1% | 8.1% | 459,526 | -74% |
| Sweden | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 5.2% | 3.9% | 163,996 | -47% |
| Sweden | From the high, 25-50 | 5.0% | 3.8% | 154,657 | -55% |
| Sweden | From the high, 35-60 | 4.8% | 3.6% | 144,226 | -49% |
| Europe tech | Always in | 10.7% | 10.7% | 214,339 | -40% |
| Europe tech | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 4.6% | 3.2% | 42,281 | -33% |
| Europe tech | From the high, 25-50 | 5.9% | 4.2% | 59,297 | -33% |
| Europe tech | From the high, 35-60 | 4.6% | 3.2% | 42,232 | -33% |
| China | Always in | 1.1% | 1.1% | 16,664 | -73% |
| China | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 4.7% | 4.1% | 81,372 | -53% |
| China | From the high, 25-50 | 4.5% | 3.9% | 75,459 | -62% |
| China | From the high, 35-60 | 4.5% | 4.0% | 76,372 | -59% |
| Brazil | Always in | 5.3% | 5.3% | 161,069 | -77% |
| Brazil | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 7.3% | 4.9% | 204,479 | -59% |
| Brazil | From the high, 25-50 | 5.4% | 3.6% | 125,031 | -63% |
| Brazil | From the high, 35-60 | 7.2% | 4.8% | 199,186 | -58% |
| India | Always in | 7.3% | 7.3% | 101,354 | -53% |
| India | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 6.4% | 5.2% | 65,192 | -43% |
| India | From the high, 25-50 | 6.9% | 5.6% | 73,183 | -37% |
| India | From the high, 35-60 | 5.7% | 4.6% | 55,291 | -46% |
| Israel | Always in | 9.1% | 9.1% | 139,618 | -42% |
| Israel | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | 7.5% | 7.4% | 102,930 | -33% |
| Israel | From the high, 25-50 | 8.0% | 7.9% | 114,232 | -31% |
| Israel | From the high, 35-60 | 7.6% | 7.5% | 105,515 | -32% |
| Turkey | Always in | 0.1% | 0.1% | 831 | -72% |
| Turkey | Ladder from the SMA, 25-50 (the spec until 2026-12-12) | -1.1% | -1.5% | -13,072 | -47% |
| Turkey | From the high, 25-50 | -1.1% | -1.5% | -12,480 | -50% |
| Turkey | From the high, 35-60 | -1.4% | -1.8% | -15,108 | -49% |

## 17. Evenly spaced ladders: 4 or 5 steps from 25% to 50%

The spec's ladder (25%, 35%, 40%, 45% and 50% below the crash day's SMA 200) against even spacing over the same range: 5 steps (25%, 31.25%, 37.5%, 43.75% and 50%) or 4 steps (25%, 33.3%, 41.7% and 50%), and 5 even steps to 55% (25%, 32.5%, 40%, 47.5% and 55%). *Deposits wait*: deposits after the last step wait for the bear's end. Each step buys the cash divided by the steps left; deposits after the last step are bought. Same markets and costs as section 14.

| Market | Line | Average IRR | After tax | Worst year | Largest fall | Ahead of the spec |
|---|---|---|---|---|---|---|
| QQQ | Always in | 13.3% | 13.3% | -42% (2008) | -83% |  |
| QQQ | Before 2026-12-12: 25, 35, 40, 45, 50 | 12.5% | 11.9% | -25% (2001) | -66% |  |
| QQQ | Even, 5 steps (the spec) | 12.5% | 12.0% | -27% (2001) | -67% | 2 of 9 |
| QQQ | Even, 4 steps | 12.7% | 12.1% | -26% (2001) | -66% | 4 of 9 |
| QQQ | Even, 5 steps to 55% | 12.4% | 11.9% | -22% (2001) | -64% | 1 of 9 |
| QQQ | Even, 5 steps, deposits wait | 12.5% | 11.9% | -28% (2001) | -64% | 2 of 9 |
| DAX | Always in | 7.4% | 7.4% | -44% (2002) | -73% |  |
| DAX | Before 2026-12-12: 25, 35, 40, 45, 50 | 10.8% | 10.2% | -9% (2018) | -30% |  |
| DAX | Even, 5 steps (the spec) | 11.2% | 10.6% | -11% (2002) | -31% | 4 of 9 |
| DAX | Even, 4 steps | 11.1% | 10.5% | -10% (2002) | -30% | 6 of 9 |
| DAX | Even, 5 steps to 55% | 10.7% | 10.1% | -11% (2002) | -28% | 2 of 9 |
| DAX | Even, 5 steps, deposits wait | 11.2% | 10.5% | -11% (2002) | -31% | 4 of 9 |
| SPY | Always in | 10.1% | 10.1% | -37% (2008) | -55% |  |
| SPY | Before 2026-12-12: 25, 35, 40, 45, 50 | 11.1% | 10.7% | -16% (2022) | -21% |  |
| SPY | Even, 5 steps (the spec) | 11.0% | 10.5% | -16% (2022) | -21% | 0 of 9 |
| SPY | Even, 4 steps | 10.9% | 10.4% | -16% (2022) | -21% | 4 of 9 |
| SPY | Even, 5 steps to 55% | 11.1% | 10.7% | -16% (2022) | -21% | 2 of 9 |
| SPY | Even, 5 steps, deposits wait | 11.0% | 10.5% | -16% (2022) | -21% | 0 of 9 |
| Nikkei 225 | Always in | 7.8% | 7.8% | -42% (2008) | -63% |  |
| Nikkei 225 | Before 2026-12-12: 25, 35, 40, 45, 50 | 4.9% | 4.6% | -15% (2011) | -34% |  |
| Nikkei 225 | Even, 5 steps (the spec) | 4.9% | 4.6% | -15% (2011) | -34% | 0 of 9 |
| Nikkei 225 | Even, 4 steps | 4.8% | 4.5% | -15% (2011) | -34% | 2 of 9 |
| Nikkei 225 | Even, 5 steps to 55% | 5.1% | 4.8% | -15% (2011) | -34% | 2 of 9 |
| Nikkei 225 | Even, 5 steps, deposits wait | 4.8% | 4.5% | -15% (2011) | -34% | 0 of 9 |
| KOSPI | Always in | 8.2% | 8.2% | -41% (2008) | -55% |  |
| KOSPI | Before 2026-12-12: 25, 35, 40, 45, 50 | 8.6% | 8.1% | -14% (2012) | -37% |  |
| KOSPI | Even, 5 steps (the spec) | 8.6% | 8.1% | -14% (2012) | -37% | 0 of 6 |
| KOSPI | Even, 4 steps | 8.9% | 8.4% | -14% (2012) | -37% | 4 of 6 |
| KOSPI | Even, 5 steps to 55% | 8.6% | 8.1% | -14% (2012) | -37% | 0 of 6 |
| KOSPI | Even, 5 steps, deposits wait | 8.6% | 8.1% | -14% (2012) | -37% | 0 of 6 |
| UK | Always in | 6.2% | 6.2% | -46% (2008) | -64% |  |
| UK | Before 2026-12-12: 25, 35, 40, 45, 50 | 7.3% | 7.1% | -16% (2000) | -34% |  |
| UK | Even, 5 steps (the spec) | 7.4% | 7.1% | -16% (2000) | -37% | 2 of 9 |
| UK | Even, 4 steps | 7.3% | 7.0% | -16% (2000) | -36% | 2 of 9 |
| UK | Even, 5 steps to 55% | 7.5% | 7.2% | -16% (2000) | -32% | 2 of 9 |
| UK | Even, 5 steps, deposits wait | 7.3% | 7.0% | -16% (2000) | -37% | 2 of 9 |
| France | Always in | 6.5% | 6.5% | -42% (2008) | -61% |  |
| France | Before 2026-12-12: 25, 35, 40, 45, 50 | 7.5% | 7.1% | -16% (2016) | -38% |  |
| France | Even, 5 steps (the spec) | 7.7% | 7.2% | -16% (2016) | -39% | 2 of 9 |
| France | Even, 4 steps | 8.0% | 7.5% | -16% (2016) | -39% | 6 of 9 |
| France | Even, 5 steps to 55% | 7.2% | 6.8% | -16% (2016) | -38% | 2 of 9 |
| France | Even, 5 steps, deposits wait | 7.6% | 7.2% | -16% (2016) | -39% | 2 of 9 |
| Sweden | Always in | 9.4% | 9.4% | -47% (2008) | -74% |  |
| Sweden | Before 2026-12-12: 25, 35, 40, 45, 50 | 9.0% | 8.7% | -25% (2016) | -46% |  |
| Sweden | Even, 5 steps (the spec) | 8.8% | 8.5% | -25% (2016) | -47% | 1 of 9 |
| Sweden | Even, 4 steps | 8.6% | 8.3% | -25% (2016) | -48% | 4 of 9 |
| Sweden | Even, 5 steps to 55% | 9.3% | 8.9% | -25% (2016) | -43% | 3 of 9 |
| Sweden | Even, 5 steps, deposits wait | 8.5% | 8.2% | -25% (2016) | -46% | 1 of 9 |
| Europe tech | Always in | 10.2% | 10.2% | -28% (2022) | -40% |  |
| Europe tech | Before 2026-12-12: 25, 35, 40, 45, 50 | 5.3% | 4.8% | -18% (2025) | -32% |  |
| Europe tech | Even, 5 steps (the spec) | 5.3% | 4.7% | -18% (2025) | -32% | 0 of 5 |
| Europe tech | Even, 4 steps | 5.4% | 4.9% | -18% (2025) | -32% | 2 of 5 |
| Europe tech | Even, 5 steps to 55% | 5.3% | 4.8% | -18% (2025) | -32% | 1 of 5 |
| Europe tech | Even, 5 steps, deposits wait | 5.3% | 4.7% | -18% (2025) | -32% | 0 of 5 |
| China | Always in | 3.1% | 3.1% | -48% (2008) | -73% |  |
| China | Before 2026-12-12: 25, 35, 40, 45, 50 | 5.4% | 4.8% | -25% (2023) | -53% |  |
| China | Even, 5 steps (the spec) | 5.2% | 4.6% | -25% (2023) | -53% | 0 of 6 |
| China | Even, 4 steps | 5.3% | 4.7% | -25% (2023) | -53% | 4 of 6 |
| China | Even, 5 steps to 55% | 4.9% | 4.4% | -26% (2023) | -49% | 1 of 6 |
| China | Even, 5 steps, deposits wait | 5.0% | 4.4% | -25% (2023) | -53% | 0 of 6 |
| Brazil | Always in | 6.4% | 6.4% | -55% (2008) | -73% |  |
| Brazil | Before 2026-12-12: 25, 35, 40, 45, 50 | 10.9% | 10.1% | -27% (2022) | -54% |  |
| Brazil | Even, 5 steps (the spec) | 10.7% | 9.9% | -27% (2022) | -55% | 0 of 8 |
| Brazil | Even, 4 steps | 10.6% | 9.8% | -27% (2022) | -55% | 1 of 8 |
| Brazil | Even, 5 steps to 55% | 10.6% | 9.8% | -27% (2022) | -53% | 4 of 8 |
| Brazil | Even, 5 steps, deposits wait | 10.1% | 9.4% | -27% (2022) | -54% | 0 of 8 |
| India | Always in | 9.7% | 9.7% | -40% (2011) | -53% |  |
| India | Before 2026-12-12: 25, 35, 40, 45, 50 | 7.7% | 7.2% | -18% (2011) | -43% |  |
| India | Even, 5 steps (the spec) | 7.7% | 7.1% | -18% (2011) | -43% | 0 of 5 |
| India | Even, 4 steps | 7.2% | 6.7% | -18% (2011) | -41% | 2 of 5 |
| India | Even, 5 steps to 55% | 7.7% | 7.1% | -18% (2011) | -43% | 0 of 5 |
| India | Even, 5 steps, deposits wait | 7.7% | 7.1% | -18% (2011) | -43% | 0 of 5 |
| Israel | Always in | 7.0% | 7.0% | -33% (2011) | -42% |  |
| Israel | Before 2026-12-12: 25, 35, 40, 45, 50 | 4.5% | 4.4% | -17% (2022) | -29% |  |
| Israel | Even, 5 steps (the spec) | 4.5% | 4.4% | -17% (2022) | -29% | 0 of 5 |
| Israel | Even, 4 steps | 4.6% | 4.5% | -17% (2022) | -28% | 3 of 5 |
| Israel | Even, 5 steps to 55% | 4.5% | 4.4% | -17% (2022) | -29% | 0 of 5 |
| Israel | Even, 5 steps, deposits wait | 4.5% | 4.4% | -17% (2022) | -29% | 0 of 5 |
| Turkey | Always in | 2.8% | 2.8% | -41% (2018) | -59% |  |
| Turkey | Before 2026-12-12: 25, 35, 40, 45, 50 | 0.0% | -0.2% | -25% (2023) | -42% |  |
| Turkey | Even, 5 steps (the spec) | 0.3% | 0.1% | -25% (2023) | -42% | 2 of 5 |
| Turkey | Even, 4 steps | 0.1% | -0.1% | -25% (2023) | -42% | 4 of 5 |
| Turkey | Even, 5 steps to 55% | -0.5% | -0.6% | -25% (2023) | -42% | 0 of 5 |
| Turkey | Even, 5 steps, deposits wait | 0.2% | 0.0% | -25% (2023) | -42% | 2 of 5 |

One account, from the first year to today:

| Market | Line | IRR | After tax | Profit after tax | Largest fall |
|---|---|---|---|---|---|
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | -83% |
| QQQ | Before 2026-12-12: 25, 35, 40, 45, 50 | 11.7% | 10.3% | 865,728 | -66% |
| QQQ | Even, 5 steps (the spec) | 11.8% | 10.4% | 883,443 | -67% |
| QQQ | Even, 4 steps | 11.9% | 10.4% | 891,954 | -66% |
| QQQ | Even, 5 steps to 55% | 11.7% | 10.3% | 864,062 | -64% |
| QQQ | Even, 5 steps, deposits wait | 11.8% | 10.3% | 878,494 | -64% |
| DAX | Always in | 7.8% | 7.8% | 427,258 | -73% |
| DAX | Before 2026-12-12: 25, 35, 40, 45, 50 | 9.7% | 8.3% | 587,134 | -30% |
| DAX | Even, 5 steps (the spec) | 10.2% | 8.7% | 660,627 | -31% |
| DAX | Even, 4 steps | 10.0% | 8.5% | 626,658 | -30% |
| DAX | Even, 5 steps to 55% | 10.0% | 8.5% | 623,125 | -28% |
| DAX | Even, 5 steps, deposits wait | 10.2% | 8.7% | 659,228 | -31% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | -55% |
| SPY | Before 2026-12-12: 25, 35, 40, 45, 50 | 9.9% | 8.3% | 565,875 | -21% |
| SPY | Even, 5 steps (the spec) | 9.8% | 8.2% | 553,298 | -21% |
| SPY | Even, 4 steps | 9.8% | 8.2% | 551,507 | -21% |
| SPY | Even, 5 steps to 55% | 9.9% | 8.3% | 566,933 | -21% |
| SPY | Even, 5 steps, deposits wait | 9.8% | 8.2% | 553,298 | -21% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | -66% |
| Nikkei 225 | Before 2026-12-12: 25, 35, 40, 45, 50 | 5.1% | 4.5% | 182,995 | -34% |
| Nikkei 225 | Even, 5 steps (the spec) | 5.1% | 4.4% | 182,055 | -34% |
| Nikkei 225 | Even, 4 steps | 5.0% | 4.4% | 177,633 | -34% |
| Nikkei 225 | Even, 5 steps to 55% | 5.2% | 4.5% | 186,811 | -34% |
| Nikkei 225 | Even, 5 steps, deposits wait | 5.1% | 4.4% | 181,074 | -34% |
| KOSPI | Always in | 8.4% | 8.4% | 187,666 | -55% |
| KOSPI | Before 2026-12-12: 25, 35, 40, 45, 50 | 9.5% | 9.0% | 221,169 | -39% |
| KOSPI | Even, 5 steps (the spec) | 9.5% | 9.0% | 220,335 | -39% |
| KOSPI | Even, 4 steps | 9.8% | 9.2% | 229,734 | -39% |
| KOSPI | Even, 5 steps to 55% | 9.5% | 9.0% | 221,169 | -39% |
| KOSPI | Even, 5 steps, deposits wait | 9.5% | 9.0% | 220,335 | -39% |
| UK | Always in | 5.9% | 5.9% | 258,048 | -64% |
| UK | Before 2026-12-12: 25, 35, 40, 45, 50 | 4.8% | 4.0% | 158,204 | -35% |
| UK | Even, 5 steps (the spec) | 5.0% | 4.1% | 167,214 | -37% |
| UK | Even, 4 steps | 4.8% | 4.0% | 159,168 | -37% |
| UK | Even, 5 steps to 55% | 4.8% | 4.0% | 161,041 | -33% |
| UK | Even, 5 steps, deposits wait | 4.9% | 4.1% | 166,603 | -37% |
| France | Always in | 6.1% | 6.1% | 271,337 | -61% |
| France | Before 2026-12-12: 25, 35, 40, 45, 50 | 4.6% | 3.4% | 130,304 | -39% |
| France | Even, 5 steps (the spec) | 5.0% | 3.7% | 147,118 | -40% |
| France | Even, 4 steps | 5.3% | 3.9% | 163,737 | -40% |
| France | Even, 5 steps to 55% | 4.8% | 3.5% | 138,747 | -38% |
| France | Even, 5 steps, deposits wait | 5.0% | 3.7% | 146,594 | -40% |
| Sweden | Always in | 8.1% | 8.1% | 459,526 | -74% |
| Sweden | Before 2026-12-12: 25, 35, 40, 45, 50 | 5.2% | 3.9% | 163,996 | -47% |
| Sweden | Even, 5 steps (the spec) | 5.2% | 3.9% | 164,925 | -47% |
| Sweden | Even, 4 steps | 5.1% | 3.8% | 157,927 | -48% |
| Sweden | Even, 5 steps to 55% | 5.3% | 4.0% | 171,156 | -47% |
| Sweden | Even, 5 steps, deposits wait | 5.1% | 3.9% | 162,269 | -47% |
| Europe tech | Always in | 10.7% | 10.7% | 214,339 | -40% |
| Europe tech | Before 2026-12-12: 25, 35, 40, 45, 50 | 4.6% | 3.2% | 42,281 | -33% |
| Europe tech | Even, 5 steps (the spec) | 4.6% | 3.2% | 42,026 | -33% |
| Europe tech | Even, 4 steps | 4.8% | 3.3% | 44,645 | -33% |
| Europe tech | Even, 5 steps to 55% | 4.6% | 3.2% | 42,429 | -33% |
| Europe tech | Even, 5 steps, deposits wait | 4.6% | 3.2% | 42,026 | -33% |
| China | Always in | 1.1% | 1.1% | 16,664 | -73% |
| China | Before 2026-12-12: 25, 35, 40, 45, 50 | 4.7% | 4.1% | 81,372 | -53% |
| China | Even, 5 steps (the spec) | 4.6% | 4.0% | 77,364 | -53% |
| China | Even, 4 steps | 4.6% | 4.0% | 78,252 | -53% |
| China | Even, 5 steps to 55% | 4.3% | 3.6% | 68,480 | -49% |
| China | Even, 5 steps, deposits wait | 4.5% | 3.9% | 76,282 | -53% |
| Brazil | Always in | 5.3% | 5.3% | 161,069 | -77% |
| Brazil | Before 2026-12-12: 25, 35, 40, 45, 50 | 7.3% | 4.9% | 204,479 | -59% |
| Brazil | Even, 5 steps (the spec) | 7.1% | 4.8% | 194,055 | -60% |
| Brazil | Even, 4 steps | 6.9% | 4.7% | 188,484 | -59% |
| Brazil | Even, 5 steps to 55% | 6.9% | 4.6% | 186,618 | -57% |
| Brazil | Even, 5 steps, deposits wait | 6.9% | 4.7% | 188,663 | -60% |
| India | Always in | 7.3% | 7.3% | 101,354 | -53% |
| India | Before 2026-12-12: 25, 35, 40, 45, 50 | 6.4% | 5.2% | 65,192 | -43% |
| India | Even, 5 steps (the spec) | 6.3% | 5.1% | 64,453 | -43% |
| India | Even, 4 steps | 5.9% | 4.8% | 58,739 | -41% |
| India | Even, 5 steps to 55% | 6.3% | 5.1% | 64,453 | -43% |
| India | Even, 5 steps, deposits wait | 6.3% | 5.1% | 64,453 | -43% |
| Israel | Always in | 9.1% | 9.1% | 139,618 | -42% |
| Israel | Before 2026-12-12: 25, 35, 40, 45, 50 | 7.5% | 7.4% | 102,930 | -33% |
| Israel | Even, 5 steps (the spec) | 7.5% | 7.4% | 102,930 | -33% |
| Israel | Even, 4 steps | 7.6% | 7.5% | 104,959 | -32% |
| Israel | Even, 5 steps to 55% | 7.5% | 7.4% | 102,930 | -33% |
| Israel | Even, 5 steps, deposits wait | 7.5% | 7.4% | 102,930 | -33% |
| Turkey | Always in | 0.1% | 0.1% | 831 | -72% |
| Turkey | Before 2026-12-12: 25, 35, 40, 45, 50 | -1.1% | -1.5% | -13,072 | -47% |
| Turkey | Even, 5 steps (the spec) | -1.1% | -1.5% | -12,744 | -47% |
| Turkey | Even, 4 steps | -1.0% | -1.5% | -12,640 | -47% |
| Turkey | Even, 5 steps to 55% | -1.5% | -1.9% | -15,779 | -50% |
| Turkey | Even, 5 steps, deposits wait | -1.1% | -1.5% | -13,033 | -47% |

