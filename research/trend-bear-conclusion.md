# Trend + Bear: conclusions

Ernest's strategy in `research/trend-bear.spec.md`, tested 2026-12-08 by `research/trend_bear.py` (`out/trend-bear.md`) and
`research/trend_bear_tests.py` (`out/trend-bear-tests.md`). A study, not advice.

**The spec now has two legs** (2026-12-08): the first leg invests 50% of the cash, and a second leg 20% below the
crash point invests the rest. `out/trend-bear.md` runs it; every section here up to *Variant: two crash legs* tested the
one-leg spec before it, labelled *Trend + Bear*, and that section compares the two.

**The setup of every test:** 3,000 to start and 500 a month, in each index's own currency. Idle cash earns 3% a year.
20% tax on the gains sold and the interest, paid each July; the account is held at the end, so only the tax paid along the
way counts. The windows are 9 periods of 5 years from 1999 (one every 3 years, the last to today) and one account from 1999
to today. Costs: 0.15% a trade on QQQ and SPY, 0 on the DAX and the Nikkei.

**The measures:**
- **Average IRR**, before and after tax: the money-weighted yearly return of each period, averaged over the 9.
- **Profit**, before and after tax: the 9 periods added; after tax, less the tax paid on the way. Each period puts in
  32,500 (26,500 for 2023–26).
- **Worst year and largest fall**, time-weighted (deposits taken out): the worst calendar year and the deepest drop from a
  high, in any period.

## Results

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | −44% (2002) | −73% |
| DAX | **Trend + Bear** | **10.8%** | **10.1%** | **96,252** | **89,818** | **−21% (2002)** | **−43%** |
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | −42% (2008) | −83% |
| QQQ | **Trend + Bear** | **12.4%** | **11.8%** | **115,491** | **111,046** | **−35% (2001)** | **−72%** |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | −37% (2008) | −55% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | −16% (2022) | −29% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | −42% (2008) | −63% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 27,142 | −34% (2008) | −54% |

The DAX in euros, QQQ and SPY in dollars, the Nikkei in yen units. The Nikkei is a price index, so always in misses its
dividends there.

## Verdict

1. **On the DAX it works.** 10.8% against 7.4% a year (10.1% after tax), 40% more profit after tax, and the worst year
   halved (−21% against −44%). The edge stays at +3.1 to +3.4 points for any SMA from 175 to 210 days, +2.2 to +3.4 for
   periods starting in 1999, 2000 or 2001, +2.7 with cash at 0%, and +2.8 with trades a day late.
2. **On QQQ it costs about 1 point a year** (12.4% against 13.3%; 11.8% after tax), 14% less profit after tax. No setting
   tested turns the edge positive; the best is −0.4 points (10 steps). QQQ's dips have been short and its uptrend strong,
   so selling below the SMA and buying back 3% above it costs more than the crashes it avoids. It still softens the falls:
   −35% against −42% in the worst year, −72% against −83% at the bottom.
3. **On SPY it is about even** (+0.9 points, ahead in 2 of 9 periods) with the falls halved. **On the Nikkei it loses**
   4 points a year: the index went sideways for years, and the rules sold and bought back at a loss.
4. **It is crash insurance, not a better engine.** The edge comes from the crash periods; in rising ones it trails by 1 to 7
   points.

## Each period

**DAX (EUR)**

| Period | Always in: IRR | Profit | Worst year | Largest fall | Trend + Bear: IRR (after tax) | Profit (after tax) | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|---|
| 1999–03 | −6.1% | −5,010 | −44% (2002) | −73% | 10.4% (9.5%) | 10,572 (9,688) | −21% (2002) | −43% |
| 2002–06 | 16.7% | 18,352 | −44% (2002) | −60% | 14.9% (14.5%) | 16,032 (15,631) | −18% (2002) | −43% |
| 2005–09 | 2.9% | 2,674 | −40% (2008) | −55% | 15.2% (14.1%) | 16,443 (15,144) | −4% (2008) | −27% |
| 2008–12 | 7.8% | 7,650 | −39% (2008) | −54% | 13.3% (12.2%) | 14,027 (12,711) | −3% (2008) | −27% |
| 2011–15 | 10.9% | 11,089 | −16% (2011) | −33% | 8.2% (7.0%) | 8,072 (6,864) | −4% (2014) | −18% |
| 2014–18 | −0.8% | −736 | −18% (2018) | −29% | 2.9% (2.8%) | 2,666 (2,565) | −9% (2018) | −16% |
| 2017–21 | 8.6% | 8,562 | −18% (2018) | −39% | 10.2% (9.7%) | 10,280 (9,804) | −9% (2018) | −17% |
| 2020–24 | 11.6% | 11,939 | −12% (2022) | −39% | 10.9% (10.2%) | 11,122 (10,398) | −5% (2022) | −14% |
| 2023–26 | 14.7% | 9,648 | +6% (2026) | −16% | 11.1% (11.0%) | 7,037 (7,014) | 0% (2026) | −16% |

**QQQ (USD)**

| Period | Always in: IRR | Profit | Worst year | Largest fall | Trend + Bear: IRR (after tax) | Profit (after tax) | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|---|
| 1999–03 | −4.6% | −3,843 | −37% (2002) | −83% | 6.6% (6.1%) | 6,421 (5,963) | −35% (2001) | −72% |
| 2002–06 | 8.9% | 8,849 | −39% (2002) | −52% | 6.3% (5.3%) | 6,040 (5,117) | −7% (2005) | −22% |
| 2005–09 | 5.2% | 4,915 | −42% (2008) | −53% | 14.3% (14.3%) | 15,228 (15,228) | −17% (2008) | −33% |
| 2008–12 | 13.1% | 13,796 | −41% (2008) | −49% | 7.1% (6.3%) | 6,910 (6,132) | −16% (2008) | −27% |
| 2011–15 | 17.4% | 19,363 | +2% (2011) | −16% | 10.9% (10.9%) | 11,146 (11,146) | −8% (2011) | −15% |
| 2014–18 | 11.8% | 12,226 | 0% (2018) | −23% | 9.7% (9.5%) | 9,796 (9,589) | −7% (2016) | −22% |
| 2017–21 | 29.5% | 38,502 | 0% (2018) | −29% | 22.3% (21.8%) | 26,541 (26,080) | +7% (2018) | −28% |
| 2020–24 | 19.0% | 21,571 | −33% (2022) | −35% | 21.6% (20.9%) | 25,374 (24,582) | −9% (2022) | −28% |
| 2023–26 | 19.0% | 13,003 | +5% (2026) | −23% | 12.5% (11.3%) | 8,034 (7,208) | −2% (2026) | −15% |

- **The largest fall is smaller in every period** on both indexes, or equal (DAX 2023–26).
- **The worst year is milder in 8 of 9 periods on the DAX and 6 of 9 on QQQ.** In calm periods (QQQ 2011–15, 2014–18 and
  2023–26; DAX 2023–26) it is deeper: a whipsaw sale and buy back costs more than the dip it avoids.

## One account, 1999 to today

170,500 put in over 27 years.

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | −44% (2002) | −73% |
| DAX | Trend + Bear | 10.3% | 8.9% | 759,563 | 669,923 | −21% (2002) | −43% |
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | −42% (2008) | −83% |
| QQQ | Trend + Bear | 11.7% | 10.3% | 1,024,588 | 857,523 | −35% (2001) | −72% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | −37% (2008) | −55% |
| SPY | Trend + Bear | 9.8% | 8.3% | 684,464 | 562,039 | −16% (2022) | −29% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | −42% (2008) | −66% |
| Nikkei 225 | Trend + Bear | 4.1% | 3.6% | 146,087 | 131,697 | −33% (2008) | −54% |

Over 27 years only the DAX stays ahead after tax. On QQQ always in ends with 1.69 million of profit against 0.86 million.

## Its parts

| Index | Always in | Trend only | Trend + Bear |
|---|---|---|---|
| DAX | 7.4% / −44% | 9.1% / −10% | 10.8% / −21% |
| QQQ | 13.3% / −42% | 12.2% / −18% | 12.4% / −35% |
| SPY | 10.1% / −37% | 10.0% / −16% | 11.0% / −16% |
| Nikkei 225 | 7.8% / −42% | 4.5% / −15% | 3.6% / −34% |

Average IRR / worst year.

- **The trend rules** help only on the DAX (+1.7 points). They are about even on SPY, −1.1 on QQQ and −3.3 on the Nikkei.
  They give the mildest worst years everywhere.
- **The bear state adds** +1.7 points on the DAX, +1.0 on SPY, +0.2 on QQQ and −0.9 on the Nikkei. It buys the deposits
  saved in cash near the low instead of waiting for the trend's buy line.
- **The bear state deepens the falls.** It invests all the cash during the crash, so in a bear market with several legs it
  buys too early: in the one account from 1999 the largest fall (in 2000–02) is −72% on QQQ with the bear state, against
  −44% with the trend only; on the DAX, −43% against −20%.

## Robustness (QQQ and the DAX)

Each value moved one at a time (`out/trend-bear-tests.md`, sections 2 and 3):

- **Stable:** the chase limit (10%, 20% or none), the rebound (3% to 10%), the number of steps (3 to 10), the days between
  steps (5 to 20) and the crash line (20% to 30%) each move the DAX's average IRR by 0.5 points or less. The spec's values
  are in the middle of a flat area, not tuned to a peak.
- **Sensitive:** the SMA length. On the DAX, 150 or 250 days cut the edge to under +1 point, while 175 to 210 days hold
  +3.1 to +3.4. Keep 200.
- **The bands:** on the DAX, 1% costs 1.4 points (more whipsaw sales) and 5% is equal to 3%. On QQQ, 5% costs 1.8 points.
- **Cash at 0%** costs 0.6 to 0.7 points. Rates were near 0 from 2009 to 2021, so 3% every year flatters the strategy.
- **Trades a day late** (at the next close) cost the DAX 0.6 points and help QQQ by 0.3: no sign that the results depend
  on trading at the signal's close.

## Against a fixed mix of 70% stock and 30% cash

The simplest way to be safer than always in: 70% of each deposit bought, 30% kept as cash at 3%, the account brought back to
70/30 each January (a sale is taxed). No signals (`out/trend-bear-tests.md`, section 5).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | Always in | 7.4% | 7.4% | 64,169 | 64,169 | −44% (2002) | −73% |
| DAX | 70/30 | 6.4% | 6.3% | 54,022 | 52,868 | −31% (2002) | −58% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | −21% (2002) | −43% |
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | −42% (2008) | −83% |
| QQQ | 70/30 | 10.8% | 10.6% | 98,019 | 96,525 | −29% (2008) | −68% |
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | −35% (2001) | −72% |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | −37% (2008) | −55% |
| SPY | 70/30 | 8.3% | 8.1% | 71,216 | 70,029 | −26% (2008) | −41% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | −16% (2022) | −29% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | 70/30 | 6.7% | 6.4% | 321,505 | 307,846 | −31% (2002) | −58% |
| DAX | Trend + Bear | 10.3% | 8.9% | 759,563 | 669,923 | −21% (2002) | −43% |
| QQQ | 70/30 | 11.4% | 11.0% | 963,926 | 915,393 | −29% (2008) | −68% |
| QQQ | Trend + Bear | 11.7% | 10.3% | 1,024,588 | 857,523 | −35% (2001) | −72% |
| SPY | 70/30 | 8.7% | 8.4% | 530,334 | 506,660 | −25% (2008) | −41% |
| SPY | Trend + Bear | 9.8% | 8.3% | 684,464 | 562,038 | −16% (2022) | −29% |

- **On the DAX and SPY, Trend + Bear beats the mix on every measure:** more return and smaller falls. On the DAX: 10.8%
  against 6.4% a year, the worst year −21% against −31%. The mix only cuts the falls by holding less stock; the trend
  rules cut them more and keep more of the return.
- **On QQQ it is a trade-off.** Over the 5-year periods Trend + Bear returns more (11.8% against 10.6% after tax), but
  the mix has the milder worst year (−29% against −35%) and fall (−68% against −72%). Over 27 years the mix ends ahead
  after tax (915,393 against 857,523 of profit), because it sells little and pays little tax along the way.
- **The weak spot is the same as before:** the 2000–02 bust on QQQ, where the bear state invested its cash too early.
  The mix's 30% cash and yearly rebalancing (buying stock each January after a fall) held up better there.
- **On the Nikkei** the mix keeps most of always in's return (6.7% against 7.8%) and Trend + Bear doesn't (3.6%).

## Variants: a broken rebound pauses the steps

A close below the crash low pauses the steps, with the count kept, until a new 5% rebound from the new low. *Pause*: that
rebound buys the next step at once and restarts the 10 days. *Pause, 10 days apart*: the step also waits until 10 trading
days after the last one (`out/trend-bear-tests.md`, section 4).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | −21% (2002) | −43% |
| DAX | Pause | 10.7% | 10.1% | 95,552 | 89,146 | −21% (2002) | −43% |
| DAX | Pause, 10 days apart | 10.7% | 10.0% | 95,080 | 88,691 | −21% (2002) | −43% |
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | −35% (2001) | −72% |
| QQQ | Pause | 12.2% | 11.6% | 113,349 | 108,966 | −37% (2001) | −72% |
| QQQ | Pause, 10 days apart | 12.3% | 11.8% | 114,775 | 110,358 | −35% (2001) | −72% |

- **Neither beats the spec's rule**, on any of the four indexes: within 0.2 points, mostly a little lower.
- **Pause buys faster in a choppy crash, not slower.** Each new 5% rebound buys a step at once: in October 2008 QQQ broke
  its low after step 1 and rebounded within days, so step 2 came 3 days after step 1, and all 5 steps were done by 24
  November against 9 December in the spec.
- **Pause, 10 days apart ends up close to the spec.** The 10 days usually run out before or with the new rebound, so its
  steps fall within a day of the spec's (2008: 13 and 28 October, 11 and 25 November, 10 December). It adds a rule for no
  gain.
- **Keep the spec's rule.** Steps every 10 days whatever the price are the simplest and do as well or better.

## Variant: two crash legs

The first leg's 5 steps invest 50% of the cash held at its first step; the rest and the deposits during the bear wait. A
second leg starts when the close is 25%, 20% or 15% below the close that set off the crash: leg 1's unbought steps are
dropped, and after a new 5% rebound 5 steps invest all the cash (no third leg). Without a second leg the cash waits for the
end of the bear, when the trend rules buy it (`out/trend-bear-tests.md`, section 6, 2026-12-08).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | Trend + Bear | 12.4% | 11.8% | 115,491 | 111,046 | −35% (2001) | −72% |
| QQQ | Second leg at 25% | 12.2% | 11.7% | 113,772 | 109,671 | −21% (2000) | −64% |
| QQQ | Second leg at 20% | 12.8% | 12.3% | 119,858 | 115,420 | −21% (2000) | −64% |
| QQQ | Second leg at 15% | 12.8% | 12.2% | 119,620 | 115,018 | −33% (2001) | −70% |
| DAX | Trend + Bear | 10.8% | 10.1% | 96,252 | 89,818 | −21% (2002) | −43% |
| DAX | Second leg at 25% | 9.8% | 9.3% | 86,226 | 80,994 | −17% (2002) | −39% |
| DAX | Second leg at 20% | 10.4% | 9.8% | 92,507 | 86,929 | −17% (2002) | −39% |
| DAX | Second leg at 15% | 10.2% | 9.6% | 90,655 | 85,151 | −17% (2002) | −39% |
| SPY | Trend + Bear | 11.0% | 10.6% | 100,275 | 96,565 | −16% (2022) | −29% |
| SPY | Second leg at 25% | 10.9% | 10.4% | 98,747 | 95,023 | −16% (2022) | −21% |
| SPY | Second leg at 20% or 15% | 10.8% | 10.3% | 97,671 | 93,989 | −16% (2022) | −27% |
| Nikkei 225 | Trend + Bear | 3.6% | 3.3% | 29,241 | 27,142 | −34% (2008) | −54% |
| Nikkei 225 | Second leg at 25%, 20% or 15% | 4.6% | 4.3% | 36,747 | 34,391 | −15% (2011) | −38% |

- **At 25% the falls are smaller on every index** at a cost of 0.1–0.2 points of IRR on QQQ and SPY and 0.8 on the DAX.
  Second legs are rare at 25%: 4 in 27 years on 4 indexes (QQQ February 2001, the DAX October 2002, SPY March 2009, the
  Nikkei October 2008).
- **At 15% most bears get a second leg** (QQQ December 2000, August 2002 and November 2008; SPY and the DAX November 2008),
  so the second half is bought soon after the first, close to the spec. On QQQ the return rises above the spec's, but its
  protection is mostly gone: worst year −33% and largest fall −70%, against −21% and −64% at 25%.
- **20% is the best of the three on QQQ:** the most return (12.3% after tax, against 11.8% for the spec) with the falls of
  the 25% bar. QQQ's second leg in 2000–02 comes late enough to keep the half back through the first fall, and in 2008 it
  buys near the low. On the DAX 20% costs 0.3 points against the spec; on SPY it keeps little of the protection (−27%).
- **Few bears decide it.** Each index has 3 to 5 bears since 1999, so the gap between 20% and 15% rests on one or two
  dates. Read 20% as a reasonable bar, not a tuned optimum.

## Tax

- **It costs 0.4 to 0.7 points of IRR** over 5 years and 1.4 to 1.5 points over 27 years. Each trend sale realizes the
  gains, while always in defers its tax until sold.
- **Selling at the end** would cost always in 20% of its gains at once, which the "held" comparison leaves out. On the
  DAX over 27 years, always in's 427,258 of profit would be about 342,000 after that tax.

## Limits of the tests

- **One index carries the case:** the DAX, over 27 years and three big crashes (2000–03, 2008, 2020). 5 of 9 periods
  ahead is little evidence, and the periods overlap.
- **The DAX at 0 cost is optimistic.** A DAX fund or CFD at eToro has a spread, and a CFD also has overnight fees. Not
  checked. At about 10 trades a year, 0.15% a trade would take about 0.15 points.
- **Trades at the signal day's close.** A real order fills later; the test with trades a day late changes little.
- **Euros and dollars aren't converted:** QQQ in dollars, as a euro investor would earn it, also carries the exchange
  rate.
- **The spec now states every rule the scripts use** (2026-12-08): steps of cash ÷ steps left, deposits bought on arrival
  after the last step, and a fresh start in a broken rebound waiting for a new rebound.

## Ideas to test next

1. **The 40/30/30 plan as one account**: two legs (second at 20%) on QQQ, and the spec or two legs at 25% on the DAX and
   SPY.
2. **Trend + Bear on the DAX, always in on QQQ**, as one plan; see how the mix behaves.
3. **The DAX with eToro's real costs** for the instrument that would be used.
