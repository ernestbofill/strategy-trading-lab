# Strategy tests: conclusions so far

Ernest's conclusions of 2026-12-05, with the figures that support them and the caveats. All runs use the app's own rules
(`research/backtest`), 20 years in five 4-year periods (2007–10 to 2023–26, the last one partial), fee 0.1% and spread 0.1% a
trade. Rates are money-weighted (IRR), a year, on the money invested. *Monthly* baselines spread the budget evenly over every
month of the period.

## 1. The comeback is the better stock strategy; one trade a stock is enough

Leaders list (45 stocks a period), 48,000 a period, 4,000 a month at most.

| | Comeback, 1 × 1,000 | Comeback, 2 × 750 | Comeback, 3 × 500 | Dip, 3 × 500 |
|---|---|---|---|---|
| IRR a year, all periods | **+17.6%** | +17.2% | +17.2% | +16.0% |
| vs SPY monthly, points a year | **+7.1** | +6.7 | +6.7 | +5.4 |
| vs the list monthly | **+2.4** | +2.0 | +2.0 | +0.7 |
| vs the list, same days and money | −0.5 | +0.2 | −0.1 | +1.6 |
| Worst year (2008) | **−47.3%** | −50.0% | −48.0% | −52.3% |
| Budget at work | 50% | 65% | 64% | 59% |
| Budget used | 72% | 93% | 92% | 89% |
| Trades | 172 | 297 | 442 | 427 |

By period, IRR a year:

| | 2007–10 | 2011–14 | 2015–18 | 2019–22 | 2023–26 |
|---|---|---|---|---|---|
| Comeback, 1 trade | +11.2% | +18.5% | +11.8% | +19.9% | +26.8% |
| Dip | +16.1% | +14.3% | +8.8% | +14.7% | +25.9% |
| SPY monthly | +6.3% | +17.9% | +6.3% | +6.4% | +15.7% |
| The list monthly | +15.4% | +17.2% | +9.2% | +11.6% | +22.6% |

- One trade has the best IRR and the mildest 2008. A 2nd or 3rd trade costs 0.4 points a year and puts more of the budget to
  work (about 65% instead of 50%); the idle budget can fund the other strategies instead.
- The monthly cap barely matters: one trade at 5,000 a month makes +17.7%, at 4,000 +17.6% (only 2023–26 moves; 9 unpaid
  signals instead of 4). With one trade a stock the signals themselves spread the money: they come in bursts (2008, 2011,
  2020), and a period spends at most 45 × 1,000.
- Caveat: against the same list bought on the comeback's own days it is −0.5. Its edge over buying the list monthly is when
  it buys, not which stocks. It also beats the dip in four of five periods, but not in 2007–10, where its 2008 turns were false
  bottoms.

## 2. The dip lags but works, and buys at other times than the comeback

- +16.0% a year, +5.4 points over SPY monthly, but only +0.7 over the list bought monthly, and the worst 2008 (−52.3%).
- It buys at different times: of the comeback's 172 buys, only 18 came within 90 days of a dip buy of the same stock (30 of
  the dip's 427 the other way). The dip buys trending stocks after a pullback; the comeback buys beaten-down stocks as they turn:

| Buys a year | 2007 | 2008 | 2009 | 2011 | 2016 | 2020 | 2021 | 2023 |
|---|---|---|---|---|---|---|---|---|
| Comeback (1 trade) | 9 | 34 | 2 | 22 | 12 | 27 | 0 | 18 |
| Dip | 45 | 5 | 46 | 45 | 7 | 44 | 24 | 53 |

- Both draw from the same 45 stocks (22–36 stocks a period bought by both), so as a combination they would share one list; a
  test of both together, on one budget, would show whether they compete for money.

## 3. Bear markets: good when it signals; Nasdaq, DAX 40 and KOSPI fit best

Each index alone, in its own currency, 1,500 a period in 5 trades of 300, a drop of 25% below the recent high. The gap is the
average over the periods where bear bought.

| | Nasdaq Composite | DAX 40 | KOSPI |
|---|---|---|---|
| IRR, bear | +17.8% | +17.1% | +11.3% |
| IRR, the index monthly | +10.6% | +6.5% | +1.5% |
| Gap, points a year | **+12.9** | **+9.8** | **+8.4** |
| Periods it bought | 2 of 5 | 3 of 5 | 3 of 4 |
| Budget at work / used | 24% / 40% | 41% / 60% | 51% / 75% |
| Worst year | −33.1% (2022) | −12.3% (2022) | −24.9% (2022) |

- Bear beats the index monthly on all 9 indexes over the periods it bought (S&P 500 +10.6, FTSE +9.2, Bovespa +8.1, NIFTY
  +15.0 on one period; IBEX +5.2 and Nikkei +3.3 are the weakest). In 2008 it had bought nothing yet, then bought near the bottom.
- Relaxing the drop to 20% buys more often but worse: on Nasdaq +11.7%, DAX +8.5%, KOSPI +5.8%. 25% stays.
- Caveats: few signals (2–3 periods each, mostly 2008–09, 2020 and 2022). KOSPI's 2023–26 is left out (Yahoo's 2026 prices look
  wrong). Nasdaq and KOSPI are price indexes (no dividends); the DAX includes them. The fund bought would differ: QQQ tracks the
  Nasdaq-100, not the Composite; EWY is MSCI Korea in dollars.

## 4. Index trend: the counterpart to bear, resisting crashes

Defaults: all in 3% above the SMA 200 (up to 10% above it), all out 3% below, 10-day cooldown. Same money as bear.

| | Nasdaq Composite | DAX 40 | KOSPI | S&P 500 (SPY) |
|---|---|---|---|---|
| IRR, trend | +14.1% | +8.9% | +4.4% | +11.0% |
| IRR, the index monthly | +10.6% | +6.5% | +1.5% | +10.5% |
| Gap, points a year | **+3.5** | **+2.5** | **+2.9** | +0.4 |
| Worst year, trend | −10.4% (2022) | −11.5% (2020) | −16.8% (2008) | −20.8% (2022) |
| Worst year, monthly | −43.0% (2008) | −40.5% (2008) | −42.3% (2008) | −39.6% (2008) |
| Budget at work | 73% | 69% | 51% | 74% |

- It resists crashes on every index: its worst year is −10% to −23%, against −27% to −45% for buying monthly.
- It beats the index on 4 of 9; on choppy markets it is whipsawed and trails: FTSE −4.9, IBEX −2.5, Nikkei −5.4, NIFTY −6.3,
  Bovespa −8.6 (54 trades).
- It is bear's counterpart: bear buys while trend is out of the market (Nasdaq 8 of bear's 10 buys, DAX 15 of 15, KOSPI 15 of 20).
- Caveat: KOSPI's trend is uneven: −17.9% in 2011–14 (monthly −1.6%), +16.4% and +15.5% in other periods.

## Caveats for every conclusion

- **In-sample:** the settings were chosen after seeing these years; there is no out-of-sample check yet.
- **Survivorship:** the leaders list can only draw companies with prices on Yahoo; in 2007, 147 S&P members had none
  (Lehman, WaMu…), so 2007–10 flatters the stock strategies.
- **One seed** decides which signals a short budget pays on a busy day.
- **Past results don't promise future ones.**

Sources: `dip-leaders.md`, `comeback-leaders-cap4000.md`, `comeback-leaders-2trades.md`, `comeback-leaders-3trades.md`,
`bear-indexes.md`, `trend-indexes.md` in `research/out/`.

## Checked on 6-year periods (2026-12-05)

Five 6-year periods overlapping by 2 years (2005–10 to 2021–26), budget +25%: `periods-6y-vs-4y.md`.

- **Conclusion 1 doesn't hold up:** the comeback drops from +17.6% to +15.4% a year and the dip, at +15.8%, is ahead. With one
  trade a stock, the comeback spends a stock's trade on its first turn in the period; the 4-year periods happened to start just
  before the big turns.
- **Conclusion 2 is stronger:** the dip barely moves (+16.0% to +15.8%).
- **Conclusions 3 and 4 hold:** bear keeps +8 to +10 points a year over the index on Nasdaq, DAX 40 and KOSPI, and Index trend
  +3 to +4 with the same worst years (−10% to −17%).

## Checked on 12 starts, every 18 months (2026-12-05)

Twelve 4-year periods starting every 18 months (July 2006 to January 2023), at the 4-year budgets: `starts-18m.md`.

- **Conclusion 1 holds on 4-year horizons:** the comeback (+16.4%) is ahead of the dip (+14.5%) in 10 of 12 starts. Its 6-year
  drop comes from the period's length (one trade a stock, spent early), not from where the periods start.
- **Conclusion 2, with a caveat:** the dip is only +0.3 over the list bought monthly (ahead in 5 of 12).
- **Conclusion 3 holds:** bear keeps +7 to +10 points a year over the index on Nasdaq, DAX 40 and KOSPI (without 2017–20, whose
  9 months of 2020 annualize to +57% to +97%), never behind there, but buys nothing in 4 to 6 of the 12 starts.
- **Conclusion 4 changes:** Index trend's extra return was start bias. Over 12 starts it is +0.9 on Nasdaq, +1.0 on DAX 40 and
  −2.0 on KOSPI. Its crash resistance holds (worst years −12% to −21% against −41% to −47%).

## Checked with the list refreshed every 9 months (2026-12-05)

The 6-year periods, 60,000, the leaders drawn again every 9 months; a stock off the list is kept but no longer watched:
`refresh-9m-vs-fixed.md`.

- **The budget becomes the limit:** about 140 stocks watched a period instead of 45, so the comeback spends 95% of the budget
  (63% fixed) and the dip all of it, often within 2 years.
- **IRR a little lower, money made higher:** comeback +15.4% → +14.9%, dip +15.8% → +14.1%; gain +33% and +19% higher in money.
- **The comeback picks better from a wider list** (vs the same days on the list: −0.5 → +0.3); the dip spends early and worse
  (+1.5 → +0.8). The refreshed list bought monthly is 0.8 points a year worse than the start-of-period list.
- **At 80,000** (same 4,000 cap) the refreshed comeback stops running out of money (IRR +15.1%, +1.6 over the list monthly);
  the dip still runs out and its edge over the list goes to +0.1. A refreshed list suits the comeback, not the dip.
- **Smaller dip trades (80,000 × 300)** pay nearly all its signals but leave the rate at +14.0% (+0.5 over the list). A refresh
  adds stocks no better than the ones it drops (next 9 months +9.7% against +9.8%; the start list +11.2%, SPY +8.2%), so a
  fresher list doesn't help either strategy's rate.

## Does the draw explain the results? (2026-12-05)

`draw-vs-strategy.md`, over the 27 periods of the 4-year, 18-month-start, 6-year and refreshed runs:

- **The list alone beats SPY** by about 3 to 4 points a year in every 6-year period, and shows no sign of getting old within
  6 years: a fresh draw is no better than the start list at any age.
- **The dip is mostly the draw:** correlation +0.75 with the list's edge, which gives 84% of the dip's lead over SPY; its own
  edge is +0.6 a year.
- **The comeback is more its own behaviour:** correlation +0.50, the list gives 63% of its lead, its own edge +1.9 a year,
  won in sharp recoveries (2020) and lost in long falls (2008).

## Refreshing every 15 months (2026-12-05)

`refresh-compare.md`: fixed, every 9 months and every 15 months, on the 6-year periods.

- **The lists alone:** every 15 months keeps the fixed list's edge over SPY (+4.4 against +4.3 points a year) and evens it a
  little (spread 2.0 against 2.4); every 9 months evens it most (0.8) but gives up a point (+3.3).
- **The strategies don't gain from it:** every 15 months, the comeback makes +13.9% (fixed +15.4%) and the dip +13.5% (fixed
  +15.8%), with no edge left over the list bought monthly. Their spread over the periods is the market's and doesn't shrink.
- These 5 fixed draws had no unlucky one to rescue; the 18-month starts had (draws −0.6 to +0.7 over SPY), so a refresh test
  on those starts would show whether it protects against a bad draw.

## Refreshing every 15 months on the 12 starts (2026-12-05)

`refresh-compare-18m.md`: the 12 four-year starts, fixed list against one drawn again every 15 months.

- **No protection against a weak draw:** in the four weakest fixed draws it lifts the strategies by +0.6 (comeback) and +0.9
  (dip) points a year, but costs 2.5 to 6.7 where the fixed draw was strong.
- **Each refresh is another draw with its own luck:** held alone, refreshed lists beat SPY by +1.2 a year against +2.1 fixed,
  with a wider spread; the draws of 2008–09, on 12-month momentum, missed the 2009 rebound.
- **The strategies:** a little lower (comeback +4.1 over SPY against +4.5, dip +2.0 against +2.7) and no steadier; their own
  edge is unchanged. On this evidence the fixed list is as good as a refreshed one, and simpler.

## Refreshing every 27 months (2026-12-05)

`refresh-compare.md`, the 6-year periods, 60,000: the closest refresh to the fixed list, still behind it. Comeback +15.1% (fixed
+15.4%), dip +14.9% (fixed +15.8%); over SPY +4.6 and +4.4 against +4.8 and +5.2. The strategies' rates spread least, but their
lead over SPY spreads more than fixed, and its lists alone are the weakest of all (+3.0 over SPY, one period behind it). Across
9, 15 and 27 months, no refresh beats the fixed list.

## Refreshing every 27 months on 8-year periods (2026-12-05)

`refresh-compare-8y.md`: four 8-year periods 4 years apart (2007–14 to 2019–26), 96,000 a period.

- **Over 8 years the refresh evens out the draw:** the refreshed lists beat SPY by +2.6 a year against +2.1 fixed, with a
  narrower spread (1.2 against 1.9).
- **The comeback:** the same rate (+16.1% against +16.2%, +4.2 over SPY both) but steadier (spread 1.8 against 3.2, worst
  period +1.6 against −0.4), and it spends 80% of the budget instead of 43%.
- **The dip:** still a little lower refreshed (+14.3% against +15.0%).
- So a refresh pays off over long runs, and for the comeback: on 8-year periods every 27 months is worth it; on 4 to 6 years
  it isn't. Only 4 periods, overlapping by half.

## Decided: refresh the list every 27 months (2026-12-06)

Ernest's choice, from the refresh tests above: a list drawn again every 27 months strikes the balance between a fixed list, where one unlucky draw decides a long run, and a frequent refresh (9 or 15 months), which swaps like for like, spreads the budget over too many stocks and cost both strategies rate on 4 and 6 years. Every 27 months came closest to the fixed list on 6 years and, on 8 years, evened out the draw at the comeback's same rate. The dip still prefers a fixed list (−0.7 a year on 8 years). Recorded in `docs/decisions.md` and `docs/backtest.md`, *Refreshing the list and selling what leaves it*.

## Selling a stock that leaves the list: +30% / −10% (2026-12-06)

`sell-on-leave.md`: the 6-year periods, the list refreshed every 27 months, 60,000. A stock held when it leaves the list is
sold at +30% or −10% from its last close before the refresh, against holding it to the period's end.

- **Nearly all of them are sold** (184 of 191 comeback positions, 172 of 180 dip), about 4 months after the refresh, more often
  at the stop loss.
- **Selling costs money:** put into SPY, the sale money ends 7.4% (comeback) and 6.3% (dip) below holding, −24,000 to −25,000
  over the 5 periods, about a tenth of each run's gain. As cash, 22% below.
- **The stop loss costs most** (−11.5% and −9.7% against −3.6% and −2.4% for the take profit). Half the sales beat holding,
  but the misses are large (NVDA, AMD, GILD went on to +340% to +400%).
- **On this test, keeping beats selling:** a dropped leader does about as well as SPY or better, as the refresh tests found.
  Stop watching it for buys and keep it.

## Selling on lower highs (2026-12-06)

`sell-on-leave-lower-highs-40-110.md`: the same test, with a stock that left the list sold when its 40-day high is below its
110-day high.

- **It sells them all, half on the first day** (median 7 days comeback, 13 dip): a dropped stock is usually already making
  lower highs.
- **It loses to holding by about as much as +30% / −10%:** into SPY −6.7% (comeback) and −5.3% (dip), −22,557 and −21,580
  over the 5 periods. Half the sales beat holding; the misses are the same leaders (PWR, NVDA, AMD, GILD).
- With both exits, keeping a dropped leader beats selling it.

## Selling at +100% / −50% (2026-12-06)

`sell-on-leave-100-50.md`: the same test with wider exits. The three exits compared over every dropped position (the sale
money into SPY, against holding to the period's end):

| Exit | Comeback: sold of 191, cost | Dip: sold of 180, cost |
|---|---|---|
| +30% / −10% | 184, −23,962 | 172, −24,685 |
| Lower highs, 40 / 110 days | 191, −22,557 | 180, −21,580 |
| +100% / −50% | 66, −15,563 | 68, −16,613 |

- **Wider exits cost less only because they sell less** (a third of the stocks, after a median of 16 months). Per stock sold
  they do worse (−11.6% and −9.1%).
- **The −50% stop loss sells at crash bottoms** (−38% and −27% against holding); the +100% take profit sells winners that keep
  going (NVDA, AMD, PWR).
- **No exit tested beats holding a dropped leader;** the less a rule sells, the less it costs.

## Selling after 28 months off the list (2026-12-06)

`sell-on-leave-after-28m.md`: a stock still off the list 28 months after it left is sold (month 55 for one dropped at month
27; one dropped at month 54 reaches the period's end first). The four exits over every dropped position (sale money into SPY,
against holding to the period's end):

| Exit | Comeback: sold of 191, cost | Dip: sold of 180, cost |
|---|---|---|
| +30% / −10% | 184, −23,962 | 172, −24,685 |
| Lower highs, 40 / 110 days | 191, −22,557 | 180, −21,580 |
| +100% / −50% | 66, −15,563 | 68, −16,613 |
| **After 28 months off the list** | 56, **−3,962** | 60, **+1,415** |

- **About even with holding, the best of the four:** half the sales beat holding, and no single stock moves it by more than
  3,392. About 3 in 10 stocks dropped at month 27 came back on the list at month 54 and are kept.
- **A stock off the list for two refreshes does about as well as SPY from then on:** selling it costs nothing and gains
  nothing; its money could go to signals the budget can't pay. Only about 17 months are left after the sale, so the test is
  small; 8-year periods would show more.

## Selling after 28 months off the list, 8-year periods (2026-12-06)

`sell-on-leave-8y-after-28m.md`: the four 8-year periods (2007–14 to 2019–26, overlapping by 4 years), 96,000, the list
refreshed every 27 months. A stock still off the list 28 months after it left is sold, at month 55 or 82.

| | Sold | Sale into SPY − held | Sales better than holding | Periods ahead |
|---|---|---|---|---|
| Comeback | 114 of 254 | **+4,658 (+2.1%)** | 60 of 114 | 3 of 4 |
| Dip | 104 of 244 | **+14,368 (+6.0%)** | 55 of 104 | 3 of 4 (+11,152 in 2015–22) |

- **The first exit that beats holding,** by about 1% (comeback) and 4% (dip) of the runs' gain, with the money put into SPY.
  Kept as cash, it trails holding.
- **On 6-year periods it was about even;** with more time left after the sale, the gain shows. A stock off the list for two
  refreshes has mostly stopped leading: the misses (KLAC, FTNT, MU) are smaller than the price exits' (NVDA, AMD, PWR).
- **A candidate rule for the app:** keep a dropped stock while the list may take it back, sell it if it is still off the list
  28 months later, and put the money to the strategy's other signals.

## Refreshing every 15 months, selling after 16 or 31 months off the list (2026-12-06)

`sell-on-leave-8y-after-16m.md`, `sell-on-leave-8y-after-31m.md`: the four 8-year periods, 96,000, the leaders drawn again
every 15 months (`comeback-leaders-8y-refresh15m.md`, `dip-leaders-8y-refresh15m.md`). A stock still off the list 16 months
(one refresh missed) or 31 months (two missed) after it left is sold; back on the list before then, it is kept.

| | Comeback IRR | Dip IRR | Comeback: sale into SPY − held | Dip: sale into SPY − held |
|---|---|---|---|---|
| Fixed list, never sold | **+16.2%** | **+15.0%** | | |
| Every 27 months, never sold | +16.1% | +14.3% | | |
| Every 27 months, sold after 28 months | | | +4,658 (114 sold) | **+14,368** (104) |
| Every 15 months, never sold | +15.0% | +14.3% | | |
| Every 15 months, sold after 16 months | | | −31,501 (208 sold) | −20,107 (207) |
| Every 15 months, sold after 31 months | | | +6 (125 sold) | +5,305 (131) |

- **Selling after one missed refresh is too soon:** it sells leaders that were only resting (AMD, AVGO, STX in 2019–26).
- **After two missed refreshes it is about even** (comeback) or a little ahead (dip), like the 27-month list sold at 28
  months, which stays the best: the 15-month list costs the comeback 1.1 points a year before any sale.
- **The timer:** a stock that has stayed off the list through more than two years of refreshes can be sold without a cost;
  sooner, it costs money.

## Decided: sell a stock still off the list 28 months after it left (2026-12-06)

Ernest's choice, with the 27-month refresh: a stock held when it leaves the list stops being watched, is kept while the next
refresh may take it back, and is sold if it is still off the list 28 months later, its money back to the strategy's budget.
Of the seven exits tested it is the one that doesn't cost money: +4,658 (comeback) and +14,368 (dip) against holding on the
8-year periods, about even on 6 years. Price exits (+30% / −10%, +100% / −50%, lower highs) and a sale after one missed
refresh all cost money, because a dropped leader keeps pace with SPY or better until it has stayed off the list for more than
two years. Recorded in `docs/decisions.md` and `docs/backtest.md`, *Refreshing the list and selling what leaves it*.


## Bear markets: selling once the bear is over (2026-12-06)

`bear-sell-6y.md`: the *Bear −25%* runs on the 9 indexes, 6-year periods 4 years apart (`bear-indexes-6y.md`), 5 buys of
375 a period. A period's buys become a sell candidate at the first close back at the drop's peak (the 126-day high the index
fell 25% from). 22 of 31 positions got back to it within their period; the other 9 are held whatever the rule.

| Exit | Sale (as cash) − held to the end | Better than holding | Sold |
|---|---|---|---|
| **High:** sold at the peak | −14,893 (−20.1% of 74,107 held) | 5 of 22 | 22 |
| **SMA 200 +3%:** sold at the first close below SMA 200 × 1.03 | −9,532 (−12.9%) | 10 of 22 | 20 |

- **Selling at the old high gives up the recovery's second half.** The peak comes back 3 to 50 months after the last buy, and
  the index goes on: SPY 2009–14 sold at +59% against +186% held (−2,378), Nasdaq 2009–14 −2,888, NIFTY 2009–14 −2,429.
- **The SMA exit is better than the high but still loses.** It wins where a new fall came before the period's end: the 2020
  buys sold in 2021–22 (SPY +456, Nasdaq +870, KOSPI +908, DAX +245). It loses where the bull ran on (Nasdaq 2021–26 −1,306,
  NIFTY 2009–14 −2,363) or whipsawed near the SMA (Bovespa 2013–18 −1,158).
- **Freeing the budget doesn't make up for it.** In 5 of the 22 the index fell 25% again later in the period (DAX, Bovespa
  and KOSPI 2011, IBEX 2010, Nasdaq 2022). Putting the sale money into those drops to the period's end would have added about
  +2,800 for either exit, against gaps of −14,893 and −9,532. The other 17 had no second bear to buy.
- **On this test, holding the bear buys to the end beats both exits.** Caveats: the sale money is kept at 0% (cash
  interest of 2–4% a year would add a few hundred), the periods end the test (a 6-year period cuts the hold short too), and
  2008–09 and 2020 are most of the sample.

## Bear markets: selling once the bear is over, money-weighted, 4 indexes (2026-12-06)

`bear-sell-6y-spy-ixic-ks11-gdaxi.md`: the same test on SPY, Nasdaq, KOSPI and the DAX, 6-year periods with 2 years of
overlap (4 years apart), compared by IRR (the buys and the sale, or the value at the period's end), so the money counts
only while invested. The drop's peak is the highest close of the 126 trading days (6 months, the default) before the index
closed 25% below it. 11 of the 14 periods that bought got back to their peak (not SPY and DAX 2005–10, KOSPI 2021–26 left
out for its prices).

| Pooled over the 11 | IRR | Better than held | End money, sale kept as cash |
|---|---|---|---|
| Held to the end | +18.0% | | 39,050 |
| High: sold at the peak | **+33.9%** | 10 of 11 | 29,711 (−9,339) |
| SMA 200 +3% | +28.9% | 8 of 11 | 33,042 (−6,008) |

- **Money-weighted, selling wins:** the bear buys make most of their gain on the way back to the peak (+20% to +65% in 3 to
  50 months), then earn the index's pace. Selling at the peak keeps the fast part: SPY 2017–22 +95% a year against +15% held,
  KOSPI 2009–14 +84% against +9%.
- **In money, holding wins:** the sale gives up 9,339 (High) or 6,008 (SMA) by the periods' ends. The two agree only if the
  freed money earns enough: **9.7% a year** (High) or **7.7%** (SMA) over the 2.7 to 2.8 years left on average.
- **So the sale pays only if the budget goes back to work in something better than the index itself.** Put back into the
  same index it earns its pace minus costs, about what holding earns. Given to a strategy with unpaid signals (another
  bear, the stock strategies at 14–16% IRR), it clears the break-even.
- **High against SMA:** High has the better IRR and SMA loses less money; the SMA sells 1 to 17 months later and was
  never sold in 2 of 11 (Nasdaq and KOSPI 2005–10, still above the line at the period's end).

## Selling what leaves the list, money-weighted (2026-12-06)

`sell-on-leave-irr.md` (`research/combined/sell_irr.py`): the seven exits again, by IRR. Only the stocks sold: their buys before they
left the list and the sale, or their value at the period's end if held, pooled per strategy and exit. The freed money is
left out, as if it went to other trades. *Break-even*: what the freed money must earn a year to the period's end to match
holding in money.

| Exit | Comeback: IRR held → sold | Break-even | Dip: IRR held → sold | Break-even |
|---|---|---|---|---|
| +30% / −10%, 6 years | 14.1% → 12.7% | 14.7% | 12.3% → **13.3%** | 12.6% |
| Lower highs 40 / 110, 6 years | 14.1% → 13.5% | 13.9% | 12.3% → **14.3%** | 11.8% |
| +100% / −50%, 6 years | 16.8% → 12.3% | 23.1% | 13.3% → 12.1% | 15.8% |
| 28 months off, 6 years | 11.0% → 8.5% | 13.8% | 9.1% → 8.6% | 8.7% |
| **28 months off, 8 years** | 10.8% → **11.1%** | **9.7%** | 9.7% → **11.1%** | **6.4%** |
| 16 months off, 8 years (15-month list) | 11.8% → 9.5% | 15.3% | 11.0% → 9.4% | 13.8% |
| 31 months off, 8 years (15-month list) | 9.4% → 7.4% | 14.6% | 8.9% → 7.6% | 11.8% |

- **The decided rule holds up:** the 28-month sale on 8-year periods is the only exit that raises the IRR for both
  strategies, and the freed money has the lowest bar to clear (9.7% and 6.4% a year, below SPY's long-run pace and the
  runs' 14–16%).
- **The dip's quick exits also raise its IRR** (+1.0 and +2.0 points for +30% / −10% and lower highs): they sell most
  stocks within weeks of leaving, so they free a lot of money early. But it has to earn 12–13% a year to match holding,
  about what the dip's own trades make, so it is a wash in practice. For the comeback they lower the IRR.
- **Selling after one missed refresh, or at −50%, lowers the IRR and sets the highest bars** (14–23%): it sells the
  leaders that were only resting.
- **The 6-year 28-month sale lowers the IRR** (−2.5 and −0.5 points): only stocks dropped at month 27 are sold, at month
  55, with about 17 months left, and held they did better over those months. On 8 years, with two sale dates, it gains.
- **Caveat:** the IRR leaves out what the freed money earns. Here it counts as 0 while free and drops out of the
  pool; the break-even is the bar for whatever trade gets it.

## Decided: the exits for the bear, the comeback and the dip (2026-12-06)

Ernest's choice, from the money-weighted tests above:

- **Bear markets: sell once the index closes back at the drop's peak** (the highest close of the 6 months before it fell
  25%). The strategy has done its job: the fast part of the recovery is made, and from there the buys only earn the index's
  pace. On SPY, Nasdaq, KOSPI and the DAX (6-year periods, 11 positions back at their peak) it lifts the IRR from +18.0% to
  +33.9%, better than held in 10 of 11; the SMA 200 +3% exit gives +28.9%. A period that never gets back to its peak is held.
- **The comeback and the dip: sell a stock still off the leaders list 28 months after it left** (decided earlier today). It
  is the only exit tested that raises the IRR of both on 8-year periods (+0.3 and +1.4 points) and asks the least of the
  freed money (9.7% and 6.4% a year). One rule, no price levels, easy to follow in Manual.

What both depend on:

- **The freed money has to go back to work.** In money the bear sale ends 9,339 below holding (−24%) unless the money earns
  9.7% a year from the sale to the period's end. Left in the bear's own budget, it waits for the next 25% drop, which came
  within the period in only 5 of the 22 recoveries on the 9 indexes. So the gain needs the budget shared with other
  strategies, or the money moved to one with signals waiting (the stock strategies, 14–16% IRR) or to the index.
- **Small samples:** the bear result rests on 11 recoveries, mostly 2009 and 2020; the 28-month rule gains on 8 years and
  loses a little IRR on 6 (−2.5 and −0.5 points), so it is close to neutral and its main use is freeing money from stocks
  the list no longer follows.

## The dip, the comeback and the bear on one budget (2026-12-06)

`out/combined.md`, from `research/combined/combined.py`. Ernest's scenario: 1,000 at the start plus 500 a month, one budget shared by
the dip (100 a trade, 3 a stock), the comeback (400, 1 a stock) and the bear (100, 5 a cycle, on SPY, the Nasdaq and the
DAX); no strategy above 50% of the money put in so far; the decided sells (28 months off the list, the bear's old high);
8-year periods, 4 years apart; idle money in SPY. Against every signal paid:

| | Shared budget | Every signal paid |
|---|---|---|
| Signals paid | 969 of 1,237 (78%): bear 100%, dip 82%, comeback 64% | all |
| IRR pooled (dip / comeback / bear) | 16.6% (15.6 / 17.2 / 24.4) | 15.9% (15.0 / 16.2 / 24.4) |
| Gain over the 4 periods | 125,954 on 156,300 bought | 202,006 on 216,100 bought |

- **No bottleneck from the money:** the budget never ran out and was below 400 on 39 days in 8,000. All 268 refusals came
  from the 50% cap, in each period's first year or two (when the cap is a few thousand) and in 2020–22.
- **The cap doesn't cost IRR,** except the comeback in the 2020 crash (2019–26: 17.7% against 21.1%). It costs gain in
  money only because less is invested.
- **Half the deposits stay idle:** at most 18,600 to 37,000 at cost in the strategies against 48,500 put in, 22,000 to
  35,000 idle at the end. The index strategy holds about half the account.
- **The account beats every deposit in SPY in all 4 periods,** by 2.0 to 3.6 points of IRR a year (7,265 to 14,358 more on
  48,500).
- **Caveats:** a refused buy is lost here (the app retries it while its window is open); SPY moves have no costs; the bear
  mixes currencies; same draws and survivorship as every run.

### Less money: 1,500 plus 350 a month, the comeback up to 60%

`out/combined-1500-350-comeback60.md` (`python research/combined/combined.py --initial 1500 --monthly 350 --cap-comeback 60`).
34,750 put in a period instead of 48,500 (−28%).

| | 1,000 + 500, all 50% | 1,500 + 350, comeback 60% |
|---|---|---|
| Signals paid | 969 (78%) | 882 (71%): dip 74%, comeback 60%, bear 86% |
| Refused: budget / cap | 0 / 268 | 118 / 237 |
| IRR pooled (unlimited: 15.9%) | 16.6% | 16.2% |
| Idle at the period's end | 22,298–35,034 | 12,207–20,891 |
| Account against every deposit in SPY | +2.0 to +3.6 points a year | +1.9 to +4.0 points a year |

- **Now the money runs out, in the crashes:** below 100 on 137 days in 2007–14 (from December 2007, 51 buys refused in
  2008–09) and 99 days in 2019–26 (38 refused in 2020). The dip and the comeback have spent it by then.
- **The bear loses its best buys:** 9 of 65 refused, all in November 2008 and March–May 2020, its IRR in 2019–26 down from
  65.7% to 57.8%. The strategy meant for crashes finds the budget empty when the crash comes.
- **The comeback's 60% doesn't help:** it is paid less (60% against 64%), refused 76 times for money and 48 for its cap;
  with less money the budget runs out before the cap.
- **The IRR barely moves** (16.2% against 16.6%) and the account still beats SPY in every period. Less money means less
  invested and less gain, not worse trades; a third to 60% of the deposits still sits idle at the end.

### The bear at 400 a trade (1,000 plus 500 a month)

`out/combined-bear400.md` (`python research/combined/combined.py --bear-trade 400`): 5 trades of 400 a cycle, 2,000 an index, at most
6,000 on the three.

| | Bear 100 a trade | Bear 400 a trade |
|---|---|---|
| Bear signals paid | 65 of 65 | 48 of 65 (74%) |
| Bear gain over the 4 periods | 2,188 | 6,225 (8,749 if every signal paid) |
| All three: IRR pooled / gain | 16.6% / 125,954 | 16.8% / 126,057 |
| Refused: budget / cap | 0 / 268 | 56 / 246 |
| Account against every deposit in SPY | +2.0 to +3.6 points a year | +2.2 to +3.3 points a year |

- **The bear's buys come when everything else buys:** its 17 refusals are all for lack of money, in November 2008–2009,
  2011 and April–May 2020, after the dip and the comeback had taken it. In 2019–26 it is paid 10 of 20 (51.1% IRR against
  65.7% with every signal paid).
- **The money now runs out** for 58 days in 2007–14 (from 2008-11-11), 11 in 2011–18 and 33 in 2019–26 (from 2020-04-07).
- **The bear gains 4,000 more, the total doesn't move:** the bear's extra buys take crash money from the dip and the
  comeback, which earn about as much from the same crash. The bear is still 5% of the gain.
- **So a bigger bear only adds if its crash money is kept for it:** a reserve or priority for the bear in a crash, or more
  money than 1,000 + 500 a month gives in the first years.

### The index strategy as the cash allocation (1,000 plus 500, bear 400)

`out/combined-bear400-index10-80.md` (`python research/combined/combined.py --bear-trade 400 --index-max 80`). The free money sits in
the index strategy, up to 80% of the money put in, split equally over SPY, the Nasdaq and the DAX and set back to equal
each month; the rest is cash. Trades draw on it instantly at no cost. 10% of the money put in is kept for the bear: the dip
and the comeback can't take the free money below it. Against the same run with the free money all in SPY
(`combined-bear400.md`):

| | Free money in SPY | Index strategy (10% / 80%) |
|---|---|---|
| Three strategies: IRR pooled / gain | 16.8% / 126,057 | 16.5% / 117,605 |
| Bear signals paid | 48 of 65 | 47 of 65 |
| Refused: money (of which the bear's 10%) / cap | 56 / 246 | 119 (85) / 191 |
| Index strategy IRR | – | 12.4%, 8.8%, −1.2%, 13.1% by period (9.2% pooled) |
| Account at the end | 82,046–101,734 | 79,031–98,934 (−2,600 to −3,200) |
| Account against every deposit in SPY | +2.2 to +3.3 points a year | +1.5 to +2.6 points a year |

- **The 10% doesn't fund the bear.** At 400 a trade on three indexes, one bear step is 1,200; 10% of the money put in was
  1,150 to 1,250 in late 2008 and 800 to 900 in spring 2020. It pays about the first step, then the free money is gone:
  all 18 bear refusals have less than 400 free (285 on 2008-10-28). A full bear cycle needs 6,000, about half to
  two-thirds of what was put in by then.
- **The reserve costs the dip and the comeback 85 buys** (2008–09, 2011 and 2020), which they would have paid.
- **The cash machine shrinks in the crash:** the index falls with the market, so in 2008 and 2020 the strategies draw on
  money that is down with it.
- **The 80% ceiling hardly matters:** the strategies keep most of the free money below it; at 100% the result is within
  550 of the account.
- **The three indexes trail SPY:** every deposit split over them gives 0.6 to 2.4 points a year less than all in SPY (the
  DAX in euros, the Nasdaq price only), and the index strategy loses money in 2015–22 (ending after the 2022 fall).
- **Where the −11,650 over the 4 periods goes:** −8,452 is the three strategies' gain (the 85 buys the reserve refused and
  the crash money that shrank), the other −3,200 the free money in the three indexes instead of SPY.
- **The account still beats every deposit in SPY in all 4 periods,** by 5,156 to 10,233.
- **So, for the bear reserve to work it has to be sized to the bear:** 6,000 (5 trades × 400 × 3 indexes) or the bear's
  cap, not 10% of the money put in. In the first years that is most of the budget.

### The index on the Index trend rules, 20% kept for the bear (1,000 plus 500, bear 400)

`out/combined-bear400-index20-80-trend.md` (`python research/combined/combined.py --bear-trade 400 --index-max 80 --index-min 20
--index-trend`): each of the three funds follows the Index trend rules (all in 3% above the SMA 200, all out 3% below; runs
`combined-runs/trend-*`), its share kept as cash while out. Against the always-in index with 10% and 20% kept for the bear:

| | Always in, 10% | Always in, 20% | Index trend, 20% |
|---|---|---|---|
| Three strategies: IRR / gain | 16.5% / 117,605 | 16.6% / 113,838 | 16.2% / 112,910 |
| Bear paid / refused (free under 400) | 47 / 18 | 51 / 14 | 51 / 14 |
| Dip and comeback refused for the reserve | 85 | 138 | 128 |
| Index strategy: IRR / gain | 9.2% / 34,516 | 9.8% / 39,062 | 10.4% / 32,830 |
| Account at the end, 4 periods added | 346,121 | 346,900 | 339,739 |
| Account against every deposit in SPY (IRR points a year) | +1.5 to +2.6 | +1.3 to +3.3 | +0.4 to +2.6 |

(Free money all in SPY, no index strategy: 357,771.)

- **The trend loses money here in 3 of 4 periods:** −3,201 (2007–14), −2,429 (2011–18) and −4,642 (2019–26) against the
  always-in index, +3,111 in 2015–22 (out for the 2022 fall). Out of the market it holds 2,200 to 5,000 cash on average,
  which earns nothing, and it buys back later than the rebound (the DAX in June 2009). Its higher IRR (10.4%) counts only
  the money while invested.
- **The trend keeps the cash, but not for the bear:** the dip and the comeback spend what is above the reserve, so in
  November 2008 and April 2020 the bear still finds under 400 free. The bear's money is the reserve, whatever the index does.
- **20% instead of 10% buys the bear 4 more trades** (51 against 47) and costs the dip and the comeback 53 more refusals;
  the account ends about the same (+779 over the 4 periods).
- **Every variant still beats every deposit in SPY in all 4 periods,** but the best account is the simplest: the free money
  in SPY (357,771), then the always-in index (about 346,500), then the trend (339,739).
- **So on this data, Index trend as the cash allocation costs more than it saves.** Its crash protection matters for the
  money held in it, not for funding the other strategies, and the reserve, not the trend, decides what the bear can buy.

### 2,000 to start, cash at 3% a year (bear 400, 20% kept for the bear)

`python research/combined/combined.py --initial 2000 --bear-trade 400 --index-max 80 --index-min 20 [--index-trend] --cash-rate 3`:
2,000 at the start and 500 a month (49,500 a period); the cash outside the index funds (a fund out of its trend, money
above 80%) earns 3% a year.

| | Free money in SPY | Always-in index, cash 3% | Index trend, no interest | Index trend, cash 3% |
|---|---|---|---|---|
| Three strategies: IRR / gain | 16.7% / 131,786 | 16.5% / 121,202 | 16.2% / 119,614 | 16.2% / 119,385 |
| Bear paid of 65 | 47 | 52 | 53 | 52 |
| Index strategy: IRR / gain | – | 9.7% / 40,461 | 10.5% / 34,538 | 10.6% / 35,017 |
| Account at the end, 4 periods added | 370,087 | 360,614 | 352,152 | 355,758 |
| Account against every deposit in SPY (IRR points a year) | +2.2 to +3.1 | +1.4 to +3.3 | +0.5 to +2.8 | +0.8 to +3.1 |

- **3% on the cash adds 3,606 over the 4 periods to the trend** (about 900 a period: it holds 2,500 to 5,500 cash on
  average). It doesn't close the gap: the trend still ends 4,856 below the always-in index, behind in 3 of 4 periods
  (−2,370, −1,724, −5,148) and ahead in 2015–22 (+4,386).
- **The extra 1,000 at the start hardly reaches the bear:** 52 of 65 against 51 with 1,000, because the dip and the comeback
  spend it in the first months and the bear's money is the 20% reserve. It adds about 3,100 a period to the account
  (trend without interest: 352,152 against 339,739 with 1,000).
- **The ranking holds:** the free money in SPY ends highest, then the always-in index, then the trend; all beat every
  deposit in SPY in all 4 periods.

### Index trend against the always-in index: the bad years

`out/combined-years.md`, from `research/combined/combined_years.py` on the 2,000-start runs with cash at 3%. The account's
time-weighted return a year (deposits are not gain), its worst full year and its largest fall (month-start values):

| Period | Worst full year: always in | Index trend | Largest fall: always in | Index trend | A year: always in | Index trend |
|---|---|---|---|---|---|---|
| 2007–14 | −44.5% (2008) | **−38.5%** | −58.2% | **−52.6%** | +11.0% | +11.3% |
| 2011–18 | −9.5% (2011) | **−6.9%** | −28.8% | **−25.5%** | +13.4% | +12.3% |
| 2015–22 | −10.0% (2018) | **−8.1%** | −29.3% | **−24.8%** | +13.7% | +13.8% |
| 2019–26 | −23.3% (2022) | **−21.5%** | −25.1% | **−23.5%** | +20.9% | +19.3% |

- **Index trend does its job: every bad year and every fall is smaller,** by 1.8 to 6.0 points a year and 1.6 to 5.6 points
  of fall, most in 2008 (−38.5% against −44.5%), when it was out of the market by September and held a quarter of the
  account as cash.
- **It costs in the rebounds:** 2019 +29.9% against +41.6% (still out after the late-2018 fall), 2012 −4.3 points, 2015 −3.9
  and −5.4. It gains in 2020 (+37.0% against +32.2%): sold on 2 to 10 March, it missed the last part of the fall to the 23 March low.
- **It can only protect its own share:** before each crash the index funds are 18% to 50% of the account; the dip and the
  comeback stocks are the rest, and they fall harder than the indexes (2008: the account −44.5% always in, SPY −34.3%). The
  account's worst years stay deeper than SPY's in every period.
- **So Index trend trims the bad years by about 2 to 6 points for about 1,200 less a period** (355,758 against 360,614 over
  the 4 periods). Protecting the account more would mean protecting the stock strategies, which hold most of it in a crash.

## Decided: no Index trend; the free money in SPY, 10% kept for the bear, new money when the bear needs it (2026-12-06)

Ernest: Index trend trims the bad years too little to be worth it. The free money goes into SPY (always in), 10% of the money
put in is kept for the bear, and when a bear signal finds too little money he puts new money in to pay it.

`python research/combined/combined.py --initial 2000 --bear-trade 400 --index-max 100 --index-min 10 --index-funds SPY
[--bear-topup]`: 2,000 to start and 500 a month, dip 100 × 3, comeback 400 × 1, bear 400 × 5 on SPY, the Nasdaq and the DAX,
50% cap each, the decided sells.

| | Free money in SPY, no reserve | SPY, 10% for the bear | SPY, 10% + new money for the bear |
|---|---|---|---|
| Signals paid: dip / comeback / bear | 712 / 201 / 47 | 710 / 195 / 47 | 727 / 199 / **65 of 65** |
| Three strategies: IRR / gain | 16.7% / 131,786 | 16.5% / 125,874 | 16.8% / 132,918 |
| Bear gain | 6,110 | 5,773 | 8,749 |
| SPY (the index strategy): IRR / gain | – | 10.8% / 45,300 | 11.3% / 51,759 |
| New money for the bear | – | – | 6,571 |
| Account at the end, 4 periods added | 370,087 | 369,172 | 389,248 |
| Account against the same deposits in SPY (IRR points a year) | +2.2 to +3.1 | +2.2 to +3.0 | +2.0 to +3.1 |

- **The 10% alone doesn't change the bear:** 47 of 65 either way; it pays about one round of bear buys (1,200), then the
  money runs out in November 2008 and April 2020 as before.
- **The new money is small and rare:** 2,992 on 4 days in October–December 2008, 111 once in September 2011, none in
  2015–22, 3,468 on 6 days in March–May 2020. With it the bear is paid every signal (24.4% IRR).
- **It pays well, being put in at the bottom:** the account ends 5,211 above the run without it on 2,992 new money in
  2007–14 and 7,992 above on 3,468 in 2019–26 (net of the new money). The bear makes 2,976 of that; the rest comes from
  the dip and comeback (their caps and the reserve grow with the money put in) and the money in SPY.
- **The account beats the same deposits in SPY in all 4 periods** by 2.0 to 3.1 points a year.
- **What it asks of you:** up to about 3,500 of new money within two to three months of a crash, at a time when the
  account is falling too (in 2008–09 it fell 59.9% from its high, month-start values, against 52.9% for SPY).

### 3,000 to start, and 10% kept as cash for the bear (cash at 3%)

`python research/combined/combined.py --initial 3000 --bear-trade 400 --index-max 100 --index-min 10 --index-funds SPY --bear-topup
[--cash-reserve 10 --cash-rate 3]`, bad years from `out/combined-years-cash-reserve.md` (`research/combined/combined_years.py`). With
`--cash-reserve 10`, 10% of the money put in is kept as cash at 3% a year instead of in SPY; the bear pays from it first, the
dip and the comeback from SPY first. New money still pays any bear buy the budget can't.

**Profit**, the 4 periods added:

| | 2,000, all in SPY | 3,000, all in SPY | 3,000, 10% cash |
|---|---|---|---|
| Paid: dip / comeback / bear | 727 / 199 / 65 | 741 / 205 / 65 | 741 / 204 / 65 |
| Put in (with the new money for the bear) | 204,571 | 208,130 | 208,015 |
| New money for the bear | 6,571 | 6,130 | 6,015 |
| Account at the end | 389,248 | 398,247 | 385,259 |
| **Profit (account − put in)** | 184,677 | **190,117** | 177,244 |
| Account IRR against the same deposits in SPY | +2.0 to +3.1 points | +1.9 to +3.5 | +0.9 to +2.6 |

**Bad years**, the account time-weighted (month-start values):

| Period | Worst year: 3,000 all in SPY | 3,000, 10% cash | Largest fall: all in SPY | 10% cash | A year: all in SPY | 10% cash |
|---|---|---|---|---|---|---|
| 2007–14 | −46.6% (2008) | −44.1% | −60.9% | −58.0% | +9.4% | +8.9% |
| 2011–18 | −10.4% (2011) | −10.5% | −29.8% | −28.8% | +13.5% | +12.9% |
| 2015–22 | −8.4% (2018) | −7.8% | −27.8% | −26.8% | +14.1% | +13.6% |
| 2019–26 | −21.3% (2022) | −20.5% | −24.1% | −23.3% | +20.9% | +20.0% |

(SPY alone: −34.3%, −0.1%, −5.1%, −19.0% worst years; −52.9%, −18.5%, −23.8%, −23.8% largest falls.)

- **The extra 1,000 at the start pays 14 more dips and 6 more comebacks** and adds 5,440 of profit over the 4 periods (about
  1,360 a period on 1,000), with the same bad years.
- **The 10% cash costs 12,873 of profit** (about 3,200 a period): 2,700 to 2,900 on average sits at 3% instead of in SPY.
- **It softens the bad years little:** the worst year by −0.1 to +2.5 points and the largest fall by 0.8 to 2.9 points. The
  account's falls come from the stocks, as with Index trend; 10% in cash can only cushion 10%.
- **It doesn't save new money either:** the bear still needs 6,015 (against 6,130), because a full bear cycle is 6,000
  and 10% of the money put in by late 2008 or spring 2020 was 1,050 to 1,400.
- **So the cash reserve buys less protection than its cost,** about like Index trend: 2 to 3 points off a 2008-like year for
  about 3,200 a period. Its other value, money ready without selling SPY at a low, is real but the new money for the bear
  already covers that case.

## Decided: 3,000 to start, the free money all in SPY (2026-12-06)

Ernest chose `combined-3000-500-bear400-index10-100-spy-topup`: 3,000 to start and 500 a month, the free money all in SPY,
10% of the money put in kept for the bear (in SPY), new money when a bear buy finds too little. No Index trend, no cash
reserve: both cost more profit than the 2 to 3 points they take off a 2008-like year. Recorded in `docs/decisions.md`, with
the bear's sale at the old high; the shared budget is a ROADMAP idea.


### Bear at 500 a trade, the comeback up to 70%

`python research/combined/combined.py --initial 3000 --bear-trade 500 --cap-comeback 70 --index-max 100 --index-min 10 --index-funds SPY
--bear-topup`, bad years from `out/combined-years-bear500-comeback70.md`. As decided, except the bear buys 500 a trade (2,500
a cycle) and the comeback may hold 70% of the money put in; the dip stays at 50%.

| | Decided (bear 400, comeback 50%) | Bear 500, comeback 70% |
|---|---|---|
| Paid: dip / comeback / bear | 741 / 205 / 65 | 739 / 227 / 65 |
| Comeback refused: budget / cap | 65 / 38 | 81 / 0 |
| New money for the bear | 6,130 | 11,435 |
| Put in (with the new money) | 208,130 | 213,435 |
| Account at the end | 398,247 | 410,158 |
| **Profit** | 190,117 | **196,723** |
| Account IRR by period | 14.9 / 12.6 / 12.8 / 18.6% | 15.0 / 12.6 / 13.2 / 18.0% |
| Against the same deposits in SPY | +1.9 to +3.5 points | +1.8 to +3.2 |
| Worst full year by period | −46.6 / −10.4 / −8.4 / −21.3% | −45.9 / −10.1 / −8.0 / −21.3% |

- **The 70% cap is no longer the limit:** no comeback buy is refused by it, and 22 more are paid. The comeback's refusals
  move to the budget, all in the crashes (2008–09, 2011, 2020), when the bear and the dip want the same money.
- **The bear at 500 nearly doubles the new money it asks:** 11,435 against 6,130, up to 4,900 within two months of a
  crash (October–December 2008, March–May 2020). The 10% reserve covers less of a 2,500 cycle than of a 2,000 one, and in
  2015–22 the budget now runs short in May 2020 (18 refusals, none before).
- **The extra profit is about the extra money:** +6,606 of profit on +5,305 more put in, almost all of it at crash lows.
  The average IRR stays at 14.7%; 2019–26 loses 0.6 points, not traced; a likely cause is the comeback buying more in 2021, before the 2022 fall.
- **The bad years don't change** (within 0.7 points): the bear is still a small part of the account.

### The dip at most 40%

`python research/combined/combined.py --initial 3000 --bear-trade 500 --cap-comeback 70 --cap-dip 40 --index-max 100 --index-min 10
--index-funds SPY --bear-topup`, bad years from `out/combined-years-dip40.md`. As the run above (bear 500, comeback 70%), with
the dip capped at 40% of the money put in (`--cap-dip`, new).

| | Dip 50% | Dip 40% |
|---|---|---|
| Paid: dip / comeback / bear | 739 / 227 / 65 | 705 / 229 / 65 |
| Dip refused: budget / cap | 38 / 87 | 38 / 121 |
| Dip IRR | 14.8% | 15.2% |
| New money for the bear | 11,435 | 11,561 |
| Profit, 4 periods added | 196,723 | 196,723 |
| Account IRR by period | 15.0 / 12.6 / 13.2 / 18.0% | 14.9 / 12.5 / 13.1 / 18.2% |
| Worst full year by period | −45.9 / −10.1 / −8.0 / −21.3% | −48.4 / −9.1 / −8.6 / −20.6% |

- **It changes almost nothing:** 34 fewer dips (4%), the money goes to SPY instead, and the profit ends the same (to the
  unit, by chance of rounding). The dip's 14.8% and SPY's 11.3% are close enough that moving 34 trades of 100 between them
  hardly shows.
- **The cap bites late in a period** (65 of the 121 in 2019–26, 38 in 2011–18), when the dip has grown into its share;
  the comeback doesn't pick up the money (2 more), as it is limited by its signals and the crash budget, not by its cap.
- **The bad years move both ways** (−2.5 to +1.0 points), not traced; no sign that a lower dip share protects the account.

### The comeback without a cap, new money when it finds too little

`python research/combined/combined.py --initial 3000 --bear-trade 400 --cap-comeback 0 --comeback-topup --index-max 100 --index-min 10
--index-funds SPY --bear-topup`, bad years from `out/combined-years-comeback-nocap.md`. As decided, but the comeback has no
cap and, like the bear, a comeback buy the budget can't pay is paid with new money that day (`--comeback-topup`, new; it keeps
the bear's 10% reserve whole). The dip keeps its 50% cap and no new money.

| | Decided | Comeback no cap, new money |
|---|---|---|
| Paid: dip / comeback / bear | 741 / 205 / 65 | 772 / 308 / 65 |
| New money: comeback / bear | – / 6,130 | 45,384 / 1,735 |
| Put in (with the new money) | 208,130 | 249,119 |
| Account at the end | 398,247 | 507,349 |
| **Profit** | 190,117 | **258,230** |
| The same deposits in SPY: profit | 146,316 | 206,475 |
| **Profit above SPY** | 43,801 | **51,755** |
| Account IRR by period | 14.9 / 12.6 / 12.8 / 18.6% | 15.0 / 12.6 / 13.5 / 19.0% |
| Time-weighted a year | 9.4 / 13.5 / 14.1 / 20.9% | 8.8 / 12.7 / 14.5 / 19.8% |
| Worst full year | −46.6 / −10.4 / −8.4 / −21.3% | −45.7 / −11.7 / −8.6 / −19.8% |
| The comeback's share of the account (average; most at cost) | 23–36%; 45–49% | 33–48%; 58–69% |

- **Every comeback is paid (308),** and the dip gets 31 more, as the comeback no longer takes its money in crashes.
- **The new money is large and comes all at once:** 45,384 over the 4 periods, almost all in crashes: 13,491 in 2008
  (8,741 in October alone), 6,716 in August–September 2011, 11,389 in March 2020, 5,850 in 2022. Comebacks signal in
  bunches when the market falls, the same days the bear wants its money.
- **Most of the extra profit is the extra money's:** +68,113 of profit on +40,989 more put in, but the same money in SPY on
  the same days would have made +60,159. The comebacks paid with new money add about 8,000 over the 4 periods (2,000 a
  period) above that.
- **The account's own return falls a little:** time-weighted, which leaves out the timing of the new money, it is lower in 3
  of 4 periods (−0.6 to −1.1 points), and the bad years move −1.3 to +1.5 points. The comeback grows to half the account.
- **So it mostly asks you to invest more at the lows,** which SPY would reward almost as well, while making the account more
  of the comeback's. The higher money-weighted IRR (+0.0 to +0.7) comes from the new money's timing, not from better
  trades.

### The STL2 plan's setting: bear first, waiting buys

`python research/combined/combined.py --initial 3000 --bear-trade 500 --cap-comeback 60 --index-max 100 --index-min 10 --index-funds
SPY --bear-topup --priority [--wait 10]`, bad years from `out/combined-years-stl2.md`; the plan is `research/STL2.md`. Dip 50%,
comeback 60%, bear 5 trades of 500 with new money when the pool is short. New options: `--priority` pays a day's buys
the bear first, then the comeback, then the dip; `--wait 10` keeps a refused dip or comeback buy waiting up to 10 trading
days while the last close stays within 5% of its price (`--wait-band`), an approximation of the app's open window.

| | Decided (bear 4 units, comeback 50%) | Plan | Plan, waiting buys |
|---|---|---|---|
| Paid: dip / comeback / bear | 741 / 205 / 65 | 739 / 220 / 65 | 749 / 219 / 65 |
| New money for the bear | 6,130 | 9,625 | 9,809 |
| Profit | 190,117 | 194,463 | 193,969 |
| Profit above the same deposits in SPY | 43,801 | 42,229 | 41,470 |
| Account IRR by period | 14.9 / 12.6 / 12.8 / 18.6% | 14.9 / 12.6 / 13.0 / 18.1% | 14.6 / 12.9 / 12.9 / 18.1% |
| Worst full year by period | −46.6 / −10.4 / −8.4 / −21.3% | – | −45.1 / −10.7 / −8.8 / −21.3% |

- **The plan ends where the decided setup did:** about 42,000 above SPY over the 4 periods, the same bad years. The extra
  bear money (5 units) earns its 24.4% but is too small a part of the account to show.
- **The bear first cuts the new money** from 11,435 (random order, comeback 70%) to 9,625: on a crash day it takes the free
  money before the dip and the comeback.
- **Waiting buys:** 41 paid after waiting, mostly dips in late 2008; they take the money of later signals, so the totals
  hardly move (−494 of profit). The window here is an approximation.
- **Pace** (money spent on buys, sale money reused included, 28 full years): median 4,500 a year, 1,900 to 11,600 in 8 years
  of 10, 19,500 in 2020; 10,500 in March 2020 alone.

### The plan against the same deposits in the leaders list

`python research/combined/combined_leaders.py` (`out/combined-leaders.md`): the STL2 plan's setting (bear first, no waiting buys)
against the same deposits, the new money for the bear included, put in the 45 leaders of the list in force: *held* (each
deposit split equally, never sold) or *refreshed* (sold and bought again equally in each new list every 27 months). 0.2% a
trade on the lists.

| Period | IRR: plan | SPY | List held | List refreshed | Worst year: plan | SPY | held | refreshed |
|---|---|---|---|---|---|---|---|---|
| 2007–14 | 14.9% | 13.2% | 16.0% | 14.0% | −45.9% (2008) | −34.3% | −38.0% | −38.0% |
| 2011–18 | 12.6% | 10.3% | 13.1% | 13.4% | −10.3% (2011) | −0.1% | −4.4% | −4.4% |
| 2015–22 | 13.0% | 9.9% | 12.7% | 13.3% | −7.7% (2018) | −5.1% | −6.8% | −8.0% |
| 2019–26 | 18.1% | 15.2% | 17.6% | 20.3% | −21.0% (2022) | −19.0% | −14.1% | −10.9% |

Profit, the 4 periods added, on 211,625 put in: plan 194,463, SPY 152,234, list held 197,613, **list refreshed 207,222**.

- **Holding the list does as well as the plan or better, with milder bad years.** Refreshed, it beats the plan in 3 of 4
  periods and by 12,759 in total; its worst year is 6 to 10 points milder in 3 periods (2008: −38.0% against −45.9%;
  2022: −10.9% against −21.0%) and about the same in 2018.
- **So the plan's edge over SPY comes from the list, not from the timing.** The dip and the comeback buy only list stocks,
  only on their signals, and leave half the money in SPY; buying the whole list with every deposit gets the list's return
  on all the money from day one.
- **The plan's deeper falls** likely come from its buys bunching in crashes (the dip and the comeback signal on falls, the bear on
  25% drops) on top of the money already invested (not traced); the list held is spread over 45 stocks at all times.
- **Caveat:** the list's quality is what's being tested. The draw is point-in-time (members and prices up to each refresh),
  but a member Yahoo has no prices for is left out of the draw, so stocks that failed may be missing. That favours both the
  list and the strategies on it, the list more, as it holds every member.

### The leaders list refreshed, with the bear paid from the list

`python research/combined/leaders_bear.py` (`out/leaders-bear.md`): 3,000 + 500 a month into the 45 leaders, refreshed every 27
months; the bear (5 × 500 a cycle, 3 indexes) is paid by selling the list pro rata, and its sale at the old high goes back
into the list. No new money. 0.2% a trade.

| Period | IRR: list | List + bear | SPY | Bear IRR | Sold from the list for the bear | Worst year: list | List + bear | Largest fall: list | List + bear |
|---|---|---|---|---|---|---|---|---|---|
| 2007–14 | 13.2% | 13.1% | 12.6% | 22.9% | 10,020 | −37.6% (2008) | −39.3% | −53.6% | −55.7% |
| 2011–18 | 13.4% | 13.7% | 10.2% | 28.3% | 2,505 | −3.9% (2011) | −1.6% | −23.3% | −20.6% |
| 2015–22 | 13.3% | 13.1% | 9.9% | 71.1% | 10,020 | −8.0% (2018) | −8.0% | −22.6% | −22.6% |
| 2019–26 | 19.9% | 19.9% | 14.9% | 65.7% | 10,020 | −10.9% (2022) | −11.6% | −25.1% | −25.2% |

Profit, the 4 periods added, on 202,000 put in: list 184,949, **list + bear 185,042**, SPY 135,901.

- **The bear adds nothing when the list pays for it:** +93 over the 4 periods. Its own IRR is high (23% to 71%), but the
  list stocks it sells at the low recover as much as the indexes it buys, and its sale at the old high goes back into the
  list near a high. It swaps one rebound for another.
- **It doesn't soften the bad years either:** −1.7 to +2.3 points on the worst year; in 2008 it is worse (it buys from
  October 2008, before the March 2009 low).
- **In the plan the bear paid off,** likely (not traced) because it is paid with new money or with money that sat in SPY, which rebounds less
  than the list. With the list as the pool, the bear's value is only the new money put in at the lows.

### The leaders list refreshed, with the bear paid by new money

`python research/combined/leaders_bear.py --new-money` (`out/leaders-bear-new-money.md`): as above, but each bear buy (5 × 500 a
cycle, 3 indexes) is paid with new money put in that day; its sale at the old high goes into the list. Against the same
deposits, the new money included, all in the list or all in SPY.

| Period | New money | IRR: list, same deposits | List + bear | SPY | Worst year: list | List + bear | SPY |
|---|---|---|---|---|---|---|---|
| 2007–14 | 10,000 | 14.4% | 14.3% | 13.6% | −38.5% (2008) | −39.2% | −34.3% |
| 2011–18 | 2,500 | 13.6% | 13.9% | 10.5% | −5.0% (2011) | −2.9% | −0.1% (2015) |
| 2015–22 | 10,000 | 13.7% | 13.6% | 10.3% | −8.0% (2018) | −8.0% | −5.1% |
| 2019–26 | 10,000 | 20.8% | 20.6% | 15.6% | −10.8% (2022) | −11.2% | −19.0% |

Profit, the 4 periods added, on 234,500 put in (32,500 of it new money): **list + bear 235,852**, the same money all in the
list 236,704, SPY 174,173. The list alone on 3,000 + 500 (no new money) made 184,949.

- **The bear's new money earns well:** +50,903 of profit on 32,500 put in at the lows, against the list with no new money.
- **But the list does the same with it:** the same new money put in the list on the same days ends 852 higher. The bear's
  indexes and the list's stocks recover about equally from a crash.
- **So on a list, the bear is a signal to invest more at the lows, not a better place for the money.** Its value is the
  timing of the new money, and that timing would earn as much put straight into the list.
- **The bad years don't change** (−0.7 to +2.1 points).

### The bear as a signal to add money to the list: SPY against the Nasdaq

`python research/combined/leaders_bear.py --signals` (`out/leaders-bear-signals.md`): the list refreshed, 3,000 + 500 a month; each
bear buy of the index (up to 5 a cycle, as the Bear rules make them) is an extra 500 put in the list that day. Nothing is
bought in the index. *IRR of the extra*: that money's own rate a year, from its deposits to the period's end.

| Signal | Cycles (4 periods) | Extra money | Profit above no extra | IRR of the extra | Its IRR by period |
|---|---|---|---|---|---|
| SPY | 3 | 7,500 | 13,723 | 19.0% | 18.2 / – / 19.6 / 23.5% |
| Nasdaq | 5 | 12,500 | 17,337 | 19.1% | 18.2 / – / 18.1 / 23.0% |
| All 3 (with the DAX) | 13 | 32,500 | 51,755 | 18.7% | 18.6 / 15.3 / 19.3 / 23.3% |

(The list's own IRR on the regular deposits: 13.2 / 13.4 / 13.3 / 19.9%.)

- **The crash money earns more than the regular deposits:** about 19% a year against 13% to 20%, 2 to 6 points more in
  each period with a signal. Buying at the lows pays, as timing and not only as more money.
- **SPY and the Nasdaq earn the same per unit of money** (19.0% against 19.1%). They differ in how often they ask: SPY 3
  cycles (October 2008; March 2020, which counts in two periods), the Nasdaq 5 (the same, plus May 2022 in two periods:
  SPY didn't fall 25% from its 126-day high in 2022). The 2008 and 2020 signals are the same day for both.
- **The DAX adds 5 of the 13 cycles** (October 2008, August 2011 in two periods, March 2020 in two), one of them in 2011
  when neither US index fell 25%.
- **So the choice of index is about how much new money you want to put in,** not about the return: SPY asks about 7,500
  over the 4 periods, the Nasdaq 12,500, all 3 32,500.
- **Caveat:** 13 cycles in 4 crashes, all of which recovered within a few years; and the periods overlap, so the same
  crash counts in two.

### The list as the account: when to sell a stock that left it, how often to draw it again

`python research/combined/list_sell.py --refresh 9,12,15,21,24,27` (`out/list-sell.md`, `list-sell.csv`; new drafts
`data/draft-8y-refresh{9,12,21,24}m.json` from `research/leaders_draft.py`). 3,000 + 500 a month and 500 on each Nasdaq bear
buy, bought equally in the 45 leaders of the list in force, never rebalanced. A stock off the list at a refresh is sold N
months later unless a later refresh puts it back (*after N*), held to the end (*never*), or everything is sold and bought
again at each refresh (*rebalance*, the earlier tests). 6 refresh intervals × 8 rules × 4 periods.

Profit, the 4 periods added (on 202,000 + 12,500 of Nasdaq extra money):

| Refresh | After 12 | 15 | 18 | 21 | 24 | 28 | Never | Rebalance |
|---|---|---|---|---|---|---|---|---|
| 9 months | 202,421 | 208,106 | 205,536 | 205,972 | 206,497 | 199,613 | 190,911 | 197,650 |
| 12 | **211,473** | 206,768 | 204,123 | 205,114 | 202,645 | 202,009 | 193,131 | 214,490 |
| 15 | 196,757 | 192,813 | 189,525 | 196,447 | 195,984 | 196,679 | 191,196 | 174,263 |
| 21 | 207,364 | 200,013 | 199,484 | 193,868 | 191,226 | 191,106 | 189,630 | 185,561 |
| 24 | 190,669 | 204,621 | 213,229 | **220,606** | 205,449 | 206,162 | 196,513 | 188,475 |
| 27 | 191,240 | 195,751 | 195,786 | 205,067 | 202,974 | 201,741 | 191,279 | 202,286 |

- **Selling beats never selling:** 33 of the 36 *after N* runs end above *never* for their refresh, by up to 24,000; never
  selling averages 192,110 against 199,552 to 204,512 for the *after N* rules.
- **How long to wait hardly matters:** averaged over the 6 intervals, *after 12* to *after 28* end within 5,000 of each other
  (*after 21* highest, 204,512). The rank of N changes from one interval to the next, so no N is clearly best.
- **No refresh interval is clearly best:** averaged over the *after N* rules, 9, 12 and 24 months end about 205,000, 15, 21
  and 27 months 195,000 to 199,000, with no trend from short to long. The gaps come from which draw dates the interval hits
  (4 overlapping periods), not from the interval as such.
- **Rebalancing is the least steady:** from 174,263 (15 months) to 214,490 (12 months).
- **The worst year is the same everywhere** (−37.7% to −42.8%, always 2008; the largest fall −53.7% to −58.4%).
- **A simple rule does as well as any:** the list drawn every 12 months, and a stock off it at two draws in a row sold
  (*12, after 12*): 211,473, the fourth best of 48 and about 10,000 above the current 27 / 28 (201,741). The best, *24, after 21*
  (220,606), sells 3 months before the next draw, which has no reason to work better than 2 draws in a row.
- **Caveat:** the differences between neighbouring settings (5,000 to 15,000 over 4 periods, about 0.3 to 1 point of IRR)
  are within what the draw dates alone move; only *sell rather than never* holds across the board.

### The chosen list setting on 6-year periods

Chosen (Ernest, 2026-12-06): the list drawn every 12 months; a stock off it at two draws in a row (12 months) is sold; 500
extra on each Nasdaq bear buy. `python research/combined/list_sell.py --refresh 12 --after 12 --length 6 --step 4 --count 5`
(`out/list-sell-6y.md`; new draft `data/draft-6y-refresh12m.json`): 5 periods of 6 years, 2 years overlap (2005–10 to
2021–26, the last to today). The Nasdaq buys are the 8-year bear runs' that fall in each period (none in 2005–07).

| Period | Put in | IRR: chosen | Never sell | Rebalance | SPY, same deposits | Worst year: chosen | SPY |
|---|---|---|---|---|---|---|---|
| 2005–10 | 41,000 | 10.9% | 10.7% | 6.9% | 4.5% | −40.9% (2008) | −34.3% |
| 2009–14 | 38,500 | 17.6% | 18.3% | 19.4% | 17.5% | −4.1% (2011) | +2.5% |
| 2013–18 | 38,500 | 12.9% | 12.0% | 11.0% | 8.7% | −1.7% (2018) | −5.2% |
| 2017–22 | 43,500 | 10.4% | 11.5% | 15.0% | 9.2% | −21.9% (2022) | −18.6% |
| 2021–26 | 41,000 | 21.9% | 19.7% | 20.9% | 14.4% | −18.9% (2022) | −19.0% |

Profit, the 5 periods added: chosen 124,513, never 120,460, rebalance 124,513 (the same total by chance; the periods differ).

- **The list beats SPY in all 5 periods,** by 3.9 points a year on average (14.8% against 10.9%), but only by 0.1 in
  2009–14.
- **The chosen rule beats never selling in 3 of 5 periods** and by 4,053 in total, a smaller edge than on 8 years.
- **It matches rebalancing in total and is steadier:** rebalancing ranges from 6.9% to 19.4%, the chosen rule from 10.4%
  to 21.9%.
- **The bad years are worse than SPY's** in 2008 (−40.9% against −34.3%) and 2022 in 2017–22 (−21.9% against −18.6%), about
  the same in 2021–26. The list holds 45 growth-tilted stocks; it falls harder in a broad crash.
- **Fixed in `list_sell.py`:** a period's last year now counts in the worst year (the period's last day closes its last
  month). `research/combined/combined_years.py` still leaves the last year out, so the earlier worst-year tables miss 2022 in
  2015–22 and 2010 in 6-year periods; the 8-year sell grid above is rerun (its profits are unchanged; its worst years now
  include 2022, down to −25.3%).

### The chosen list setting with eToro's costs

eToro's fees (etoro.com/trading/fees, read 2026-12-06): real stocks $1 or $2 a buy and a sale depending on the country
($1 for Ernest); none on ETFs; none on opening a recurring-investment buy; no markup on the market spread; 0.75% to convert
between a EUR account and USD (20% to 80% less with Club tiers; free on recurring-investment deposits). The spread of large
US stocks isn't published: 0.05% a side is assumed here.

`python research/combined/list_sell.py --refresh 12 --after 12 --length 6 --step 4 --count 5 --min-trade 150|200`
(`out/list-sell-6y-min150-fee1.md`, `-min200-fee1.md`): the chosen setting on 6-year periods, with trades of at least 150 or
200 (a 500 deposit makes 3 trades of 167 or 2 of 250), each to the next stock of the list in turn (alphabetical,
continuing across draws) instead of split equally over 45; $1 and 0.05% a buy or sale. Money below the minimum waits for the
next deposit.

| | 0.2% a trade, split equally | Min 150, $1 | Min 200, $1 |
|---|---|---|---|
| Profit, 5 periods | 124,513 | 123,066 | 124,486 |
| IRR (average) | 14.77% | 14.68% | 14.74% |
| IRR by period | 10.9 / 17.6 / 12.9 / 10.4 / 21.9% | 11.8 / 18.0 / 12.3 / 10.5 / 20.8% | 11.4 / 18.4 / 12.8 / 9.3 / 21.8% |
| Trades a period (6 years) | – | 390 to 520 | 281 to 375 |
| Costs a period | – | 426 to 573 | 317 to 427 |
| Worst year (2008) | −40.9% | −42.0% | −41.2% |

- **The costs are small:** about 300 to 600 per 6-year period, 0.8% to 1.3% of the money put in over the 6 years; the 0.2% used
  so far was about right.
- **Buying in turn instead of all 45 at once changes little:** the totals end within 1,500 of each other; single periods move
  by up to 1.1 points, from which stocks happen to be bought when, not from the costs.
- **200 is the better minimum:** a quarter fewer trades and costs, the same result. With $1 a trade the fee is 0.4% of a 250
  buy (0.7% of 150).
- **Not modelled:** the 0.75% EUR to USD conversion, which applies to SPY the same way (about 3.75 on a 500 deposit; none
  with a recurring investment), and the $1 opening fee a recurring-investment buy doesn't pay.

### Is it the sectors? The list without one group at a time

`python research/combined/list_sell.py --refresh 12 --after 12 --length 6 --step 4 --count 5 --min-trade 200 --exclude <group>`
(`out/list-sell-6y-min200-fee1-no-*.md`; `--exclude-industry Semiconductor` also drops semiconductor stocks among the
momentum seats). The chosen setting with eToro's costs; a group's stocks are left out of every draw, the rest of the list
keeps its picks (so the list is shorter, not refilled). SPY on the same deposits: 10.9% a year on average.

| Left out | Seats | Profit, 5 periods | IRR (average) | IRR by period | Worst year (2008) |
|---|---|---|---|---|---|
| Nothing (45 stocks) | – | 124,486 | 14.7% | 11.4 / 18.4 / 12.8 / 9.3 / 21.8% | −41.2% |
| Semiconductors | 5 | 114,412 | 13.9% | 12.7 / 18.5 / 11.7 / 9.5 / 17.3% | −39.8% |
| … and semiconductors among the momentum seats | 5+ | 114,048 | 13.9% | 12.7 / 18.5 / 11.7 / 9.3 / 17.3% | −39.8% |
| Hardware | 3 | 112,668 | 13.7% | 10.3 / 17.1 / 12.6 / 10.0 / 18.6% | −39.8% |
| Internet and platforms | 4 | 119,805 | 14.2% | 9.0 / 17.0 / 10.5 / 11.9 / 22.6% | −41.6% |
| Big pharma | 3 | 121,982 | 14.6% | 11.7 / 18.3 / 12.9 / 9.5 / 20.5% | −43.3% |
| Grid and power equipment | 5 | 122,605 | 14.6% | 10.5 / 18.7 / 13.2 / 9.9 / 20.8% | −42.2% |
| Oil and gas | 3 | 123,845 | 14.7% | 10.3 / 18.6 / 13.5 / 9.1 / 21.8% | −43.9% |
| Banks | 3 | 125,055 | 14.9% | 11.5 / 18.7 / 12.9 / 10.3 / 20.9% | −41.7% |
| Software | 5 | 126,059 | 14.8% | 11.5 / 19.3 / 10.5 / 10.4 / 22.5% | −43.4% |
| Utilities and renewables | 4 | 133,879 | 15.5% | 12.0 / 19.2 / 12.5 / 9.9 / 24.0% | −42.6% |
| Momentum seats | 10 | 137,005 | 15.9% | 11.8 / 18.9 / 13.2 / 11.1 / 24.2% | −38.1% |
| **All 4 tech groups** (semis, software, hardware, internet) | 17 | 92,448 | 11.6% | 9.6 / 14.9 / 5.8 / 12.4 / 15.2% | −37.0% |

- **The semiconductors add about 10,000** (0.8 points a year), almost all of it in 2021–26 (21.8% against 17.3%); in
  2005–10 the list does better without them. Without them the list still beats SPY in all 5 periods (13.9% against 10.9%).
- **Hardware adds as much with 3 seats** (12,000, 1.0 point): the tech groups carry the most.
- **Without all 4 tech groups the edge almost goes:** 11.6% against SPY's 10.9%, behind SPY in 2009–14 and 2013–18. So
  much of the list's lead over SPY comes from its tech seats, which did well over 2005–2026.
- **Two groups cost money:** without the 10 momentum seats the list makes 12,500 more (and its 2008 is 3 points milder);
  without utilities and renewables 9,400 more. Single-group results move by about as much as the draw dates do, so they
  are hints, not settings: dropping the momentum seats would be the next thing to test.
- **Caveat:** 2005–2026 rewarded US tech. The list's lead depends on the next 20 years doing the same. (The draw itself
  looks only at data up to each draw date, so it doesn't pick later winners.)

### How solid is the edge? The chosen setting as one account, 2005 to today

`python research/combined/list_edge.py` (`out/list-edge.md`): the chosen setting (yearly draw, sold off two draws in a row, Nasdaq
signal, trades of 200 in turn at $1 + 0.05%) as one account from January 2005 to December 2026, against the same deposits in
SPY.

- **Over these 22 years the edge is large and steady:** 16.3% a year time-weighted against 10.5% (IRR 18.2% against 12.6%);
  the list beats SPY in 18 of 22 years; mean yearly excess +7.0% (median +6.2%), t = 3.4; a bootstrap of the years puts the
  mean excess between +3.7% and +10.3% (90%).
- **Part of it is more market, not skill:** beta 1.18 to SPY. The monthly regression leaves an alpha of +3.9% a year.
- **The costs don't matter:** 5,819 over 22 years, 0.08 points of IRR.
- **The risk is larger:** 2008 −41.2% (SPY −34.3%), 2022 −32.2% (SPY −19.0%), 2011 −4.9% (SPY +2.5%); tracking error 8.5%
  a year, so a year 10 points behind SPY is normal.
- **Survivorship:** in the 2005 draw only 274 of 495 members had Yahoo prices (55%); by 2020 over 90%. Missing members are
  delisted firms, failures among them, so the early years are flattered. The edge is larger in 2016–2026 (+9.0% a year on
  average) than in 2005–2015 (+5.1%), so survivorship isn't its main source.
- **Hindsight in the groups:** the stocks are drawn with data up to each draw, but the 9 groups (semiconductors, grid and
  power, internet and platforms…) were chosen in 2026. Without the 4 tech groups the 6-year tests' edge falls from 3.9 to
  0.7 points a year. This bias can't be measured from inside the data.

### With Spanish tax on the stocks sold

`python research/combined/list_edge.py`, its last section: the same account with each year's gains less losses on the stocks sold
(losses carried 4 years) taxed at the Spanish savings rates (19% to 30%, 2025–2026 brackets for every year) and paid on
1 July of the next year from outside money. SPY is never sold, so it pays only if sold at the end. Dividends, EUR/USD and the
2-month wash-sale rule left out.

- **Tax paid on the way: 112,239 over 22 years,** small until 2020 (under 3,000 a year), then 7,000 to 18,500 a year and
  56,470 for 2025, as the account grew and the sold stocks carried large gains.
- **Held, the tax costs 0.9 points of IRR:** 17.26% against 18.15% untaxed and SPY's 12.56% (untaxed, as it is never sold).
  The edge falls from 5.6 to 4.7 points.
- **Sold at the end, the gap narrows less:** the list's 15.93% after all tax against SPY's 10.81%, an edge of 5.1 points.
  SPY's deferral is worth about 0.5 points a year over the list's yearly sales; selling everything in one year puts most of
  the gain in the 30% bracket (243,960 for the list, 148,121 for SPY).
- **Approximations:** one year's sale at the end overstates the final tax (selling over several years uses the lower
  brackets); today's brackets applied to 2005–2024 slightly overstate the early tax; dividends, taxed every year for both,
  would narrow SPY's deferral advantage.

### Without the momentum seats, and without the Nasdaq extra buys

`python research/combined/list_edge.py [--exclude Momentum] [--extra 0]` (`out/list-edge-no-momentum*.md`, `-no-bear.md`) and
`python research/combined/list_sell.py --length 6 --step 4 --count 5 --refresh 12 --after 12 --min-trade 200 [--exclude Momentum]
--extra 0` (`out/list-sell-6y-min200-fee1-no-*bear.md`). The chosen setting with eToro's costs; the momentum seats are the
10 of 45 drawn on 12-month momentum from any sector; without them the list keeps its 35 group seats.

| One account 2005–2026 | Put in | Account | IRR | SPY | Edge | After all tax | SPY after tax | Worst year |
|---|---|---|---|---|---|---|---|---|
| Chosen setting | 142,000 | 1,527,870 | 18.15% | 12.56% | 5.6 | 15.93% | 10.81% | −41.2% |
| Without momentum | 142,000 | 1,731,462 | 19.02% | 12.56% | 6.5 | 16.77% | 10.81% | −38.1% |
| Without the bear buys | 134,500 | 1,449,133 | 18.07% | 12.46% | 5.6 | 15.87% | 10.74% | −41.0% |
| Without both | 134,500 | 1,655,740 | 19.00% | 12.46% | 6.5 | 16.77% | 10.74% | −38.0% |

| 6-year periods (5) | Put in | Profit | IRR | SPY | Edge | Worst year |
|---|---|---|---|---|---|---|
| Chosen setting | 202,500 | 124,486 | 14.74% | 10.86% | 3.9 | −41.2% |
| Without momentum | 202,500 | 137,005 | 15.85% | 10.86% | 5.0 | −38.1% |
| Without the bear buys | 192,500 | 117,627 | 14.55% | 10.65% | 3.9 | −41.0% |
| Without both | 192,500 | 128,958 | 15.64% | 10.65% | 5.0 | −38.0% |

- **The bear buys change nothing but the amount:** the edge over SPY is the same to 0.1 point with or without them. The 15
  extra 500s (7,500) end as 78,737 in the list, and the IRR barely moves (18.07% to 18.15%): they earn what the other deposits earn.
  They are a habit for adding money in a crash, not a source of edge.
- **Without the momentum seats the list does better:** +0.9 points of IRR on one account, +1.1 on the 6-year periods, ahead
  of the chosen setting in all 5 periods, a milder worst year (−38% against −41%), and 1,100 fewer trades. It beats SPY in
  17 of 22 years instead of 18.
- **But it leans more on hindsight:** the momentum seats are the only part of the list not tied to a sector chosen in 2026;
  the 9 groups were picked knowing which sectors led. Dropping momentum makes the list fully the groups, so its better
  result is the part least likely to repeat. The 6-year test without the 4 tech groups (edge 0.7 points) is the warning.

### Are the momentum seats better than SPY or random picks?

`python research/combined/momentum_seats.py --base 6y-refresh12m --hold 12` and `--base 8y-refresh27m --hold 27`
(`out/momentum-seats-*.md`): each draw's 10 momentum seats held in equal parts until the next draw, against SPY, the 35 group
seats, every drawable member in equal parts, and 2,000 random sets of 10 from the same members (not in a group seat, with a
12-1 momentum, at most 3 per sector).

| Draw | Draws | Momentum | Random | Groups (35) | All | SPY | Momentum beats random |
|---|---|---|---|---|---|---|---|
| Every January, held 12 months | 22 | +11.1% | +11.7% | +16.9% | +12.0% | +11.4% | 11 of 22, rank 49% |
| Every 27 months, held 27 months | 16 | +10.1% | +11.8% | +15.1% | +12.1% | +11.8% | 5 of 16, rank 41% |

- **The momentum seats are no better than chance:** they rank at the middle of the random draws, and trail SPY by 0.3 and
  1.8 points a year. The 12-1 rank adds nothing over drawing 10 of the same stocks at random.
- **They swing more:** 2008 −63.9% (random −34.6%), 2009 +0.3% (random +38.6%): momentum stocks before a turn are the ones
  that fall hardest and recover last, the known momentum crash.
- **The list's edge is the groups:** +16.9% and +15.1% a year against SPY's +11.4% and +11.8%; an equal-weight S&P 500
  (*All*) adds only about 0.5 points. This matches the list without momentum doing better, and puts all of the edge on
  the 9 groups chosen in 2026 (*Hindsight in the groups*).
### A trailing P/E list: the 10 cheapest leaders (2011–2026)

`python research/combined/pe_list.py` (`out/pe-list.md`): at each January draw from 2011, the 10 of the 45 leaders with the lowest
trailing P/E make the whole list; the 10 highest and all 45 for comparison. Trailing P/E: the close the day before the draw
over the diluted EPS of the last 12 months filed with the SEC by then (XBRL company facts, free; no look-ahead). Forward P/E
history isn't free (Koyfin and TIKR show it but don't allow export; Zacks and FactSet sell it). The chosen setting as one
account, with eToro's costs and the Nasdaq extra buys.

| List | Profit | IRR | Years ahead of SPY | Worst year | Largest fall |
|---|---|---|---|---|---|
| 10 cheapest P/E | 152,402 | 10.5% | 7 of 16 | −15.3% | −35.0% |
| 10 dearest P/E | 534,239 | 20.1% | 11 of 16 | −44.6% | −49.8% |
| All 45 (chosen setting) | 522,372 | 19.9% | 11 of 16 | −30.7% | −33.9% |
| SPY, same deposits | 251,451 | 14.0% | | −19.0% | −23.8% |

- **Cheap trailing P/E leads nowhere here:** the 10 cheapest lag SPY by 3.5 points a year and the 45 by 9.5. They are
  mostly banks, oil and cyclicals at their peak earnings (GS, JPM, WFC, COP, XOM, GM, F, HPQ); they fell less in 2022
  (−14% against −31%) but missed 2020, 2023 and 2024 (−3%, +7%, +12% against +35%, +40%, +48%).
- **The dearest 10 match the 45** (20.1% against 19.9%) with a −45% year: the list's gains came from the expensive growth
  names, so a P/E filter would cut the part that worked.
- **Caveats:** trailing, not forward, P/E (a fast grower looks dear on trailing earnings); one era, 2011–2026, when growth
  beat value; 10 stocks are concentrated; 34 to 44 of the 45 have a P/E each draw (SEC tagging thin in 2010, a few
  filers missed), and a loss counts as no P/E.

### Against QQQ (the Nasdaq-100)

`python research/combined/list_edge.py --bench QQQ [--exclude Momentum]` (`out/list-edge-vs-qqq.md`,
`out/list-edge-no-momentum-vs-qqq.md`): the same one account, 2005 to today, against the same deposits in QQQ. *Deposits only*: `--extra 0` (`out/list-edge-no-bear-vs-qqq.md`,
`out/list-edge-no-momentum-no-bear-vs-qqq.md`), 3,000 + 500 a month and nothing else, 134,500 put in.

| One account 2005–2026 | Account | IRR | QQQ | Edge | Years ahead | t | After all tax (QQQ) | Worst year (QQQ) |
|---|---|---|---|---|---|---|---|---|
| Chosen setting | 1,527,870 | 18.14% | 16.87% | 1.3 | 12 of 22 | 1.06 | 15.93% (14.82%) | −41.2% (−38.2%) |
| Without momentum | 1,731,462 | 19.02% | 16.87% | 2.2 | 14 of 22 | — | 16.76% (14.82%) | −38.1% (−38.2%) |
| Deposits only (no Nasdaq extra buys) | 1,449,133 | 18.07% | 16.62% | 1.5 | 13 of 22 | 1.17 | 15.86% (14.58%) | −41.0% (−38.2%) |
| Deposits only, without momentum | 1,655,740 | 19.00% | 16.62% | 2.4 | 14 of 22 | 1.52 | 16.77% (14.58%) | −38.0% (−38.2%) |

- **Most of the edge over SPY is owning what QQQ owns:** against QQQ it falls from 5.6 to 1.3 points of IRR. Beta 1.02 to
  QQQ (1.18 to SPY), tracking error 6.2%.
- **What is left isn't significant:** mean yearly excess +1.8% (t = 1.06), the list ahead in 12 of 22 years, a bootstrap
  range of −0.9% to +4.6%.
- **It comes from four years:** 2005, 2006, 2024 and 2025 give +58 points of excess; over the other 18 years the list
  trails QQQ by about 1 point a year. 2024–25 is semiconductors and grid and power, the groups chosen in 2026.
- **Deposits only, the same picture:** without the Nasdaq extra buys the edge is 1.5 points (2.4 without momentum),
  t = 1.17 (1.52), a bootstrap chance of 89% (94%) that the mean excess is above 0. Still not significant.
- **After tax the gap holds:** 15.93% against 14.82% held to the end and both sold (16.76% without momentum), as QQQ, like
  SPY, is never sold until then.

### Index trend with monthly deposits, against always in (QQQ and SPY)

`python research/trend-bear/trend_deposits.py` (`out/trend-deposits.md`): 3,000 + 500 a month into one fund. *Always in*: each deposit
bought at the month's first open. *Trend*: the Index trend rules, deposits bought while in and kept as cash at 3% while
out. $1 + 0.05% a trade; Spanish tax on sales and interest each year, everything sold and taxed at the end. A Python study of
the rules, not the engine.

| QQQ | IRR: always in | IRR: trend | After all tax: always in | After all tax: trend | Largest fall: always in | trend |
|---|---|---|---|---|---|---|
| 2000–2026 (164,500 put in) | 14.57% | 11.83% | 1,313,889 | 879,533 | −83.3% | −31.8% |
| 2005–2026 (134,500) | 16.73% | 12.96% | 895,103 | 577,707 | −53.5% | −26.8% |
| 2007–14 / 2011–18 / 2015–22 / 2019–26 (50,500 each) | 17.0 / 14.5 / 12.1 / 18.1% | 13.1 / 10.3 / 13.8 / 15.4% | | | | |

- **The trend costs money with monthly deposits:** 2.7 to 3.8 points of IRR a year on QQQ over 2000–2026 and 2005–2026,
  434,000 less after tax over 27 years. It wins one of the four 8-year periods (2015–22). SPY is the same: 11.06% against
  9.48% over 2000–2026, the trend ahead only in 2007–14.
- **Even with the 2000–02 crash in:** the trend avoids most of QQQ's −83% (−32%), and still ends a third lower.
- **Why:** with monthly deposits a crash is when the money buys cheapest; the trend keeps the deposits in cash exactly then
  and buys back once the price is 3% above the SMA 200, after the rebound has started (2009 −22 points, 2023 −21, 2019 −18).
  Whipsaws add to it: 2015 and 2016 cost QQQ 29 points.
- **What it buys is a smaller fall:** largest fall −27% to −32% against −53% to −83%, worst year −14% against −42%.
- **3% on cash every year flatters the trend** (rates were near 0 in 2009–2021); the result is a ceiling for it.

## Trend + Bear on QQQ and the DAX (`out/trend-bear.md`)

The full evaluation, with further tests, is in `research/trend-bear/trend-bear-conclusion.md`.

`python research/trend-bear/trend_bear.py`, rules in `research/trend-bear/trend-bear.spec.md`: the trend rules (all in more than 3% above the SMA
200, at most 20% above; all out more than 3% below), and a bear state from a close 25% below the SMA 200 with two legs: the
first buys 50% of the cash in 5 steps from the first 5% rebound off the low, every 10 trading days; a close 20% below the
crash point starts a second leg, whose 5 steps buy all the cash. The bear ends when the close is back 3% above the SMA 200.
3,000 + 500 a month, 9 periods of 5 years from 1999 (one every 3 years, the last to today), each index in its own currency;
costs 0.15% on QQQ, 0 on the DAX; idle cash earns 3% a year. Tax: 20% of each year's net gains on sales and interest, paid
every July; the account is held at the end, so only the tax paid on the way counts (always in pays none).

| Index | Always in: profit / average IRR | Trend + Bear | After tax | Periods ahead (IRR) |
|---|---|---|---|---|
| QQQ | 128,381 / 13.3% | 119,858 / 12.8% | 115,420 / 12.3% | 3 of 9 |
| DAX | 64,169 / 7.4% | 92,507 / 10.4% | 86,929 / 9.8% | 4 of 9 |

On the DAX it works (+3.0 points a year, the worst year −17% against −44%) and holds up when each rule's value is moved;
on QQQ it costs about 0.5 points a year for a worst year of −21% against −42%. The 126-day-high variant was dropped; the
one-leg bear (the spec before 2026-12-08) is compared in the conclusion file. Details, the tests on SPY and the Nikkei, the
parts and the robustness checks: `research/trend-bear/trend-bear-conclusion.md`.

## The comeback on random Nasdaq lists, every signal paid (2026-12-08)

Per 4-year period from 2007, 5 random lists of 20 stocks from the S&P 500 members listed on the Nasdaq. Every comeback signal
is paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held
(`out/comeback-nasdaq-draws.md`, `research/comeback/nasdaq_draws.py`).

| Period | Buys (of 20) | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | At the start: profit |
|---|---|---|---|---|---|---|
| 2007–10 | 19.2 | 6.4% | 2.8% | 5 of 5 | 736 | 483 |
| 2011–14 | 12.0 | 26.7% | 16.3% | 5 of 5 | 2,730 | 3,321 |
| 2015–18 | 11.2 | 10.8% | 11.6% | 2 of 5 | 701 | 2,220 |
| 2019–22 | 18.8 | 17.1% | 15.4% | 4 of 5 | 2,306 | 3,103 |
| 2023–26 | 17.0 | 23.0% | 22.3% | 4 of 5 | 3,321 | 4,889 |
| All | 15.6 | 16.8% | 13.7% | 20 of 25 | | |

- **The comeback beats buying the list at the start by 3.1 points of IRR,** and in 20 of 25 lists. Most of the edge is
  2007–10 and 2011–14, where the falls of 2008 and 2011 gave cheap buys; in 2015–18 it is behind.
- **It makes less money:** it buys 16 of the 20 stocks on average, later and for less time, so its profit is lower in 4 of
  5 periods. The IRR leaves out the money waiting for a signal; that money has to earn elsewhere.
- **The rules work without the leaders list:** random large Nasdaq stocks are enough for an edge in IRR.
Against the Nasdaq itself (QQQ): *at the start*, a list's 4,000 bought at the period's first close; *same days*, each
comeback buy's money put in QQQ that day instead.

| Period | QQQ at the start: IRR | Profit | Comeback: IRR | QQQ, same days: IRR | Comeback ahead | Comeback: profit | QQQ, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | 6.5% | 1,136 | 6.4% | 10.9% | 0 of 5 | 736 | 1,287 |
| 2011–14 | 18.3% | 3,823 | 26.7% | 22.2% | 5 of 5 | 2,730 | 2,135 |
| 2015–18 | 11.7% | 2,218 | 10.8% | 12.9% | 1 of 5 | 701 | 852 |
| 2019–22 | 15.2% | 3,044 | 17.1% | 14.0% | 5 of 5 | 2,306 | 1,819 |
| 2023–26 | 26.6% | 6,090 | 23.0% | 22.9% | 3 of 5 | 3,321 | 3,105 |
| All | 15.7% | | 16.8% | 16.6% | 14 of 25 | | |

- **QQQ beats the random lists bought at the start** (15.7% against 13.7%): its weight in the largest winners counts.
- **On the same days, QQQ almost matches the comeback** (16.6% against 16.8%, the comeback ahead in 14 of 25). Most of the
  comeback's edge over buying at the start is buying after a fall, which QQQ bought on those days gets too. The stocks
  themselves add little: they win in 2011–14 and 2019–22, and lose in 2007–10 and 2015–18.
- **Limits:** large caps only (S&P 500 members), the Nasdaq by today's listing, delisted stocks without Yahoo prices left
  out, and 5 lists a period.

### A picker 10% better than random

Each list is kept only if, bought at the start and held, it ends at least 10% above the period's average Nasdaq member
(equal money in each); otherwise it is drawn again. 1 random list in 3 to 9 passes (`out/comeback-nasdaq-draws-edge10.md`,
`python research/comeback/nasdaq_draws.py --edge 10`).

| Period | Comeback: IRR | The list at the start: IRR | QQQ at the start: IRR | QQQ, same days: IRR | Comeback ahead of QQQ, same days |
|---|---|---|---|---|---|
| 2007–10 | 12.6% | 6.6% | 6.5% | 12.5% | 2 of 5 |
| 2011–14 | 28.7% | 21.5% | 18.3% | 22.0% | 5 of 5 |
| 2015–18 | 16.6% | 16.1% | 11.7% | 12.9% | 3 of 5 |
| 2019–22 | 19.8% | 18.3% | 15.2% | 13.1% | 5 of 5 |
| 2023–26 | 30.0% | 25.9% | 26.6% | 23.0% | 5 of 5 |
| All | 21.5% | 17.7% | 15.7% | 16.7% | 20 of 25 |

- **The picker's edge carries into the comeback:** 21.5% against 16.8% on random lists, and 4.8 points a year over the
  same money in QQQ on the same days (0.2 with random lists). Ahead in 20 of 25 lists.
- **Bought at the start, the better lists beat QQQ** too (17.7% against 15.7%), but the comeback adds 3.8 points to them.
- **Profit is still lower than the list bought at the start** in 4 of 5 periods: less money is in, for less time.
- **The filter is hindsight:** it stands for a picker who is right about the period's winners, not a rule the app can
  apply. It shows the comeback pays off only with stocks better than the average.

### Repeat comebacks

A comeback ends with its trade, and the stock stays watched. A new beatdown is a close 30% below the highest close since
that trade, and below the SMA 200; the rules' next turn after it buys again, 200 each time, with no cap
(`python research/comeback/nasdaq_draws.py --repeat [--edge 10]`, `out/comeback-nasdaq-draws-repeat.md` and `-edge10-repeat.md`).

| Lists | Buys a period (20 stocks) | Comeback: IRR | QQQ, same days: IRR | Ahead of QQQ, same days | List at the start: IRR | QQQ at the start: IRR |
|---|---|---|---|---|---|---|
| Random, one comeback a stock | 15.6 | 16.8% | 16.6% | 14 of 25 | 13.7% | 15.7% |
| Random, repeat comebacks | 38.9 | 23.8% | 16.7% | 20 of 25 | 13.7% | 15.7% |
| 10% better, one comeback a stock | 15.5 | 21.5% | 16.7% | 20 of 25 | 17.7% | 15.7% |
| 10% better, repeat comebacks | 38.4 | 25.1% | 16.7% | 24 of 25 | 17.7% | 15.7% |

- **Repeats add 5 to 7 points a year** on random lists and 3.6 on the better ones, and on random lists they beat QQQ on
  the same days by 7 points (0.2 with one comeback a stock). Only 2015–18 stays behind, with fewer falls to buy.
- **They put more money in:** about 2.5 times the buys (9,600 to 12,200 a period in 2007–10, 2019–22 and 2023–26), so
  the profit now beats the list bought at the start in 4 of 5 periods on random lists.
- **A falling stock buys again and again:** a new 30% fall from the last high triggers each time, up to 7 buys of one stock
  in 4 years (LUMN and NWL in 2023–26, EBAY and SLM in 2007–10). A cap on trades a stock would bound it; untested.

#### At most 3 or 4 comebacks a stock

`--repeat --cap 3` or `--cap 4` (`out/comeback-nasdaq-draws[-edge10]-repeat-cap<n>.md`):

| Lists | Buys a period | Comeback: IRR | QQQ, same days: IRR | Ahead of QQQ, same days |
|---|---|---|---|---|
| Random, no cap | 38.9 | 23.8% | 16.7% | 20 of 25 |
| Random, at most 3 | 32.0 | 20.7% | 16.7% | 15 of 25 |
| Random, at most 4 | 35.6 | 22.5% | 16.8% | 19 of 25 |
| 10% better, no cap | 38.4 | 25.1% | 16.7% | 24 of 25 |
| 10% better, at most 3 | 31.0 | 24.4% | 16.9% | 22 of 25 |
| 10% better, at most 4 | 34.6 | 25.2% | 16.9% | 24 of 25 |

- **A cap of 3 costs return:** 3.1 points on random lists and 0.7 on the better ones. The 4th and later buys of a stock that
  kept falling came near its low, mostly in 2008–09 (2007–10: 61 buys a period without the cap, 46 with it), so they paid.
- **It bounds the money a stock takes** (600 at most), which matters for a falling stock that never comes back, such as
  NWL; in these periods the uncapped buys still paid on average.
- **A cap of 4 keeps most of it:** 1.3 points below no cap on random lists, and the same as no cap on the better ones
  (25.2% against 25.1%), while a stock that keeps falling takes 800 at most. The 4th buy still catches most of the 2008–09
  lows; the 5th to 7th were few. 4 is the better cap of the two.
