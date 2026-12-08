# Selling a stock that leaves the list: after 31 months off the list

The comeback and the dip on the four 8-year periods (2007–14 to 2019–26, overlapping by 4 years), 96,000 a period, the leaders drawn again every 15 months (`comeback-leaders-8y-refresh15m.md`, `dip-leaders-8y-refresh15m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: if it is still off the list 31 months after it left, it is sold at the next open after the first close from that day on (the period's end comes first for a stock dropped at the last refresh), with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave-8y-after-31m.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | Time | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|
| Comeback | 392 | 597,423 | 125 | 0 | 111 | 156 |
| Dip | 357 | 665,767 | 131 | 0 | 110 | 116 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| **Comeback, all sold** | 125 | 945 | 141,712 | 172,238 | 238,978 | -66,741 (-27.9%) | 238,985 | 6 (+0.0%) | 73 of 125 |
| **Dip, all sold** | 131 | 945 | 168,304 | 211,994 | 270,901 | -58,907 (-21.7%) | 276,206 | 5,305 (+2.0%) | 77 of 131 |

## By period, all sold, sale into SPY − held

| | 2007–14 | 2011–18 | 2015–22 | 2019–26 |
|---|---|---|---|---|
| Comeback | 5,232 (40) | -389 (17) | -3,789 (19) | -1,048 (49) |
| Dip | -367 (38) | 6,844 (30) | 4,375 (23) | -5,547 (40) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Dip | 2019–26 | STX | 2022-10-01 | Time 2025-05-02 | +88.6% | +1035.0% | -8,244 |
| Comeback | 2019–26 | STX | 2022-10-01 | Time 2025-05-02 | +88.6% | +1035.0% | -6,367 |
| Dip | 2007–14 | MU | 2010-10-01 | Time 2013-05-02 | +26.2% | +385.6% | -6,145 |
| Comeback | 2015–22 | KLAC | 2016-04-01 | Time 2018-11-02 | +39.4% | +495.7% | -5,463 |
| Comeback | 2019–26 | FTNT | 2020-04-01 | Time 2022-11-02 | +177.8% | +780.9% | -3,781 |
| Dip | 2015–22 | AVGO | 2017-07-01 | Time 2020-02-04 | +47.0% | +193.0% | -3,636 |
| Dip | 2019–26 | AMAT | 2022-10-01 | Time 2025-05-02 | +90.6% | +306.3% | -3,139 |
| Comeback | 2019–26 | AMAT | 2022-10-01 | Time 2025-05-02 | +90.6% | +306.3% | -2,749 |
| Dip | 2019–26 | NVR | 2021-07-01 | Time 2024-02-02 | +44.2% | +14.0% | 1,954 |
| Dip | 2015–22 | RCL | 2016-04-01 | Time 2018-11-02 | +39.8% | -33.9% | 2,246 |
| Comeback | 2019–26 | INTU | 2022-10-01 | Time 2025-05-02 | +66.6% | -26.0% | 2,451 |
| Comeback | 2019–26 | AAP | 2020-04-01 | Time 2022-11-02 | +112.1% | -47.1% | 3,937 |
| Dip | 2011–18 | BBWI | 2013-07-01 | Time 2016-02-02 | +114.7% | -31.7% | 6,223 |

## What it shows

1. **The list drawn again every 15 months, a stock sold if still off it 31 months after it left** (two refreshes missed). 125 comeback and 131 dip positions are sold, a median of 31 months after leaving; 156 and 116 times a dropped stock came back first and was kept.
2. **About even with holding, a little ahead for the dip:** put into SPY, the sales end +6 (0.0%) for the comeback and +5,305 (+2.0%) for the dip over the 4 periods; more than half the sales beat holding (73 of 125, 77 of 131).
3. **Far better than selling at 16 months** (−31,501 and −20,107): the extra refresh keeps the leaders that were only resting (AMD, AVGO), and the misses left are smaller (STX, MU, KLAC: up to 8,244).
4. **Not better than the 27-month list sold at 28 months** (`sell-on-leave-8y-after-28m.md`: +4,658 and +14,368), and the 15-month list itself does worse for the comeback (IRR +15.0% against +16.1% refreshed every 27 months; the dip +14.3% both).

## Caveats

- **A sold stock isn't bought back** if it comes back on the list later (the run doesn't model the sale).
- **The sale money goes into SPY,** not back into the strategy's own signals.
- **Four periods overlapping by half;** same seed and survivorship as every run here.
