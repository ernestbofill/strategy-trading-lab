# Trend + Bear: conclusions

Ernest's strategy in `research/trend-bear.spec.md`, tested 2026-12-08 by `research/trend_bear.py` (`out/trend-bear.md`) and
`research/trend_bear_tests.py` (`out/trend-bear-tests.md`). A study, not advice.

**The setup of every test:** 3,000 to start and 500 a month, in each index's own currency. Idle cash earns 3% a year.
20% tax on the gains sold and the interest, paid each July; the account is held at the end, so only the tax paid along the
way counts. The windows are 9 periods of 5 years from 1999 (one every 3 years, the last to today) and one account from 1999
to today. Costs: 0.15% a trade on QQQ and SPY, 0 on the DAX and the Nikkei.

## Verdict

1. **On the DAX it works.** The average IRR is 10.6% against 7.4% always in (9.9% after tax). The edge stays at +2.9 to
   +3.2 points for any SMA from 175 to 210 days, for periods starting in 1999, 2000 or 2001, with cash at 0%, and with
   trades a day late. As one account from 1999 it ends with 924,000 against 598,000 (10.3% against 7.8% a year; 8.8% after
   tax).
2. **On QQQ it costs about 1 point a year** (12.2% against 13.3%), and more over a long run: as one account from 1999 it
   ends with 1.19 million against 1.86 million. No setting tested turns the edge positive; the best is −0.5 points (10
   steps). QQQ's dips have been short and its uptrend strong, so selling below the SMA and buying back 3% above it costs
   more than the crashes it avoids.
3. **What it buys everywhere is smaller falls.** The average largest fall in a period is −23% against −44% on the DAX,
   −28% against −40% on QQQ, and −18% against −35% on SPY. No period loses money on QQQ, the DAX or SPY; always in lost in
   1999–03.
4. **It is crash insurance, not a better engine.** The edge comes from the crash periods; in rising ones it trails by 1 to 7
   points. Each period's IRR, with its worst calendar year (time-weighted, deposits taken out) in brackets:

   | Period | DAX always in | DAX Trend + Bear | QQQ always in | QQQ Trend + Bear |
   |---|---|---|---|---|
   | 1999–03 | −6.1% (−44% in 2002) | 10.1% (−21% in 2002) | −4.6% (−37% in 2002) | 6.3% (−35% in 2001) |
   | 2002–06 | 16.7% (−44% in 2002) | 14.6% (−17% in 2002) | 8.9% (−39% in 2002) | 6.1% (−7% in 2005) |
   | 2005–09 | 2.9% (−40% in 2008) | 14.8% (−4% in 2008) | 5.2% (−42% in 2008) | 13.9% (−17% in 2008) |
   | 2008–12 | 7.8% (−40% in 2008) | 12.7% (−3% in 2008) | 13.1% (−41% in 2008) | 6.6% (−16% in 2008) |
   | 2011–15 | 10.9% (−16% in 2011) | 8.1% (−4% in 2014) | 17.4% (+2% in 2011) | 10.9% (−8% in 2011) |
   | 2014–18 | −0.8% (−18% in 2018) | 2.9% (−9% in 2018) | 11.8% (0% in 2018) | 9.7% (−7% in 2016) |
   | 2017–21 | 8.6% (−18% in 2018) | 10.1% (−9% in 2018) | 29.5% (0% in 2018) | 22.3% (+7% in 2018) |
   | 2020–24 | 11.6% (−12% in 2022) | 10.9% (−5% in 2022) | 19.0% (−33% in 2022) | 21.6% (−9% in 2022) |
   | 2023–26 | 14.7% (+6% in 2026) | 11.1% (0% in 2026) | 19.0% (+5% in 2026) | 12.5% (−2% in 2026) |
   | Average IRR / worst year | 7.4% / −44% | 10.6% / −21% | 13.3% / −42% | 12.2% / −35% |

   Trend + Bear's worst year is milder in 8 of 9 periods on the DAX and 6 of 9 on QQQ. In calm periods (QQQ 2011–15,
   2014–18 and 2023–26; DAX 2023–26) it is deeper: a whipsaw sale and buy back costs more than the dip it avoids.

## Its parts

| Index | Always in | Trend only | Trend + Bear | Trend + Bear, one account (always in) |
|---|---|---|---|---|
| QQQ | 13.3% / −42% (2008) | 12.2% / −18% (2000) | 12.2% / −35% (2001) | 11.6% / −35% (14.1% / −42%) |
| DAX | 7.4% / −44% (2002) | 9.1% / −10% (2020) | 10.6% / −21% (2002) | 10.3% / −21% (7.8% / −44%) |
| SPY | 10.1% / −37% (2008) | 10.0% / −16% (2022) | 10.9% / −16% (2022) | 9.8% / −16% (10.7% / −37%) |
| Nikkei 225 | 7.8% / −42% (2008) | 4.5% / −15% (2011) | 3.6% / −30% (2008) | 4.1% / −32% (8.5% / −42%) |

Average IRR over the 9 periods / the worst calendar year in any of them (time-weighted). The Nikkei is a price index, so
always in misses its dividends there.

- **The trend rules** help only on the DAX (+1.7 points). They are about even on SPY, −1.1 on QQQ and −3.3 on the Nikkei,
  where the index went sideways for years.
- **The bear state adds** +1.5 points on the DAX and +0.9 on SPY, 0 on QQQ and −0.9 on the Nikkei. It buys the deposits
  saved in cash near the low instead of waiting for the trend's buy line.
- **The bear state raises the falls.** It invests all the cash during the crash, so in a bear market with several legs it
  buys too early. In 2000–02 the one account's largest fall is −69% on QQQ with the bear, against −44% with the trend
  only; on the DAX −41% against −20%. The 5-year averages hide this, because few periods start before a multi-leg bear.

## Robustness (QQQ and the DAX)

Each value moved one at a time (`out/trend-bear-tests.md`, section 2):

- **Stable:** the chase limit (10%, 20% or none), the rebound (3% to 10%), the number of steps (3 to 10), the days between
  steps (5 to 20) and the crash line (20% to 30%) each move the result by 0.5 points or less on the DAX. The spec's values
  are in the middle of a flat area, not tuned to a peak.
- **Sensitive:** the SMA length. On the DAX, 150 or 250 days cut the edge to +0.8 points, while 175 to 210 days hold
  +2.9 to +3.2. Keep 200.
- **The bands:** on the DAX, 1% costs 1.4 points (more whipsaw sales) and 5% is equal to 3%. On QQQ, the wider band costs
  1.2 points.
- **Cash at 0%** costs 0.6 to 0.7 points. Rates were near 0 from 2009 to 2021, so 3% every year flatters the strategy.
- **Trades a day late** (at the next close) cost the DAX 0.6 points and help QQQ by 0.4: no sign that the results depend
  on trading at the signal's close.

## Tax

- **It costs 0.5 to 0.7 points of IRR** over 5 years and 1.4 to 1.5 points over 27 years. Each trend sale realizes the
  gains, while always in defers its tax until sold.
- **The one account from 1999 pays a lot of tax:** 89,000 on the DAX and 166,000 on QQQ. Even so, the DAX stays ahead
  after tax: 8.8% against 7.8%.
- **Selling at the end** would cost always in 20% of its gains at once, which the "held" comparison leaves out. On the
  DAX, always in's 598,000 would leave about 512,000 after that tax.

## Limits of the tests

- **One index carries the case:** the DAX, over 27 years and three big crashes (2000–03, 2008, 2020). 5 of 9 periods
  ahead is little evidence, and the periods overlap.
- **The DAX at 0 cost is optimistic.** A DAX fund or CFD at eToro has a spread, and a CFD also has overnight fees. Not
  checked. At about 10 trades a year, 0.15% a trade would take about 0.15 points.
- **Rules where the spec is open**, decided in the scripts:
  - steps of cash / steps left;
  - after the bear's 5th step, deposits wait in cash until the bear ends;
  - what is held when a crash starts is kept;
  - the state at a period's start comes from running the rules on the history before it;
  - trades at the signal day's close.
- **Euros and dollars aren't converted:** QQQ in dollars, as a euro investor would earn it, also carries the exchange
  rate.

## Ideas to test next

1. **A cap on the bear's buys** (for example half the cash), to soften multi-leg bears like 2000–02 and 2008.
2. **Trend + Bear on the DAX, always in on QQQ**, as one plan; see how the mix behaves.
3. **The DAX with eToro's real costs** for the instrument that would be used.
