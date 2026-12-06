# Selling a stock that leaves the list: +100% / −50%

The comeback and the dip on the five 6-year periods (2005–10 to 2021–26, overlapping by 2 years), 60,000 a period, the leaders drawn again every 27 months (`comeback-leaders-6y-refresh27m.md`, `dip-leaders-6y-refresh27m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: from its last close before the refresh, a close at +100% or more (take profit, TP) or −50% or less (stop loss, SL) sells it at the next open, with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave-100-50.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | TP | SL | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|---|
| Comeback | 191 | 242,358 | 38 | 28 | 0 | 117 | 8 |
| Dip | 180 | 301,192 | 36 | 32 | 0 | 101 | 11 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| Comeback, TP | 38 | 524 | 44,075 | 89,060 | 102,780 | -13,720 (-13.3%) | 98,949 | -3,832 (-3.7%) | 18 of 38 |
| Comeback, SL | 28 | 452 | 30,130 | 14,538 | 30,818 | -16,281 (-52.8%) | 19,087 | -11,731 (-38.1%) | 7 of 28 |
| **Comeback, all sold** | 66 | 490 | 74,205 | 103,598 | 133,599 | -30,001 (-22.5%) | 118,036 | -15,563 (-11.6%) | 25 of 66 |
| Dip, TP | 36 | 553 | 60,866 | 123,305 | 138,693 | -15,388 (-11.1%) | 134,017 | -4,676 (-3.4%) | 18 of 36 |
| Dip, SL | 32 | 459 | 51,989 | 24,909 | 44,685 | -19,775 (-44.3%) | 32,748 | -11,937 (-26.7%) | 9 of 32 |
| **Dip, all sold** | 68 | 498 | 112,856 | 148,214 | 183,378 | -35,164 (-19.2%) | 166,764 | -16,613 (-9.1%) | 27 of 68 |

## By period, all sold, sale into SPY − held

| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 |
|---|---|---|---|---|---|
| Comeback | -6,607 (18) | -4,335 (12) | – | -4,922 (15) | 301 (21) |
| Dip | -7,596 (21) | -98 (8) | 3,801 (8) | -6,728 (14) | -5,993 (17) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Dip | 2021–26 | NVDA | 2023-04-01 | TP 2024-01-17 | +102.9% | +402.1% | -4,394 |
| Dip | 2021–26 | PWR | 2023-04-01 | TP 2024-11-22 | +105.1% | +294.8% | -4,293 |
| Dip | 2017–22 | FCX | 2019-04-01 | SL 2020-03-17 | -49.6% | +207.2% | -2,932 |
| Dip | 2005–10 | CMI | 2009-07-01 | TP 2010-04-26 | +101.6% | +218.5% | -2,174 |
| Comeback | 2021–26 | NVDA | 2023-04-01 | TP 2024-01-17 | +102.9% | +402.1% | -2,155 |
| Dip | 2021–26 | AMD | 2023-04-01 | TP 2024-03-04 | +109.3% | +360.3% | -2,083 |
| Comeback | 2017–22 | FCX | 2019-04-01 | SL 2020-03-17 | -49.6% | +207.2% | -2,039 |
| Comeback | 2009–14 | PHM | 2011-04-01 | SL 2011-08-24 | -51.5% | +195.9% | -1,874 |
| Dip | 2013–18 | MAS | 2015-04-01 | TP 2018-01-10 | +100.0% | +30.5% | 1,132 |
| Comeback | 2021–26 | NOW | 2023-04-01 | TP 2024-09-23 | +101.6% | -9.1% | 1,405 |
| Dip | 2009–14 | WYNN | 2013-07-01 | TP 2014-03-05 | +101.7% | +23.9% | 1,532 |
| Dip | 2013–18 | STZ | 2015-04-01 | TP 2017-12-29 | +101.8% | +44.1% | 1,801 |
| Dip | 2021–26 | NOW | 2023-04-01 | TP 2024-09-23 | +101.6% | -9.1% | 1,958 |

## What it shows

1. **A third of the dropped stocks are sold, after more than a year:** 66 of 191 (comeback) and 68 of 180 (dip), a median of 16 months after the refresh; 117 and 101 are held to the end, and 8 and 11 come back on the list first.
2. **It costs less in total, only because it sells less:** put into SPY, the sales end −15,563 (comeback) and −16,613 (dip) below holding over the 5 periods, against about −22,000 to −25,000 for +30% / −10% and lower highs. Per stock sold it is worse: −11.6% and −9.1% (+30% / −10%: −7.4% and −6.3%).
3. **The −50% stop loss sells at the bottom:** −38.1% and −26.7% against holding, and only 7 of 28 and 9 of 32 stop-loss sales beat it. A leader down 50% is most often in a crash (FCX in March 2020, then +207% held; PHM in 2011), which it recovers from.
4. **The +100% take profit still trails holding** (−3.7% and −3.4%, half the sales better): it sells the winners that keep going (NVDA, AMD and PWR sold at about +100%, then +295% to +402% held) and gains on those that stall (NOW, STZ, MAS, WYNN).
5. **Selling helps in 2 of 9 period runs** with a sale (the comeback in 2021–26, the dip in 2013–18; the comeback sells nothing in 2013–18). Three exits tested, none beats holding a dropped leader.

## Caveats

- **The sale money isn't reinvested by the strategy** (SPY to the period's end stands in for it).
- **Late leavers have little time:** a stock dropped at month 54 has 18 months left in its period, so it rarely reaches +100% or −50%.
- **Same periods, one seed, survivorship**, as for every run here.
