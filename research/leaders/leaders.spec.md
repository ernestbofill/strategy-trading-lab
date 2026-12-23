# Leaders spec

Buys strong 12-month winners on a pullback from their 52-week high, betting their momentum continues. No fixed budget: each signal is funded when it fires.

Status: **research only** (Ernest, 2026-12-13). The edge is too small to use: on the best pool (`QQQ ∩ SPY`) +6.5 points a year over `QQQ` before tax, +0.7 after 20% tax, at beta 1.4 and −52.8% in 2022 (`QQQ` −32.9%). Not planned as a template or a strategy. Rules settled 2026-12-12; pool set to `QQQ ∩ SPY` on 2026-12-13.

## Parameters

Values are defaults.
Days are trading days.
A signal is read on a day's adjusted close and its trade is made at the next trading day's adjusted open.

- `reference_index`: `SPY` The index used for relative strength and the market uptrend filter (changed from `QQQ` on 2026-12-20; earlier v1 tests in `leaders-review.md` and `qc-leaders.md` used `QQQ`)
- `gain_days`: 252 days (12 months) The period for the stock's and index's return
- `min_gain_pct`: 70% The stock's 12-month return, at least (keeps bear-market defensive stocks out when the index is negative)
- `min_rs_pct`: 70% How far ahead of the reference index's 12-month return the stock must be (`stock_12m − index_12m >= 70%`)
- `high_days`: 252 days The period of the 52-week high of closes
- `pullback_min_pct`: 15% How far below the 52-week high the close must be, at least
- `pullback_max_pct`: 25% How far below the 52-week high the close may be, at most (safety rail against gap-downs into broken trends; `>= 25%` drops off sharply)
- `index_sma_days`: 200 days Reference index SMA floor for new buys (`SPY >= SMA 200`; added 2026-12-20)
- `sell_rule`: **open** (2026-12-22) Either **leaves the list** (`QQQ ∩ SPY`, annual check) or **naive 12 months** (`252` trading days). Replaces v1's `sell_rs_pct = -25%`.
- `max_open_per_stock`: **open** (2026-12-22) Either **1 open lot per ticker** (`1/stock`) or **no per-ticker cap** (governed only by `repeat_cooldown_days`)
- `repeat_cooldown_days`: 252 days (1 year) Minimum trading days after a buy on a stock before it can buy again
- `per_trade`: 200 The amount of each trade

## Stocks

**Candidate pool:** **`QQQ ∩ SPY`**, the Nasdaq-100 stocks that are also in the S&P 500 (65–87 stocks, refreshed each January; no personal stock-picking bias). The reference index is `SPY` (changed from `QQQ` on 2026-12-20). Best of the three official pools in QuantConnect (`research/out/qc-leaders.md`, run with `QQQ` as reference): +6.5 points a year held over `QQQ` vs +3.7 on all `QQQ` holdings and +0.6 on `SPY` holdings vs `SPY`; median trade +28.8% vs +5.7%; +4.2 without `NVDA` vs +1.9.

Because historical Nasdaq-100 constituent dates are not in the repo yet, tests so far use **all eligible S&P 500 members listed on the Nasdaq** (62–142 stocks a period) as a proxy. It is close to `QQQ ∩ SPY` (plus Nasdaq-listed banks, which the Nasdaq-100 leaves out). It is free of index-membership bias (point-in-time S&P 500), not of survivorship bias: Yahoo has no prices for 33–35% of the 2007–08 members (delistings, bankruptcies). It also differs from the real `QQQ`, which has no profitability rule and holds non-S&P 500 growth stocks and foreign ADRs. `research/leaders/qc_leaders.py` runs the rules on the official `QQQ`, `QQQ ∩ SPY` and `SPY` holdings in QuantConnect, with delisted stocks (`research/out/qc-leaders.md`; all three runs done).

Earlier pool tests (Yahoo proxy), why a whole index rather than a short list:
- **Curated 20-stock lists** (200 draws from the Nasdaq S&P 500 pool, 6-year periods, no sells, vs `QQQ` same days):
  - Whole pool (~90 stocks): 21.4 buys/period, **+18.1% IRR** (+6.3 pts vs `QQQ`, +4.0 pts vs pool at start).
  - `+10%` picker bias (hindsight filter, as in the Comeback v1 study): 5.8 buys/period, **+25.5% IRR** (+14.2 pts vs `QQQ`, 81% of lists ahead).
  - Random 20-stock list (0% bias): 4.7 buys/period, **+14.1% IRR** (+4.0 pts vs `QQQ`, only 53% ahead; +0.3 pts vs list at start).
  - `−10%` worse picker: 3.9 buys/period, **+4.1% IRR** (**−5.3 pts** vs `QQQ`, only 23% ahead; −6.5 pts vs list at start).
  Because the strategy relies on catching a few power-law winners, shrinking the list to 20 stocks hurts even a neutral picker (−4 points) and punishes a bad list severely.
- **Non-Nasdaq S&P 500** (out of sample, 212–325 stocks a period, against `SPY`): the same pullback curve (`15%–20%` peak, cliff past `25%–30%`) and `+70%` peak hold on 6-year periods (+2.2 pts/yr, 4 of 5 ahead), while a 20-year hold without selling trails `SPY` (−1.9 pts/yr).
- **European tech** (`EXV3` STOXX Europe 600 Technology + 12 fallen EU tech names, and `TecDAX`): pools are too shallow (~30–45 stocks) and top-heavy (`ASML` + `SAP` = 43% of `EXV3`, and neither triggers `+70%` often). Comparing against the same pool bought on the same days (cancelling survivorship bias), `RS +70%` with `15–25%` dip trails the pool (−1.6 pts on `EXV3` + fallen, −1.2 pts on `TecDAX`) because `+70%` in Europe mostly selects mid-cap boom-bust cyclicals. The `>= 30%` pullback cliff still holds everywhere (−13.5 to −20.5 pts vs pool).

## Budget

None. Each signal asks for `per_trade`; the tests fund every one. Sale proceeds are not recycled into a shared budget in the rule tests.

## Test settings

These are not rules of the strategy, only of the tests.

- Three windows, to check stability across regimes:
  - Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26 to December 2026), matching the Comeback v1 study.
  - Five 6-year periods with 2-year overlap (2005–10, 2009–14, 2013–18, 2017–22, 2021–26).
  - One continuous 20-year run (2007–2026), pool refreshed each 1 January.
- Costs: 0.1% fee and 0.1% spread (0.2% total) on each buy and each sell. No tax in the rule tests.
- Prices: Yahoo's closes and opens adjusted for splits and dividends, in dollars.
- IRR: money-weighted on the money put in, a year; idle cash is left out. For 20-year runs with short/medium holds (where XIRR discounts later years heavily), we also track undiscounted compound IRR/yr across all trades and equal-weight buy-year IRR.
- Compared with: `QQQ` (`SPY` out of sample) bought and sold with the same `per_trade` on the exact same trade days (*same days*).

## Strategy

### Buy

A stock gives a buy signal on a close that meets all three rules:

1. **Strong leader:** 12-month return is at least `min_gain_pct` **and** at least `min_rs_pct` above the reference index's 12-month return:
   `stock_12m >= 70% + max(0, index_12m)`
2. **Pullback:** the close is between `pullback_min_pct` and `pullback_max_pct` below its `high_days` high (`15%–25%` below the 52-week high).
3. **Market uptrend (added 2026-12-20):** the reference index close is at or above its `index_sma_days` simple moving average (`SPY >= SMA 200`). Previously dropped as redundant under the short-hold `RS < −25%` sell rule; paired with `Leaves index` it removes bear-market entries and lifts after-tax edge and median trade return.

The signal is bought at the next trading day's open, `per_trade`, as one trade.

Tested and dropped (`research/out/leaders-study.md`, `research/out/leaders-exits-rs.md`):
- **Raw gain without relative strength (`+60%`, `5–15%` dip):** flooded 2021 after the 2020 crash and trailed `QQQ` on 6-year periods (−0.9 points a year, 1 of 5 ahead). Relative strength cuts the 2021 flood in half and lifts 6-year edge to +6.4 points a year.
- **Stock SMA floor (`close > SMA 120`, `SMA 50`, `SMA 200`) and up-day filter:** redundant or slightly negative; a stock up ≥70% over 12 months within 15–25% of its 52-week high is almost always above its SMA 120 already.
- **No pullback (`>= 0%`) or deeper pullback (`>= 25%`, `>= 30%`):** buying near highs loses half the edge (+2.1 vs +6.4 points on 6-year periods); waiting past 25%–30% buys broken trends (−5.7 points on 4-year periods, −7.9 on 6-year periods).

### Repeats

**Open decision (2026-12-22): whether to cap at 1 open lot per ticker (`1/stock`) or allow overlapping lots.**

- **With `1/stock` (`max_open_per_stock = 1`):** a ticker can only be bought again after its open lot is sold (and at least `repeat_cooldown_days = 252` trading days after the previous buy). In QuantConnect with `Leaves QQQ ∩ SPY`, this caps open lots at 26 (36 buys vs 59, peak 41% cost share with Trend, 17.1% sold, −35.6% max DD, $0 extra deposits).
- **Without a per-ticker cap (`repeat_cooldown_days = 252` only):** a ticker can buy again every 252 trading days even while an earlier lot is still open. In QuantConnect with `Leaves QQQ ∩ SPY`, this reaches 59 buys / max 48 open lots (peak 89% cost share with Trend, 19.5% sold, −41.5% max DD). With `Naive 12m`, both options behave identically because each lot is sold at 252 trading days.

Earlier v1 tests with `RS 12m < −25%` (2007–2026, Yahoo proxy):
- **Rebuy after 1 year (overlapping allowed):** 84 buys (9 overlapping), +28.8%/yr vs +15.5% `QQQ`, +$9,672 profit, 6.1 avg open positions (max 17 stocks), +6.2 pts on 6y periods (4/5). The 9 overlapping lots add +$2,102 on $1,800 put in (`NVDA` ×3, `AMZN`, `BKNG`, `AMD`, `FANG` vs `PLTR`, `VIAV`) and keep equal-weight buy-year IRR at +21.9%.
- **Rebuy only after sell (`>= 1y`):** 75 buys, +28.1%/yr vs +15.0% `QQQ`, +$7,569 profit, 5.0 avg open positions (max 17 stocks), +5.2 pts on 6y periods (4/5), +3.1 pts OOS, buy-year IRR drops to +11.8%.
- **No rebuys (1 buy/stock):** 48 buys, +20.4%/yr vs +14.3% `QQQ`, +$3,120 profit.
- Tested (no sells): requiring a new +70% price leg above the last buy price gives nearly identical results to the 1-year cooldown (+4.3 vs +4.2 at `>= 10%`), so the simpler 1-year cooldown is the default.

### Sell

**Open decision (2026-12-22): sell condition is open between `Leaves the list` and `Naive 12 months`.** Every sell executes at the next trading day's open.

1. **Leaves the list (`QQQ ∩ SPY`):** hold each lot until the stock drops out of the candidate pool (annual check; delistings close at the delisting price). Tax-deferred compounder: in QuantConnect (`2010–2026`, Spanish tax), standalone +22.4% sold (+9.4 vs `SPY`, +7.2 ex-`NVDA`; +21.5% / +8.5 with `1/stock`), and with STL2 Trend (`1/stock`, 3% 300–5k) **17.1% sold (+4.4 vs `SPY`, +2.4 ex-`NVDA`)**, −35.6% max DD, $12.3k interim tax (lower than Trend alone).
2. **Naive 12 months (`252` trading days):** sell each lot at the next open once held for 252 trading days. High-velocity, low-drawdown cash-reuse satellite: in QuantConnect (`2010–2026`), standalone +38.8% held IRR (+23.1 vs `SPY`, +19.6% alpha, 0 delisted, avg 3.2 / max 13 open lots), and with STL2 Trend (3–5%, 300–5k) **13.3%–13.5% sold (+0.6 to +0.9 vs `SPY`)**, −26.8% to −27.9% max DD, $0 extra deposits, at the cost of realizing gains annually ($21.8k–$24.0k interim tax).

Earlier v1 sell rule (`RS 12m < −25%`, superseded after tax review — +0.7 to +0.9 pts/yr after tax in QuantConnect):
- **2007–2026 Yahoo proxy (84 buys, before tax):** 1.5y avg hold, **+28.8%/yr** undiscounted IRR vs +15.5% `QQQ` (+20.0% vs +16.0% XIRR), **+$9,672** profit vs +$4,430 `QQQ`, avg **6.1** open positions (median 5, max 19 lots / 17 stocks, 2.9% of days empty).
- **Six-year overlapping periods:** +19.9% vs +13.7% `QQQ` (+6.2 pts, 4 of 5 ahead); out of sample on non-Nasdaq S&P 500 vs `SPY`: +2.4 pts (4 of 5 ahead).

Other exits tested and dropped (2007–2026 Yahoo proxy and 2010–2026 QuantConnect v2):
- **Naive 18 / 24 months:** sits through the Year 2 momentum hangover and caps winners; dominated by `RS 12m < −25%` (24m: +21.6% vs +12.0%, +$6,622, avg 7.0 / max 26 positions).
- **`Close < SMA 200` (`0%` or `3%` buffer) and `2y + Close < SMA 200`:** too sparse standalone (avg 2.1 open at −3%, empty 30.6% of days) and negative after tax vs `QQQ` (−0.1 to −0.5 pts/yr at 2y).
- **Hard entry stops (−15% to −25%):** trigger on 56–63% of buys, whipsaw 10 of top 15 winners, and tax-loss offsets recover only +0.1 to +0.2 pts/yr.
- **`Leaves OR 2y + underwater (< buy)`:** dominated on every metric in QuantConnect by `1/stock + Leaves QQQ ∩ SPY` (+8.1 vs +8.5 pts/yr, avg 14.9 vs 12.1 open lots, −49.8% vs −48.2% max DD).
- **Other `RS 12m` thresholds (`0%`, `−15%`, `−35%`, `−50%`):** `0%` (~0.7y hold) is dominated by `Naive 12m`; `−15%` and `−35%` shake out winners early; `−50%` (+4.8 pts/yr after tax in QC, $1,482 interim tax) is dominated by `Leaves QQQ ∩ SPY` (+9.4 pts/yr, $218 interim tax).

## Results so far

Default rules (`RS +70%`, `15%–25%` below 52-week high, sell `RS 12m < −25%`, `repeat >= 1y`), Nasdaq-listed S&P 500, no tax:

| Test window | Buys (per yr) | Leaders IRR | QQQ same days | Edge (pts/yr) | Periods ahead |
|---|---:|---:|---:|---:|---:|
| Five 6-year periods (2005–26, with sell) | 107 (3.6/yr) | +19.9% | +13.7% | +6.2 | 4 of 5 |
| One 20-year run (2007–26, with sell, XIRR) | 84 (4.2/yr) | +20.0% | +16.0% | +4.0 | — |
| One 20-year run (2007–26, with sell, undiscounted/yr) | 84 (4.2/yr) | +28.8% | +15.5% | +13.4 | — |
| Buy-rule baseline: five 6-year periods (no sell) | 107 (3.6/yr) | +18.1% | +11.8% | +6.3 | 4 of 5 |
| Buy-rule baseline: 20-year run (no sell, XIRR) | 84 (4.2/yr) | +20.9% | +17.4% | +3.5 | — |

## Review (2026-12-13)

Checks raised by outside feedback, in `research/leaders/leaders_review.py` (`research/out/leaders-review.md`). Same engine as `research/out/leaders-vs-comeback.md`; with prices through 2026-12-11 the default rules make 77 buys on the Nasdaq pool (84 in the tables above, from an earlier price download).

- **Literature.** The buy rule is a threshold form of 12-month momentum (Jegadeesh & Titman 1993; Asness 1994; Novy-Marx 2012) bought on a short-term dip (Jegadeesh 1990). The pullback cliff past 25%–30% matches George & Hwang (2004): nearness to the 52-week high carries momentum. The Year 2 hangover of 18–24 month holds matches Jegadeesh & Titman (2001). Watching the whole pool rather than 20 stocks follows Bessembinder (2018): a few stocks make most of the gains.
- **Risk.** Worst year **−47.4% (2008)**, against −38.8% for the same lots in `QQQ` (all lots bought in 2007; no buys in 2008). Max drawdown of the open book **−60.8%** vs −53.4%. Beta **1.34** to `QQQ`, volatility 37% vs 23%. The edge is not only beta on Nasdaq: alpha **+5.7%** a year after beta. Out of sample it is not: alpha −5.3% on the non-Nasdaq S&P 500.
- **Slow sell.** A lot sold by `RS 12m < −25%` is a median **27%** below its peak when sold (worst −64%: `AMD` 2018, +477% at peak, sold at +109%). Lots up 50% or more at their peak: median peak +173%, median gain at sale +77%. Faster sells cut the big winners (`leaders-exits-rs.md`).
- **Tax (20% on realized gains).** The 20-year edge goes: **+17.5% vs +17.5%** `QQQ` with sale proceeds rotated into `QQQ` (+0.6 before tax), +16.1% vs +16.0% with both sold and taxed at the end. Every other pool trails its index after tax (−0.3 to −0.7).
- **Threshold.** `+70%` is the best of `+50%`…`+80%` on Nasdaq 6-year periods (+6.3, 4 of 5 ahead; `+50%` and `+60%` are 2 of 5), and the held-IRR edge is positive at every threshold (+2.7 to +4.6). Out of sample every threshold trails `SPY` on the 20-year held IRR (−0.9 to −2.1) while leading on 6-year periods (−1.1 to +2.7, 4 of 5).
- **Concentration.** Without `NVDA` the 20-year edge falls from +4.0 to +2.7 (+3.7 on 6-year periods) and goes negative without the 3 best trades (−1.9). Rebuying only after a sale keeps it (+4.2, 4 of 5) with fewer open lots (4.9 vs 6.0).
- **Pool.** The full S&P 500 against `SPY` makes 205 buys (+0.9 held, +4.7 on 6-year periods, 4 of 5), but after tax it trails `SPY` (−0.3), and its 118 non-Nasdaq buys trail `SPY` over 20 years (−0.9 held, alpha −5.3%): `+70%` outside tech mostly finds cyclicals, as in Europe. Unlike `Comeback`, a wider pool doesn't help `Leaders`.

- **Official `QQQ` holdings (QuantConnect, delisted stocks included, 2010 to 2026-09-15):** 89 buys, **+22.1% vs +18.4%** held (+3.7, close to the proxy's +4.0), none delisted while held. After tax **+19.2% vs +19.2%**. Beta 1.38, alpha +2.2% a year, max drawdown −60.6% vs −35.3% (2022: −56.0% vs −32.8%). The edge rises with the threshold (+2.7, +2.0, +3.7, +4.0 for +50% to +80%). `NVDA` makes 45% of the profit; without it +1.9.
- **Official `QQQ ∩ SPY` holdings (QuantConnect):** 51 buys, **+25.4% vs +18.8%** held (+6.5), median trade +28.8% (+5.7% on `QQQ`). After tax **+19.9% vs +19.2%** (+0.7). Beta 1.40, alpha +5.1%, worst year 2022 at −52.8% vs −32.9%. Without `NVDA` +4.2. As for `Comeback`, the S&P 500 filter on the Nasdaq-100 is the better pool.
- **Official `SPY` holdings (QuantConnect, vs `SPY`):** 243 buys, +14.0% vs +13.5% held (+0.6), median trade +0.1%, after tax −0.4, alpha −1.2%. Unlike `Comeback`, the S&P 500 is the worst pool for `Leaders`: 12-month leadership works among large profitable tech and growth stocks, not in every sector.

Decided (Ernest, 2026-12-13): pool `QQQ ∩ SPY`; `Leaders` stays research only, the after-tax edge being too small for its risk.

## Leaders v2 test: tax- & risk-fix (2026-12-18)

Follow-up study in `research/leaders/leaders_v2.py` (`research/out/leaders-v2.md`, committed offline Yahoo dataset through 2026-12-17, Spanish 4-year FIFO tax-loss carryforward). Status remains **research only** pending QuantConnect verification (`research/leaders/qc_leaders_v2.py`).

- **Hard entry stops (−15% / −20%) fail.** They trigger on 56–63% of buys, stopping out 10 of the top 15 eventual multi-baggers (`MU`, `AMZN`, `AAPL`, `AMD`, `NFLX`, `STX`, `WDC`, `BKNG`). Spanish 4-year tax-loss offsets recover only +0.1 to +0.2 pts/yr (most losses expire unused when paired with slow winner exits), while whipsaws cut compounding by 2.5–3.5 pts/yr (`Stop −15%/−20% + RS < −50%`: +0.0 to +0.2 pts/yr after tax, −47% to −51% in 2022).
- **`QQQ >= SMA 200` alone does not fix 2022** (−46.8% vs −41.8% on v1): the 2022 drawdown came from 2020–21 entries made while `QQQ > SMA 200`, while pausing in 2022 blocked Energy entries that cushioned the drop. Hard lot caps without replacement create start-date path dependence; sector caps barely change 2022 (−48% to −55%).
- **`2y + Close < SMA 200`** cuts 2022 to −19.5% to −27.1% (beating `QQQ` −32.9%), but trails `QQQ` after tax (−0.1 to −0.5 pts/yr).
- **What fixes tax drag (pure uncapped sell rules, no entry stop):** on the Nasdaq ex-Financials proxy (closest to `QQQ ∩ SPY`), holding until leaving the index (`Leaves S&P 500` locally; `Leaves QQQ ∩ SPY` in QuantConnect) lifts after-tax edge to **+3.1 pts/yr** (2010–26, +2.1 ex-`NVDA`) and **+3.9 pts/yr** (2007–26, +3.2 ex-`NVDA`), with 81–82% win rate, 54% beat-`QQQ` rate, +108–109% median trade, $29–$32 interim tax, and beta 1.21 (down from 1.39). Adding **`QQQ >= SMA 200`** lifts this further to **+3.4 / +4.2 pts/yr** (+2.3 / +3.5 ex-`NVDA`) and +130–137% median trade. The runner-up **`Leaves OR 2y + underwater (< buy)`** keeps $0 interim tax and shortens avg hold from 6.0y to 3.9y (+1.3 / +2.5 pts/yr, +0.2 / +1.8 ex-`NVDA`).
- **Capped weakest-RS replacement (`max 10, repl < 0`) dropped:** ablation showed `repl < 0` degrades trade quality (median +7%, 57% win, $7.4k–$10.5k interim tax) and sits on a fragile parameter peak. Portfolio lot caps belong to money management, separate from the buy/sell rules.
- **Full S&P 500 vs `SPY` (ignoring `QQQ`):** hard entry stops and `2y + < SMA 200` still fail (−0.1 to −1.1 pts/yr). `Leaves S&P 500` (+4.5 pts/yr in 2007–26, +2.0 in 2010–26, 5/5 6y periods) beats `SPY` after tax mainly by tilting into the Nasdaq-100 winners inside the S&P 500 (`MU`, `NVDA`, `AMZN`, `AVGO`, `NFLX`); on 2010–26 it still trails plain `QQQ` (−2.4 pts/yr) because non-Nasdaq entries dilute the winners.
- **Out of sample (`Non-Nasdaq S&P 500` vs `SPY`):** every v2 variant trails `SPY` after tax (−0.4 to −2.5 pts/yr).
- **Official `QQQ ∩ SPY` vs `SPY` in QuantConnect (2026-12-20, backtest `cfe66a007840eca522a810de5fbc5af0`, delisted stocks included, `research/out/qc-leaders-v2.md`):**
  - **`Buy: SPY >= SMA 200 + Leave QQQ ∩ SPY`:** 59 buys (2 delisted, 11 sold), 5.0y avg hold, **85% win / 61% beat `SPY`**, **+156% median trade**, **+22.4% vs +13.0% `SPY` after tax (+9.4 pts/yr, +7.2 ex-`NVDA`; ~+4.9 pts/yr over `QQQ`)**, **$88,564 vs $34,218 `SPY` (2.59×)**, **$218** interim tax, beta **1.31**, alpha **+7.8%/yr**, max DD **−49.7%** (2022 −42.8%, vs v1's −56.0%), avg 17.6 / max 48 open lots. Flat across `+60%` (+9.2), `+70%` (+9.4), `+80%` (+8.6).
  - **`Buy: SPY >= SMA 200 + 1/stock + Leave QQQ ∩ SPY`:** 36 buys, **+21.5% (+8.5 pts/yr, +6.4 ex-`NVDA`)**, **$65,229 vs $25,201 (2.59×)**, 81% win, +121% median, max DD −48.2% (2022 −42.4%), **avg 12.1 / max 26 open lots**. Dominates `Leave OR 2y < buy` (+8.1 pts/yr, +6.0 ex-`NVDA`, avg 14.9 / max 39) on every metric.
  - **`Buy: SPY >= SMA 200 + Naive 12m` (252d):** 59 buys (0 delisted), 0.9y hold, **+38.8%/yr held IRR (+23.1 pts/yr over `SPY`)**, **+19.6%/yr alpha**, **80% win / 58% beat**, +29% median, top stock `MU` only 19%, best 2022 (**−40.3%**), **avg 3.2 / max 13 open lots**; rotated into `SPY` after tax is +1.5 pts/yr due to cash sitting in `SPY` 90% of the time (suited for shared-budget cash reuse like STL2, not standalone rotation).
- **Inside STL2's shared budget with Trend (`SPY 45% / DAX 30% / QQQ 25%`, Spanish progressive tax, QuantConnect `469026177b9aa35cee36d55573fec8ea`, `research/stl2/qc-trend-leaders.md`):**
  - **`Trend + 1/stock + Leave (3% 300–5k, sell+add)`:** **17.1% sold (+4.4 pts/yr over `SPY`'s 12.7%, +5.4 over Trend alone's 11.7%; +2.4 ex-`NVDA`)**, **$656,846 vs $417,514 `SPY`**, **$0 extra deposits**, **$12,272** interim tax (below Trend alone's $14,563), peak cost share 41%, max DD −35.6%. At `300–1k`: **15.2% (+2.5 vs `SPY`)**, **−31.4% max DD** (below `SPY`'s −33.7%).
  - **`Trend + Naive 12m (300–5k, sell+add)`:** **13.3% (+0.6 vs `SPY`, −26.8% DD)** at 3% and **13.5% (+0.9 vs `SPY`, −27.9% DD)** at 5%, **$0 extra deposits**, 0 delisted.

## Still to test

Pending Ernest's decision on whether to reopen Leaders as an STL2 strategy (`1/stock + Leave QQQ ∩ SPY` vs `Naive 12m`):

1. **Full 3-strategy STL2 check in QuantConnect:** `Trend + Comeback v2 + Leaders v2` together survivorship-free (offline 5-year periods in `research/stl2/trend-leaders.md` average 17.0% sold, +4.4 vs `SPY`, worst DD −28.7%).
2. **Formal conclusion report:** `research/leaders/leaders-conclusion.md` once the remaining checks are done.
