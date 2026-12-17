# Comeback spec (v2 — crash turnarounds)

Buys large-cap S&P 500 (`SPY`) stocks after a deep market-wide sell-off once they bounce off their recent low on heavier volume. No fixed budget: each signal is funded from outside money when it fires.

Status: buy, sell, pool, and risk-cap rules settled and validated (2026-12-14 — S&P 500/`SPY` pool, **24-month** exit, **no overlapping lot per ticker**, **30%** single-sector open-lot cap; validated survivorship-free on QuantConnect `SPY_ETF` and `GFC_2008_COARSE`).

## Parameters

Values are defaults.
Days are trading days unless noted.
A signal is read on a day's adjusted close and its trade is made at the next trading day's adjusted open.

- `reference_index`: `SPY` The index used for the market-crash gate and benchmark (`QQQ` in earlier Nasdaq development tests)
- `index_drawdown_pct`: `15%` How far below its 52-week high the reference index must have been to allow buys
- `index_window_days`: `90` days How long after an index `index_drawdown_pct` close the market-crash gate stays open
- `drawdown_pct`: `60%` How far below its 52-week high (252 days) today's close must be
- `low_days`: `90` days The period of the recent low the turn is measured from
- `above_low_pct`: `10%` How far above the `low_days` low today's close must be, at least
- `volume_ratio`: `1.2` The 5-day average volume over the 50-day average, at least
- `max_open_per_ticker`: `1` (no overlapping trades per ticker) Ignore new signals on a stock while a lot on that ticker is already open; removes a separate cooldown parameter and keeps manual tracking simple
- `max_sector_pct`: `30%` (with a `3`-lot minimum allowance per sector) Maximum share of open lots in a single sector at buy time: skip a buy if its sector already holds `≥ max(3, floor(30% × (open_lots + 1)))` open lots (same-day candidates ranked by highest 50-day average dollar volume; existing open lots are never force-sold)
- `exit_months`: `24` months (`730` calendar days) How long to hold each buy before selling at the next trading day's open (close contenders: `18` or `12` months)
- `per_trade`: `200` Reference unit in backtests (results scale linearly; **size down** on a 500-stock pool to handle 60–180+ concurrent crisis lots — see *Budget & crash concurrency* below)
- `trade_pct`: `3%` STL2's trade size (Ernest, 2026-12-17, raised from 2%: most years have no or few buys, and the user lowers it manually as the account grows past comfort): a share of the book value (invested amounts at cost + cash), replacing `per_trade` (STL `research/stl2/`, PRs 332–335)
- `min_trade`: `300` USD The smallest buy: a smaller `trade_pct` amount is raised to it
- `max_trade`: `5,000` USD The largest buy: a larger `trade_pct` amount is cut to it
- `share_alerts`: `30%`, `50%`, `70%` A notification when Comeback's share of the book value first reaches each level (Ernest, 2026-12-16; **no cap** on the share, and a *Pause buys* switch)
- `share_colours`: `60%` (alert), `75%` (warning) Where the share shown on the strategy page and the dashboard turns colour
- `spend_alert`: `25%` in `6` months A notification when Comeback's buys (at cost) in the last 6 months pass this share of the book value (Ernest, 2026-12-17)

## Stocks

**Candidate pool:** the complete **S&P 500 (`SPY`)** (~500 large-cap US stocks, no personal stock-picking bias).

### Why S&P 500 (`SPY`) instead of Nasdaq-100 (`QQQ`)

QuantConnect survivorship-bias-free runs (`out/qc-survivorship-free.md`) decisively favored `SPY` over `QQQ`:
- **Official `SPY_ETF` (2010–26, 108 buys, zero survivorship bias):** **41.5% vs. 29.7% `SPY` (+11.8 pts/yr)** held IRR (**+106.9% avg / +89.3% med**, **80% win / 60% beat**), even with zero 2008 GFC boost and after absorbing every major S&P 500 collapse (`CHK` −97.3%, `FRC` −93.9%, `DISH` −61.1%, `SIVB` −54.8%, `SBNY` −49.7%).
- **Official `QQQ_ETF` (2010–26, 31 buys, zero survivorship bias):** **20.3% vs. 24.4% `QQQ` (−4.1 pts/yr)**, only **29% beat `QQQ`** (+38.7% avg / +17.0% med). Unprofitable 2021-bubble IPOs and foreign ADRs inside `QQQ` dragged 2022–25 below mega-cap-dominated `QQQ`.
- **S&P 500 quality screen confirmed (`QQQ_AND_SPY`, 2010–26, 17 buys):** Restricting `QQQ` to stocks also in `SPY` lifted median return from **+17.0% → +61.9%** and flipped 2020–26 from −3.5 → **+7.6 pts**, confirming that S&P 500 membership (GAAP profitability + US domicile) is the real quality filter — while full `SPY_ETF` delivers **6× the trade diversification** (108 vs. 17 buys) and a much steadier edge across sectors.
- **27-year continuity (2000–26):** Broad non-Nasdaq US large caps (`US_TOP500_NON_NASDAQ` vs. `SPY`, 332 buys) earned **21.0% vs. 9.9% `SPY` (+11.2 pts/yr, +50.0% med)** including **+11.0 pts** in the 2000–02 dot-com bust, vs. `NASDAQ_TOP100`'s **4.4% vs. 0.0% `QQQ` (+4.4 pts, −10.1% med)** and **−4.7%** IRR in 2000–02.

*Historical note:* Early Phase 2 rule-simplification and exit studies (`exits-test.md`, `simplify-test.md`, `cooldown-test.md`) were developed on Yahoo's Nasdaq S&P 500 pool (`62–151` stocks) and validated out of sample on Yahoo's non-Nasdaq S&P 500 pool (`228–355` stocks, 172 buys: **43.3% vs. 18.5% SPY, +24.8 pts/yr**).

## Regime profile

**Comeback v2 is specifically a deep systemic liquidation harvester** (`2008–09`, `2020`, `2025`):
- **True systemic panics drive almost all the excess return:** on `SPY_ETF`, **2020** produced 58 buys (100% win, +166.9% avg / +152.7% med, **+44.2 pts** vs. `SPY`) and **2025** produced 5 buys (80% win, +120.1% avg, **+49.1 pts**); on `US_TOP500_NON_NASDAQ`, **2008–09** produced 178 buys (87% win, **+23.5 pts**).
- **In mild or choppy corrections (`2011`, `2018–19`, `2022–23`), expect it to roughly match or lag `SPY` until a true panic hits:** on `SPY_ETF`, `2011` was −10.0 pts (6 buys), `2018–19` was negative (5 buys incl. `CHK`), `2022` was +3.1 pts (24 buys, +5.7% med), and `2023` was −2.2 pts (6 buys incl. `SBNY` & `FRC`).

## Budget & crash concurrency

None in backtests: each signal asks for `per_trade` from outside money; idle cash is not counted. Separate from `Trend + Bear` so the trend account is never compromised.

**Moving from ~100 stocks to 500 stocks multiplies crash concurrency:**
- **Official `SPY_ETF` (2010–26, active 70% of days):** **0 buys** in 8 calm years (2013–17, 2021, 2024, 2026); with the 30% sector cap + 18m cooldown (`93` buys), **peak 55 simultaneous open lots** in Jun 2020 (`$11,000` at `$200`/lot; worst open MTM **−30.0%** on 15 lots in Mar 2020; uncapped was 62–63 lots / `$12,400–$12,600`).
- **2008-scale GFC (`US_TOP500_NON_NASDAQ` & `GFC_2008_COARSE`):** `US_TOP500_NON_NASDAQ` (~385 stocks) hit **177 simultaneous open lots** in Aug 2009 (`$35,400` at `$200`/lot) with **−43.0% open unrealized MTM** on 104 lots in Nov 2008; the full 500-stock coarse GFC run (`GFC_2008_COARSE`, including every 2008 bank failure) peaked at **276 open lots** capped (**282–287** uncapped; `$55,200` on `2009-07-10`) with **−50% to −53% worst open MTM**.
- **Practical sizing rule:** Size `per_trade` so ~200–280 concurrent crash buys (and a −50% unrealized drawdown while open) never exceed available outside funding (e.g., `$50`/lot ≈ `$10k–$14k` peak GFC bill vs. `$200`/lot ≈ `$40k–$55k`).
- **Sector concentration risk:** Mitigated by the **30% single-sector open-lot cap** (min 3 lots; see *Sector cap* below) so a 2008-style Financials wipeout (which caused almost every total loss in `GFC_2008_COARSE`) or 2020-style Energy/Travel flood cannot dominate the open book.

## Test settings

These are not rules of the strategy, only of the tests.

- **Primary survivorship-bias-free validation (`out/qc-survivorship-free.md`):** QuantConnect Cloud (`qc_comeback_v2.py`) on AlgoSeek delisted-inclusive US daily bars (adjusted OHLCV + `Delisting` events) and official `SPY` ETF constituents (`2010–26`), plus 2000–26 `US_TOP500_NON_NASDAQ` / `NASDAQ_TOP100` (and AlgoSeek coarse 2008 Financials check).
- **Earlier local Yahoo development windows (`exits-test.md`, `dotcom-2000-test.md`, matching `research/leaders/leaders.spec.md`):**
  - Continuous 20-year run (2007–26 to 4 December 2026, pool refreshed each 1 January), evaluated on both **held IRR** and **20-year IRR rotating proceeds into the benchmark**.
  - Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26) and five 6-year overlapping periods (2005–10 … 2021–26).
- Costs: 0.1% fee and 0.1% spread (0.2% total) on each buy and each sell. No tax in baseline held-IRR tests; 20% Spanish tax on realized gains evaluated in `Rotate → SPY` compounding tests.
- Compared with: `SPY` (`QQQ` in Nasdaq tests) bought and sold with the exact same amount on the exact same trade days (*same days*).

## Strategy

### Buy

No state machine beyond the 1-open-lot-per-ticker rule and the 30% single-sector open-lot cap. A stock in the S&P 500 (`SPY`) gives a buy signal on a close when all four conditions hold **today**:

1. **Market crash:** `SPY` closed at least `index_drawdown_pct` (**15%**) below its 52-week high at least once in the last `index_window_days` (**90**) trading days.
2. **Deeply beaten down:** the stock's close is at least `drawdown_pct` (**60%**) below its 52-week high **today**.
3. **Turning up:** the stock's close is at least `above_low_pct` (**10%**) above its `low_days` (**90**-day) low.
4. **Heavier volume:** 5-day average volume is at least `volume_ratio` (**1.2×**) the 50-day average volume.

The signal is bought at the next trading day's open, `per_trade`, as one trade (subject to the no-overlap rule and sector cap below).

### No overlapping lot per ticker

Strictly **`≤ 1` open lot per ticker** at any time (`max_open_per_ticker = 1`): while a position on a ticker is open, ignore any new buy signals on that ticker. Once the lot closes (at its 24-month exit or earlier), the ticker is immediately eligible again on a future fresh signal. Replaces the earlier 18-month fixed cooldown — removes one parameter and makes manual tracking trivial (just check whether you already hold the ticker) with virtually no behavioral difference under a 24-month hold.

### Sector cap (30% single-sector limit)

At buy time (next trading day's open, after any scheduled sells or delistings free up slots), skip a buy if its sector already holds:

```
open_lots_in_sector >= max(3, floor(30% * (total_open_lots + 1)))
```

- The **3-lot minimum allowance** per sector prevents deadlocking the first 1–9 crash buys before the book builds up (`3 / 10 = 30%`).
- When multiple signals fire on the same day, evaluate them in descending order of **50-day average dollar volume** (largest, most liquid S&P 500 names first).
- **Existing open lots are never force-sold** if other sectors later expire; the cap applies strictly to new buys.
- A buy skipped by the sector cap opens no position, so the ticker remains eligible on a future fresh signal once a sector slot opens.

### Sell

Sell the entire position at the next trading day's open once it has been held `exit_months` (**24 months** / `730` calendar days).

Horizon comparison (survivorship-free `SPY_ETF` 2010–26, 108 buys, and `GFC_2008_COARSE`, 324 buys, pre-cap baseline with 12m cooldown):
- **24 months (default, 730 days):** **#1 on Rotate → `SPY` after-20% tax compounding** in both `SPY_ETF` (**20.1% / $87,063** vs. **17.5% / $71,699**, **+2.6 pts/yr after tax**; +133.9% avg / +90.8% med; 37.0% vs. 25.8% held IRR) and `GFC_2008_COARSE` (**16.0% / $101,530** vs. **11.2% / $89,157**, **+4.8 pts/yr after tax**), as well as earlier Yahoo non-Nasdaq Rotate→`SPY` (#1 at 16.8% / $415k).
- **18 months (close contender, 548 days):** **#1 on `SPY_ETF` held IRR** (**41.5% vs. 29.7% `SPY`, +11.8 pts/yr**, +106.9% avg / +89.3% med, 80% win / 60% beat), **19.1% ($80,871, +1.6 pts/yr after tax)** rotating into `SPY`.
- **12 months (contender, 365 days):** fastest capital return; **41.2% vs. 31.6% `SPY` (+9.6 pts/yr)** held IRR and **19.7% ($84,500, +2.2 pts/yr after tax)** rotating into `SPY`.

### Tested and dropped

All in `research/comeback/out/`:
- **`below_sma200` (`simplify-test.md`):** Zero effect at −60% (identical trades on Nasdaq: 84 → 84, 0.0 pt difference).
- **90-day candidate window (`simplify-test.md`):** Actively hurt. Requiring the stock to still be down ≥ 60% **today** improves 2-year edge on Nasdaq and non-Nasdaq by blocking stale bounces that already recovered to −45%.
- **Up day, ≤ 22% chase cap, and pullback-from-above bypass (`simple-variants.md`):** Unnecessary once `candidate_days` is removed; dropping them keeps the rule to four plain checks with no state machine.
- **No volume rule (`simple-variants.md`):** Dropping `vol ≥ 1.2×` adds 12 Nasdaq buys (69 vs. 57) but cuts 18-month held IRR edge by **−8.4 pts/yr** (**45.1% vs. 26.4%, +18.7** vs. **+27.1** with volume; rotate→QQQ **20.6%** vs. **21.2%**), and trails at 12m (+24.2 vs. +38.0), 24m (+13.8 vs. +20.2), and out of sample on non-Nasdaq S&P 500 at all three horizons (18m: +23.6 vs. +24.8).
- **Dropping the +10% bounce (`simplify-test.md`):** Buying immediately on the −60% drop costs **−5.6 pts/yr** at 2y on Nasdaq by catching falling knives.
- **Dropping the index −15% crash gate (`simplify-test.md`):** Costs another **−4.1 pts/yr** by letting in bull-market value traps.
- **v1 spec (`−30%`, cap 4) & 2-beatdown state machines (`Def A`, `Def B`):** `−30%` cap 4 trails QQQ over 3 years (−1.5 pts/yr); `Def B` (2 × −30% in same bear) is beaten across every horizon and out-of-sample market by the simpler −60% drop.
- **6-month exit (`exits-test.md`):** Sells too early (+26.7% avg trade vs. +70%–+126% for 12–24m).
- **≥ 6m & below high since buy, 0% to −25% (`exits-test.md`):** 0% triggers immediately at 6m; trailing stops (−10% to −25%) get chopped out at 6–9m during volatile crash recoveries and underperform 12–24m on every metric in both Nasdaq and non-Nasdaq pools.
- **`Close ≤ SMA 90 / 120 / 200` (`exits-test.md`):** Raw sells on day 2 (stocks buy deep below their SMA); reclaim-then-break sells at 4–6m; after-6m sells at 8–10m. All trail 12–24m fixed time exits in both pools.
- **Hybrid exits at 1y and 18m — cut losers / hold winners to 2–3y, or sell unless above `SMA 252`/`200` (`hybrid-exits-test.md`, `hybrid-exits-18m-test.md`):** Every variant underperforms plain **18 months** (and **24 months**) across Nasdaq and non-Nasdaq S&P 500. At 1y, cutting losers/below-SMA sells early-crash entries right before their Year-2 surge (+75% vs. +37% QQQ; +69% vs. +27% SPY). At 18m, Year-3 gains vanish across every bucket (+13% by 24m → +15% by 36m for 18m winners in both pools), and the `SMA 252`/`200` filter flips sign out of sample (below-SMA stocks beat SPY 71% of the time in 18m→24m).
- **Dropping or shortening the repeat cooldown (`cooldown-test.md`):** `0d` buys distressed names 7–14× in a single year (`ZION` 14×, `HBAN` 11×, `KEY` 13×, `MBI` 20×), spiking peak open trades from 29 to 151 on Nasdaq with almost no extra edge (+27.9 vs. +27.1). `21d, max 2/252d` adds strong marginal trades (+26.7 on Nasdaq, +48.0 on SPY) but raises peak open trades from 29 to 50.

## Results so far

*The primary survivorship-bias-free QuantConnect validation (`SPY_ETF`, `QQQ_ETF`, `QQQ_AND_SPY`, `US_TOP500_NON_NASDAQ`, `NASDAQ_TOP100`) is summarized under **Survivorship note & QuantConnect validation** below. The first three sub-tables record the earlier Phase 2 Yahoo development baseline (complete Nasdaq S&P 500 pool, `62–151` stocks, vs. `QQQ`, and non-Nasdaq S&P 500 out of sample vs. `SPY`, outside-funded per signal, no tax):*

### Exit comparison (continuous 20-year run, 2007–26, 57 buys; `out/exits-test.md`)

| Exit rule | Trade ret avg (med) | Win / Beat QQQ | Held IRR vs QQQ (edge) | Rotate→QQQ 20y IRR (end val) | Out of sample (172 buys vs SPY) |
|---|---:|---:|---:|---:|---:|
| **18 months (default)** | **+95.7% (+81.8%)** | **77% / 56%** | **53.0% vs 25.9% (+27.1)** | **21.2% ($213k)** | **43.3% vs 18.5% (+24.8)**; 74% beat |
| 12 months (contender) | +70.1% (+85.2%) | 77% / 68% | 66.3% vs 28.3% (+38.0) | 20.9% ($205k) | 51.6% vs 20.6% (+30.9); 80% beat |
| 24 months (contender) | +126.0% (+74.0%) | 74% / 56% | 46.9% vs 26.7% (+20.2) | 21.1% ($212k) | 39.3% vs 18.7% (+20.7); 72% beat |
| Hold forever (no sell) | +2574% (+364%) | 82% / 37% | 23.7% vs 19.0% (+4.7) | 23.7% ($305k) | 15.7% vs 14.4% (+1.3); 47% beat |

*Same buys into `QQQ` held to end: **$157k (19.0%)**. Same buys into `SPY` out of sample: **$290k (14.4%)** (18m rotate→SPY = $402k / 16.6%; 24m = $415k / 16.8%; Hold forever = $354k / 15.7%).*

### Leaders-spec windows (18-month exit or window end, held IRR vs. QQQ same days)

| Test window | Buys | Comeback IRR | QQQ same days | Edge (pts/yr) | Periods ahead |
|---|---:|---:|---:|---:|---:|
| Five 4-year periods (2007–26) | 58 | **61.4%** | 28.6% | **+32.8** | 3 of 5* |
| Five 6-year periods (2005–26) | 90 | **67.4%** | 30.1% | **+37.3** | **4 of 5** |
| Continuous 20-year run (2007–26) | 57 | **53.0%** | 25.9% | **+27.1** | — |

*\*The two 4-year periods behind `QQQ` are `2011–14` (only 2 buys) and `2019–22` (19 buys, where 2022 crash entries are cut off mid-crash at Dec 2022 before their 2023–24 rebound; in `2021–26` those same entries earn 41.1% vs. 24.2% QQQ).*

### Multi-year deflationary bear check (2000–02 dot-com bust; `out/dotcom-2000-test.md`)

On point-in-time `sp500-membership.csv` (Yahoo survivors only — **41%** of Jan 2000 members are missing/delisted from Yahoo, plus 52 excluded for <15m warm-up), the exact same 4 buy rules + 18-month exit face a 2.5-year bear market:

| Cohort (18m exit, survivors only) | Buys | Trade ret avg (med) | Win / Beat idx | Held IRR vs idx (edge) |
|---|---:|---:|---:|---:|
| 2000–02 Nasdaq (all Yahoo-tagged) | 33 | +11.1% (−19.9%) | 39% / 73% | 6.0% vs −13.2% (+19.2) |
| — 2001 entries only (sold into 2002–03 trough) | 12 | **−46.1% (−41.2%)** | **0% / 58%** | **−33.4% vs −30.2% (−3.2)** |
| — 2002 entries only (near bottom) | 10 | +88.0% (+82.9%) | 70% / 70% | 50.9% vs 24.4% (+26.5) |
| 2000–02 Nasdaq tech cohort (excl. 5 non-tech NYSE→NQ switchers*) | 26 | +3.7% (−29.9%) | 35% / 69% | 2.0% vs −13.4% (+15.4) |
| 2000–02 Non-Nasdaq S&P 500 (vs. `SPY`) | 24 | +24.8% (+6.8%) | 62% / 62% | 14.7% vs −0.1% (+14.7) |
| Full 27-year Nasdaq (2000–26) | 91 | +67.4% (+51.4%) | 64% / 63% | 18.6% vs 5.5% (+13.1) |

*\*Yahoo reports each stock's current exchange: 5 non-tech NYSE stocks in 2000 (`GT`, `MAT`, `CAR`, `XRX`, `XEL`) moved to Nasdaq later (similarly, `ORCL`/`CIEN` moved Nasdaq→NYSE later). On the 26-buy tech cohort, 2001 entries were 11 buys at −48.1% avg (0% win) and 2002 entries were 8 buys at +86.6% avg (75% win).*

- **2001 confirms the fixed-18m risk:** 0 of 12 Nasdaq buys made money at 18 months; a 36-month exit turned 2000–02 Nasdaq positive on median (+32.4% avg / +12.1% med, 58% win) by holding past the Oct 2002 trough.
- **With 10%–25% added delisted failures (−90% loss at 9m, same-day bench exit):** 2000–02 Nasdaq 18m held IRR drops from **+6.0%** to **+0.1% / −4.8% / −8.1%** (still ahead of `QQQ`'s −14.0% to −14.4%, but negative in absolute dollars).

### Beta and crash drawdown (`out/dotcom-2000-test.md`)

On the 2007–26 baseline (18m exit, capital-weighted daily WLS regression):
- **Nasdaq (57 buys vs. `QQQ`):** realized daily **β = 1.38** (**1.57** in 2008–10, R² = 0.75; 48% vs. 23% annualized vol). Linearly, `β × QQQ` (`1.38 × +49.2% = +67.8%`) accounts for part of the **+95.7%** average trade return, leaving **+27.9%** residual (pre-survivorship haircut). Open lots hit **−41.1%** unrealized P/L in Nov 2008 (12 lots) and **−44.2%** in Mar 2020 (4 lots).
- **Non-Nasdaq (172 buys vs. `SPY`):** realized daily **β = 1.67** (**1.68** in 2008–10, R² = 0.86; 44% vs. 22% vol). Worst open unrealized P/L: **−51.9%** in Nov 2008 (55 lots).

### Complementarity with `Leaders`

On the same 2007–26 Nasdaq pool, `Leaders` (`research/leaders/leaders.spec.md`, 84 buys) and `Comeback` (57 buys) fire in opposite regimes: `Leaders` buys bull-market pullbacks (0 buys in 2008; 11 in 2010; 12 in 2021; 26 in 2025–26), while `Comeback` buys crash turnarounds (30 in 2008–09; 7 in 2020; 12 in 2022–23; 0 in 11 bull years).

### Survivorship note & QuantConnect validation (`out/qc-survivorship-free.md`)

`sp500-membership.csv` uses point-in-time S&P 500 membership, but Yahoo lacks price histories for delisted stocks (excluding recent IPOs/spinoffs with <15m warm-up): **41%** of Jan 2000 members (79 removed in 2000–03), **33%–35%** of 2007–08 members (53 removed in 2008–10, incl. `LEHMQ`, `BSC`, `WAMUQ`, `WB`, `MER`, `CFC`, `MTLQQ`), and **6%–9%** in 2020–22 (incl. `SIVB`, `FRC`).

Running [`qc_comeback_v2.py`](qc_comeback_v2.py) inside QuantConnect Cloud on AlgoSeek's delisted-inclusive US daily dataset (1998–2026) across 8 runs exposed six decisive findings:
- **Settled spec (`24m` exit, `30%` sector cap; validated with `18m` cooldown before locking the simpler `no overlapping lot per ticker` rule) on BOTH `SPY_ETF` (Run 7) and `GFC_2008_COARSE` (Run 8):**
  - **`SPY_ETF` (2010–26, 93 buys, 7 delistings, 94% direct Morningstar sector coverage):** **38.2% vs. 25.6% `SPY` (+12.6 pts/yr)** held IRR (up from +11.3 uncapped), **+132.9% avg / +88.5% med**, **21.5% pre-tax ($85,879) / 20.0% after 20% tax ($76,032)** vs. **17.4% ($62,155)** rotating into `SPY` (**+4.2 pre / +2.6 pts/yr after tax** — matching uncapped to the decimal while cutting peak open lots **62 → 55**).
  - **`GFC_2008_COARSE` (2008–11, zero Morningstar filter, 298 buys / 288 in 2008–09 GFC):** The 30% sector cap blocked **52** crowded early-crash signals averaging **−1.8% / −21.2% med** (37% win, **−3.0 pts** vs. `SPY`), completely dodging `AIG` (−92.6%) and holding Financials strictly to `30%` max open share (`46` peak lots). That lifted median trade from **+49.2% → +61.8%**, held IRR edge from **+14.2 → +15.8 pts/yr** (**31.5% vs. 15.2%, +16.3 pts/yr** on 2008–09 GFC), and Rotate → `SPY` after-20% tax edge from **+4.7 → +5.6 pts/yr** (**+5.9 pts/yr** on 2008–09 GFC: **17.6% / $96,142** vs. **11.7% / $81,615**). `24m` finished #1 on after-tax Rotate → `SPY` in **both** `SPY_ETF` (+2.6) and `GFC_2008_COARSE` (+5.6).
- **Official `SPY` constituents baseline (Run 4, 18m exit / 12m cd uncapped, 108 buys):** **41.5% vs. 29.7% `SPY` (+11.8 pts/yr)** held IRR, **+106.9% avg / +89.3% med**, **80% win / 60% beat**, absorbing every 2018–23 S&P 500 collapse (`CHK` −97.3%, `FRC` −93.9%, `DISH` −61.1%, `SIVB` −54.8%, `SBNY` −49.7%); Rotate → `SPY` **20.6% pre / 19.1% after-20% tax (+3.1 / +1.6 pts/yr)** at 18m vs. **+4.2 / +2.6 pts/yr** at 24m.
- **2008–09 GFC pre-2010 Morningstar gap closed (`GFC_2008_COARSE`, Run 6 uncapped):** Confirmed Morningstar dropped fundamental rows for **11 of 14** iconic 2008 failures (`LEH`, `BSC`, `WM`, `WB`, `MER`, `CFC`, `GM`, `FNM`, `FRE`, `CIT`, `ABK`) even though every single one ranked organically in the Jan 1, 2008 top-500 by dollar volume. Even uncapped after absorbing every 2008 bankruptcy (`LEH` −99.5%, `WM` −98.9%, `NT` −97.3%, `CIT` −95.9%, `CC` −94.2%, `AIG` −94.1%, `GM` −93.3%, `FNM` −92.6%, `FRE` −90.9%, `ABK` −87.9%, `NCC` −79.8%, `SOV` −70.1%, `WB` −63.4%, `MBI` −63.1%, `MER` −57.9%), the 2008–09 18m edge took only a 23% haircut from Run 2's +23.5 pts down to **+18.2 pts/yr** (**32.3% vs. 14.1% `SPY`**).
- **Official `QQQ` constituents (`QQQ_ETF`, 2010–26, 31 buys) vs. `QQQ ∩ SPY` overlap (`QQQ_AND_SPY`, 17 buys):** Raw `QQQ_ETF` **trailed `QQQ`** at 18m (**20.3% vs. 24.4%, −4.1 pts**, +38.7% avg / +17.0% med, only 29% beat). Requiring **S&P 500 membership (`QQQ_AND_SPY`)** lifted median return **+17.0% → +61.9%** and flipped **2020–26** from **−3.5 → +7.6 pts**, confirming S&P 500 membership is the real quality filter while full `SPY_ETF` provides 6× the trade count.
- **Point-in-time `NASDAQ_TOP100` (2000–26, 195 buys) vs. `US_TOP500_NON_NASDAQ` (332 buys):** In 2000–02 dot-com, `NASDAQ_TOP100` dropped to **−4.7%** IRR (2001: 2% win; peak 82 lots / −57.8% MTM; full 27y +4.4 pts), while `US_TOP500_NON_NASDAQ` stayed positive in 2000–02 (**10.1% vs. −0.9%, +11.0 pts**) and across all 27 years (**21.0% vs. 9.9%, +11.2 pts, +50.0% med**).

## Still to test

1. **Combined `Leaders` + `Comeback` calendar:** Measure combined yearly cash demand and return when `Leaders` (`QQQ`) and `Comeback v2` (`SPY`, 24m exit / no overlapping lot per ticker / 30% sector cap) run together.
