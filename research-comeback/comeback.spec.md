# Comeback spec (v2 — crash turnarounds)

Buys large-cap Nasdaq stocks after a deep market-wide sell-off once they bounce off their recent low on heavier volume. No fixed budget: each signal is funded from outside money when it fires.

Status: draft buy rules settled (2026-12-12); sell rules open (next to test, likely no later than 2 years).

## Parameters

Values are defaults.
Days are trading days.
A signal is read on a day's adjusted close and its trade is made at the next trading day's adjusted open.

- `reference_index`: `QQQ` The index used for the market-crash gate (`SPY` in out-of-sample tests on non-Nasdaq stocks)
- `index_drawdown_pct`: `15%` How far below its 52-week high the reference index must have been to allow buys
- `index_window_days`: `90` days How long after an index `index_drawdown_pct` close the market-crash gate stays open
- `drawdown_pct`: `60%` How far below its 52-week high (252 days) today's close must be
- `low_days`: `90` days The period of the recent low the turn is measured from
- `above_low_pct`: `10%` How far above the `low_days` low today's close must be, at least
- `volume_ratio`: `1.2` The 5-day average volume over the 50-day average, at least
- `repeat_cooldown_days`: `252` days (1 year) At most 1 buy per stock per crash; a stock can signal again only in a later crash
- `per_trade`: `200` The amount of each trade (results scale linearly with any fixed per-signal amount)

## Stocks

**Candidate pool:** the complete **Nasdaq-100 (`QQQ`)** (~100 large-cap US tech and growth stocks, no personal stock-picking bias).

Because historical Nasdaq-100 constituent dates are not in the repo yet, tests use **all eligible S&P 500 members listed on the Nasdaq** (`62–151` stocks, refreshed each 1 January from `research/data/draft-6y-refresh12m.json`), matching `research/leaders.spec.md`.

Why the complete pool instead of a 20-stock list:
- **Captures the crash winners:** Deep crash turnarounds catch power-law rebounders (e.g., NVDA, META, NFLX, TSLA, AMD in 2022–23) alongside losers (PENN, PYPL, MTCH, MRNA, ILMN). Watching the complete pool prevents a bad 20-stock draw from missing the winners.
- **Selective yet diversified:** On the complete Nasdaq pool, the 4 rules fire **57 buys in 20 years (~2.9/yr)**—zero buys in 11 of 20 years, concentrated in actual market crashes.
- **Out of sample:** On the complete non-Nasdaq S&P 500 pool (`228–355` stocks, vs. `SPY`), the exact same 4 rules fire **172 buys in 20 years** and earn **83.2% vs. 30.9% SPY (+52.3 pts)** at 1 year (80% beat SPY) and **50.1% vs. 23.1% SPY (+27.0 pts/yr)** at 2 years (86% win, 72% beat SPY).

## Budget

None. Each signal asks for `per_trade` from outside money; idle cash is not counted. Separate from `Trend + Bear` so the trend account is never compromised.

Signal pace on the complete Nasdaq pool (2007–26, **57 buys total**):
- **0 buys** in 11 calm years (2007, 2010, 2012–15, 2017–18, 2021, 2024, 2026).
- **Crash years:** 2008 (19), 2009 (11), 2011 (2), 2016 (1), 2019 (2), 2020 (7), 2022 (10), 2023 (2), 2025 (3).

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

No state machine beyond the 1-year repeat cooldown. A stock gives a buy signal on a close when all four conditions hold **today**:

1. **Market crash:** `QQQ` closed at least `index_drawdown_pct` (**15%**) below its 52-week high at least once in the last `index_window_days` (**90**) trading days.
2. **Deeply beaten down:** the stock's close is at least `drawdown_pct` (**60%**) below its 52-week high **today**.
3. **Turning up:** the stock's close is at least `above_low_pct` (**10%**) above its `low_days` (**90**-day) low.
4. **Heavier volume:** 5-day average volume is at least `volume_ratio` (**1.2×**) the 50-day average volume.

The signal is bought at the next trading day's open, `per_trade`, as one trade.

### One buy per crash

After a buy, no new signal on that stock for `repeat_cooldown_days` (**252** trading days / 1 year). Capping at **1 buy per stock per crash** bounds single-stock bankruptcy exposure.

### Tested and dropped

All in `research-comeback/out/`:
- **`below_sma200` (`simplify-test.md`):** Zero effect at −60% (identical trades on Nasdaq: 84 → 84, 0.0 pt difference).
- **90-day candidate window (`simplify-test.md`):** Actively hurt. Requiring the stock to still be down ≥ 60% **today** improves 2-year edge on Nasdaq and non-Nasdaq by blocking stale bounces that already recovered to −45%.
- **Up day, ≤ 22% chase cap, and pullback-from-above bypass (`simple-variants.md`):** Unnecessary once `candidate_days` is removed; dropping them keeps the rule to four plain checks with no state machine.
- **No volume rule (`simple-variants.md`):** Simple 3-rule without volume gives more trades (69 vs. 57) and slightly higher 2y IRR on Nasdaq (49.4% vs. 47.5%), while `vol ≥ 1.2×` boosts 1y edge on Nasdaq (+37.2 vs. +28.4 pts, 70% beat QQQ) and both 1y and 2y edge out of sample on non-Nasdaq S&P 500 (+52.3 vs. +47.1 at 1y; +27.0 vs. +24.4 at 2y) with fewer buys.
- **Dropping the +10% bounce (`simplify-test.md`):** Buying immediately on the −60% drop costs **−5.6 pts/yr** at 2y on Nasdaq by catching falling knives.
- **Dropping the QQQ −15% crash gate (`simplify-test.md`):** Costs another **−4.1 pts/yr** by letting in bull-market value traps.
- **v1 spec (`−30%`, cap 4) & 2-beatdown state machines (`Def A`, `Def B`):** `−30%` cap 4 trails QQQ over 3 years (−1.5 pts/yr); `Def B` (2 × −30% in same bear) is beaten across every horizon and out-of-sample market by the simpler −60% drop.

### Sells (open)

Put aside while locking in the buy rules. Fixed-horizon checks show nearly all outperformance happens in **Years 1 and 2**, with Year 3 lagging or giving back gains across Nasdaq, non-Nasdaq S&P 500, and Europe.

**Next to test:** exit rules capped around **2 years** (fixed time exits 12–24m, trailing stops, `Close < SMA 200` after recovery, `RS` decay, and rotating proceeds into `QQQ` vs. holding forever, pre-tax and after tax).

## Results so far

Complete Nasdaq S&P 500 pool (`62–151` stocks), outside-funded per signal, no tax, compared against `QQQ` bought on the exact same days:

### Fixed holding horizons (continuous 20-year run, 2007–26, 57 buys)

| Horizon | Comeback IRR/yr | QQQ same days | Edge (pts/yr) | Win rate | Beat QQQ | Break-even zero rate $p^*$ |
|---|---:|---:|---:|---:|---:|---:|
| **1 year** (n=57) | **70.7%** | 33.5% | **+37.2** | 77% | **70%** | 22% |
| **2 years** (n=54) | **47.5%** | 28.6% | **+18.8** | 74% | **56%** | 24% |
| **3 years** (n=54) | **30.0%** | 22.4% | **+7.6** | 76% | **54%** | 17% |

Out of sample on the complete non-Nasdaq S&P 500 pool (172 buys vs. `SPY` same days): **1y: 83.2% vs. 30.9% (+52.3, 80% beat SPY)**, **2y: 50.1% vs. 23.1% (+27.0/yr, 72% beat SPY, $p^* = 33\%$)**, **3y: 31.7% vs. 16.1% (+15.7/yr, 63% beat SPY)**.

### Leaders-spec windows (held to window end, IRR vs. QQQ same days)

| Test window | Buys | Comeback IRR | QQQ same days | Edge (pts/yr) | Periods ahead |
|---|---:|---:|---:|---:|---:|
| Five 4-year periods (2007–26) | 48 | **32.0%** | 19.5% | **+12.6** | 4 of 5 |
| Five 6-year periods (2005–26) | 69 | **31.5%** | 19.2% | **+12.3** | **5 of 5** |
| Continuous 20-year run (2007–26) | 57 | **23.7%** | 19.0% | **+4.7** | — |

### Complementarity with `Leaders`

On the same 2007–26 Nasdaq pool, `Leaders` (`research/leaders.spec.md`, 84 buys) and `Comeback` (57 buys) fire in opposite regimes: `Leaders` buys bull-market pullbacks (0 buys in 2008; 11 in 2010; 12 in 2021; 26 in 2025–26), while `Comeback` buys crash turnarounds (30 in 2008–09; 7 in 2020; 12 in 2022–23; 0 in 11 bull years).

### Survivorship note

`draft-6y-refresh12m.json` uses point-in-time S&P 500 membership, but Yahoo lacks price histories for delisted bankruptcies (e.g., Enron, Lehman, WaMu, BBBY, SVB, First Republic). Stocks down 60% carry higher distress risk than −30% drops; however, **24%** of bought Nasdaq stocks (and **33%** outside Nasdaq) would have to go completely to \$0 to erase the 2-year edge over the index.

## Still to test

1. **Exit rules (next):** Fixed time exits (12, 18, 24 months), trailing stops, `Close < SMA 200` after recovery, and `RS` decay—comparing pre-tax and after 20% Spanish tax, and rotating proceeds into `QQQ` vs. holding forever.
2. **Historical Nasdaq-100 membership:** Verify against true historical `QQQ` constituents (including delisted names) once available.
3. **Combined `Leaders` + `Comeback` calendar:** Measure combined yearly cash demand and return when both run on the same `QQQ` pool.
