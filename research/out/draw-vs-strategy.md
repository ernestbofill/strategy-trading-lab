# Does the draw explain the results?

Two checks of how much of the dip's and the comeback's results comes from the leaders list itself. Script: `research/draw_vs_strategy.py`.

## 1. The draws alone, against SPY

The 6-year periods with the list drawn again every 9 months: each list held in equal parts until the next refresh, against SPY held over the same days. *Fixed*: the start-of-period list held all period, rebalanced at the same days. A year, compounded (time-weighted, not IRR: no monthly buying).

| | 2005–10 | 2009–14 | 2013–18 | 2017–22 | 2021–26 | Average |
|---|---|---|---|---|---|---|
| Refreshed list | +5.9% | +18.8% | +15.0% | +13.6% | +17.9% | +14.2% |
| Fixed list | +10.8% | +18.4% | +15.2% | +15.2% | +16.8% | +15.3% |
| SPY | +2.7% | +16.4% | +12.0% | +10.4% | +13.3% | +11.0% |
| Refreshed − SPY, points | +3.2 | +2.3 | +3.0 | +3.3 | +4.6 | +3.3 |

Over the 40 windows of 9 months: the current list beat SPY in 28, by +2.7 points a window on average; the start list in 28, by +3.4.

### Does a draw get old?

The start list's lead over SPY in each 9-month window after its draw, averaged over the 5 periods (2021–26 has 8 windows, the last one partial), against the list just drawn at that window.

| Months since the start draw | 0–9 | 9–18 | 18–27 | 27–36 | 36–45 | 45–54 | 54–63 | 63–72 |
|---|---|---|---|---|---|---|---|---|
| Start list − SPY, points | +6.4 | +2.3 | +2.6 | +0.4 | +1.0 | +7.2 | +6.9 | +0.7 |
| Fresh list − SPY, points | +6.4 | +4.5 | -1.3 | -1.7 | +0.5 | +8.0 | +7.2 | -2.1 |

## 2. The draw against the strategy, period by period

Every period of the runs below. *Draw*: the list bought monthly minus SPY bought monthly (IRR, points a year). *Strategy*: the strategy minus SPY monthly. *Own edge*: the strategy minus the list monthly. Correlation across the periods: does a period with a good draw also give the strategy a good result?

### 4-year periods, fixed list

| Period | Draw | Comeback | Comeback own edge | Dip | Dip own edge |
|---|---|---|---|---|---|
| 2007–10 | +9.0 | +4.8 | -4.2 | +9.8 | +0.7 |
| 2011–14 | -0.6 | +0.6 | +1.3 | -3.6 | -3.0 |
| 2015–18 | +2.8 | +5.5 | +2.7 | +2.5 | -0.4 |
| 2019–22 | +5.3 | +13.5 | +8.2 | +8.3 | +3.0 |
| 2023–26 | +6.9 | +11.1 | +4.2 | +10.2 | +3.3 |

### 12 starts every 18 months, fixed list

| Period | Draw | Comeback | Comeback own edge | Dip | Dip own edge |
|---|---|---|---|---|---|
| 2006–10 | +5.0 | +4.9 | -0.2 | +6.5 | +1.4 |
| 2008–11 | +0.7 | -2.9 | -3.6 | -4.6 | -5.3 |
| 2009–13 | +2.6 | +1.5 | -1.1 | +1.2 | -1.3 |
| 2011–14 | -0.6 | +0.6 | +1.3 | -3.6 | -3.0 |
| 2012–16 | +2.6 | +5.9 | +3.3 | +0.1 | -2.5 |
| 2014–17 | +4.1 | +7.4 | +3.3 | +2.9 | -1.2 |
| 2015–19 | +0.9 | -1.0 | -1.8 | +6.9 | +6.0 |
| 2017–20 | +2.2 | +13.0 | +10.7 | +9.4 | +7.1 |
| 2018–22 | +0.2 | +6.3 | +6.1 | -0.9 | -1.2 |
| 2020–23 | +2.6 | +7.6 | +5.0 | +6.7 | +4.0 |
| 2021–25 | +1.3 | +0.1 | -1.2 | -2.7 | -4.1 |
| 2023–26 | +6.9 | +11.1 | +4.2 | +10.2 | +3.3 |

### 6-year periods, fixed list

| Period | Draw | Comeback | Comeback own edge | Dip | Dip own edge |
|---|---|---|---|---|---|
| 2005–10 | +6.7 | +2.9 | -3.8 | +7.5 | +0.8 |
| 2009–14 | +1.8 | +3.1 | +1.2 | -0.1 | -1.9 |
| 2013–18 | +2.5 | +5.3 | +2.8 | +7.9 | +5.4 |
| 2017–22 | +4.7 | +9.7 | +5.1 | +7.0 | +2.4 |
| 2021–26 | +3.4 | +3.3 | -0.1 | +3.9 | +0.5 |

### 6-year periods, refreshed list, 60,000

| Period | Draw | Comeback | Comeback own edge | Dip | Dip own edge |
|---|---|---|---|---|---|
| 2005–10 | +5.7 | +3.6 | -2.1 | +5.5 | -0.2 |
| 2009–14 | +1.0 | +1.8 | +0.8 | +1.2 | +0.2 |
| 2013–18 | +2.3 | +1.2 | -1.1 | +6.1 | +3.9 |
| 2017–22 | +2.2 | +7.5 | +5.3 | +3.4 | +1.2 |
| 2021–26 | +4.0 | +8.0 | +4.0 | +1.7 | -2.3 |

### Summary, all the periods above

Overlapping periods count the same years more than once, so the periods are not independent; take the correlations as a direction, not a test.

| | Periods | Correlation, draw vs strategy | Slope | Average draw | Average strategy | Average own edge | Draw share |
|---|---|---|---|---|---|---|---|
| Comeback | 27 | +0.50 | 0.88 | +3.2 | +5.0 | +1.9 | 63% |
| Dip | 27 | +0.75 | 1.39 | +3.2 | +3.8 | +0.6 | 84% |

*Slope*: points of strategy result per point of draw. *Draw share*: the average draw edge over the average strategy edge, how much of the strategy's lead over SPY the list alone gives.

## What it shows

1. **The draw has an edge of its own:** held alone, the list beats SPY by about 3 to 4 points a year in every 6-year period (refreshed +3.3, fixed +4.3).
2. **No sign a draw gets old within 6 years:** the start list's lead over SPY doesn't fall with its age, and a list just drawn is no better at any age. A refresh swaps like for like; the 6-year runs give no reason to refresh.
3. **The dip's results are mostly the draw:** correlation +0.75, about 1.4 points of dip result per point of draw, and the list alone gives 84% of the dip's lead over SPY. Its own edge is +0.6 a year, negative in 12 of 27 periods.
4. **The comeback is more its own behaviour:** correlation +0.50, and the list gives 63% of its lead; its own edge is +1.9 a year, negative in 10 of 27 periods. It is a timing bet: −4.2 in 2007–10 (false bottoms in 2008), +10.7 in 2017–20 (the 2020 turn).
5. **So** a good or bad draw decides most of a period for the dip; the comeback adds a timing edge on top, which pays in sharp recoveries and costs in long falls.
