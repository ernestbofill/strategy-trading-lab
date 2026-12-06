# Selling a stock that leaves the list: after 28 months off the list

The comeback and the dip on the four 8-year periods (2007–14 to 2019–26, overlapping by 4 years), 96,000 a period, the leaders drawn again every 27 months (`comeback-leaders-8y-refresh27m.md`, `dip-leaders-8y-refresh27m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: if it is still off the list 28 months after it left, it is sold at the next open after the first close from that day on (the period's end comes first for a stock dropped at the last refresh), with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave-8y-after-28m.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | Time | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|
| Comeback | 254 | 381,465 | 114 | 0 | 93 | 47 |
| Dip | 244 | 461,723 | 104 | 0 | 90 | 50 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| **Comeback, all sold** | 114 | 855 | 135,076 | 180,838 | 221,807 | -40,969 (-18.5%) | 226,464 | 4,658 (+2.1%) | 60 of 114 |
| **Dip, all sold** | 104 | 855 | 160,310 | 212,311 | 239,950 | -27,638 (-11.5%) | 254,318 | 14,368 (+6.0%) | 55 of 104 |

## By period, all sold, sale into SPY − held

| | 2007–14 | 2011–18 | 2015–22 | 2019–26 |
|---|---|---|---|---|
| Comeback | 964 (24) | 1,200 (20) | -367 (24) | 2,862 (46) |
| Dip | -30 (19) | 2,999 (23) | 11,152 (20) | 248 (42) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Comeback | 2015–22 | KLAC | 2017-04-01 | Time 2019-08-02 | +50.7% | +343.4% | -4,475 |
| Dip | 2019–26 | FTNT | 2021-04-01 | Time 2023-08-02 | +109.4% | +383.3% | -3,355 |
| Comeback | 2019–26 | FTNT | 2021-04-01 | Time 2023-08-02 | +109.4% | +383.3% | -2,826 |
| Comeback | 2015–22 | ABBV | 2017-04-01 | Time 2019-08-02 | +11.6% | +221.0% | -2,152 |
| Dip | 2019–26 | APA | 2023-07-01 | Time 2025-11-04 | -28.9% | +50.6% | -1,864 |
| Comeback | 2007–14 | MU | 2009-04-01 | Time 2011-08-02 | +80.3% | +762.3% | -1,818 |
| Dip | 2007–14 | ORLY | 2011-07-01 | Time 2013-11-04 | +89.7% | +194.0% | -1,805 |
| Comeback | 2019–26 | APA | 2023-07-01 | Time 2025-11-04 | -28.9% | +50.6% | -1,440 |
| Comeback | 2019–26 | CMG | 2021-04-01 | Time 2023-08-02 | +36.9% | +36.0% | 2,269 |
| Dip | 2019–26 | CMG | 2021-04-01 | Time 2023-08-02 | +36.9% | +36.0% | 2,401 |
| Dip | 2015–22 | NFLX | 2019-07-01 | Time 2021-11-02 | +86.0% | -19.7% | 2,431 |
| Dip | 2019–26 | INTU | 2023-07-01 | Time 2025-11-04 | +50.0% | -37.8% | 2,503 |
| Dip | 2019–26 | ADBE | 2021-04-01 | Time 2023-08-02 | +13.5% | -54.0% | 2,752 |

## What it shows

1. **More stocks are sold, with more time left:** refreshes at months 27, 54 and 81, so a stock dropped at month 27 is sold at month 55 (41 months left) and one dropped at month 54 at month 82 (14 months left); one dropped at month 81 reaches the period's end first. 114 of 254 comeback and 104 of 244 dip positions are sold; 47 and 50 came back on the list first and are kept.
2. **Selling beats holding, a little:** put into SPY, the sales end +4,658 (+2.1%) for the comeback and +14,368 (+6.0%) for the dip over the 4 periods, about 1% and 4% of the runs' gain (349,662 and 383,857). Just over half the sales beat holding (60 of 114, 55 of 104).
3. **Steady for the comeback, one period for the dip:** the comeback is ahead in 3 of 4 periods (−367 in the fourth). The dip's 2015–22 gives +11,152 of its +14,368 (ADBE, NFLX and INTU fell after it sold them); without it, +3,216.
4. **The misses are smaller than with the price exits:** KLAC (sold at +51% in 2019, +343% held), FTNT and MU. After two refreshes off the list, few dropped stocks are still the leaders that run away.
5. **Only with the money put to work:** kept as cash, the sales end 18.5% and 11.5% below holding. In the app the money would buy the signals the budget can't pay, which SPY stands in for here.
6. **So on 8-year runs, selling a stock still off the list 28 months after it left pays a little;** on 6-year runs (`sell-on-leave-after-28m.md`) it was about even. It is the only exit tested that doesn't cost money.

## Caveats

- **Four periods overlapping by half,** and the dip's result rests on 2015–22.
- **The sale money goes into SPY,** not back into the strategy's own signals.
- **Same seed and survivorship** as every run here; 2019–26 ends on 2026-12-04, about 13 months after its last sales.
