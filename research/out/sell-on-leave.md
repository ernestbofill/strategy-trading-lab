# Selling a stock that leaves the list: +30% / −10%

The comeback and the dip on the five 6-year periods (2005–10 to 2021–26, overlapping by 2 years), 60,000 a period, the leaders drawn again every 27 months (`comeback-leaders-6y-refresh27m.md`, `dip-leaders-6y-refresh27m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: from its last close before the refresh, a close at +30% or more (take profit, TP) or −10% or less (stop loss, SL) sells it at the next open, with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | TP | SL | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|---|
| Comeback | 191 | 242,358 | 82 | 102 | 0 | 7 | 0 |
| Dip | 180 | 301,192 | 71 | 101 | 0 | 8 | 0 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| Comeback, TP | 82 | 166 | 106,598 | 140,136 | 166,510 | -26,374 (-15.8%) | 160,545 | -5,965 (-3.6%) | 40 of 82 |
| Comeback, SL | 102 | 116 | 124,309 | 109,755 | 156,216 | -46,461 (-29.7%) | 138,220 | -17,997 (-11.5%) | 48 of 102 |
| **Comeback, all sold** | 184 | 128 | 230,906 | 249,891 | 322,726 | -72,835 (-22.6%) | 298,765 | -23,962 (-7.4%) | 88 of 184 |
| Dip, TP | 71 | 167 | 122,167 | 161,591 | 186,652 | -25,062 (-13.4%) | 182,142 | -4,510 (-2.4%) | 40 of 71 |
| Dip, SL | 101 | 123 | 165,446 | 145,663 | 207,363 | -61,700 (-29.8%) | 187,188 | -20,175 (-9.7%) | 47 of 101 |
| **Dip, all sold** | 172 | 126 | 287,613 | 307,254 | 394,016 | -86,762 (-22.0%) | 369,330 | -24,685 (-6.3%) | 87 of 172 |

## By period, all sold, sale into SPY − held

| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 |
|---|---|---|---|---|---|
| Comeback | -7,619 (38) | -8,183 (42) | 1,250 (17) | -9,544 (42) | 135 (45) |
| Dip | -8,976 (31) | 3,589 (40) | 4,449 (26) | -10,033 (39) | -13,714 (36) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Dip | 2021–26 | NVDA | 2023-04-01 | TP 2023-05-26 | +36.4% | +402.1% | -6,183 |
| Dip | 2021–26 | PWR | 2023-04-01 | TP 2023-12-20 | +30.2% | +294.8% | -5,860 |
| Dip | 2017–22 | NVDA | 2019-04-01 | SL 2019-05-14 | -10.9% | +227.6% | -5,063 |
| Dip | 2021–26 | LLY | 2025-07-01 | SL 2025-08-08 | -16.0% | +84.5% | -4,808 |
| Dip | 2021–26 | AMD | 2023-04-01 | SL 2023-04-25 | -11.3% | +360.3% | -4,010 |
| Dip | 2005–10 | AAPL | 2009-07-01 | TP 2009-09-24 | +31.4% | +126.5% | -3,777 |
| Comeback | 2009–14 | GILD | 2011-04-01 | SL 2011-08-05 | -11.2% | +343.9% | -3,119 |
| Comeback | 2021–26 | NVDA | 2023-04-01 | TP 2023-05-26 | +36.4% | +402.1% | -3,033 |
| Dip | 2013–18 | WDC | 2015-04-01 | SL 2015-07-01 | -12.5% | -54.3% | 2,018 |
| Dip | 2017–22 | AMD | 2021-07-01 | TP 2021-10-26 | +30.9% | -31.0% | 2,147 |
| Dip | 2009–14 | AMZN | 2013-07-01 | TP 2013-10-28 | +29.6% | +11.8% | 2,246 |
| Dip | 2017–22 | NFLX | 2021-07-01 | TP 2021-11-01 | +30.5% | -44.2% | 2,474 |
| Dip | 2021–26 | ALB | 2023-04-01 | SL 2023-04-06 | -11.7% | -59.6% | 2,551 |

## What it shows

1. **Almost every stock that leaves the list hits one of the two exits, within months:** 184 of 191 for the comeback, 172 of 180 for the dip, a median of about 4 months after the refresh. The stop loss comes first more often (102 and 101 against 82 and 71): −10% is within a leader's normal swings.
2. **Selling costs money.** Against holding to the period's end, the sales give 22% less as cash and 6 to 7% less put into SPY: −23,962 for the comeback and −24,685 for the dip over the 5 periods, about a tenth of each run's gain (201,035 and 246,934).
3. **The stop loss does most of the damage** (−11.5% and −9.7% into SPY, against −3.6% and −2.4% for the take profit): a leader that drops 10% after leaving the list more often recovers than keeps falling.
4. **A coin flip with a long tail against it:** about half the sales beat holding (88 of 184, 87 of 172), but the ones that lose miss leaders that went on compounding (NVDA sold at +36% in 2023, +402% held; AMD sold at −11%, +360% held; GILD −11%, +344% held). The ones that win avoid falls of 30 to 60% (ALB, NFLX, WDC, AMD in 2021), smaller in money.
5. **Leaving the list doesn't make a stock a laggard:** held to the end, the comeback's stocks sold end at 322,726, against 298,765 if their sale money had gone into SPY. As the refresh tests found, the stocks a refresh drops do about as well as the ones it adds.
6. **Selling helps in 4 of 10 period runs** (the comeback in 2013–18 and 2021–26, the dip in 2009–14 and 2013–18), by 4,449 at most, and costs up to 13,714 in the others.

## Caveats

- **The sale money isn't reinvested by the strategy:** with the list refreshed, both runs spend 93 to 100% of the budget and leave signals unpaid (446 comeback, 2,936 dip), so in the app the money would buy them. SPY to the period's end stands in for that.
- **One pair of exits:** +30% / −10% from the last close before the refresh, as asked; not tuned.
- **Same periods, one seed, survivorship** in the early draws, as for every run here. 2021–26 ends on 2026-12-04.
