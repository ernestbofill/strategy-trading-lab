# Selling a stock that leaves the list: lower highs (40-day high below the 110-day high)

The comeback and the dip on the five 6-year periods (2005–10 to 2021–26, overlapping by 2 years), 60,000 a period, the leaders drawn again every 27 months (`comeback-leaders-6y-refresh27m.md`, `dip-leaders-6y-refresh27m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: on the first close from the refresh day on where the highest close of the last 40 trading days is below the highest close of the last 110 (lower highs, LH), it is sold at the next open, with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave-lower-highs-40-110.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | LH | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|
| Comeback | 191 | 242,358 | 191 | 90 | 0 | 0 |
| Dip | 180 | 301,192 | 180 | 85 | 0 | 0 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| **Comeback, all sold** | 191 | 7 | 242,358 | 252,835 | 335,853 | -83,018 (-24.7%) | 313,296 | -22,557 (-6.7%) | 94 of 191 |
| **Dip, all sold** | 180 | 13 | 301,192 | 314,760 | 409,583 | -94,822 (-23.2%) | 388,003 | -21,580 (-5.3%) | 95 of 180 |

## By period, all sold, sale into SPY − held

| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 |
|---|---|---|---|---|---|
| Comeback | -4,823 (39) | -10,998 (45) | 2,359 (18) | -11,414 (44) | 2,319 (45) |
| Dip | -6,909 (32) | 2,508 (43) | 3,738 (28) | -12,434 (40) | -8,483 (37) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Dip | 2021–26 | PWR | 2023-04-01 | LH 2023-10-31 | -1.0% | +294.8% | -6,687 |
| Dip | 2021–26 | NVDA | 2023-04-01 | LH 2023-10-30 | +47.9% | +402.1% | -5,689 |
| Dip | 2017–22 | NVDA | 2019-04-01 | LH 2019-04-02 | +2.1% | +227.6% | -4,645 |
| Dip | 2021–26 | AMD | 2023-04-01 | LH 2023-08-10 | +13.6% | +360.3% | -3,636 |
| Dip | 2021–26 | LLY | 2025-07-01 | LH 2025-07-02 | -0.4% | +84.5% | -3,636 |
| Dip | 2005–10 | CMI | 2009-07-01 | LH 2009-10-12 | +35.5% | +218.5% | -3,159 |
| Comeback | 2009–14 | GILD | 2011-04-01 | LH 2011-06-02 | -3.2% | +343.9% | -3,100 |
| Comeback | 2009–14 | AAPL | 2013-07-01 | LH 2013-07-02 | +3.4% | +101.4% | -2,964 |
| Dip | 2013–18 | WHR | 2015-04-01 | LH 2015-04-29 | -9.5% | -41.7% | 1,645 |
| Dip | 2005–10 | VLO | 2007-04-01 | LH 2007-09-06 | +11.5% | -61.8% | 1,756 |
| Dip | 2009–14 | F | 2011-04-01 | LH 2011-04-04 | +3.2% | +12.2% | 2,286 |
| Dip | 2013–18 | WDC | 2015-04-01 | LH 2015-04-02 | +0.9% | -54.3% | 2,596 |
| Dip | 2021–26 | ALB | 2023-04-01 | LH 2023-04-04 | -1.9% | -59.6% | 2,884 |

## What it shows

1. **It sells every stock that leaves the list, most within days:** all 191 comeback and 180 dip positions, 90 and 85 on the first day (median 7 and 13 days). A stock usually leaves the list because its momentum faded, so its 110-day high is already more than 40 days old: in practice the rule is close to selling on leaving the list.
2. **Selling still costs money,** a little less than +30% / −10%: put into SPY, the sale money ends 6.7% (comeback) and 5.3% (dip) below holding, −22,557 and −21,580 over the 5 periods (+30% / −10%: −23,962 and −24,685). As cash, 24.7% and 23.2% below.
3. **Again a coin flip with a long tail against it:** 94 of 191 and 95 of 180 sales beat holding. The misses are the same leaders (PWR sold at −1%, +295% held; NVDA in 2019 and 2023; AMD; GILD), the wins the same falls avoided (ALB, WDC, VLO, WHR).
4. **Selling helps in 4 of 10 period runs** (the comeback in 2013–18 and 2021–26, the dip in 2009–14 and 2013–18), by 3,738 at most, and costs up to 12,434 in the others.
5. **So lower highs don't single out the dropped stocks that go on to fall.** Both exits tested lose to holding by about a tenth of the runs' gain, because a leader dropped from the list does about as well as SPY or better.

## Caveats

- **Closes, not intraday highs:** the 40 and 110-day highs are the highest adjusted closes.
- **The rule counts from the refresh day, not from a new lower high:** a stock already making lower highs is sold the next day. Waiting for a high made after leaving would sell fewer.
- **The sale money isn't reinvested by the strategy** (SPY to the period's end stands in for it); same periods, one seed, survivorship, as for every run here.
