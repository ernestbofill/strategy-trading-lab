# Selling a stock that leaves the list: after 28 months off the list

The comeback and the dip on the five 6-year periods (2005–10 to 2021–26, overlapping by 2 years), 60,000 a period, the leaders drawn again every 27 months (`comeback-leaders-6y-refresh27m.md`, `dip-leaders-6y-refresh27m.md`). A stock held when a refresh drops it from the list becomes a sell candidate: if it is still off the list 28 months after it left, it is sold at the next open after the first close from that day on (the period's end comes first for a stock dropped at the last refresh), with the runs' costs (0.2% a trade). A stock back on the list at a later refresh first is watched again and kept. Script: `research/sell_on_leave.py`; every position in `sell-on-leave-after-28m.csv`.

Only the stocks sold are compared: the sale money, kept as cash or put into SPY to the period's end, against holding them to the period's end (the runs' end value, no sale). Nothing else in the run changes.

## What happened to the stocks that left the list

| | Times a held stock left | Value when they left | Time | Sold on the first day | Neither (held to the end) | Back on the list |
|---|---|---|---|---|---|---|
| Comeback | 191 | 242,358 | 56 | 0 | 113 | 22 |
| Dip | 180 | 301,192 | 60 | 0 | 92 | 28 |

## The stocks sold: sale against holding to the end

| | Sold | Days to the sale, median | Value when they left | Sale money | Held to the end | Sale, cash − held | Sale into SPY | Into SPY − held | Sales better than holding |
|---|---|---|---|---|---|---|---|---|---|
| **Comeback, all sold** | 56 | 856 | 62,348 | 76,899 | 92,037 | -15,138 (-16.4%) | 88,075 | -3,962 (-4.3%) | 28 of 56 |
| **Dip, all sold** | 60 | 856 | 88,196 | 101,135 | 113,601 | -12,466 (-11.0%) | 115,015 | 1,415 (+1.2%) | 34 of 60 |

## By period, all sold, sale into SPY − held

| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 |
|---|---|---|---|---|---|
| Comeback | -2,402 (10) | -1,521 (14) | 887 (5) | -634 (8) | -293 (19) |
| Dip | -1,009 (14) | 312 (14) | 4,734 (11) | 947 (5) | -3,569 (16) |

## Largest differences

| Strategy | Period | Stock | Left | Exit | Sold | Held to the end | Sale into SPY − held |
|---|---|---|---|---|---|---|---|
| Dip | 2021–26 | AMD | 2023-04-01 | Time 2025-08-04 | +78.2% | +360.3% | -3,392 |
| Comeback | 2021–26 | AMD | 2023-04-01 | Time 2025-08-04 | +78.2% | +360.3% | -2,103 |
| Dip | 2013–18 | CRM | 2015-04-01 | Time 2017-08-02 | +36.7% | +105.0% | -1,353 |
| Dip | 2005–10 | DDS | 2007-04-01 | Time 2009-08-04 | -65.3% | +22.0% | -1,332 |
| Comeback | 2005–10 | DDS | 2007-04-01 | Time 2009-08-04 | -65.3% | +22.0% | -1,154 |
| Comeback | 2009–14 | SHW | 2011-04-01 | Time 2013-08-02 | +117.5% | +228.5% | -972 |
| Dip | 2021–26 | AAPL | 2023-04-01 | Time 2025-08-04 | +25.4% | +113.3% | -832 |
| Comeback | 2009–14 | KR | 2011-04-01 | Time 2013-08-02 | +72.8% | +186.5% | -820 |
| Dip | 2013–18 | WHR | 2015-04-01 | Time 2017-08-02 | -8.2% | -41.7% | 1,057 |
| Dip | 2013–18 | STZ | 2015-04-01 | Time 2017-08-02 | +71.7% | +44.1% | 1,303 |
| Comeback | 2021–26 | INTU | 2023-04-01 | Time 2025-08-04 | +78.7% | -35.9% | 1,382 |
| Dip | 2021–26 | INTU | 2023-04-01 | Time 2025-08-04 | +78.7% | -35.9% | 1,495 |
| Dip | 2013–18 | DXC | 2015-04-01 | Time 2017-08-02 | +195.3% | +132.9% | 1,570 |

## What it shows

1. **Only the stocks dropped at month 27 can be sold:** 28 months later is month 55, after the next refresh (month 54); a stock dropped at month 54 reaches 28 months after its period ends. Of the stocks dropped at month 27, 56 + 22 (comeback) and 60 + 28 (dip), about 3 in 10 came back on the list at month 54 and are kept; the rest are sold at month 55, with about 17 months of the period left.
2. **About even with holding, the best of the four exits tested:** put into SPY, the sales end −3,962 (−4.3%) for the comeback and +1,415 (+1.2%) for the dip over the 5 periods; half the sales beat holding (28 of 56, 34 of 60).
3. **No crash or rally decides it:** the differences are small, 3,392 at most (AMD, sold at +78% in August 2025, +360% held). By period it helps the dip in 3 of 5 (most in 2013–18, +4,734) and the comeback in 1 of 5.
4. **So a stock that stays off the list for two refreshes is no worse than SPY from then on,** and no better: selling it frees money without a cost, but no gain either.

## Caveats

- **Little time after the sale:** about 17 months, so the effect is small by construction. On 8-year periods a sale at month 55 would leave 41 months.
- **The sale money isn't reinvested by the strategy** (SPY to the period's end stands in for it); with the list refreshed, both runs leave signals unpaid, which the money would buy in the app.
- **Same periods, one seed, survivorship**, as for every run here.
