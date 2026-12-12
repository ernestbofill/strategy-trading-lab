# Comeback spec (v2 — simple crash turnarounds)

Buys large-cap Nasdaq stocks after a deep market-wide sell-off once they bounce off their recent low. No fixed budget: each signal is funded from outside money when it fires.

Status: draft buy rules settled (2026-12-12); sell rules open (next to test, likely no later than 2 years).

## Parameters

Values are defaults.
Days are trading days.
A signal is read on a day's adjusted close and its trade is made at the next trading day's adjusted open.

- `reference_index`: `QQQ` The index used for the market-crash gate (`SPY` in out-of-sample tests on non-Nasdaq stocks)
- `index_drawdown_pct`: `15%` How far below its 52-week high the reference index must have been to allow buys
- `index_window_days`: `90` days How long after an index `index_drawdown_pct` close the market-crash gate stays open
- `drawdown_pct`: `60%` How far below its 52-week high (252 days) today's close must be *(tighter option: `65%` to cut buys from ~3.5/yr to ~2.6/yr)*
- `low_days`: `90` days The period of the recent low the turn is measured from
- `above_low_pct`: `10%` How far above the `low_days` low today's close must be, at least
- `repeat_cooldown_days`: `252` days (1 year) At most 1 buy per stock per crash; a stock can signal again only in a later crash
- `per_trade`: `200` The amount of each trade (results scale linearly with any fixed per-signal amount)

## Stocks

**Candidate pool:** the complete **Nasdaq-100 (`QQQ`)** (~100 large-cap US tech and growth stocks, no personal stock-picking bias).

Because historical Nasdaq-100 constituent dates are not in the repo yet, tests use **all eligible S&P 500 members listed on the Nasdaq** (`62–151` stocks, refreshed each 1 January from `research/data/draft-6y-refresh12m.json`), matching `research/leaders.spec.md`.

Why the complete pool instead of a 20-stock list:
- **Captures the crash winners:** In 2022–23, deep crash turnarounds caught NVDA, META, NFLX, TSLA, and AMD alongside losers (PENN, PYPL, MTCH, MRNA, ILMN). Watching the complete pool guarantees catching those rebounders rather than risking a bad 20-stock subset.
- **Enough signals at −60% / −65%:** On the complete Nasdaq pool, the simple 3-rule spec fires **69 buys in 20 years (~3.5/yr)** at −60% and **52 buys (~2.6/yr)** at −65%—selective, yet diversified across each crash.
- **Out of sample:** On the complete non-Nasdaq S&P 500 pool (`228–355` stocks, vs. `SPY`), the same 3 rules earn **47.2% vs. 22.8% SPY (+24.4 pts/yr)** at 2 years for −60% (86% win, 71% beat SPY) and **53.7% vs. 23.1% SPY (+30.6 pts/yr)** for −65% (87% win, 75% beat SPY).

## Budget

None. Each signal asks for `per_trade` from outside money; idle cash is not counted. Separate from `Trend + Bear` so the trend account is never compromised.

Signal pace on the complete Nasdaq pool (2007–26):
- **−60%:** **69 buys in 20 years** (~3.5/yr). Zero buys in 10 of 20 years; fires almost exclusively in crashes: 2008–09 (34), 2011 (4), 2016 (2), 2019 (2), 2020 (8), 2022–23 (14), 2025–26 (5).
- **−65%:** **52 buys in 20 years** (~2.6/yr). 2008–09 (29), 2011 (2), 2016 (1), 2019 (1), 2020 (5), 2022–23 (10), 2025–26 (4).

## Test settings

These are not rules of the strategy, only of the tests.

- Four views, matching `research/leaders.spec.md` plus fixed holding horizons:
  - Fixed holding horizons: **1, 2, and 3 years** after each buy on the continuous 20-year run (2007–26, pool refreshed each 1 January).
  - Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26 to 4 December 2026).
  - Five 6-year periods with 2-year overlap (2005–10, 2009–14, 2013–18, 2017–22, 2021–26).
  - One continuous 20-year run (2007–26, pool refreshed each 1 January), held to end.
- Costs: 0.1% fee and 0.1% spread (0.2% total) on each buy. No tax in buy-rule tests.
- Prices: Yahoo's closes and opens adjusted for splits and dividends, in dollars.
- Compared with: `QQQ` (`SPY` out of sample) bought with the exact same amount on the exact same trade days (*same days*), held for the exact same horizon.

## Strategy

### Buy

No state machine beyond the 1-year repeat cooldown. A stock gives a buy signal on a close when all three conditions hold **today**:

1. **Market crash:** `QQQ` closed at least `index_drawdown_pct` (**15%**) below its 52-week high at least once in the last `index_window_days` (**90**) trading days.
2. **Deeply beaten down:** the stock's close is at least `drawdown_pct` (**60%**, or **65%** for fewer buys) below its 52-week high **today**.
3. **Turning up:** the stock's close is at least `above_low_pct` (**10%**) above its `low_days` (**90**-day) low.

The signal is bought at the next trading day's open, `per_trade`, as one trade.

### One buy per crash

After a buy, no new signal on that stock for `repeat_cooldown_days` (**252** trading days / 1 year). Capping at **1 buy per stock per crash** bounds single-stock bankruptcy exposure.

### Tested and dropped

All in `research-comeback/out/`:
- **`below_sma200` (`simplify-test.md`):** Zero effect at −60% / −65% (literally identical trades on Nasdaq: 84 → 84, 0.0 pt difference).
- **90-day candidate window (`simplify-test.md`):** Actively hurt. Requiring the stock to still be down ≥ 60% **today** improves 2-year edge on Nasdaq (+19.7 → +21.8 pts/yr) and non-Nasdaq (+23.8 → +29.6 pts/yr) by blocking stale bounces that already recovered to −45%.
- **Up day + ≤ 22% chase cap (`simple-variants.md`):** Essentially flat on Nasdaq (−0.1 pt/yr at 2y on −60%, −1.7 pts/yr on −65%; loses ~4 pts/yr on 4y/6y windows), while adding +2.7 to +4.2 pts/yr outside Nasdaq. Left out for simplicity.
- **Volume ≥ 1.2× (`simple-variants.md`):** Adds +2.6 pts/yr at 2y on Nasdaq −60% (52.5% vs. 49.4%, cutting buys 69 → 61), but adds only +0.1 pt/yr on −65%, drops 4y consistency from 5/5 to 4/5 (3/4 at −65%), and changes non-Nasdaq by <1 pt. Left out for simplicity.
- **Dropping the +10% bounce (`simplify-test.md`):** Buying immediately on the −60% drop costs **−5.6 pts/yr** at 2y on Nasdaq (43.3% vs. 49.4%) by catching falling knives. Keep the +10% bounce.
- **Dropping the QQQ −15% crash gate (`simplify-test.md`):** Costs another **−4.1 pts/yr** by letting in bull-market value traps. Keep the QQQ gate.
- **v1 spec (`−30%`, cap 4) & 2-beatdown state machines (`Def A`, `Def B`):** `−30%` cap 4 trails QQQ over 3 years (−1.5 pts/yr); `Def B` (2 × −30% in same bear) is beaten across every horizon and out-of-sample market by the simpler −60% / −65% rule.

### Sells (open)

Put aside while locking in the buy rules. Fixed-horizon checks (`research-comeback/out/simple-variants.md`, `qqq-pool-test.md`) show nearly all outperformance happens in **Years 1 and 2**, with Year 3 lagging or giving back gains across Nasdaq, non-Nasdaq S&P 500, and Europe.

**Next to test:** exit rules capped around **2 years** (fixed time exits 12–24m, trailing stops, `Close < SMA 200` after recovery, `RS` decay, and rotating proceeds into `QQQ` vs. holding forever, pre-tax and after tax).

## Results so far

Complete Nasdaq S&P 500 pool (`62–151` stocks), outside-funded per signal, no tax, compared against `QQQ` bought on the exact same days (`research-comeback/out/simple-variants.md`):

### Simple 3-rule vs. optional filters (−60%, 2007–26)

| Variant (−60%) | 20y buys | 1y IRR vs. QQQ (edge) | 2y IRR/yr vs. QQQ (edge) | 3y IRR/yr vs. QQQ (edge) | 2y Win / Beat QQQ | 2y $p^*$ |
|---|---:|---|---|---|---|---:|
| **Simple (3 rules)** | **69 (3.5/yr)** | **62.7% vs. 34.3% (+28.4)** | **49.4% vs. 28.6% (+20.7)** | **34.4% vs. 23.1% (+11.4)** | **75% / 59%** | **26%** |
| + Up day & ≤ 22% chase cap | 68 (3.4/yr) | 61.9% vs. 34.6% (+27.3) | 49.8% vs. 29.2% (+20.6) | 33.8% vs. 23.2% (+10.6) | 77% / 60% | 26% |
| + Vol ≥ 1.2× | 61 (3.0/yr) | 70.6% vs. 34.3% (+36.3) | 52.5% vs. 29.2% (+23.3) | 35.0% vs. 22.7% (+12.3) | 75% / 55% | 28% |
| + Up day, ≤ 22% cap & Vol ≥ 1.2× | 53 (2.6/yr) | 68.7% vs. 34.3% (+34.3) | 50.9% vs. 29.5% (+21.4) | 30.8% vs. 22.7% (+8.1) | 77% / 54% | 26% |

### Simple 3-rule: −60% vs. −65% across `leaders.spec.md` windows (held to window end)

| Rule | Five 4y periods (2007–26) | Five 6y periods (2005–26) | Continuous 20y (2007–26) |
|---|---|---|---|
| **Simple −60%** | 33.1% vs. 20.8% (**+12.4**, 5/5) | 33.2% vs. 20.0% (**+13.2**, 5/5) | 23.2% vs. 19.0% (**+4.1**) |
| **Simple −65%** | 36.9% vs. 20.5% (**+16.4**, 5/5) | 32.9% vs. 20.0% (**+12.9**, 5/5) | 25.0% vs. 19.2% (**+5.8**) |

### Complementarity with `Leaders`

On the same 2007–26 Nasdaq pool, `Leaders` (`research/leaders.spec.md`, 84 buys) and `Comeback Simple −60%` (69 buys) fire in opposite regimes: `Leaders` buys bull-market pullbacks (0 buys in 2008; 11 in 2010; 12 in 2021; 26 in 2025–26), while `Comeback Simple −60%` buys crash turnarounds (34 in 2008–09; 8 in 2020; 14 in 2022–23; 0 in 10 bull years).

### Survivorship note

`draft-6y-refresh12m.json` uses point-in-time S&P 500 membership, but Yahoo lacks price histories for delisted bankruptcies (e.g., Enron, Lehman, WaMu, BBBY, SVB, First Republic). Stocks down 60%–65% carry higher distress risk than −30% drops; however, **26%** of bought Nasdaq stocks (and **30%–36%** outside Nasdaq) would have to go completely to \$0 to erase the 2-year edge over the index.

## Still to test

1. **Exit rules (next):** Fixed time exits (12, 18, 24 months), trailing stops, `Close < SMA 200` after recovery, and `RS` decay—comparing pre-tax and after 20% Spanish tax, and rotating proceeds into `QQQ` vs. holding forever.
2. **Historical Nasdaq-100 membership:** Verify against true historical `QQQ` constituents (including delisted names) once available.
3. **Combined `Leaders` + `Comeback` calendar:** Measure combined yearly cash demand and return when both run on the same `QQQ` pool.
