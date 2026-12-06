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
- **The app shows what the settings will use:** "about X a year, up to Y in a crash month", from the runs. A typical year
  should use less than the deposits (6,000 a year at 500), or the pool shrinks. Crash months are far above it (8,741 of
  comebacks alone in October 2008 in the run without a comeback cap).

## Results so far

All in `research/out/`, 4 periods of 8 years (2007–14, 2011–18, 2015–22, 2019–26), 3,000 + 500 a month.

| Run | Profit | New money | Account IRR | Above SPY, same deposits | Worst full year |
|---|---|---|---|---|---|
| Bear 4 units, comeback 50% (`combined-3000-500-bear400-index10-100-spy-topup`) | 190,117 | 6,130 | 12.6–18.6% | +1.9 to +3.5 points | −46.6% (2008) |
| Bear 5 units, comeback 70% (`…-comeback70-bear500-…`) | 196,723 | 11,435 | 12.6–18.0% | +1.8 to +3.2 | −45.9% |
| Dip 40% as well (`…-comeback70-dip40-bear500-…`) | 196,723 | 11,561 | 12.5–18.2% | +1.7 to +3.1 | −48.4% |

The plan's own setting (dip 50%, comeback 60%, bear 5 units) is not run yet.

## Still to test

1. **The plan's setting,** with the same-day priority (the runs order same-day buys at random) and waiting signals (the runs
   drop a buy they can't pay).
2. **The cash buffer** with eToro's costs (spread, any fee on SPY) against all in SPY.
3. **The pace figures** for the app: money used per year, typical and in crashes, and the new money a bear market asks.
4. **The unit ratio:** whether 1/5 of the deposit is the best default.

## For the rewrite

- Today each strategy has its own budget and monthly limit; the pool, the units and the new money for the bear go across
  strategies.
- Simulation and manual (`live`) never share a pool: their results are never mixed.
- Results show per strategy and for the whole account, against SPY and with the bad years.
