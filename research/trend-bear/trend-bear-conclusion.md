# Trend + Bear: conclusions

Ernest's strategy in `research/trend-bear/trend-bear.spec.md`, tested 2026-12-08 by `research/trend-bear/trend_bear.py` (`out/trend-bear.md`) and
`research/trend-bear/trend_bear_tests.py` (`out/trend-bear-tests.md`). A study, not advice.

**The strategy as tested:** the spec with two crash legs. The trend rules buy all the cash more than 3% above the SMA 200
(at most 20% above) and sell all more than 3% below it. A close 25% below the SMA 200 starts a bear. Its first leg buys 50%
of the cash in 5 steps, 10 trading days apart, from the first 5% rebound off the low. A close 20% below the crash point
starts a second leg, whose 5 steps buy all the cash. The bear ends 3% above the SMA 200. The one-leg bear (all the cash in
the first leg, the spec before 2026-12-08) is compared in *Two crash legs*.

**The spec since 2026-12-10** replaces the two legs with a price ladder: one step at each of 25%, 35%, 40%, 45% and 50%
below the crash day's SMA 200, each the cash divided by the steps left, and deposits after the 5th step bought on
arrival (see *A price ladder instead of the legs*). The sections before it test the two-leg version; on the plan's mix
the two are within 0.01 points. **Since 2026-12-12** the steps are evenly spaced: 25%, 31.25%, 37.5%, 43.75% and 50%
(see *Evenly spaced ladders*). Since then `trend_bear.py` and `trend_bear_tests.py` run the even ladder by default, so
sections 1–3, 5, 7, 8, 10, 12 and 13 of `out/trend-bear-tests.md` now show it; the numbers quoted below for those
sections are the two-leg version's (in git history before this change). Sections 4, 6, 9, 11, 14 and 15 still run the two legs.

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
| DAX | **Trend + Bear** | **10.4%** | **9.8%** | **92,507** | **86,929** | **−17% (2002)** | **−39%** |
| QQQ | Always in | 13.3% | 13.3% | 128,381 | 128,381 | −42% (2008) | −83% |
| QQQ | **Trend + Bear** | **12.8%** | **12.3%** | **119,858** | **115,420** | **−21% (2000)** | **−64%** |
| SPY | Always in | 10.1% | 10.1% | 90,691 | 90,691 | −37% (2008) | −55% |
| SPY | Trend + Bear | 10.8% | 10.3% | 97,671 | 93,989 | −16% (2022) | −27% |
| Nikkei 225 | Always in | 7.8% | 7.8% | 69,110 | 69,110 | −42% (2008) | −63% |
| Nikkei 225 | Trend + Bear | 4.6% | 4.3% | 36,747 | 34,391 | −15% (2011) | −38% |

The DAX in euros, QQQ and SPY in dollars, the Nikkei in yen units. The Nikkei is a price index, so always in misses its
dividends there.

## Verdict

1. **On the DAX it works.** 10.4% against 7.4% a year (9.8% after tax), 35% more profit after tax, and the worst year
   −17% against −44%. The edge stays at +2.7 to +3.0 points for any SMA from 175 to 210 days, +1.8 to +3.0 for periods
   starting in 1999, 2000 or 2001, +2.2 with cash at 0%, and +2.6 with trades a day late.
2. **On QQQ it costs about half a point a year** (12.8% against 13.3%; 12.3% after tax), 10% less profit after tax, for
   half the worst year: −21% against −42%, and a largest fall of −64% against −83%. No setting tested turns the edge
   positive; the closest are trades a day late (0.0) and steps 20 days apart (−0.2). QQQ's dips have been short and its
   uptrend strong, so selling below the SMA and buying back 3% above it costs about as much as the crashes it avoids.
3. **On SPY it is a little ahead** (+0.7 points, ahead in 3 of 9 periods) with the falls halved. **On the Nikkei it loses**
   3 points a year: the index went sideways for years, and the rules sold and bought back at a loss.
4. **It is crash insurance, not a better engine.** The edge comes from the crash periods; in rising ones it trails by 1 to 7
   points.
5. **Out of sample, the protection holds and the return depends on the crashes.** On 9 markets it was never tuned on, the
   worst year and the largest fall are smaller on every one. The return is ahead only where the sample has a deep, long
   bear (China, Brazil); elsewhere the one account earns 1.4 to 6.3 points a year less than always in (see *Out of
   sample*). Expect a cost in return, paid back only in a long bear.

## Each period

**DAX (EUR)**

| Period | Always in: IRR | Profit | Worst year | Largest fall | Trend + Bear: IRR (after tax) | Profit (after tax) | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|---|
| 1999–03 | −6.1% | −5,010 | −44% (2002) | −73% | 10.5% (9.9%) | 10,678 (10,090) | −17% (2002) | −39% |
| 2002–06 | 16.7% | 18,352 | −44% (2002) | −60% | 15.3% (14.8%) | 16,469 (16,009) | −16% (2002) | −39% |
| 2005–09 | 2.9% | 2,674 | −40% (2008) | −55% | 17.0% (15.9%) | 18,845 (17,533) | −5% (2008) | −18% |
| 2008–12 | 7.8% | 7,650 | −39% (2008) | −54% | 12.0% (10.7%) | 12,382 (10,903) | −4% (2008) | −18% |
| 2011–15 | 10.9% | 11,089 | −16% (2011) | −33% | 7.4% (6.4%) | 7,182 (6,140) | −4% (2014) | −18% |
| 2014–18 | −0.8% | −736 | −18% (2018) | −29% | 2.9% (2.8%) | 2,666 (2,565) | −9% (2018) | −16% |
| 2017–21 | 8.6% | 8,562 | −18% (2018) | −39% | 7.3% (7.3%) | 7,065 (7,065) | −9% (2018) | −17% |
| 2020–24 | 11.6% | 11,939 | −12% (2022) | −39% | 10.1% (9.5%) | 10,182 (9,611) | −5% (2022) | −14% |
| 2023–26 | 14.7% | 9,648 | +6% (2026) | −16% | 11.1% (11.0%) | 7,037 (7,014) | 0% (2026) | −16% |

**QQQ (USD)**

| Period | Always in: IRR | Profit | Worst year | Largest fall | Trend + Bear: IRR (after tax) | Profit (after tax) | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|---|
| 1999–03 | −4.6% | −3,843 | −37% (2002) | −83% | 10.0% (9.5%) | 10,114 (9,654) | −21% (2000) | −64% |
| 2002–06 | 8.9% | 8,849 | −39% (2002) | −52% | 6.0% (5.1%) | 5,769 (4,898) | −7% (2005) | −17% |
| 2005–09 | 5.2% | 4,915 | −42% (2008) | −53% | 14.8% (14.8%) | 15,933 (15,933) | −15% (2008) | −32% |
| 2008–12 | 13.1% | 13,796 | −41% (2008) | −49% | 7.3% (6.5%) | 7,152 (6,330) | −14% (2008) | −26% |
| 2011–15 | 17.4% | 19,363 | +2% (2011) | −16% | 10.9% (10.9%) | 11,146 (11,146) | −8% (2011) | −15% |
| 2014–18 | 11.8% | 12,226 | 0% (2018) | −23% | 9.7% (9.5%) | 9,796 (9,589) | −7% (2016) | −22% |
| 2017–21 | 29.5% | 38,502 | 0% (2018) | −29% | 22.3% (21.8%) | 26,541 (26,080) | +7% (2018) | −28% |
| 2020–24 | 19.0% | 21,571 | −33% (2022) | −35% | 21.6% (20.9%) | 25,374 (24,582) | −9% (2022) | −28% |
| 2023–26 | 19.0% | 13,003 | +5% (2026) | −23% | 12.5% (11.3%) | 8,034 (7,208) | −2% (2026) | −15% |

- **The largest fall is smaller in every period** on both indexes, or equal (DAX 2023–26).
- **The worst year is milder in 8 of 9 periods on the DAX and 6 of 9 on QQQ.** In calm periods (QQQ 2011–15, 2014–18 and
  2023–26; DAX 2023–26) it is deeper: a whipsaw sale and buy back costs more than the dip it avoids.
- **The two legs pay off in 1999–03:** on QQQ 10.0% against 6.6% with one leg, and a largest fall of −64% against −72%.

## One account, 1999 to today

170,500 put in over 27 years.

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | Always in | 7.8% | 7.8% | 427,258 | 427,258 | −44% (2002) | −73% |
| DAX | Trend + Bear | 9.7% | 8.4% | 668,415 | 590,814 | −17% (2002) | −39% |
| QQQ | Always in | 14.1% | 14.1% | 1,687,441 | 1,687,441 | −42% (2008) | −83% |
| QQQ | Trend + Bear | 11.9% | 10.4% | 1,079,402 | 903,125 | −21% (2000) | −64% |
| SPY | Always in | 10.7% | 10.7% | 831,500 | 831,500 | −37% (2008) | −55% |
| SPY | Trend + Bear | 9.6% | 8.1% | 647,817 | 532,091 | −16% (2022) | −27% |
| Nikkei 225 | Always in | 8.5% | 8.5% | 496,012 | 496,012 | −42% (2008) | −66% |
| Nikkei 225 | Trend + Bear | 4.8% | 4.2% | 185,209 | 164,866 | −14% (2011) | −40% |

Over 27 years only the DAX stays ahead after tax. On QQQ always in ends with 1.69 million of profit against 0.90 million:
the tax paid along the way compounds, and 27 years of QQQ's uptrend reward staying in.

## Its parts

| Index | Always in | Trend only | Trend + Bear |
|---|---|---|---|
| DAX | 7.4% / −44% | 9.1% / −10% | 10.4% / −17% |
| QQQ | 13.3% / −42% | 12.2% / −18% | 12.8% / −21% |
| SPY | 10.1% / −37% | 10.0% / −16% | 10.8% / −16% |
| Nikkei 225 | 7.8% / −42% | 4.5% / −15% | 4.6% / −15% |

Average IRR / worst year.

- **The trend rules** help only on the DAX (+1.7 points). They are about even on SPY, −1.1 on QQQ and −3.3 on the Nikkei.
  They give the mildest worst years everywhere.
- **The bear state adds** +1.3 points on the DAX, +0.8 on SPY, +0.6 on QQQ and +0.1 on the Nikkei. It buys the deposits
  saved in cash near the low instead of waiting for the trend's buy line.
- **The bear state still deepens the falls,** less than with one leg. In the one account from 1999 the largest fall (in
  2000–02) is −64% on QQQ with the bear state, against −44% with the trend only (−72% with one leg); on the DAX, −39%
  against −20% (−43% with one leg).

## Robustness (QQQ and the DAX)

Each value moved one at a time (`out/trend-bear-tests.md`, sections 2 and 3):

- **Stable:** the chase limit (10%, 20% or none), the rebound (3% to 10%), the number of steps (3 to 10), the days between
  steps (5 to 20), the crash line at 20% and the first leg's share (30% to 70%) each move the DAX's average IRR by 0.4
  points or less. The crash line at 30% costs 0.8. The spec's values are in a flat area, not tuned to a peak.
- **Sensitive:** the SMA length. On the DAX, 150 or 250 days cut the edge to +0.4 and +1.0 points, while 175 to 210 days
  hold +2.7 to +3.0. On QQQ, 210 days or more cost 1.5 to 2.1 points. Keep 200.
- **The bands:** on the DAX, 1% costs 1.4 points (more whipsaw sales) and 5% is about equal to 3%. On QQQ, 5% costs 1.8
  points.
- **Cash at 0%** costs 0.6 to 0.8 points. Rates were near 0 from 2009 to 2021, so 3% every year flatters the strategy.
- **Trades a day late** (at the next close) cost the DAX 0.5 points and help QQQ by 0.4: no sign that the results depend
  on trading at the signal's close.

## Against a fixed mix of 70% stock and 30% cash

The simplest way to be safer than always in: 70% of each deposit bought, 30% kept as cash at 3%, the account brought back to
70/30 each January (a sale is taxed). No signals (`out/trend-bear-tests.md`, section 5).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | 70/30 | 6.4% | 6.3% | 54,022 | 52,868 | −31% (2002) | −58% |
| DAX | Trend + Bear | 10.4% | 9.8% | 92,507 | 86,929 | −17% (2002) | −39% |
| QQQ | 70/30 | 10.8% | 10.6% | 98,019 | 96,525 | −29% (2008) | −68% |
| QQQ | Trend + Bear | 12.8% | 12.3% | 119,858 | 115,420 | −21% (2000) | −64% |
| SPY | 70/30 | 8.3% | 8.1% | 71,216 | 70,029 | −26% (2008) | −41% |
| SPY | Trend + Bear | 10.8% | 10.3% | 97,671 | 93,989 | −16% (2022) | −27% |
| Nikkei 225 | 70/30 | 6.7% | 6.5% | 56,085 | 54,962 | −30% (2008) | −49% |
| Nikkei 225 | Trend + Bear | 4.6% | 4.3% | 36,747 | 34,391 | −15% (2011) | −38% |

One account, 1999 to today:

| Index | Line | IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | 70/30 | 6.7% | 6.4% | 321,505 | 307,846 | −31% (2002) | −58% |
| DAX | Trend + Bear | 9.7% | 8.4% | 668,415 | 590,814 | −17% (2002) | −39% |
| QQQ | 70/30 | 11.4% | 11.0% | 963,926 | 915,393 | −29% (2008) | −68% |
| QQQ | Trend + Bear | 11.9% | 10.4% | 1,079,402 | 903,125 | −21% (2000) | −64% |
| SPY | 70/30 | 8.7% | 8.4% | 530,334 | 506,660 | −25% (2008) | −41% |
| SPY | Trend + Bear | 9.6% | 8.1% | 647,817 | 532,091 | −16% (2022) | −27% |

- **Over the 5-year periods Trend + Bear beats the mix on every measure on the DAX, QQQ and SPY:** more return and smaller
  falls. With one leg, QQQ was a trade-off (the mix had the milder falls); the two legs settle it.
- **Over 27 years on QQQ the mix ends a little ahead after tax** (915,393 against 903,125 of profit, 11.0% against 10.4%),
  because it sells little and pays little tax along the way. Before tax Trend + Bear is ahead.
- **On the Nikkei** the mix keeps most of always in's return (6.7% against 7.8%) and Trend + Bear doesn't (4.6%).

## The KOSPI, 2007 to today

6 periods of 5 years from 2007 (one every 3 years, the last to today) and one account from 2007, in won units, cost 0. The
KOSPI (^KS11) is a price index: dividends (about 1.5–2% a year) are left out, which costs always in a little more than
Trend + Bear, invested 80% of the days (`out/trend-bear-tests.md`, section 7).

| Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|
| Always in | 8.2% | 8.2% | 51,923 | 51,923 | −41% (2008) | −55% |
| Trend only | 7.4% | 7.0% | 49,187 | 46,783 | −14% (2012) | −37% |
| **Trend + Bear** | **8.8%** | **8.3%** | **58,915** | **55,456** | **−14% (2012)** | **−37%** |
| One leg | 9.5% | 8.9% | 64,201 | 60,484 | −14% (2012) | −37% |
| 70/30 | 7.1% | 7.0% | 43,301 | 42,553 | −29% (2008) | −40% |

| Period | Always in: IRR | Largest fall | Worst year | Trend + Bear: IRR (after tax) | Largest fall | Worst year |
|---|---|---|---|---|---|---|
| 2007–11 | 4.5% | −55% | −41% (2008) | 11.5% (10.2%) | −25% | −10% (2008) |
| 2010–14 | 0.3% | −26% | −11% (2011) | −7.0% (−7.1%) | −35% | −14% (2012) |
| 2013–17 | 7.0% | −16% | −5% (2014) | 4.5% (4.5%) | −21% | −9% (2014) |
| 2016–20 | 10.9% | −44% | −17% (2018) | 13.8% (13.3%) | −13% | −2% (2018) |
| 2019–23 | 4.0% | −36% | −25% (2022) | 6.9% (5.5%) | −13% | 0% (2023) |
| 2022–26 | 22.4% | −48% | −25% (2022) | 23.3% (23.2%) | −37% | −13% (2024) |

One account from 2007: Trend + Bear 9.6% (9.0% after tax) and 221,130 of profit after tax, against 8.4% and 187,666.

- **It works on the KOSPI, the DAX's way:** a little more return (+0.6 points before tax, +0.1 after) and much smaller
  falls (worst year −14% against −41%, largest fall −37% against −55%). Ahead in 4 of 6 periods.
- **Its weak spot is a sideways market.** In 2010–14 the KOSPI stayed in a band (about 1,800 to 2,200): the trend rules
  sold and bought back at a loss, −7.0% a year against 0.3%, with a deeper fall (−35% against −26%).
- **One leg did better here** (+0.7 points). The KOSPI's 2008 crash got its second leg two weeks after the first, so the
  half held back changed little; in 2020 (one leg) half the cash waited for the bear's end.
- **The 70/30 mix loses to Trend + Bear on every measure.**
- **2026 is a bubble and bust in the data.** The KOSPI rose from about 2,500 in April 2025 to 9,115 on 22 June 2026, then
  fell 48% to 4,698 on 25 November, with daily moves up to 18%. The trend sold on 13 October at 6,035, a crash started on
  20 November at 4,870, and the first leg bought steps 1 and 2 on 24 November and 8 December. These prices are past the
  knowledge of the model that wrote this and weren't checked against a second source.

## With the costs of eToro's ETFs

Each index as the ETF in the spec, with its TER taken from the units held and a margin over eToro's spread paid on each
trade (`out/trend-bear-tests.md`, section 8). QQQ's and SPY's prices already carry their own fees, so only the
difference is added.

| ETF | TER (added) | Spread a trade | Always in | Trend + Bear | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| CNDX.L (QQQ) | 0.30% (0.10%) | 0.08% | 13.2% | 12.8% | 12.3% | −21% (2000) | −64% |
| CSPX.L (SPY) | 0.07% (0) | 0.06% | 10.1% | 10.9% | 10.5% | −16% (2022) | −27% |
| CG1.PA (DAX) | 0.10% | 0.12% | 7.2% | 10.1% | 9.5% | −17% (2002) | −40% |
| FLXK.L (KOSPI, from 2007) | 0.09% | 0.15% | 8.0% | 8.5% | 8.0% | −14% (2012) | −37% |

Average IRR over the periods; worst year and largest fall of Trend + Bear.

- **The costs don't change the verdict.** Against the tests above, Trend + Bear moves by −0.3 to +0.1 points and always
  in by −0.2 to 0: the edge is +2.9 points on the DAX, +0.8 on SPY, +0.5 on the KOSPI and −0.4 on QQQ.
- **The spread costs the DAX and the KOSPI about 0.2 points a year** (0.12% and 0.15% a trade, with the fund fee another
  0.1). On QQQ and SPY it is below the 0.15% used before, so Trend + Bear gains a little there.
- **Not counted:** the 15% tax on US dividends inside Irish funds such as CNDX.L and CSPX.L (about 0.1 and 0.2 points a
  year, for both lines), eToro's currency conversion if the account's cash is in another currency, and FTSE Korea's
  difference from the KOSPI.

## Out of sample: markets the rules were not tuned on

The rules were tuned on QQQ and the DAX, so their edge may be overfitted. The spec, unchanged, on four other markets
against the same deposits always in the same fund (`out/trend-bear-tests.md`, section 12):

- **UK, France, Sweden** (for the Nordics): iShares' MSCI country funds EWU, EWQ and EWD, in dollars, from 1999.
  Yahoo's Nordic indexes stop in 2015, so Sweden, the largest Nordic market, stands in.
- **European tech:** iShares STOXX Europe 600 Technology (EXV3.DE), in euros, from 2009. It starts in 2008, so it has no
  2000–02 bubble.
- **Prices and costs:** dividends and the fund fee are in the prices, and each trade costs 0.1%.

| Fund | Line | Average IRR | After tax | Worst year | Largest fall | Ahead | One account: IRR | After tax | Largest fall |
|---|---|---|---|---|---|---|---|---|---|
| UK | Always in | 6.2% | 6.2% | −46% (2008) | −64% | | 5.9% | 5.9% | −64% |
| UK | **Trend + Bear** | **6.9%** | **6.7%** | **−16% (2000)** | **−38%** | **6 of 9** | **4.4%** | **3.7%** | **−38%** |
| France | Always in | 6.5% | 6.5% | −42% (2008) | −61% | | 6.1% | 6.1% | −61% |
| France | **Trend + Bear** | **7.3%** | **6.9%** | **−16% (2016)** | **−42%** | **4 of 9** | **4.7%** | **3.4%** | **−42%** |
| Sweden | Always in | 9.4% | 9.4% | −47% (2008) | −74% | | 8.1% | 8.1% | −74% |
| Sweden | **Trend + Bear** | **8.2%** | **7.9%** | **−25% (2016)** | **−52%** | **3 of 9** | **4.5%** | **3.4%** | **−52%** |
| Europe tech | Always in | 10.2% | 10.2% | −28% (2022) | −40% | | 10.7% | 10.7% | −40% |
| Europe tech | **Trend + Bear** | **5.0%** | **4.6%** | **−18% (2025)** | **−32%** | **1 of 5** | **4.4%** | **3.0%** | **−33%** |

For comparison, in sample (one account from 1999): the DAX 9.7% against 7.8%, QQQ 11.9% against 14.1%, SPY 9.6% against
10.7%, and the KOSPI from 2007 9.6% against 8.4%.

- **The protection holds.** On every market the worst year is 16% to 25% instead of 28% to 47%. The largest fall is 8 to
  26 points smaller.
- **The return doesn't.** Over 5-year periods the UK and France gain 0.7 and 0.8 points, Sweden loses 1.2 and European
  tech 5.2. As one account from 1999 it loses everywhere, by 1.4 to 6.3 points a year, and more after tax, because each
  sale realizes gains.
- **Why the long account loses more than the periods:**
  - Each 5-year period starts with fresh money, so a crash in it weighs heavily.
  - Over 27 years the repeated sales and buy-backs add up: each one sells below the SMA and buys back 3% above it.
  - After every sale the cash waits for the trend.
- **European tech is the worst fit:** a strong rise since 2009 with short falls. The trend rules sold 18 times, each
  sale bought back higher, and only 2020 and 2022 were deep enough for a bear.
- **So the edge on the DAX and the KOSPI is partly luck of the sample.** Treat Trend + Bear as insurance: over 27 years it cost
  1.4 to 3.6 points a year on these broad markets and 6.3 on a steadily rising one, for falls about a third smaller and
  worst years about half as deep. QQQ and SPY, in sample, show the same.

### China, Brazil, India, Israel and Turkey

Dollar funds with dividends: FXI (China, from 2006), EWZ (Brazil, from 2002), EPI (India), EIS (Israel) and TUR (Turkey),
the last three from 2010, as they start in 2008. Each trade costs 0.1% (`out/trend-bear-tests.md`, section 13).

| Fund | Line | Average IRR | After tax | Worst year | Largest fall | Ahead | One account: IRR | After tax | Largest fall |
|---|---|---|---|---|---|---|---|---|---|
| China | Always in | 3.1% | 3.1% | −48% (2008) | −73% | | 1.1% | 1.1% | −73% |
| China | **Trend + Bear** | **5.2%** | **4.6%** | **−23% (2023)** | **−41%** | **4 of 6** | **4.4%** | **3.8%** | **−42%** |
| Brazil | Always in | 6.4% | 6.4% | −55% (2008) | −73% | | 5.3% | 5.3% | −77% |
| Brazil | **Trend + Bear** | **11.8%** | **10.9%** | **−27% (2022)** | **−50%** | **5 of 8** | **7.7%** | **5.1%** | **−61%** |
| India | Always in | 9.7% | 9.7% | −40% (2011) | −53% | | 7.3% | 7.3% | −53% |
| India | **Trend + Bear** | **6.9%** | **6.3%** | **−18% (2011)** | **−41%** | **1 of 5** | **5.7%** | **4.6%** | **−41%** |
| Israel | Always in | 7.0% | 7.0% | −33% (2011) | −42% | | 9.1% | 9.1% | −42% |
| Israel | **Trend + Bear** | **4.6%** | **4.5%** | **−17% (2022)** | **−28%** | **2 of 5** | **7.6%** | **7.5%** | **−32%** |
| Turkey | Always in | 2.8% | 2.8% | −41% (2018) | −59% | | 0.1% | 0.1% | −72% |
| Turkey | **Trend + Bear** | **−0.9%** | **−1.1%** | **−25% (2023)** | **−47%** | **1 of 5** | **−1.5%** | **−1.9%** | **−52%** |

- **The protection holds on all five:** the worst year is −17% to −27% instead of −33% to −55%, and the largest fall is
  12 to 32 points smaller over the periods.
- **It wins where the market had long bears:** China (2008, 2021–22) by 2.1 points over the periods and 3.3 as one
  account, Brazil (2008, 2011–15) by 5.4 and 2.4 (about even after tax: 5.1% against 5.3%).
- **It loses where it didn't:** India, Israel and Turkey by 2.4 to 3.7 points over the periods, 1.5 to 1.6 as one
  account. Their tests start in 2010, so they miss 2008, the crash that pays most.
- **Turkey loses money either way** (in dollars, with the lira's fall): always in makes 0.1% a year, Trend + Bear −1.5%.
  A choppy market with sharp falls and rebounds is where selling below the SMA and buying back above it costs most.

## Two crash legs

The spec against one leg (all the cash in the first leg's 5 steps) and against a second leg at 25% or 15% below the crash
point (`out/trend-bear-tests.md`, section 6).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| QQQ | One leg | 12.4% | 11.8% | 115,491 | 111,046 | −35% (2001) | −72% |
| QQQ | Second leg at 25% | 12.2% | 11.7% | 113,772 | 109,671 | −21% (2000) | −64% |
| QQQ | **Trend + Bear (second leg at 20%)** | **12.8%** | **12.3%** | **119,858** | **115,420** | **−21% (2000)** | **−64%** |
| QQQ | Second leg at 15% | 12.8% | 12.2% | 119,620 | 115,018 | −33% (2001) | −70% |
| DAX | One leg | 10.8% | 10.1% | 96,252 | 89,818 | −21% (2002) | −43% |
| DAX | Second leg at 25% | 9.8% | 9.3% | 86,226 | 80,994 | −17% (2002) | −39% |
| DAX | **Trend + Bear (second leg at 20%)** | **10.4%** | **9.8%** | **92,507** | **86,929** | **−17% (2002)** | **−39%** |
| DAX | Second leg at 15% | 10.2% | 9.6% | 90,655 | 85,151 | −17% (2002) | −39% |
| SPY | One leg | 11.0% | 10.6% | 100,275 | 96,565 | −16% (2022) | −29% |
| SPY | Second leg at 25% | 10.9% | 10.4% | 98,747 | 95,023 | −16% (2022) | −21% |
| SPY | **Trend + Bear (second leg at 20% or 15%)** | **10.8%** | **10.3%** | **97,671** | **93,989** | **−16% (2022)** | **−27%** |
| Nikkei 225 | One leg | 3.6% | 3.3% | 29,241 | 27,142 | −34% (2008) | −54% |
| Nikkei 225 | Any of the two-leg bars | 4.6% | 4.3% | 36,747 | 34,391 | −15% (2011) | −38% |

- **Holding back half for a second leg makes the falls smaller on every index.** With the second leg at 20%, QQQ also
  gains 0.4 points against one leg; the DAX gives up 0.4 and SPY 0.2.
- **At 25% second legs are rare** (4 in 27 years on 4 indexes), so in most bears half the cash waits for the bear's end and
  is bought higher. On the DAX in 2001–02 the trend bought it in March 2002, near a top, and sold it in May at a loss.
- **At 15% most bears get a second leg** soon after the first, close to one leg: QQQ's falls come back to −33% and −70%.
- **At 20% QQQ gets both:** in 2000–02 the half is held back through the first fall, and in November 2008 the second leg
  buys near the low. Second legs at 20%: QQQ February 2001, October 2002 and November 2008; the DAX September 2002 and
  February 2009; SPY November 2008; the Nikkei October 2008.
- **Few bears decide it.** Each index has 3 to 5 bears since 1999, so the gap between 20% and 15% rests on one or two
  dates. Read 20% as a reasonable bar, not a tuned optimum.

## One leg at a 40% crash

Instead of two legs: the bear starts only 40% below the SMA 200, its 5 steps invest all the cash, and each deposit after
them is bought on arrival. Against the spec and one leg at 25% (the spec before 2026-12-08), on the 5 indexes and the 9
out-of-sample funds (`out/trend-bear-tests.md`, section 14). *Crashes*: crossings of the crash line from above the SMA,
since the first year.

| Market | Crashes at 25% / 40% | Spec: average IRR | One leg at 25% | One leg at 40% | Largest fall: spec / 40% | Worst year: spec / 40% | One account, after tax: spec / 40% |
|---|---|---|---|---|---|---|---|
| QQQ | 3 / 2 | 12.8% | 12.4% | **13.1%** | −64% / **−57%** | −21% / **−18%** | 10.4% / **10.6%** |
| DAX | 5 / 1 | **10.4%** | 10.8% | 9.1% | −39% / −40% | −17% / **−13%** | **8.4%** / 7.2% |
| SPY | 3 / 0 | **10.8%** | 11.0% | 10.0% | −27% / **−21%** | −16% / −16% | **8.1%** / 7.6% |
| Nikkei 225 | 2 / 1 | 4.6% | 3.6% | **5.2%** | −38% / **−34%** | −15% / −15% | 4.2% / **4.7%** |
| KOSPI (2007) | 3 / 1 | **8.8%** | 9.5% | 8.2% | −37% / −37% | −14% / −14% | **9.0%** / 8.4% |
| UK | 2 / 1 | 6.9% | 7.0% | 6.9% | −38% / **−35%** | −16% / −16% | **3.7%** / 3.5% |
| France | 5 / 1 | **7.3%** | 8.4% | 6.5% | −42% / −42% | −16% / −16% | **3.4%** / 2.7% |
| Sweden | 6 / 1 | 8.2% | 8.3% | 8.1% | −52% / **−41%** | −25% / −25% | **3.4%** / 3.2% |
| Europe tech (2009) | 2 / 0 | **5.0%** | 5.8% | 4.5% | −32% / −32% | −18% / −18% | **3.0%** / 2.4% |
| China (2006) | 4 / 1 | **5.2%** | 4.5% | 4.2% | **−41%** / −44% | **−23%** / −30% | **3.8%** / 2.5% |
| Brazil (2002) | 5 / 3 | 11.8% | 10.1% | **13.2%** | −50% / −50% | −27% / −27% | 5.1% / **5.5%** |
| India (2010) | 3 / 1 | 6.9% | 8.8% | **7.7%** | **−41%** / −49% | −18% / −18% | 4.6% / **5.2%** |
| Israel (2010) | 2 / 0 | **4.6%** | 5.5% | 3.9% | **−28%** / −33% | −17% / −17% | **7.5%** / 7.0% |
| Turkey (2010) | 5 / 1 | **−0.9%** | −0.3% | −1.2% | −47% / −46% | −25% / −25% | **−1.9%** / −2.0% |

Bold: the better of the spec and one leg at 40%.

- **A 40% crash is rare:** 0 to 3 in 27 years per market (none on SPY, European tech or Israel), against 2 to 6 at 25%.
  Where it never fires, one leg at 40% is the trend rules alone (SPY 10.0%, European tech 4.5%, Israel 3.9%).
- **It loses to the spec on average:** −0.2 points over the periods, ahead on 4 of 14 markets (QQQ, the Nikkei, Brazil,
  India), behind on 9. After tax, as one account, it is behind on 10 of 14.
- **It wins where the deep crash came late.** QQQ crossed 40% on 20 November 2008, the day of its low, and the Nikkei on
  24 October 2008, 8% above its March 2009 low. In 2000–02 QQQ crossed it in February 2001, so its buying started later
  than at 25%, and its largest fall is −57% against −64%.
- **It loses the 25–40% falls** (the DAX, SPY, France, the KOSPI, China): the cash saved by the trend sale waits for the
  price to recover the SMA, instead of buying near the low.
- **Protection is about the same:** the largest fall is smaller on 5 markets and larger on 4 (China, India, Israel, the
  DAX by a point).
- **One leg at 25% does as well as the spec on average** (+0.1 points over the 14 markets) but has deeper falls on
  QQQ (−72% against −64%), Sweden, China, Brazil and the Nikkei, the reason for the second leg.
- **Keep the spec.** A 40% line would turn Trend + Bear into the trend rules plus a rare crash buy: better on QQQ, the
  largest weight in the plan, but worse on the DAX, SPY and the KOSPI, the other 60%.

### One leg at 30% and 35%

The same single leg with the crash line in between (section 14). Average IRR over the periods / largest fall.

| Market | Spec (two legs, 25/20) | One leg at 25% | 30% | 35% | 40% |
|---|---|---|---|---|---|
| QQQ | 12.8% / −64% | 12.4% / −72% | 12.4% / −71% | 12.8% / −69% | 13.1% / −57% |
| DAX | 10.4% / −39% | 10.8% / −43% | 10.4% / −41% | 9.5% / −35% | 9.1% / −40% |
| SPY | 10.8% / −27% | 11.0% / −29% | 10.4% / −29% | 10.6% / −26% | 10.0% / −21% |
| Nikkei 225 | 4.6% / −38% | 3.6% / −54% | 5.1% / −34% | 5.1% / −34% | 5.2% / −34% |
| KOSPI | 8.8% / −37% | 9.5% / −37% | 8.2% / −37% | 8.2% / −37% | 8.2% / −37% |
| UK | 6.9% / −38% | 7.0% / −41% | 7.4% / −36% | 7.4% / −36% | 6.9% / −35% |
| France | 7.3% / −42% | 8.4% / −41% | 7.5% / −41% | 6.6% / −41% | 6.5% / −42% |
| Sweden | 8.2% / −52% | 8.3% / −60% | 7.9% / −58% | 8.4% / −48% | 8.1% / −41% |
| Europe tech | 5.0% / −32% | 5.8% / −32% | 4.7% / −32% | 4.7% / −32% | 4.5% / −32% |
| China | 5.2% / −41% | 4.5% / −51% | 3.1% / −51% | 3.5% / −51% | 4.2% / −44% |
| Brazil | 11.8% / −50% | 10.1% / −62% | 9.5% / −61% | 13.0% / −50% | 13.2% / −50% |
| India | 6.9% / −41% | 8.8% / −32% | 7.4% / −49% | 7.7% / −49% | 7.7% / −49% |
| Israel | 4.6% / −28% | 5.5% / −27% | 5.6% / −27% | 3.9% / −33% | 3.9% / −33% |
| Turkey | −0.9% / −47% | −0.3% / −47% | −1.1% / −46% | −1.2% / −46% | −1.2% / −46% |
| **Average of the 14** | **7.3%** | **7.5%** | **7.0%** | **7.2%** | **7.1%** |
| Ahead of the spec | | 10 of 14 | 5 of 14 | 5 of 14 | 4 of 14 |
| **The plan's mix** (40% QQQ, 20% SPY, 25% DAX, 15% KOSPI) | **11.2%** | **11.3%** | **10.9%** | **10.9%** | **10.7%** |
| The plan's mix, one account after tax | 9.2% | 9.4% | 9.0% | 8.8% | 8.8% |

- **30% and 35% are not a middle ground.** On the plan's mix they lose 0.3 to 0.4 points against the spec, close to
  40%'s 0.5, and on QQQ they keep most of one leg's deep fall in 2000–02 (−71% and −69% against −64%). Only 40%
  gives QQQ a smaller fall than the spec.
- **The results jump from one line to the next** (Brazil 9.5% at 30%, 13.0% at 35%; Israel 5.6% then 3.9%): each market
  has 1 to 5 bears, and a line decides which of them are bought. No crash line is a robust optimum.
- **The simplest rule with the best return is one leg at 25%** (the spec before 2026-12-08): +0.2 points on the 14
  markets and +0.1 on the plan's mix (+0.2 after tax). It costs the protection on multi-leg bears: QQQ −72% against
  −64% in 2000–02, Brazil −62% against −50%, the Nikkei −54% against −38%.
- **The choice is protection against simplicity, not return.** All five versions are within 0.5 points on the plan's mix.
  The spec has the best protection on QQQ for the cost of a second rule. One leg at 40% is as simple, gives QQQ the
  smallest fall and costs about 0.5 points on the other 60%.

## A price ladder instead of the legs

The bear buys one step at each of 25%, 35%, 40%, 45% and 50% below the SMA 200 of the crash's first day, at the first
close that reaches it, with no rebound and no days between steps. *Equal*: each step buys the cash divided by the steps
left. *Rising*: weights 1 to 5, so the deeper steps buy more. Deposits after the 5th step wait for the bear's end, and
steps not reached are dropped then. Same 14 markets and costs as the 40% test (`out/trend-bear-tests.md`, section 15).

| Market | Spec: average IRR | Ladder, equal | Ladder, rising | Largest fall: spec / equal | Worst year: spec / equal | One account after tax: spec / equal |
|---|---|---|---|---|---|---|
| QQQ | **12.8%** | 12.4% | 12.4% | −64% / −63% | **−21%** / −26% | 10.4% / 10.3% |
| DAX | 10.4% | **10.7%** | 10.5% | −39% / **−30%** | −17% / **−9%** | 8.4% / 8.3% |
| SPY | 10.8% | **11.1%** | 10.9% | −27% / **−21%** | −16% / −16% | 8.1% / **8.3%** |
| Nikkei 225 | 4.6% | 4.8% | **5.0%** | −38% / **−34%** | −15% / −15% | 4.2% / **4.4%** |
| KOSPI (2007) | **8.8%** | 8.6% | 8.0% | −37% / −37% | −14% / −14% | 9.0% / 9.0% |
| UK | 6.9% | 7.3% | **7.4%** | −38% / **−34%** | −16% / −16% | 3.7% / **4.0%** |
| France | 7.3% | **7.4%** | 7.3% | −42% / **−38%** | −16% / −16% | 3.4% / 3.3% |
| Sweden | 8.2% | **8.7%** | **8.7%** | −52% / **−45%** | −25% / −25% | 3.4% / **3.8%** |
| Europe tech (2009) | 5.0% | **5.3%** | 4.9% | −32% / −32% | −18% / −18% | 3.0% / **3.2%** |
| China (2006) | 5.2% | 5.2% | **5.3%** | **−41%** / −53% | **−23%** / −25% | 3.8% / **4.1%** |
| Brazil (2002) | **11.8%** | 10.4% | 11.2% | **−50%** / −54% | −27% / −27% | **5.1%** / 4.8% |
| India (2010) | 6.9% | **7.7%** | 6.8% | **−41%** / −43% | −18% / −18% | 4.6% / **5.2%** |
| Israel (2010) | **4.6%** | 4.5% | 4.1% | **−28%** / −29% | −17% / −17% | 7.5% / 7.4% |
| Turkey (2010) | −0.9% | **−0.1%** | −0.5% | −47% / **−42%** | −25% / −25% | −1.9% / **−1.6%** |
| **Average of the 14** | 7.3% | **7.4%** | 7.3% | | | |
| **The plan's mix** (40% QQQ, 20% SPY, 25% DAX, 15% KOSPI) | **11.2%** | 11.2% | 11.0% | | | 9.2% / 9.2% |

Always in, for reference: 7.7% on the 14, 10.4% on the plan's mix, 11.0% as one account.

- **The equal ladder matches the spec with simpler rules.** +0.1 points on the 14 markets, −0.05 on the plan's mix and
  the same after tax as one account. It is ahead on 9 markets and behind on 4. It needs no legs, rebounds, held-back
  half or days between steps: five price levels, fixed on the crash day.
- **It protects at least as well:** the largest fall is smaller on 8 markets and larger on 4. The DAX gains most: −30%
  against −39% and a worst year of −9% against −17%. China (−53% against −41%) and Brazil lose most: in 2008 they
  fell past −50% fast, so all 5 steps were bought by 22 October (China) and 7 October (Brazil), before the lows later
  that month.
- **QQQ is its weak spot,** the largest weight in the plan: −0.4 points, and a worst year of −26% against −21%. In 2002 and
  2008 the ladder reached only its 40% step. The rest of the cash waited for the bear's end (March 2003, May 2009),
  while the spec's second leg bought near the lows (October 2002, November 2008).
- **Rising weights don't help:** −0.1 points against equal on the 14 and −0.2 on the plan's mix. Many bears never reach
  −45% or −50%, so the money saved for the deep steps waits in cash until the bear ends.
- **Periods ahead look low** (1 to 6 of 9) because most periods have no bear and equal the spec.
- **Worth keeping as an option.** The equal ladder is as good on these tests and easier to follow by hand. Switching
  trades a little QQQ protection in a 2000–02-style bear for better results on the DAX and SPY.

### A tighter ladder: 25, 30, 35, 40 and 45%

The same equal ladder with steps 5 points apart, ending at 45% (section 15, *Ladder 25-45*). Average IRR / largest fall /
worst year.

| Market | Spec | Ladder 25–50 | Ladder 25–45 |
|---|---|---|---|
| QQQ | **12.8% / −64% / −21%** | 12.4% / −63% / −26% | 12.4% / −64% / −30% |
| DAX | 10.4% / −39% / −17% | 10.7% / **−30% / −9%** | **10.8%** / −33% / −11% |
| SPY | 10.8% / −27% / −16% | 11.1% / **−21%** / −16% | **11.3%** / −22% / −16% |
| Nikkei 225 | 4.6% / −38% / −15% | **4.8% / −34%** / −15% | 4.4% / −36% / −15% |
| KOSPI | **8.8%** / −37% / −14% | 8.6% / −37% / −14% | 8.7% / −37% / −14% |
| UK | 6.9% / −38% / −16% | **7.3% / −34%** / −16% | 7.0% / −38% / −16% |
| France | 7.3% / −42% / −16% | **7.4% / −38%** / −16% | 7.2% / −42% / −16% |
| Sweden | 8.2% / −52% / −25% | **8.7% / −45%** / −25% | 8.4% / −48% / −25% |
| Europe tech | 5.0% / −32% / −18% | 5.3% / −32% / −18% | **5.4%** / −32% / −18% |
| China | **5.2% / −41% / −23%** | 5.2% / −53% / −25% | 5.0% / −55% / −23% |
| Brazil | **11.8% / −50%** / −27% | 10.4% / −54% / −27% | 9.1% / −57% / −27% |
| India | 6.9% / **−41%** / −18% | 7.7% / −43% / −18% | **8.2%** / −43% / −18% |
| Israel | 4.6% / −28% / −17% | 4.5% / −29% / −17% | **5.3% / −27%** / −17% |
| Turkey | −0.9% / −47% / −25% | −0.1% / **−42%** / −25% | **0.0% / −42%** / −25% |
| **Average of the 14** | 7.3% | **7.4%** | **7.4%** |
| **The plan's mix** | 11.2% | 11.15% | **11.23%** |
| The plan's mix, one account after tax | 9.2% | 9.2% | **9.3%** |

- **The tighter ladder buys earlier and a little more:** 1 to 3 more steps per market over 27 years. On the plan's mix it
  is the best of the three, by less than 0.1 points: +0.03 against the spec and +0.08 against the 25–50 ladder.
- **It gives back most of the 25–50 ladder's protection:** its largest fall is larger than that ladder's on 9 of 14
  markets, and QQQ's worst year is −30% (−26% for 25–50, −21% for the spec). Spending the cash by 45% leaves less for
  the deep end of a long bear.
- **Against the spec,** it is ahead on 8 markets and behind on 6, with a smaller largest fall on 6 and a larger one on 3.
- **25–50 is the better ladder.** The return gap between the three is under 0.1 points on the plan's mix, but the 25–50
  ladder has the smaller falls on most markets.

### Deposits after the ladder's 5th step bought at once

After the 5th step each deposit is bought the day it arrives, instead of waiting for the bear's end (section 15,
*deposits bought*). It only matters in bears that reach the last step.

| | Spec | Ladder 25–50, wait | 25–50, deposits bought | Ladder 25–45, wait | 25–45, deposits bought |
|---|---|---|---|---|---|
| Average IRR, 14 markets | 7.3% | 7.4% | **7.5%** | 7.4% | **7.5%** |
| The plan's mix | 11.20% | 11.15% | 11.21% | 11.23% | **11.27%** |
| The plan's mix, one account after tax | 9.2% | 9.2% | 9.2% | **9.3%** | **9.3%** |
| Markets ahead / behind the spec | | 9 / 4 | 10 / 4 | 8 / 6 | 9 / 3 |
| Largest fall smaller / larger than the spec | | 8 / 4 | 7 / 5 | 6 / 3 | 6 / 6 |
| QQQ: IRR / largest fall / worst year | 12.8% / −64% / −21% | 12.4% / −63% / −26% | 12.5% / −66% / −25% | 12.4% / −64% / −30% | 12.5% / −68% / −29% |
| DAX: IRR / largest fall / worst year | 10.4% / −39% / −17% | 10.7% / −30% / −9% | 10.8% / −30% / −9% | 10.8% / −33% / −11% | 10.8% / −35% / −12% |
| Brazil: IRR / largest fall | 11.8% / −50% | 10.4% / −54% | 10.9% / −54% | 9.1% / −57% | 9.7% / −57% |

- **Buying the deposits adds about 0.1 points** on the 14 markets (both ladders) and 0.04 to 0.06 on the plan's mix. It
  helps most where the bears went past the last step: Brazil +0.5 to +0.6, Sweden and China +0.2 to +0.3.
- **It makes the falls a little deeper** where the price kept falling after the 5th step: QQQ −66% against −63%
  (25–50) and −68% against −64% (25–45), the DAX −35% against −33% on 25–45.
- **The same trade-off as the spec's legs:** money in sooner earns a little more and falls further in a long bear.
  The return differences are under 0.1 points on the plan's mix, so neither choice is clearly better.

## The ladder measured from the 52-week high

The spec's ladder against the same ladder measured from the highest close of the 252 days up to the crash day, to see
whether it fits fast and slow crashes better (`out/trend-bear-tests.md`, section 16). The crash (25% below the SMA 200)
and the bear's end are unchanged; deposits after the 5th step are bought in all three.

- *From the high, 25–50*: the same levels. On the crash day the price is already 31% to 51% below the 52-week high, so
  2 to 4 steps are bought that day.
- *From the high, 35–60*: 35%, 45%, 50%, 55% and 60%, shifted by the usual gap between the high and the SMA on the crash
  day (10 to 15 points). Chosen after seeing the bears, so it is itself a little fitted.

| Market | The spec (from the SMA, 25–50) | From the high, 25–50 | From the high, 35–60 |
|---|---|---|---|
| QQQ | 12.5% / −66% / −25% | 12.3% / −71% / −34% | 12.5% / −67% / −28% |
| DAX | 10.8% / −30% / −9% | 10.8% / −40% / −17% | 10.7% / −28% / −9% |
| SPY | 11.1% / −21% / −16% | 11.0% / −28% / −16% | 10.9% / −21% / −16% |
| Nikkei 225 | 4.9% / −34% / −15% | 4.7% / −38% / −15% | 5.2% / −34% / −15% |
| KOSPI | 8.6% / −37% / −14% | 9.8% / −37% / −14% | 8.7% / −37% / −14% |
| UK | 7.3% / −34% / −16% | 6.7% / −45% / −16% | 7.3% / −34% / −16% |
| France | 7.5% / −38% / −16% | 7.6% / −46% / −16% | 7.8% / −38% / −16% |
| Sweden | 9.0% / −46% / −25% | 8.3% / −55% / −25% | 8.5% / −49% / −25% |
| Europe tech | 5.3% / −32% / −18% | 6.4% / −32% / −18% | 5.3% / −32% / −18% |
| China | 5.4% / −53% / −25% | 4.7% / −62% / −28% | 4.7% / −59% / −25% |
| Brazil | 10.9% / −54% / −27% | 8.8% / −61% / −34% | 10.8% / −55% / −27% |
| India | 7.7% / −43% / −18% | 8.5% / −37% / −18% | 6.7% / −46% / −18% |
| Israel | 4.5% / −29% / −17% | 5.3% / −27% / −17% | 4.7% / −28% / −17% |
| Turkey | 0.0% / −42% / −25% | 0.8% / −45% / −25% | −0.3% / −42% / −25% |
| **Average of the 14** | **7.5%** | **7.5%** | 7.4% |
| **The plan's mix** | 11.21% | **11.29%** | 11.16% |
| The plan's mix, one account after tax | 9.2% | **9.4%** | 9.1% |
| Largest fall smaller / larger than the spec | | 2 / 10 | 2 / 5 |

Average IRR / largest fall / worst year.

- **Neither fixes fast and slow crashes.** The bears' lows range from 26% to 70% below the crash day's SMA (31% to 76%
  below the 52-week high). A 5-step ladder is spent too early in the deepest ones (China and Brazil 2008, −73% from the
  high) or leaves cash in the moderate ones, whatever it is measured from. On the crash day the high sits 5 to 24 points
  above the SMA, so changing the anchor mostly shifts every step by about the same amount.
- **From the high, 25–50 buys too early:** the same return (+0.08 on the plan's mix, +0.15 after tax) for a larger largest
  fall on 10 of 14 markets: QQQ −71% against −66% (worst year −34% against −25%), the DAX −40% against −30%.
- **From the high, 35–60 is about the spec, a little worse:** −0.15 points on the 14 markets and −0.05 on the plan's mix,
  with the same falls on most markets and a deeper one in China (−59% against −53%).
- **Keep the SMA anchor.** It ties the crash, the ladder and the bear's end to one indicator, and no anchor did better.

## Evenly spaced ladders: 4 or 5 steps from 25% to 50%

The spec's ladder (25, 35, 40, 45 and 50% below the crash day's SMA 200) against even steps over the same range: 5 steps
(25, 31.25, 37.5, 43.75 and 50%) or 4 steps (25, 33.3, 41.7 and 50%). Deposits after the last step are bought in all
three (`out/trend-bear-tests.md`, section 17). Average IRR / largest fall / worst year:

| Market | The spec | Even, 5 steps | Even, 4 steps |
|---|---|---|---|
| QQQ | 12.5% / −66% / −25% | 12.5% / −67% / −27% | 12.7% / −66% / −26% |
| DAX | 10.8% / −30% / −9% | 11.2% / −31% / −11% | 11.1% / −30% / −10% |
| SPY | 11.1% / −21% / −16% | 11.0% / −21% / −16% | 10.9% / −21% / −16% |
| Nikkei 225 | 4.9% / −34% / −15% | 4.9% / −34% / −15% | 4.8% / −34% / −15% |
| KOSPI | 8.6% / −37% / −14% | 8.6% / −37% / −14% | 8.9% / −37% / −14% |
| UK | 7.3% / −34% / −16% | 7.4% / −37% / −16% | 7.3% / −36% / −16% |
| France | 7.5% / −38% / −16% | 7.7% / −39% / −16% | 8.0% / −39% / −16% |
| Sweden | 9.0% / −46% / −25% | 8.8% / −47% / −25% | 8.6% / −48% / −25% |
| Europe tech | 5.3% / −32% / −18% | 5.3% / −32% / −18% | 5.4% / −32% / −18% |
| China | 5.4% / −53% / −25% | 5.2% / −53% / −25% | 5.3% / −53% / −25% |
| Brazil | 10.9% / −54% / −27% | 10.7% / −55% / −27% | 10.6% / −55% / −27% |
| India | 7.7% / −43% / −18% | 7.7% / −43% / −18% | 7.2% / −41% / −18% |
| Israel | 4.5% / −29% / −17% | 4.5% / −29% / −17% | 4.6% / −28% / −17% |
| Turkey | 0.0% / −42% / −25% | 0.3% / −42% / −25% | 0.1% / −42% / −25% |
| **Average of the 14** | 7.54% | 7.56% | 7.54% |
| **The plan's mix** | 11.21% | 11.29% | **11.37%** |
| The plan's mix, one account after tax | 9.21% | 9.32% | 9.30% |
| Largest fall smaller / larger than the spec | | 0 / 6 | 2 / 4 |

- **All three are the same within noise:** 7.54% to 7.56% on the 14 markets, and within 0.16 points on the plan's mix.
  The plan's mix gains most on the DAX (+0.3 to +0.4) and QQQ (+0.2 with 4 steps).
- **Even spacing puts more money in early:** its second step is at 31% or 33% instead of 35%. The falls are 1 to 3
  points deeper on 4 to 6 markets (UK, Sweden, Brazil, the DAX's worst year −10% or −11% against −9%).
- **4 steps against 5:** the same average, a little more on the plan's mix, and no clear difference in the falls.
- **None of the three is better on both return and falls,** and a difference of 0.16 points rests on a few bears.
  Ernest chose the even 5 steps as the spec on 2026-12-12, for the simpler rule and the slightly higher return.

### 5 even steps to 55%

5 even steps from 25% to 55% (25, 32.5, 40, 47.5 and 55%) against 5 even steps to 50% and the spec (section 17).
Average IRR / largest fall / worst year:

| Market | The spec | Even to 50% | Even to 55% |
|---|---|---|---|
| QQQ | 12.5% / −66% / −25% | 12.5% / −67% / −27% | 12.4% / **−64% / −22%** |
| DAX | 10.8% / −30% / **−9%** | **11.2%** / −31% / −11% | 10.7% / **−28%** / −11% |
| SPY | 11.1% / −21% / −16% | 11.0% / −21% / −16% | 11.1% / −21% / −16% |
| Nikkei 225 | 4.9% / −34% / −15% | 4.9% / −34% / −15% | **5.1%** / −34% / −15% |
| UK | 7.3% / −34% / −16% | 7.4% / −37% / −16% | **7.5% / −32%** / −16% |
| France | 7.5% / −38% / −16% | **7.7%** / −39% / −16% | 7.2% / −38% / −16% |
| Sweden | 9.0% / −46% / −25% | 8.8% / −47% / −25% | **9.3% / −43%** / −25% |
| China | **5.4%** / −53% / −25% | 5.2% / −53% / −25% | 4.9% / **−49%** / −26% |
| Brazil | **10.9%** / −54% / −27% | 10.7% / −55% / −27% | 10.6% / **−53%** / −27% |
| Turkey | 0.0% / −42% / −25% | **0.3%** / −42% / −25% | −0.5% / −42% / −25% |
| **Average of the 14** | 7.54% | **7.56%** | 7.46% |
| **The plan's mix** | 11.21% | **11.29%** | 11.15% |
| The plan's mix, one account after tax | 9.21% | **9.32%** | 9.26% |
| Largest fall smaller / larger than the spec | | 0 / 6 | **6 / 0** |

The KOSPI, European tech, India and Israel are the same in all three.

- **Going to 55% trades a little return for smaller falls.** Against even steps to 50% it loses 0.10 points on the 14
  markets and 0.14 on the plan's mix, and its largest fall is smaller on 7 markets and larger on none.
- **It has the smallest falls of all the ladders tested,** smaller than the spec's on 6 markets and larger on none:
  QQQ −64% with a worst year of −22% (the spec −66% and −25%, the two legs it replaced −64% and −21%), China −49%
  against −53%, Sweden −43% against −46%.
- **The cost against the spec is small:** −0.08 points on the 14 markets and −0.06 on the plan's mix; +0.05 after tax as
  one account.
- **Why:** the last step waits for a 55% fall, so more cash is left for the deep bears (QQQ 2000–02, China 2008) and,
  in bears that stop short of it, the deposits wait for the bear's end.

### Even steps: deposits after the 5th step bought or waiting

The spec's even ladder (25% to 50%) with deposits after the 5th step bought on arrival (the spec) or waiting for the
bear's end (section 17, *Even, 5 steps, deposits wait*). Average IRR / largest fall / worst year:

| Market | Bought (the spec) | Wait |
|---|---|---|
| QQQ | 12.5% / −67% / **−27%** | 12.5% / **−64%** / −28% |
| Nikkei 225 | **4.9%** / −34% / −15% | 4.8% / −34% / −15% |
| UK | **7.4%** / −37% / −16% | 7.3% / −37% / −16% |
| France | **7.7%** / −39% / −16% | 7.6% / −39% / −16% |
| Sweden | **8.8%** / −47% / −25% | 8.5% / **−46%** / −25% |
| China | **5.2%** / −53% / −25% | 5.0% / −53% / −25% |
| Brazil | **10.7%** / −55% / −27% | 10.1% / **−54%** / −27% |
| Turkey | **0.3%** / −42% / −25% | 0.2% / −42% / −25% |
| **Average of the 14** | **7.56%** | 7.45% |
| **The plan's mix** | 11.29% | 11.29% |
| The plan's mix, one account after tax | **9.32%** | 9.29% |

The DAX, SPY, the KOSPI, European tech, India and Israel are the same either way.

- **Buying is ahead by 0.11 points on the 14 markets,** on 7 markets and behind on none. The gain comes from the bears
  that went past the 50% step: Brazil +0.6, Sweden +0.3, China +0.2.
- **On the plan's mix they are the same** (11.29%), 0.03 points apart after tax. In the plan's 4 markets only QQQ's
  2000–02 bear and the DAX's 2002 bear went past the 50% step.
- **Waiting keeps QQQ's largest fall 3 points smaller** (−64% against −67%), and Sweden's and Brazil's 1 point, but QQQ's
  worst year is a point deeper (−28% against −27%).
- **Keep buying, the spec.** It is the same on the plan's mix and better on the markets with deep bears.

## A third leg, with 1,000 more

The spec plus a third leg: a close 20% below the one that started the second leg drops leg 2's steps still to buy, adds
1,000 of outside money that day, and after a new 5% rebound 5 steps invest all the cash. Nothing is held back for it. The
1,000 counts as money put in. No TER or spread (`out/trend-bear-tests.md`, section 9).

| Index | Line | Average IRR | After tax | Worst year | Largest fall | One account: IRR | Profit | Extra put in |
|---|---|---|---|---|---|---|---|---|
| QQQ | Trend + Bear | 12.8% | 12.3% | −21% (2000) | −64% | 11.9% | 1,079,402 | |
| QQQ | Third leg | 12.8% | 12.2% | −23% (2001) | −65% | 11.9% | 1,087,004 | 1,000 (March 2001) |
| DAX | Trend + Bear | 10.4% | 9.8% | −17% (2002) | −39% | 9.7% | 668,415 | |
| DAX | Third leg | 10.4% | 9.9% | −17% (2002) | −39% | 9.8% | 679,742 | 1,000 (March 2003) |
| Nikkei 225 | Trend + Bear | 4.6% | 4.3% | −15% (2011) | −38% | 4.8% | 185,209 | |
| Nikkei 225 | Third leg | 4.6% | 4.3% | −15% (2011) | −39% | 4.8% | 186,023 | 1,000 (October 2008) |
| SPY, KOSPI | Third leg | no third leg since 1999 (the KOSPI since 2007): the same as Trend + Bear | | | | | | 0 |

- **It asked for 1,000 three times in 27 years on 5 indexes:** QQQ on 12 March 2001, the DAX on 12 March 2003 and the
  Nikkei on 27 October 2008. For the plan's four funds (QQQ, SPY, the DAX, the KOSPI), each run as its own account, that
  is 2,000 in 27 years. In the 5-year periods: 1 of 9 on QQQ, 2 of 9 on the DAX and the Nikkei, none on SPY or the KOSPI.
- **It changes the results by 0.1 points at most.** The one account's extra profit (7,600 on QQQ, 11,300 on the DAX) is
  mostly the 1,000 itself growing for 25 years; the IRR doesn't move.
- **The timing is luck.** The DAX's third leg fell on the day of its 2003 low; QQQ's, in March 2001, came 19 months before
  its low, and its worst year and largest fall get a point worse.
- **Not worth a rule.** It fires too rarely to test and does no better than the spec. Keep the spec at two legs.

### Tighter bars: 20/15/10 and 25/10/10

As a/b/c: the crash a% below the SMA 200, the second leg b% below the crash's first close, the third c% below the close
that started the second leg. Each third leg adds 1,000 and spends all the cash.

| Index | Bars | Average IRR | After tax | Worst year | Largest fall | Periods with a third leg, extra put in | One account: IRR | Extra put in |
|---|---|---|---|---|---|---|---|---|
| QQQ | **25/20 (the spec)** | **12.8%** | **12.3%** | **−21% (2000)** | **−64%** | | **11.9%** | |
| QQQ | 25/20/20 | 12.8% | 12.2% | −23% (2001) | −65% | 1 of 9, 1,000 | 11.9% | 1,000 |
| QQQ | 20/15/10 | 12.2% | 11.7% | −33% (2001) | −72% | 4 of 9, 5,000 | 11.6% | 3,000 |
| QQQ | 25/10/10 | 12.8% | 12.2% | −30% (2001) | −68% | 4 of 9, 5,000 | 11.8% | 3,000 |
| DAX | **25/20 (the spec)** | **10.4%** | **9.8%** | **−17% (2002)** | **−39%** | | **9.7%** | |
| DAX | 25/20/20 | 10.4% | 9.9% | −17% (2002) | −39% | 2 of 9, 2,000 | 9.8% | 1,000 |
| DAX | 20/15/10 | 10.2% | 9.6% | −15% (2002) | −42% | 4 of 9, 5,000 | 9.6% | 3,000 |
| DAX | 25/10/10 | 10.3% | 9.7% | −16% (2002) | −39% | 4 of 9, 4,000 | 9.6% | 2,000 |
| SPY | **25/20 (the spec)** | **10.8%** | **10.3%** | **−16% (2022)** | **−27%** | | **9.6%** | |
| SPY | 20/15/10 | 10.5% | 10.1% | −16% (2022) | −29% | 2 of 9, 2,000 | 9.4% | 1,000 |
| SPY | 25/10/10 | 10.7% | 10.3% | −16% (2022) | −29% | 2 of 9, 2,000 | 9.5% | 1,000 |
| Nikkei 225 | **25/20 (the spec)** | **4.6%** | **4.3%** | **−15% (2011)** | **−38%** | | **4.8%** | |
| Nikkei 225 | 20/15/10 | 4.8% | 4.6% | −15% (2011) | −38% | 2 of 9, 2,000 | 5.2% | 1,000 |
| Nikkei 225 | 25/10/10 | 4.6% | 4.3% | −15% (2011) | −38% | 2 of 9, 2,000 | 4.8% | 1,000 |
| KOSPI | **25/20 (the spec)** | **8.8%** | **8.3%** | **−14% (2012)** | **−37%** | | **9.6%** | |
| KOSPI | 20/15/10 | 8.9% | 8.3% | −14% (2012) | −37% | 1 of 6, 1,000 | 9.6% | 1,000 |
| KOSPI | 25/10/10 | 8.9% | 8.3% | −14% (2012) | −37% | 1 of 6, 1,000 | 9.6% | 1,000 |

SPY and the KOSPI had no third leg at 25/20/20, so it equals the spec there.

- **Tighter bars ask for more money:** up to 3,000 in 27 years in one account (QQQ and the DAX), and a third leg in 4 of 9
  periods on QQQ and the DAX. 25/20/20 asked for 1,000 at most.
- **They spend the cash too early on QQQ.** In 2000–01 both later legs come within 3 months of the crash (third legs on
  20 December 2000 and 20 February 2001), 20 months before the October 2002 low, so
  the worst year goes from −21% to −30% or −33% and the largest fall from −64% to −68% or −72%. 20/15/10 also loses 0.6
  points of IRR.
- **Elsewhere they change little:** the DAX and SPY lose 0.1 to 0.3 points, the Nikkei and the KOSPI gain 0.1 to 0.2.
- **Keep 25/20 with two legs.** Neither tighter set beats it on QQQ, the largest weight in the plan, and both weaken its
  protection in a long bear like 2000–02.

## The end of the bear: today's SMA or the crash's

The spec ends the bear when the close is more than 3% above the SMA 200 of that day, which has fallen during the bear.
Against: more than 3% above the SMA 200 of the day the crash was detected (`out/trend-bear-tests.md`, section 10).

| Index | Bear ends 3% above | Average IRR | After tax | Worst year | Largest fall | One account: IRR |
|---|---|---|---|---|---|---|
| QQQ | **Today's SMA (the spec)** | **12.8%** | **12.3%** | **−21% (2000)** | **−64%** | **11.9%** |
| QQQ | Crash's SMA | 12.0% | 11.6% | −42% (2008) | −74% | 12.1% |
| DAX | **Today's SMA (the spec)** | **10.4%** | **9.8%** | **−17% (2002)** | **−39%** | **9.7%** |
| DAX | Crash's SMA | 10.7% | 10.2% | −26% (2002) | −46% | 10.1% |
| SPY | **Today's SMA (the spec)** | **10.8%** | **10.3%** | **−16% (2022)** | **−27%** | **9.6%** |
| SPY | Crash's SMA | 10.3% | 9.9% | −16% (2022) | −27% | 9.7% |
| Nikkei 225 | **Today's SMA (the spec)** | **4.6%** | **4.3%** | **−15% (2011)** | **−38%** | **4.8%** |
| Nikkei 225 | Crash's SMA | 5.5% | 5.5% | −42% (2008) | −63% | 6.4% |
| KOSPI | **Today's SMA (the spec)** | **8.8%** | **8.3%** | **−14% (2012)** | **−37%** | **9.6%** |
| KOSPI | Crash's SMA | 8.8% | 8.3% | −14% (2012) | −37% | 9.6% |

- **After a bubble, the crash's SMA can take a decade or more to reach.** QQQ's bear from November 2000 ends in February
  2014, 13 years later; the Nikkei's from August 1990 ends in January 2024. The DAX's from 2001 lasts 5 years.
- **A long bear is always in.** The bear never sells, so through 2008 QQQ and the Nikkei hold everything: their worst
  year and largest fall become always in's (−42%, −74% and −63%). The 2002 and 2008 crashes never set off a new bear,
  because a crash only comes from the trend state.
- **The return moves both ways:** +0.3 on the DAX and +0.9 on the Nikkei, −0.8 on QQQ and −0.5 on SPY; the KOSPI is the
  same. Where it gains, it gains by holding through the next crash.
- **Keep today's SMA.** Ending the bear on today's SMA doesn't leave the account unguarded: the trend rules take over and
  sell 3% below the SMA, so a second fall is sold, as in 2002 and 2008. The crash's SMA gives that protection up for
  years after a bubble.

## Deposits after a leg's 5 steps

The spec buys a deposit on arrival after the second leg's steps; after the first leg's, it waits for a second leg or the
bear's end. Against: bought on arrival after either leg (the half held back still waits), and waiting after either leg
until the bear's end (`out/trend-bear-tests.md`, section 11).

| Index | Spec: IRR | Bought after either leg | Wait after either leg | Largest fall (spec / either / wait) |
|---|---|---|---|---|
| QQQ | 12.8% | 12.8% | 12.7% | −64% / −64% / −62% |
| DAX | 10.4% | 10.4% | 10.3% | −39% / −39% / −38% |
| SPY | 10.8% | 10.8% | 10.7% | −27% / −27% / −27% |
| Nikkei 225 | 4.6% | 4.3% | 4.5% | −38% / −41% / −38% |
| KOSPI | 8.8% | 8.8% | 8.8% | −37% / −37% / −37% |

- **It barely matters:** the three rules are within 0.1 points on four indexes, and the one account from 1999 moves by
  less than 1% of its profit. Deposits of 500 a month for the few months between a leg's last step and the next event
  are small against the account.
- **Buying after either leg** loses only on the Nikkei (−0.3 points, the worst year −17% in 2008), where the deposits
  bought between leg 1's steps and the October 2008 second leg fell further.
- **Waiting after either leg** costs 0.1 points almost everywhere for a 1–2 point smaller fall on QQQ and the DAX.
- **Keep the spec,** or simplify it to "deposits after a leg's last step are bought on arrival": the results allow
  either.

## Variants: a broken rebound pauses the steps

A close below the crash low pauses the steps, with the count kept, until a new 5% rebound from the new low. *Pause*: that
rebound buys the next step at once and restarts the 10 days. *Pause, 10 days apart*: the step also waits until 10 trading
days after the last one (`out/trend-bear-tests.md`, section 4).

| Index | Line | Average IRR | After tax | Profit | After tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|---|
| DAX | Trend + Bear | 10.4% | 9.8% | 92,507 | 86,929 | −17% (2002) | −39% |
| DAX | Pause | 10.5% | 9.9% | 93,884 | 88,233 | −16% (2002) | −39% |
| DAX | Pause, 10 days apart | 10.3% | 9.8% | 91,959 | 86,403 | −17% (2002) | −39% |
| QQQ | Trend + Bear | 12.8% | 12.3% | 119,858 | 115,420 | −21% (2000) | −64% |
| QQQ | Pause | 12.7% | 12.1% | 118,599 | 114,208 | −22% (2000) | −64% |
| QQQ | Pause, 10 days apart | 12.7% | 12.2% | 118,933 | 114,511 | −23% (2001) | −65% |

- **Neither changes much,** on any of the four indexes: within 0.2 points either way.
- **Pause buys faster in a choppy crash, not slower.** Each new 5% rebound buys a step at once: with one leg in October
  2008 QQQ broke its low after step 1 and rebounded within days, so step 2 came 3 days after step 1.
- **Keep the spec's rule.** Steps every 10 days whatever the price are the simplest and do as well.

## Tax

- **It costs 0.3 to 0.6 points of IRR** over 5 years and 1.3 to 1.5 points over 27 years. Each trend sale realizes the
  gains, while always in defers its tax until sold.
- **Selling at the end** would cost always in 20% of its gains at once, which the "held" comparison leaves out. On the
  DAX over 27 years, always in's 427,258 of profit would be about 342,000 after that tax.

## Limits of the tests

- **One index carries the case:** the DAX, over 27 years and three big crashes (2000–03, 2008, 2020). 4 of 9 periods
  ahead is little evidence, and the periods overlap. On four markets it was not tuned on, the return edge is gone (see
  *Out of sample*).
- **Costs are the ETFs' TER and an estimated spread** (see *With the costs of eToro's ETFs*); the other sections use 0.15%
  a trade on QQQ and SPY and 0 on the DAX, the Nikkei and the KOSPI.
- **Trades at the signal day's close.** A real order fills later; the test with trades a day late changes little.
- **Euros and dollars aren't converted:** QQQ in dollars, as a euro investor would earn it, also carries the exchange
  rate.
- **The ladder's levels rest on few bears:** 1 to 5 a market. About ten ladders were tested, all within about 0.2 points
  on return, and the even ladder was chosen after the out-of-sample funds had been seen (see *Evenly spaced ladders*).

## Ideas to test next

1. **The plan as one account:** 40% QQQ, 20% SPY, 25% the DAX and 15% the KOSPI, with the eToro costs.
2. **CNDX.L** (eToro's Nasdaq 100 fund, in the spec) on its own prices, against QQQ's.
