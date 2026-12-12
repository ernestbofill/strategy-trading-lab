# Leaders spec

Buys strong 12-month winners on a pullback from their 52-week high, betting their momentum continues. No fixed budget: each signal is funded when it fires.

Status: draft buy, repeat, and sell rules settled (2026-12-12).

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
- `sell_rs_pct`: -25% Relative strength floor that triggers a sell (`stock_12m − index_12m < -25%`)
- `sell_cooldown_days`: 20 days Minimum trading days after a sell on a stock before it can buy again
- `repeat_cooldown_days`: 252 days (1 year) Minimum trading days after a buy on a stock before it can buy again while still held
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

None. Each signal asks for `per_trade`; the tests fund every one. Sale proceeds are not recycled into a shared budget in the rule tests.

## Test settings

These are not rules of the strategy, only of the tests.

- Three windows, to check stability across regimes:
  - Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26 to December 2026), matching `comeback.spec.md`.
  - Five 6-year periods with 2-year overlap (2005–10, 2009–14, 2013–18, 2017–22, 2021–26).
  - One continuous 20-year run (2007–2026), pool refreshed each 1 January.
- Costs: 0.1% fee and 0.1% spread (0.2% total) on each buy and each sell. No tax in the rule tests.
- Prices: Yahoo's closes and opens adjusted for splits and dividends, in dollars.
- IRR: money-weighted on the money put in, a year; idle cash is left out. For 20-year runs with short/medium holds (where XIRR discounts later years heavily), we also track undiscounted compound IRR/yr across all trades and equal-weight buy-year IRR.
- Compared with: `QQQ` (`SPY` out of sample) bought and sold with the same `per_trade` on the exact same trade days (*same days*).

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

- After a buy, the stock stays watched and can buy again once `repeat_cooldown_days` (252 trading days) have passed while held (overlapping lots allowed), or `sell_cooldown_days` (20 trading days) after a sell, and both buy rules hold again.
- Tested with `RS 12m < −25%` (2007–2026):
  - **Rebuy after 1 year (overlapping allowed):** 84 buys (9 overlapping), +29.0%/yr vs +15.2% `QQQ`, +$9,756 profit, 6.2 avg open positions (max 17 stocks), +6.9 pts on 6y periods (4/5). The 9 overlapping lots add +$2,102 on $1,800 put in (`NVDA` ×3, `AMZN`, `BKNG`, `AMD`, `FANG` vs `PLTR`, `VIAV`) and keep equal-weight buy-year IRR at +21.9%.
  - **Rebuy only after sell (20d cooldown):** 75 buys, +28.3%/yr vs +14.8% `QQQ`, +$7,654 profit, 5.1 avg open positions (max 17 stocks), +6.0 pts on 6y periods (4/5), +3.0 pts OOS, buy-year IRR drops to +11.6%.
  - **No rebuys (1 buy/stock):** 48 buys, +20.4%/yr vs +14.3% `QQQ`, +$3,120 profit.
- Tested (no sells): requiring a new +70% price leg above the last buy price gives nearly identical results to the 1-year cooldown (+4.3 vs +4.2 at `>= 10%`), so the simpler 1-year cooldown is the default.

### Sell

A held lot is sold on a close where the stock's 12-month return lags the reference index by more than 25 percentage points (mirror of the `RS +70%` buy rule):

`stock_12m − index_12m < -25%`

The sell is made at the next trading day's open. After a sell, the stock waits `sell_cooldown_days` (20 trading days) before it can buy again.

Why `RS 12m < −25%` (balanced book of ~5–6 open positions on average, rarely empty, strong edge on Nasdaq and out of sample, lets multi-year winners run while cutting laggards):
- **2007–2026 (84 buys, 20d post-sell cooldown):** 1.5y avg hold, **+29.0%/yr** undiscounted IRR vs +15.2% `QQQ` (+20.0% vs +15.9% XIRR), **+$9,756** profit vs +$4,377 `QQQ`, avg **6.2** open positions (median 5, max 19 lots / 17 stocks, 2.9% of days empty).
- **Six-year overlapping periods:** +20.2% vs +13.4% `QQQ` (+6.9 pts, 4 of 5 ahead); out of sample on non-Nasdaq S&P 500 vs `SPY`: +2.3 pts (4 of 5 ahead).

Tested and dropped (2007–2026 with 20d post-sell cooldown, vs `QQQ` same buy and sell days):
- **Naive 12 months:** highest steady yearly IRR (+31.1% vs +13.2% `QQQ`, +$4,682 profit, 0.9y hold), but holds too few positions (avg 3.8, median 3, empty 17.7% of days) and caps multi-year winners at 1 year.
- **Naive 18 / 24 months:** sits through the Year 2 momentum hangover and caps winners; dominated by `RS 12m < −25%` (24m: +21.6% vs +12.0%, +$6,622, avg 7.0 / max 26 positions).
- **`Close < SMA 200` (`0%` or `3%` buffer):** too sparse (avg 2.4, median 1 open position, empty 23.7% of days at −3%), lower profit (+$4,068 at −3%), heavily concentrated in 2025–2026 (equal-weight buy-year avg +12.6% vs +21.9% for `RS 12m < −25%`), and prone to short-hold outliers out of sample.
- **Other `RS 12m` thresholds (`0%`, `−15%`, `−35%`, `−50%`):**
  - `0%` (~0.7y hold, +$3,524) is dominated by naive 12 months.
  - `−15%` (1.1y hold, +26.4%/yr, +$5,314, avg 4.5 positions, +8.1 on 6y) shakes out winners too early and cuts 20-year profit nearly in half vs `−25%`.
  - `−35%` (2.1y hold, +22.2%/yr, +$12,859, avg 9.0 positions, +0.1 XIRR edge) holds laggards longer without keeping the biggest compounders.
  - `−50%` (3.7y hold, +24.2%/yr, +$62,252 vs +$26,005 `QQQ`, avg 15.6 / max 23 stocks, +6.2 on 6y) is a viable longer-hold compounder, dropped to keep the active book compact at ~5–6 positions.
- **`Leaves S&P 500` (alone or `AND Close < SMA 200 − 3%`) / `No sell`:** largest total compounding (+$117k–$133k over 20 years, ~7y hold), but accumulates too many simultaneous positions (avg 28.2, median 24, growing to 43 stocks / 74 lots by 2026).

Open idea (not yet testable):
- **Sell when the stock leaves the Nasdaq-100 (`QQQ`):** cannot be tested yet because the repo does not have a historical Nasdaq-100 constituent dataset. Revisit once that dataset is added — either as an alternative to `RS 12m < −25%` or paired with it.

## Results so far

Default rules (`RS +70%`, `15%–25%` below 52-week high, sell `RS 12m < −25%`, 20d post-sell cooldown, `repeat >= 1y`), Nasdaq-listed S&P 500, no tax:

| Test window | Buys (per yr) | Leaders IRR | QQQ same days | Edge (pts/yr) | Periods ahead |
|---|---:|---:|---:|---:|---:|
| Five 6-year periods (2005–26, with sell) | 133 (4.4/yr) | +20.2% | +13.4% | +6.9 | 4 of 5 |
| One 20-year run (2007–26, with sell, XIRR) | 84 (4.2/yr) | +20.0% | +15.9% | +4.1 | — |
| One 20-year run (2007–26, with sell, undiscounted/yr) | 84 (4.2/yr) | +29.0% | +15.2% | +13.8 | — |
| Buy-rule baseline: five 6-year periods (no sell) | 107 (3.6/yr) | +18.1% | +11.8% | +6.3 | 4 of 5 |
| Buy-rule baseline: 20-year run (no sell, XIRR) | 84 (4.2/yr) | +20.9% | +17.4% | +3.5 | — |

## Still to test

1. **Historical Nasdaq-100 membership & `Leaves Nasdaq-100` exit:** verify the Nasdaq S&P 500 proxy results against true historical Nasdaq-100 (`QQQ`) constituents (capturing fast growers before S&P 500 inclusion and removed losers), and test selling when a stock leaves the Nasdaq-100.
2. **Overlap with `comeback`:** whether `leaders` buys at different times and on different stocks than `comeback` (bull pullbacks vs crash turnarounds).
3. **Formal conclusion report:** `research/leaders-conclusion.md` once the remaining checks are done.
