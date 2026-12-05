# Start bias: 4-year periods starting every 18 months

Do the results depend on where the periods start? The picked setting of each strategy, at the 4-year budgets, run on 12
periods of 4 years that start every 18 months: January 2023 back to July 2006 (2006–10 is July 2006 to June 2010, 2008–11 is
January 2008 to December 2011, and so on; the last, 2023–26, is partial, to 2026-12-04). Every year is in two or three periods.
The leaders are drawn again at each start (`leaders-draft-18m.md`, 45 seats each). Rates are money-weighted (IRR), a year; *All*
is the average of the periods; *monthly* baselines spread the budget evenly over every month of the period.

| Setting | |
|---|---|
| Comeback | 1 × 1,000, 48,000, 4,000 a month |
| Dip | 3 × 500, 48,000, 4,000 a month |
| Bear −25% | 5 × 300, 1,500 |
| Index trend | all in, 1,500 |

Sources: `comeback-leaders-18m.md`, `dip-leaders-18m.md`, `bear-indexes-18m.md`, `trend-indexes-18m.md`, with the settings in
`research/settings/*-18m.json`.

## Overview

| | 5 back-to-back periods | 5 periods of 6 years | 12 starts, every 18 months |
|---|---|---|---|
| Comeback, IRR | +17.6% | +15.4% | **+16.4%** |
| Dip, IRR | +16.0% | +15.8% | **+14.5%** |
| Bear, gap over the index, Nasdaq / DAX 40 / KOSPI | +12.9 / +9.8 / +8.4 | +7.7 / +8.9 / +9.7 | **+9.2 / +10.1 / +7.4** (without 2017–20) |
| Trend, gap over the index, Nasdaq / DAX 40 / KOSPI | +3.5 / +2.5 / +2.9 | +3.0 / +3.2 / +3.9 | **+0.9 / +1.0 / −2.0** |

## Stock strategies: the comeback leads again

| | Comeback | Dip |
|---|---|---|
| IRR a year, all 12 | **+16.4%** | +14.5% |
| Lowest and highest period | +0.5% (2006–10) to +30.1% (2017–20) | +2.1% (2006–10) to +26.5% (2017–20) |
| vs SPY monthly, points a year | **+4.6** (ahead in 10 of 12) | +2.7 (ahead in 7 of 12) |
| vs the list monthly | **+2.2** (ahead in 7 of 12) | +0.3 (ahead in 5 of 12) |
| vs the list, same days and money | −0.5 | +0.7 |
| Worst year | −55.4% (2008) | −60.0% (2008) |
| Budget at work | 49% | 59% |
| Budget used | 72% | 85% |
| Trades | 414 | 976 |

| IRR a year | 06–10 | 08–11 | 09–13 | 11–14 | 12–16 | 14–17 | 15–19 | 17–20 | 18–22 | 20–23 | 21–25 | 23–26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Comeback | +0.5% | +5.0% | +16.6% | +18.5% | +15.9% | +21.5% | +11.7% | +30.1% | +14.2% | +19.7% | +16.2% | +26.8% |
| Dip | +2.1% | +3.3% | +16.3% | +14.3% | +10.0% | +16.9% | +19.5% | +26.5% | +6.9% | +18.8% | +13.4% | +25.9% |
| SPY monthly | −4.4% | +7.9% | +15.1% | +17.9% | +10.0% | +14.1% | +12.7% | +17.1% | +7.8% | +12.1% | +16.1% | +15.7% |
| The list monthly | +0.7% | +8.6% | +17.6% | +17.2% | +12.6% | +18.2% | +13.5% | +19.4% | +8.1% | +14.7% | +17.4% | +22.6% |

- **The comeback is ahead of the dip in 10 of 12 starts** (+1.9 points a year on average). The dip wins only 2006–10 and
  2015–19.
- So the 6-year drop came from the **length** of the period, not where the 4-year periods started: over 4 years, one trade a
  stock pays off whatever the start; over 6 years, the trade is more often spent on an early turn and the stock is not bought
  again.
- **Both depend on the start a lot:** from about +1% (starting into 2008) to +30% (starting in 2017). Starting into 2008, both
  trail SPY bought monthly or barely beat it, with worst years of −50% to −60%.
- **The dip's edge over the list bought monthly is +0.3**: it beats it in only 5 of 12 starts. Its value is in buying at
  other times than the comeback, not in beating the list.

## Bear markets: holds where it signals, idle in half the starts

| | Nasdaq Composite | DAX 40 | KOSPI |
|---|---|---|---|
| Starts it bought in | 6 of 12 | 7 of 12 | 7 of 11 |
| IRR, bear (all / without 2017–20) | +29.0% / +17.4% | +21.1% / +15.1% | +21.9% / +9.4% |
| IRR, the index monthly | +13.1% | +7.2% | +3.7% |
| Gap, points a year (all / without 2017–20) | +17.6 / **+9.2** | +15.9 / **+10.1** | +18.4 / **+7.4** |
| Gap lowest to highest, without 2017–20 | +3.3 to +19.2 | +6.0 to +15.7 | +0.7 to +14.0 |
| Budget at work | 30% | 34% | 37% |
| Worst year | −33.1% (2022) | −19.5% (2022) | −24.9% (2022) |

- **The gap is never negative on Nasdaq, DAX 40 and KOSPI:** in every start where bear bought, it beat the index bought
  monthly. Across the 9 indexes, it fell behind in 4 starts, all by under 2.5 points (Nikkei 2006–10, 2008–11 and 2021–25,
  IBEX 2011–14).
- **2017–20 inflates the average:** it bought in March 2020 and the period ends in December, so 9 months annualize to +57%
  to +97%. Without it, the gaps (+7 to +10) match the earlier tests.
- **In 4 to 6 of the starts it buys nothing** (Nasdaq 6, DAX 40 5, KOSPI 4; the starts from 2012 to 2015 on all three): a
  bear strategy started in a calm market can wait four years for a signal. Its budget at work is about a third.

## Index trend: the edge was start bias; the crash protection is not

| | Nasdaq Composite | DAX 40 | KOSPI | S&P 500 (SPY) |
|---|---|---|---|---|
| IRR, trend | +14.0% | +8.2% | +1.7% | +10.9% |
| IRR, the index monthly | +13.1% | +7.2% | +3.7% | +11.8% |
| Gap, points a year | **+0.9** | **+1.0** | **−2.0** | −1.0 |
| Starts ahead | 5 of 12 | 6 of 12 | 5 of 11 | 3 of 12 |
| Worst year, trend | −15.0% (2015) | −11.8% (2020) | −16.8% (2008) | −20.8% (2022) |
| Worst year, monthly | −46.9% (2008) | −40.6% (2008) | −44.9% (2008) | −43.8% (2008) |

| Gap on Nasdaq | 06–10 | 08–11 | 09–13 | 11–14 | 12–16 | 14–17 | 15–19 | 17–20 | 18–22 | 20–23 | 21–25 | 23–26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Trend − monthly | +13.8 | +7.4 | +0.8 | −4.4 | −3.8 | −8.7 | −11.4 | −4.9 | +10.9 | +13.4 | −1.7 | −0.6 |

- **The +3 to +4 points of the earlier tests came from where the periods started.** Trend wins big in a start that runs into
  a crash (2006–10, 2008–11, 2018–22, 2020–23) and trails by 4 to 11 points in the bull starts (2011–17). Over 12 starts it is
  level with the index on Nasdaq and DAX 40, and behind on KOSPI (−16 to −19 points in 2011–16, whipsawed).
- **The crash protection holds** in every start: worst years −12% to −21%, against −41% to −47% for buying monthly.
- It is insurance: about the same return as the index, with a third of the worst year. Not an extra return.

## What changes in the conclusions

1. **Comeback over dip holds on 4-year horizons** (10 of 12 starts, +1.9 a year). Over 6-year periods the dip catches up,
   because the comeback buys a stock only once.
2. **The dip works, but barely beats the list bought monthly** (+0.3, 5 of 12). Its case is combining it with the comeback.
3. **Bear holds:** +7 to +10 points a year over the index on Nasdaq, DAX 40 and KOSPI wherever it buys, never behind there.
   But it buys in only about half the starts.
4. **Index trend: crash resistance yes, extra return no.** Its edge over the index is about zero once the start is varied
   (Nasdaq +0.9, DAX +1.0, KOSPI −2.0).

## Caveats

- **Overlapping periods aren't independent:** 2008, 2020 and 2022 count in two or three periods each. The 12 starts show the
  spread over start dates, not 12 separate tests.
- **In-sample:** the settings were picked on the earlier runs, over the same years.
- **Survivorship:** the leaders can only be drawn from companies with prices on Yahoo, which flatters the 2006–11 starts.
- **KOSPI 2023–26 is left out** (Yahoo's 2026 prices look wrong); 2021–25 ends in June 2025 and stays.
- **Past results don't promise future ones.**
