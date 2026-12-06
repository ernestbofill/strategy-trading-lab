# Selling a stock that leaves the list: after 16 months off the list

The comeback and the dip on the four 8-year periods (2007–14 to 2019–26, overlapping by 4 years), 96,000 a period, the leaders drawn again every 15 months (`comeback-leaders-8y-refresh15m.md`, `dip-leaders-8y-refresh15m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: if it is still off the list 16 months after it left, it is sold at the next open after the first close from that day on (the period's end comes first for a stock dropped at the last refresh), with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave-8y-after-16m.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | Time | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|
| Comeback | 369 | 527,771 | 208 | 0 | 53 | 108 |
| Dip | 337 | 613,272 | 207 | 0 | 49 | 81 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| **Comeback, all sold** | 208 | 489 | 258,697 | 294,559 | 448,266 | -153,707 (-34.3%) | 416,765 | -31,501 (-7.0%) | 115 of 208 |
| **Dip, all sold** | 207 | 489 | 319,063 | 355,565 | 492,884 | -137,319 (-27.9%) | 472,777 | -20,107 (-4.1%) | 120 of 207 |

## By period, all sold, sale into SPY − held

| | 2007–14 | 2011–18 | 2015–22 | 2019–26 |
|---|---|---|---|---|
| Comeback | 186 (61) | 843 (29) | -4,676 (49) | -27,853 (69) |
| Dip | 468 (54) | -3,419 (46) | 9,421 (47) | -26,577 (60) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Dip | 2019–26 | AMD | 2021-07-01 | Time 2022-11-02 | -32.9% | +380.3% | -21,782 |
| Comeback | 2019–26 | AMD | 2021-07-01 | Time 2022-11-02 | -32.9% | +380.3% | -16,290 |
| Comeback | 2019–26 | AVGO | 2020-04-01 | Time 2021-08-03 | +113.8% | +1437.4% | -13,565 |
| Dip | 2019–26 | AVGO | 2020-04-01 | Time 2021-08-03 | +113.8% | +1437.4% | -9,715 |
| Dip | 2019–26 | STX | 2022-10-01 | Time 2024-02-02 | +72.0% | +1035.0% | -8,087 |
| Dip | 2011–18 | AMZN | 2013-07-01 | Time 2014-11-04 | +9.5% | +440.9% | -8,087 |
| Comeback | 2019–26 | MU | 2024-01-01 | Time 2025-05-02 | -6.2% | +759.1% | -8,063 |
| Comeback | 2019–26 | STX | 2022-10-01 | Time 2024-02-02 | +72.0% | +1035.0% | -6,246 |
| Dip | 2015–22 | RCL | 2016-04-01 | Time 2017-08-02 | +47.1% | -33.9% | 2,888 |
| Comeback | 2019–26 | INTU | 2022-10-01 | Time 2024-02-02 | +63.9% | -26.0% | 3,019 |
| Dip | 2015–22 | NVDA | 2021-04-01 | Time 2022-08-02 | +35.9% | +9.6% | 3,292 |
| Comeback | 2019–26 | AAP | 2020-04-01 | Time 2021-08-03 | +131.0% | -47.1% | 3,806 |
| Dip | 2011–18 | BBWI | 2013-07-01 | Time 2014-11-04 | +54.6% | -31.7% | 3,833 |

## What it shows

1. **The list drawn again every 15 months, a stock sold if still off it 16 months after it left** (one refresh missed). 208 comeback and 207 dip positions are sold; 108 and 81 times a dropped stock came back at the next refresh first and was kept.
2. **Selling costs money:** put into SPY, the sales end −31,501 (−7.0%) for the comeback and −20,107 (−4.1%) for the dip over the 4 periods, though just over half the sales beat holding (115 of 208, 120 of 207).
3. **2019–26 decides it:** −27,853 and −26,577 there, from leaders sold after one missed refresh that went on to run (AMD sold at −33% in November 2022, +380% held; AVGO sold at +114% in 2021, +1,437% held; STX +1,035% held). Without 2019–26: −3,647 (comeback) and +6,470 (dip).
4. **One missed refresh is too soon:** a dropped leader is often only resting. Compare `sell-on-leave-8y-after-31m.md` (two missed refreshes).

## Caveats

- **A sold stock isn't bought back** if it comes back on the list later (the run doesn't model the sale).
- **The sale money goes into SPY,** not back into the strategy's own signals.
- **Four periods overlapping by half;** same seed and survivorship as every run here.
