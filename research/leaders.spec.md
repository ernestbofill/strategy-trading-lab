# Leaders spec

Buys strong 12-month winners on a pullback from their 52-week high, betting their momentum continues. No fixed budget: each signal is funded when it fires.

Status: draft buy rules settled (2026-12-11); sell rules put aside for now.

## Parameters

Values are defaults.
Days are trading days.
A signal is read on a day's adjusted close and its trade is made at the next trading day's adjusted open.

- `reference_index`: `QQQ` The index used for relative strength (`SPY` in out-of-sample tests on non-Nasdaq stocks)
- `gain_days`: 252 days (12 months) The period for the stock's and index's return
- `min_gain_pct`: 70% The stock's 12-month return, at least (keeps bear-market defensive stocks out when the index is negative)
- `min_rs_pct`: 70% How far ahead of the reference index's 12-month return the stock must be (`stock_12m − index_12m >= 70%`)
- `high_days`: 252 days The period of the 52-week high of closes
- `pullback_min_pct`: 15% How far below the 52-week high the close must be, at least
- `pullback_max_pct`: 25% How far below the 52-week high the close may be, at most (safety rail against gap-downs into broken trends; `>= 25%` drops off sharply)
- `repeat_cooldown_days`: 252 days (1 year) Minimum trading days after a buy on a stock before it can buy again
- `per_trade`: 200 The amount of each trade

## Stocks

**Candidate pool:** the **Nasdaq-100 (`QQQ`)** (~100 large-cap US tech and growth leaders, no personal stock-picking bias).

Because historical Nasdaq-100 constituent dates are not in the repo yet, tests so far use **all eligible S&P 500 members listed on the Nasdaq** (62–142 stocks a period) as a survivorship-bias-free proxy.

Why `QQQ` instead of other pools:
- **Curated 20-stock lists** (200 draws from the Nasdaq S&P 500 pool, 6-year periods, no sells, vs `QQQ` same days):
  - Whole pool (~90 stocks): 21.4 buys/period, **+18.1% IRR** (+6.3 pts vs `QQQ`, +4.0 pts vs pool at start).
  - `+10%` picker bias (hindsight filter, as in `comeback-conclusion.md`): 5.8 buys/period, **+25.5% IRR** (+14.2 pts vs `QQQ`, 81% of lists ahead).
  - Random 20-stock list (0% bias): 4.7 buys/period, **+14.1% IRR** (+4.0 pts vs `QQQ`, only 53% ahead; +0.3 pts vs list at start).
  - `−10%` worse picker: 3.9 buys/period, **+4.1% IRR** (**−5.3 pts** vs `QQQ`, only 23% ahead; −6.5 pts vs list at start).
  Because the strategy relies on catching a few power-law winners, shrinking the list to 20 stocks hurts even a neutral picker (−4 points) and punishes a bad list severely.
- **Non-Nasdaq S&P 500** (out of sample, 212–325 stocks a period, against `SPY`): the same pullback curve (`15%–20%` peak, cliff past `25%–30%`) and `+70%` peak hold on 6-year periods (+2.2 pts/yr, 4 of 5 ahead), while a 20-year hold without selling trails `SPY` (−1.9 pts/yr).
- **European tech** (`EXV3` STOXX Europe 600 Technology + 12 fallen EU tech names, and `TecDAX`): pools are too shallow (~30–45 stocks) and top-heavy (`ASML` + `SAP` = 43% of `EXV3`, and neither triggers `+70%` often). Comparing against the same pool bought on the same days (cancelling survivorship bias), `RS +70%` with `15–25%` dip trails the pool (−1.6 pts on `EXV3` + fallen, −1.2 pts on `TecDAX`) because `+70%` in Europe mostly selects mid-cap boom-bust cyclicals. The `>= 30%` pullback cliff still holds everywhere (−13.5 to −20.5 pts vs pool).

## Budget

None. Each signal asks for `per_trade`; the tests fund every one. Nothing is sold in the buy-rule tests.

## Test settings

These are not rules of the strategy, only of the tests.

- Three windows, to check stability across regimes:
  - Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26 to December 2026), matching `comeback.spec.md`.
  - Five 6-year periods with 2-year overlap (2005–10, 2009–14, 2013–18, 2017–22, 2021–26).
  - One continuous 20-year run (2007–2026), pool refreshed each 1 January.
- Costs: 0.1% fee and 0.1% spread (0.2% total) on each buy. No tax in the buy-rule tests.
- Prices: Yahoo's closes and opens adjusted for splits and dividends, in dollars.
- IRR: money-weighted on the money put in, a year; idle cash is left out.
- Compared with: `QQQ` (`SPY` out of sample) bought with the same `per_trade` on the exact same trade days (*same days*), held to the same end.

## Strategy

### Buy

A stock gives a buy signal on a close that meets both rules:

1. **Strong leader:** 12-month return is at least `min_gain_pct` **and** at least `min_rs_pct` above the reference index's 12-month return:
   `stock_12m >= 70% + max(0, index_12m)`
2. **Pullback:** the close is between `pullback_min_pct` and `pullback_max_pct` below its `high_days` high (`15%–25%` below the 52-week high).

The signal is bought at the next trading day's open, `per_trade`, as one trade.

Tested and dropped (`research/out/leaders-study.md`, `research/out/leaders-exits-rs.md`):
- **Raw gain without relative strength (`+60%`, `5–15%` dip):** flooded 2021 after the 2020 crash and trailed `QQQ` on 6-year periods (−0.9 points a year, 1 of 5 ahead). Relative strength cuts the 2021 flood in half and lifts 6-year edge to +6.4 points a year.
- **Stock SMA floor (`close > SMA 120`, `SMA 50`, `SMA 200`) and up-day filter:** redundant or slightly negative; a stock up ≥70% over 12 months within 15–25% of its 52-week high is almost always above its SMA 120 already.
- **Reference index bull filter (`QQQ > SMA 200`):** redundant and slightly negative; in bear markets few stocks meet the +70% gain floor anyway.
- **No pullback (`>= 0%`) or deeper pullback (`>= 25%`, `>= 30%`):** buying near highs loses half the edge (+2.1 vs +6.4 points on 6-year periods); waiting past 25%–30% buys broken trends (−5.7 points on 4-year periods, −7.9 on 6-year periods).

### Repeats

- After a buy, the stock stays watched and can buy again once `repeat_cooldown_days` (252 trading days) have passed and both buy rules hold again.
- Tested: repeating every ≥1 year adds +1.0 to +1.2 points a year over one buy a stock on 6-year periods (+6.4 vs +5.4 at `>= 15%`) and +0.9 points over 20 years, concentrating into multi-year compounders (`MU`, `NVDA`, `AMD`, `NFLX`, `AVGO`). Requiring a new +70% price leg above the last buy price gives nearly identical results (+4.3 vs +4.2 at `>= 10%`), so the simpler 1-year cooldown is the default.

### Sells (open)

Put aside while locking in the buy rules. Three exit candidates remain open, depending on whether the strategy is run as a short/medium-term momentum swing (freeing cash) or a long-term compounder (measured against buying and selling `QQQ` on the exact same days, no tax):

1. **Fast trend break — `Close < SMA 200` (`0%` or `3%` buffer):** ~5–6 month average hold. Strongest Nasdaq IRR edge while invested (+23.9% / +11.1 pts at 0%, +20.6% / +10.2 pts at 3%, 5 of 5 six-year periods; +7.0 to +7.2 pts over 20 years), frees cash fast, but small total compounding (+$3.5k over 20 years). Looser buffers (6%–15%) degrade monotonically.
2. **Symmetric momentum break — `RS 12m < 0%` or `RS 12m < −25%`:** mirror of the `RS +70%` buy rule. Works both on Nasdaq and out of sample on non-Nasdaq S&P 500 (4 of 5 periods).
   - `RS 12m < 0%` (trails `QQQ` over 12m): ~9-month hold, +22.4% (+10.2 pts, 4/5) on 6-year periods, +6.7 pts out of sample.
   - `RS 12m < −25%` (lags `QQQ` by 25 pts): ~1.5-year hold, +19.9% (+6.2 pts, 4/5) on 6-year periods, +20.0% (+4.0 pts, +$9.7k) over 20 years, +2.4 pts out of sample.
3. **Long-term compounding — `Leaves S&P 500` alone (or no sell):** ~7-year hold, +20.6% (+3.2 pts, +$117k) over 20 years, +18.5% (+6.1 pts, 4/5) on 6-year periods. Adding `AND Close < SMA 200 − 3%` sold the same 10 lots at slightly worse prices.

## Results so far

Default buy rules (`RS +70%`, `15%–25%` below 52-week high, `repeat >= 1y`), Nasdaq-listed S&P 500, no sells, no tax:

| Test window | Buys (per yr) | Leaders IRR | QQQ same days | Edge (pts/yr) | Periods ahead |
|---|---:|---:|---:|---:|---:|
| Five 4-year periods (2007–26) | 75 (3.8/yr) | +17.8% | +9.5% | +8.3 | 4 of 5 |
| Five 6-year periods (2005–26) | 107 (3.6/yr) | +18.1% | +11.8% | +6.3 | 4 of 5 |
| One 20-year run (2007–26) | 84 (4.2/yr) | +20.9% | +17.4% | +3.5 | — |

*(Uncapped `>= 15%` is almost identical: +7.3 on 4y, +6.4 on 6y, +3.5 on 20y, adding 3–5 trades.)*

## Still to test

1. **Historical Nasdaq-100 membership:** verify the Nasdaq S&P 500 proxy results against true historical Nasdaq-100 (`QQQ`) constituents (capturing fast growers before S&P 500 inclusion and removed losers).
2. **Overlap with `comeback`:** whether `leaders` buys at different times and on different stocks than `comeback` (bull pullbacks vs crash turnarounds).
3. **Final sell rule:** pick between `Close < SMA 200` (`0%`–`3%`), `RS 12m < 0%` / `−25%`, `Leaves QQQ` / `Leaves S&P 500`, or hold forever.
4. **Formal conclusion report:** `research/leaders-conclusion.md` once the remaining checks are done.
