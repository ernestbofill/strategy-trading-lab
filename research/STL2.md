# STL2: one budget for three strategies

Ernest's plan for a rewrite of STL (2026-12-06), from the research in `research/out/conclusions.md` (the sections from
*The dip, the comeback and the bear on one budget* on). A plan, not a spec: it holds what is decided and what is still to
test. Not in `ROADMAP.md` or `TODO.md` on purpose.

## Budget

- **One shared pool** for the three strategies: the dip, the comeback and the bear. They compete for it.
- **Start:** about 30 units (3,000). **Monthly deposit:** 5 units (500).
- **The user adds money for the bear.** A bear buy the pool can't pay is paid with a new deposit. The start is kept low on
  purpose: the user has other savings for these deposits.
- **The most the bear can ask:** 3 indexes (SPY, the Nasdaq, the DAX) × 25 units = 75 units (7,500) in one bear market,
  when all three fall together. A later bear market on the same index asks again.

## The unit

- **1 unit = 1/5 of the monthly deposit** by default (100 at 500 a month). The ratio is a setting, until a better one is found.
- Trade sizes are in units, so the pace scales with the deposit.

## Strategies

| Strategy | Buys | Size | Most of the pool (at cost) | Sells |
|---|---|---|---|---|
| Dip | 3 trades a stock | 1 unit a trade | 50% | 28 months after the stock leaves the 27-month list, unless back on it first |
| Comeback | 1 trade a stock | 4 units | 60% | As the dip |
| Bear | 5 trades a bear market, per index | 5 units a trade (25 a cycle) | No cap; asks for new money | At the next open after the close reaches the drop's old high |

- **The caps count positions at cost** against the money put in so far (the start plus the deposits). They add up to more
  than 100% on purpose: the strategies compete.
- **Same-day signals:** the bear first, then the comeback, then the dip.
- **A signal that finds no money waits:** it buys when the pool allows, as long as the signal is still valid.
- **A sale's money goes back to the pool.**
- The caps and sizes are defaults, not optimal values; the tests show the caps change profit little and mostly decide how
  concentrated the account gets.

## Idle money

- **Most of it in an index fund (SPY).** It earns more than cash (11.3% a year in the runs) but carries the index's risk.
- **Some of it in cash** (3% a year at eToro), to avoid selling and buying SPY for every trade and deposit. Each round trip
  costs a spread and may be a taxable sale. **To test:** the cash buffer's size (about two months of trades, 1,000 to 1,500)
  with eToro's real costs; deposits land in cash, cash above the buffer goes to SPY, SPY is sold only when the cash runs out.
- Tested and dropped: a 10% cash reserve for the bear (−12,873 of profit, the worst year at most 2.5 points better) and the
  Index trend rules on the idle money (about −1,200 a period, the worst year 1.8 to 6 points better).

## Risk: what the app must show

- **The bad years, next to SPY.** The risk is in the stocks, not in the idle money: in the 2007–14 runs the account's worst
  year was −46.6% (SPY −34.3%) and its largest fall −61% (SPY −53%). Cash or Index trend change that by a few points at
  most; the caps are the lever.
- **What a bear market may ask:** up to 75 units of new money, most of it within two months of the crash.

## Pacing

- **Buy while there is budget.** The trade sizes and the monthly deposit are the pace.
- **The app shows what the settings will use**, from the runs. At the plan's setting, money spent on buys (sale money
  reused included) in the 28 full years of the 4 periods: **about 4,500 a year** (median; 1,900 to 11,600 in 8 years of 10),
  **up to 19,500 in a crash year** (2020) **and 10,500 in a crash month** (March 2020); 4,300 in August 2011, 3,400 in October
  2008. A typical year uses less than the deposits (6,000 a year at 500), so the idle money in SPY grows.

## Results so far

All in `research/out/`, 4 periods of 8 years (2007–14, 2011–18, 2015–22, 2019–26), 3,000 + 500 a month.

| Run | Profit | New money | Account IRR | Above SPY, same deposits | Worst full year |
|---|---|---|---|---|---|
| Bear 4 units, comeback 50% (`combined-3000-500-bear400-index10-100-spy-topup`) | 190,117 | 6,130 | 12.6–18.6% | +1.9 to +3.5 points | −46.6% (2008) |
| Bear 5 units, comeback 70% (`…-comeback70-bear500-…`) | 196,723 | 11,435 | 12.6–18.0% | +1.8 to +3.2 | −45.9% |
| Dip 40% as well (`…-comeback70-dip40-bear500-…`) | 196,723 | 11,561 | 12.5–18.2% | +1.7 to +3.1 | −48.4% |
| **The plan:** dip 50%, comeback 60%, bear 5 units, bear first (`…-comeback60-bear500-…-priority`) | 194,463 | 9,625 | 12.6–18.1% | +1.7 to +3.1 | — |
| **The plan, with waiting buys** (`…-priority-wait10-5`) | 193,969 | 9,809 | 12.9–18.1% | +1.4 to +3.0 | −45.1% |

Against the leaders list (`out/combined-leaders.md`, `out/leaders-bear.md`): the same deposits bought equally in the 45
leaders and refreshed every 27 months made 207,222 against the plan's 194,463, with milder worst years in 3 of 4 periods.
With the bear paid by selling the list (3,000 + 500, no new money), the bear adds +93 over the 4 periods.
With the bear paid by new money (32,500 over the 4 periods), the same money put straight into the list on the same days
ends 852 higher: on a list, the bear's value is the signal to invest more at the lows.
Used as that signal (`out/leaders-bear-signals.md`), each bear buy an extra 500 into the list: the extra money earns about
19% a year with SPY, the Nasdaq or all 3 as the signal, against 13% to 20% on the regular deposits. SPY asks 7,500 over the
4 periods, the Nasdaq 12,500, all 3 32,500.

On the list as the account (`out/list-sell.md`): selling a stock that left the list beats never selling in 33 of 36 runs;
how long to wait (12 to 28 months) and how often to draw the list (9 to 27 months) show no clear best. Drawing it every 12
months and selling a stock off two draws in a row made 211,473, about 10,000 above the 27 / 28 months used so far.
**Chosen (2026-12-06):** that rule, with 500 extra on each Nasdaq bear buy. On 6-year periods with 2 years overlap
(`out/list-sell-6y.md`) it beats SPY in all 5 periods (14.8% against 10.9% a year on average) and never selling in 3 of 5;
its worst years are 2008 (−40.9%, SPY −34.3%) and 2022 (−21.9%, SPY −18.6%).
**With eToro's costs** ($1 a buy or sale, 0.05% spread; `out/list-sell-6y-min200-fee1.md`): trades of at least 200 (a 500
deposit buys 2 stocks), each deposit to the next stocks of the list in turn. 124,486 of profit against 124,513 with the 0.2%
used before; about 50 to 60 trades and 50 to 70 of costs a year.
**Sectors** (`out/list-sell-6y-min200-fee1-no-*.md`): without the 5 semiconductor seats the list makes 10,000 less (13.9%
against 14.7% a year) and still beats SPY in every period; without all 4 tech groups only 11.6% against SPY's 10.9%.
Without the 10 momentum seats it makes 12,500 more (tested below).
**As one account 2005–2026** (`out/list-edge.md`): 16.3% a year against SPY's 10.5%, ahead in 18 of 22 years, beta 1.18,
alpha +3.9% a year, costs 0.08 points. Much of it is the tech groups chosen in 2026 with hindsight; the early years are
flattered by delisted members missing from the draw.
**With Spanish tax** on the stocks sold (`out/list-edge.md`): 112,239 paid over 22 years, 0.9 points of IRR (17.3% against
SPY's 12.6% held); after selling everything and all tax, 15.9% against 10.8%. The edge falls from 5.6 to 4.7–5.1 points.
**Without the momentum seats** (`out/list-edge-no-momentum*.md`): 19.0% against 18.2%, worst year −38% against −41%, but
the list is then only the groups chosen in 2026 with hindsight. **Without the Nasdaq extra buys**: the same edge to 0.1
point; the extra 500s earn what any deposit earns, so the signal is optional.
**Against QQQ, deposits only** (3,000 + 500 a month, no extra buys; `out/list-edge-no-bear-vs-qqq.md`): 18.1% against
16.6% a year, ahead in 13 of 22 years, t = 1.17; 19.0% without momentum. Most of the edge over SPY is owning what QQQ owns.
**A cheap trailing P/E list** (`out/pe-list.md`, 2011–2026): the 10 cheapest leaders made 10.5% a year against SPY's
14.0% and the 45's 19.9%; the 10 dearest 20.1%. No case for P/E seats from this test.

Profit above the same deposits in SPY, the 4 periods added: 43,801 (bear 4 units), 42,229 (the plan), 41,470 (the plan with
waiting buys). The plan's worst years (2008, 2011, 2018, 2022): −45.1, −10.7, −8.8, −21.3%; SPY −34.3, −0.1, −5.1, −19.0%.

- **The plan pays:** 739 dips (86%), 220 comebacks (71%), every bear buy; 749 and 219 with waiting buys.
- **The bear first saves new money:** 9,625 against 11,435 in random order (bear 5 units, comeback 70%), as the bear takes
  the free money before the others on a crash day; the dip and the comeback then wait or miss more.
- **Waiting buys change little:** 41 buys are paid after waiting (36 dips, 5 comebacks), mostly in late 2008, and they take
  the money of later signals. The runs approximate the window (10 trading days, within 5% of the price); the rules' own
  windows aren't in the runs.

## Still to test

1. ~~The plan's setting~~ and ~~the pace figures~~: done above (2026-12-06).
2. **The cash buffer** with eToro's costs (spread, any fee on SPY) against all in SPY.
3. **The unit ratio:** whether 1/5 of the deposit is the best default.

## For the rewrite

- Today each strategy has its own budget and monthly limit; the pool, the units and the new money for the bear go across
  strategies.
- Simulation and manual (`live`) never share a pool: their results are never mixed.
- Results show per strategy and for the whole account, against SPY and with the bad years.
