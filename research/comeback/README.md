# Comeback v2 research (`research/comeback/`)

*A backtest study, December 2026. Not investment advice.*

> **Settled spec:** [`comeback.spec.md`](comeback.spec.md) — **S&P 500 (`SPY`) pool**, **4 buy checks** (`SPY −15%` in last 90d, stock `−60%` today, `≥ +10%` off 90d low, `vol5/vol50 ≥ 1.2`), **no overlapping lot per ticker (`≤ 1` open lot/stock)**, **30% single-sector open-lot cap (min 3 lots)**, **24-month exit** — survivorship-free QuantConnect `SPY_ETF` (2010–26, 93 buys incl. all bankruptcies, 18m cd validation): **38.2% vs. 25.6% SPY (+12.6 pts/yr)** held IRR, **20.0% vs. 17.4% SPY (+2.6 pts/yr after 20% tax)** rotating into `SPY`, peak 55 lots; 2008–09 `GFC_2008_COARSE` (zero Morningstar gap, 288 buys incl. all 2008 bank failures): **31.5% vs. 15.2% SPY (+16.3 pts/yr)** held IRR, **17.6% vs. 11.7% SPY (+5.9 pts/yr after 20% tax)** rotating into `SPY` (30% cap blocked 52 crowded signals averaging −1.8% / −21.2% med).

This README documents **Phase 1** (the initial 2-beatdown hypothesis from the Comeback v1 study, removed 2026-12-14; in git history). Later phases that narrowed the rules down to `comeback.spec.md` live in:
- **1-buy deep drawdowns & complete Nasdaq pool:** [`one_buy_test.py`](one_buy_test.py) (`out/one-buy-test.md`), [`qqq_pool_test.py`](qqq_pool_test.py) (`out/qqq-pool-test.md`).
- **Parameter simplification:** [`simplify_test.py`](simplify_test.py) (`out/simplify-test.md`), [`simple_variants.py`](simple_variants.py) (`out/simple-variants.md`).
- **Exit rules & Year-1 / 18m hybrids:** [`exits_test.py`](exits_test.py) (`out/exits-test.md`), [`hybrid_exits_test.py`](hybrid_exits_test.py) (`out/hybrid-exits-test.md`), [`hybrid_exits_18m_test.py`](hybrid_exits_18m_test.py) (`out/hybrid-exits-18m-test.md`).
- **Repeat cooldown & open positions:** [`cooldown_test.py`](cooldown_test.py) (`out/cooldown-test.md`).
- **2000–02 dot-com bear, survivorship audit & empirical beta:** [`dotcom_2000_test.py`](dotcom_2000_test.py) (`out/dotcom-2000-test.md`).
- **Survivorship-bias-free QuantConnect Cloud study (1998–2026 AlgoSeek + `SPY_ETF` / `QQQ_ETF` / `QQQ_AND_SPY`):** [`qc_comeback_v2.py`](qc_comeback_v2.py) (`out/qc-survivorship-free.md`).

---

## Phase 1: Requiring 2 beatdowns (skipping leg 1)

Tests the hypothesis from the Comeback v1 study: leg 1 of Comeback (−30% below 52-week high and below SMA 200) adds no edge over buying QQQ/SPY on the same days, while legs 2–4 drive the excess return. Should Comeback skip leg 1 and require 2 beatdowns—or is a simpler deeper drawdown or an index regime filter better?

Phase 1 scripts: [`fetch_data.py`](fetch_data.py), [`comeback_engine.py`](comeback_engine.py), [`run_study.py`](run_study.py), [`regime_and_skew.py`](regime_and_skew.py), [`strong_signals.py`](strong_signals.py). Full tables: [`out/full-results.md`](out/full-results.md), [`out/regime-and-skew.md`](out/regime-and-skew.md), and [`out/strong-signals.md`](out/strong-signals.md).

## Bottom line

1. **Leg 1 really has no edge—in both universes.** Across full S&P 500 pools (2007–26), leg 1 earns **15.5% vs. 16.5% QQQ (−1.0 pt)** on Nasdaq and **12.4% vs. 13.3% SPY (−0.9 pt)** outside Nasdaq. On clean **3-year forward returns**, the current spec (`DD 30%, cap 4`) trails QQQ (**+71.0% vs. +77.7%**, only 34.4% of trades beat QQQ).
2. **For an outside-funded "few, strong signals" watchlist (separate from `Trend + Bear`), combine an index crash gate + depth (or same-bear 2 beatdowns) + a 2-buy per-stock cap.** Two rules clear every bar across all 5 universes (Nasdaq, Non-Nasdaq, Eurozone, and 2000–06 dot-com):
   - **Option A (strongest 3y excess & survivorship margin):** `Index down ≥ 15% (90d) + 2 beatdowns in the same bear (< SMA 200), cap 2` (or `Index < SMA 200 + same-bear 2 beatdowns, cap 2`) — **~1.5 buys/year** on a 20-stock list (zero buys in 11 of 20 years), **+30.6% to +34.9%** 3-year mean excess on Nasdaq, **+37.5% to +45.3%** outside Nasdaq, **+16% to +19%** in Europe, still ahead of QQQ/SPY/DAX even if **10%** of bought stocks go to \$0 ($p^* = 12\%–23\%$).
   - **Option B (simplest rule, no 2-beatdown state machine):** `Index down ≥ 15% (90d) + Single DD 50%, cap 2` — **~1.8 buys/year** on a 20-stock list, **+20.4%** 3-year mean excess on Nasdaq, **+39.8%** outside Nasdaq, **+22.9%** in Europe, **+47.6%** in the 2000–06 dot-com bust (beating Option A there), peak crash-year bill **\$7,313** at \$500/buy ($p^* = 10\%–20\%$).
3. **The single strongest filter is the index regime.** Lone bull-market double-crashers (index above SMA 200 and not down ≥ 15%) earn **10.8% (+0.7 pt)** on Nasdaq and **7.0% (−1.5 pts)** outside Nasdaq—mostly value traps (AMD 2011, FOSL, MAT, APA, VTRS, ENPH). Gating on the index cuts zombie rates (down ≥ 40% after 3 years) roughly in half and lifts win rates to **72%–82%**.
4. **Fixed idle cash fails; outside funding or parked capital works.** With \$4,000 sitting in 3% cash, every sparse variant loses to QQQ (15.6%) or SPY (10.7%). Funding signals on demand from outside money (without touching `Trend + Bear`) removes idle-cash drag completely.
5. **Buy a basket across the crash, not 1–2 names.** On Nasdaq 2007–26, even the best rules have negative *median* 3-year excess vs. QQQ (**−9% to −15%**; 40–44% of single trades beat QQQ) while winning strongly on the *mean* (+20% to +35%) via right-tail rebounds. Outside Nasdaq and in Europe, both mean and median excess are positive (+8% to +23% median).

---

## 0. Validation against `research/backtest`

`comeback_engine.py` ports `ComebackRules.cs`, `BuyWindow.cs`, `RulesRunner.cs`, `BacktestLine.cs`, and `Program.cs` (`Repeat`), evaluated on the exact 25 Nasdaq draws and 25 non-Nasdaq draws from `research/out/comeback-*-draws-repeat-cap4.md` (prices to 2026-12-04):

| Check | Buys/period | Comeback IRR | Index same days | List held | Ahead of index |
|---|---|---|---|---|---|
| Nasdaq, cap 1 (`research/` ref: 15.6 / 16.8% / 16.6%) | 15.6 | 16.8% | 16.6% | 13.7% | 14 of 25 |
| Nasdaq, cap 4 (`research/` ref: 35.6 / 22.5% / 16.8%) | 35.6 | 22.5% | 16.8% | 13.7% | 19 of 25 |
| Non-Nasdaq, cap 1 (`research/` ref: 14.9 / 12.5% / 13.5%) | 14.6 | 12.5% | 13.5% | 9.6% | 10 of 25 |
| Non-Nasdaq, cap 4 (`research/` ref: 31.3 / 15.1% / 14.4%) | 31.3 | 15.1% | 14.4% | 9.6% | 11 of 25 |

---

## 1. Leg-by-leg anatomy (full S&P 500 pools, 2007–26)

Running the full drawable S&P 500 pools (67–145 Nasdaq, 228–328 non-Nasdaq) removes random-draw noise:

| Universe | Leg | Trades (5 periods) | Avg period IRR | Index same days | Edge (pts) | Win rate | Median trade ret | Median 52w DD |
|---|---|---|---|---|---|---|---|---|
| Nasdaq (full) | Leg 1 | 402 | 15.5% | 16.5% | −1.0 | 71.9% | +36.2% | −37.8% |
| Nasdaq (full) | Leg 2 | 262 | 19.9% | 16.5% | +3.5 | 65.3% | +22.5% | −43.5% |
| Nasdaq (full) | Leg 3 | 161 | 25.4% | 15.2% | +10.2 | 59.6% | +11.2% | −48.0% |
| Nasdaq (full) | Leg 4 | 97 | 29.9% | 13.3% | +16.7 | 62.9% | +10.4% | −54.3% |
| Nasdaq (full) | **Legs 2–4** | **520** | **23.5%** | **16.1%** | **+7.4** | **63.1%** | **+17.1%** | **−46.8%** |
| Non-Nasdaq (full) | Leg 1 | 1,045 | 12.4% | 13.3% | −0.9 | 76.0% | +37.7% | −37.7% |
| Non-Nasdaq (full) | Leg 2 | 643 | 15.9% | 14.7% | +1.3 | 68.0% | +26.8% | −44.8% |
| Non-Nasdaq (full) | Leg 3 | 367 | 23.6% | 14.0% | +9.6 | 67.0% | +19.1% | −51.3% |
| Non-Nasdaq (full) | Leg 4 | 194 | 28.6% | 13.3% | +15.3 | 70.1% | +27.3% | −57.7% |
| Non-Nasdaq (full) | **Legs 2–4** | **1,204** | **19.8%** | **14.6%** | **+5.2** | **68.0%** | **+24.6%** | **−47.0%** |

- **Win rates drop and median returns shrink on later legs**, while IRR rises—classic Bessembinder right-tail skew. On Nasdaq `Def B` in 2023–26 (47 trades), median return is **+26.6%** while mean return is **+117.8%** (driven by MU +904%, MRNA +846%/+843%/+620%, AMD +364%, LUMN +258%, alongside ENPH −60% to −70% and XRAY −42%).
- **Each later leg buys deeper off the 52-week high**: median drawdown steps from −38% (leg 1) → −44% (leg 2) → −48% to −51% (leg 3) → −54% to −58% (leg 4).

---

## 2. Which "2nd beatdown" definition? (Check #4)

On the full Nasdaq pool, **210 of 262 leg-2 trades (80%)** had reclaimed SMA 200 between leg 1 and leg 2 (separate sell-offs). Only **52 (20%)** occurred inside the same unbroken bear below SMA 200.

Definitions tested (all at `drawdown_pct = 30%`, `below_sma200 = true`):
- **Def A (`skip_leg1`):** current `Repeat` state machine, skipping leg 1 and funding legs 2–4 (any 2nd beatdown in the period).
- **Def B (`same_bear_no_sma200`):** leg counter resets to 0 if close ever reaches `≥ SMA 200`; buys only after 2 beatdowns within one unbroken bear (up to 3 buys).
- **Def C (`same_bear_no_high`):** leg counter resets to 0 if close reclaims the pre-leg-1 52-week high.
- **Def D (`two_drops_no_turn1`):** 1st −30% drop → +10% bounce (no volume required) → 2nd −30% drop from bounce peak → confirmed volume turn buys (`D2` adds reset above SMA 200).

Full S&P 500 pools (2007–26, zero draw variance) and 25 random draws:

| Variant | NQ full buys/20 | NQ full IRR (vs QQQ) | SPx full buys/20 | SPx full IRR (vs SPY) | NQ 25 draws mean / med | SPx 25 draws mean / med |
|---|---|---|---|---|---|---|
| Baseline: cap 1 | 15.4 | 15.5% (−1.0) | 14.7 | 12.4% (−0.9) | 16.8% / — | 12.5% / — |
| Baseline: cap 4 (spec) | 35.4 | 19.2% (+2.4) | 32.1 | 16.3% (+2.0) | 22.5% / 19.9% | 15.1% / 18.1% |
| Def A: skip leg 1 (legs 2–4) | 20.0 | 23.5% (+7.4) | 17.3 | 19.8% (+5.2) | 30.3% / 26.6% | 15.1% / 17.5% |
| Def A1: leg 2 only (1 buy) | 10.0 | 19.9% (+3.5) | 9.1 | 15.9% (+1.3) | 23.9% / — | 13.2% / — |
| Def B: same bear (<SMA200, 3 buys) | 9.1 | 32.7% (+16.5) | 8.4 | 21.8% (+6.7) | 46.7% / 32.3% | 14.1% / 20.2% |
| Def C: same DD (<52wH, 3 buys) | 15.3 | 22.4% (+5.6) | 14.0 | 20.9% (+5.9) | 29.8% / 28.2% | 15.4% / 17.3% |
| Def D: 2 drops (no vol on turn 1) | 20.6 | 24.8% (+8.5) | 17.3 | 19.4% (+4.9) | 31.2% / — | 14.0% / — |
| Def D2: 2 drops, same bear <SMA200 | 12.3 | 29.6% (+13.6) | 10.6 | 22.0% (+7.1) | 39.6% / — | 16.0% / — |

- `Def D` matches or slightly beats `Def A` (+8.5 vs. +7.4 on Nasdaq): requiring volume on the *virtual* first turn adds nothing.
- `Def B` delivers the highest deployed IRR on full pools, but fires only **1.6 buys/draw in 2011–14** and **3.2 in 2015–18** on Nasdaq (2.4 / 4.6 on non-Nasdaq). Its 46.7% mean on Nasdaq 25 draws drops to **32.3% median**, and its 14.1% mean on non-Nasdaq 25 draws actually trails SPY (15.4%) due to small-sample losers.

---

## 3. Simpler alternative: deeper single drawdown (Check #1)

Sweep of `drawdown_pct` (30%–60%) with 1 buy (`cap 1`) and repeats (`cap 4`), full S&P 500 pools (2007–26):

| Variant | NQ buys/20 | NQ IRR | QQQ SD | NQ edge | SPx buys/20 | SPx IRR | SPY SD | SPx edge |
|---|---|---|---|---|---|---|---|---|
| DD 30%, cap 1 | 15.4 | 15.5% | 16.5% | −1.0 | 14.7 | 12.4% | 13.3% | −0.9 |
| DD 45%, cap 1 | 8.8 | 18.0% | 17.7% | +0.4 | 7.8 | 15.3% | 15.0% | +0.3 |
| DD 50%, cap 1 | 6.6 | 19.4% | 17.8% | +1.7 | 5.9 | 16.7% | 15.4% | +1.3 |
| DD 55%, cap 1 | 5.1 | 25.1% | 18.6% | +6.5 | 4.4 | 20.4% | 15.7% | +4.7 |
| DD 60%, cap 1 | 3.8 | 26.7% | 19.3% | +7.4 | 3.5 | 23.3% | 16.0% | +7.3 |
| DD 30%, cap 4 (spec) | 35.4 | 19.2% | 16.8% | +2.4 | 32.1 | 16.3% | 14.2% | +2.0 |
| **DD 45%, cap 4** | **14.7** | **22.8%** | **17.6%** | **+5.2** | **12.7** | **20.5%** | **15.4%** | **+5.1** |
| **DD 50%, cap 4** | **10.5** | **24.5%** | **17.6%** | **+6.9** | **8.9** | **21.6%** | **15.6%** | **+5.9** |
| DD 55%, cap 4 | 7.1 | 26.9% | 18.1% | +8.8 | 6.4 | 24.4% | 15.9% | +8.4 |
| *Def A: skip leg 1 (30%)* | *20.0* | *23.5%* | *16.1%* | *+7.4* | *17.3* | *19.8%* | *14.6%* | *+5.2* |
| *Def B: same bear (<SMA200)* | *9.1* | *32.7%* | *16.2%* | *+16.5* | *8.4* | *21.8%* | *15.1%* | *+6.7* |

- **1 buy (`cap 1`) at −45% or −50% does not match 2 beatdowns** (+0.4 / +1.7 on Nasdaq vs. +7.4 for Def A); it needs −55% to catch up.
- **Repeats (`cap 4`) at −45% or −50% match or beat Def A** across full pools, and beat both Def A and Def B on the 25 non-Nasdaq draws (**18.7% (+3.0)** at DD 45% cap 4 and **18.4% (+2.3)** at DD 50% cap 4 vs. 15.1% (+0.3) for Def A and 14.1% (−1.3) for Def B).
- **Conclusion:** Drawdown depth explains most of the improvement over the 30% spec. `Def B`'s extra gap over `DD 50% cap 4` on Nasdaq (+16.5 vs. +6.9) disappears outside Nasdaq (+6.7 vs. +5.9) and comes with half the diversification.

---

## 4. Systemic crash vs. idiosyncratic collapse (Check #2)

Full S&P 500 pools (2007–26), excluding buys within 60 calendar days of period end (removes single-trade Dec 26–28, 2018 buys whose 3-day returns distorted annualized XIRR in `out/full-results.md`; full table in [`out/regime-and-skew.md`](out/regime-and-skew.md)):

| Strategy | Regime | NQ n (per) | NQ IRR (edge) | NQ win | SPx n (per) | SPx IRR (edge) | SPx win |
|---|---|---|---|---|---|---|---|
| Spec (DD 30%, cap 4) | Unconstrained | 873 (5p) | 19.3% (+2.4) | 68.8% | 2,169 (5p) | 16.3% (+2.0) | 72.8% |
| Spec (DD 30%, cap 4) | Index < SMA 200 (signal day) | 444 (5p) | 23.4% (+3.8) | 76.1% | 1,306 (5p) | 19.3% (+3.0) | 80.1% |
| Spec (DD 30%, cap 4) | **Idiosyncratic ONLY** | 296 (5p) | **11.9% (+0.9)** | 55.7% | 607 (5p) | **7.9% (−0.8)** | 55.8% |
| Def A (skip leg 1) | Unconstrained | 476 (5p) | 23.7% (+7.4) | 66.0% | 1,136 (5p) | 19.9% (+5.1) | 69.7% |
| Def A (skip leg 1) | **Index < SMA 200 (signal day)** | 242 (5p) | **33.1% (+14.0)** | 69.8% | 697 (5p) | **24.5% (+7.1)** | 77.8% |
| Def A (skip leg 1) | **Index down ≥ 15% (90d)** | 270 (5p) | **32.1% (+13.4)** | 71.9% | 701 (4p) | **28.1% (+9.5)** | 81.0% |
| Def A (skip leg 1) | **Idiosyncratic ONLY** | 188 (5p) | **10.8% (+0.7)** | 58.0% | 364 (5p) | **7.0% (−1.5)** | 53.3% |
| Def B (same bear) | Index < SMA 200 (signal day) | 123 (5p) | 40.2% (+22.1) | 73.2% | 377 (5p) | 28.1% (+10.4) | 83.0% |
| Def B (same bear) | Index down ≥ 20% (90d) | 115 (3p) | 45.8% (+27.7) | 76.5% | 290 (3p) | 39.1% (+20.1) | 91.7% |
| Def B (same bear) | Idiosyncratic ONLY | 57 (5p) | 21.7% (+10.9) | 68.4% | 135 (5p) | 7.3% (−2.2) | 60.7% |
| Single DD 45% (cap 4) | **Index < SMA 200 (signal day)** | 199 (5p) | **26.9% (+6.9)** | 73.4% | 604 (5p) | **24.7% (+7.6)** | 81.1% |
| Single DD 45% (cap 4) | **Idiosyncratic ONLY** | 92 (5p) | **10.6% (−0.6)** | 51.1% | 167 (5p) | **7.5% (−1.4)** | 51.5% |

- **Bull-market lone collapses have zero or negative edge** across Spec, Def A, DD 45%, and DD 50% (win rates collapse from ~75–85% in crashes to **41–58%** in bull markets).
- **Virtually the entire edge comes from systemic drawdowns.** Even on the 25 non-Nasdaq draws where unconstrained Def A had +0.3 pts, gating on `SPY down ≥ 15% (90d)` raises it to **27.9% vs. 18.7% SPY (+9.2 pts)**.

---

## 5. Fixed budget and `Trend + Bear` shared cash (Check #3A)

### Standalone fixed budget (\$4,000/period, 25 draws, 2007–26)

| Variant (\$4,000 start) | NQ budget in stocks | NQ IRR (3% cash) | NQ IRR (idle in QQQ) | SPx budget in stocks | SPx IRR (3% cash) | SPx IRR (idle in SPY) |
|---|---|---|---|---|---|---|
| Index bought at start | 100% | **15.6%** | 15.6% | 100% | **10.7%** | 10.7% |
| List bought at start | 100% | 13.7% | 13.7% | 100% | 9.6% | 9.6% |
| Spec: DD 30% cap 4 | 71% | 14.1% | 18.0% | 65% | 8.9% | 10.5% |
| Def A: skip leg 1 | 39% | 11.8% | **19.0%** | 34% | 8.0% | 12.3% |
| Def B: same bear (<SMA200) | 23% | 10.7% | 18.9% | 22% | 7.0% | 11.7% |
| Single DD 45% cap 4 | 38% | 11.2% | 18.3% | 31% | 7.8% | 11.8% |
| Single DD 50% cap 1 | 22% | 7.5% | 16.6% | 19% | 5.9% | 11.5% |
| Systemic Def A (idx DD ≥ 15%) | 25% | 8.9% | 17.6% | 24% | 8.7% | **12.9%** |

Sitting in 3% cash loses to buy-and-hold on every variant; parking idle capital in the index turns the edge into **+2.2 to +3.4 pts/yr** on total capital.

### Opportunistic sleeve inside `Trend + Bear` (QQQ, \$3,000 + \$500/month)

Comeback sleeve buys \$500/signal ONLY from `Trend + Bear`'s idle cash (outside uptrend), capped at 35% of account value; averaged over 5 random 20-stock Nasdaq lists per 4-year block:

| Architecture | 2007–26 (20y): End value | IRR | Max DD | 2000–26 (27y): End value | IRR | Max DD |
|---|---|---|---|---|---|---|
| Always-in QQQ (same deposits) | \$958,997 | 17.5% | — | \$1,781,979 | 14.6% | — |
| Pure `Trend + Bear` (QQQ spec) | \$577,796 | 13.5% | −27.2% | \$1,100,238 | 11.9% | −31.8% |
| T+B + Spec cap 4 (hold) | \$904,523 | 16.9% | −29.6% | \$2,556,008 | 16.3% | −35.5% |
| T+B + Def A skip leg 1 (hold) | \$939,179 | 17.1% | −29.4% | \$1,951,812 | 14.9% | −32.8% |
| T+B + Def A (sell on uptrend) | \$572,274 | 13.4% | −27.1% | \$1,121,211 | 12.0% | −32.5% |
| T+B + Def B same bear (hold) | \$958,649 | 17.2% | −30.7% | \$1,660,872 | 14.1% | −32.3% |
| **T+B + Single DD 45% cap 4 (hold)** | **\$1,092,262** | **17.9%** | **−31.9%** | **\$2,777,871** | **16.7%** | **−35.2%** |
| T+B + Single DD 50% cap 1 (hold) | \$788,480 | 15.9% | −27.1% | \$2,242,685 | 15.6% | −33.3% |

- Funding a held Comeback sleeve from `Trend + Bear`'s bear/downtrend cash adds **+3.4 to +4.8 pts/yr** over pure `Trend + Bear` with only 2–5 points of extra max drawdown.
- Selling the sleeve when `Trend + Bear` re-enters an uptrend destroys the entire gain (drops back to 13.4% / 12.0%): the winners need multi-year compounding.
- **Single DD 45% cap 4** beats both Def A and Def B in both windows. *(Caveat: 2000–06 carries 47–51% Yahoo survivorship bias.)*

---

## 6. Out-of-sample tests: 2000–06 & Eurozone large caps (Check #3B)

| Variant | NQ 2000–03 (48 stocks) | NQ 2003–06 (57 stocks) | SPx 2000–03 (191 stocks) | Eurozone 2007–26 (79–83 stocks, vs DAX TR) |
|---|---|---|---|---|
| List held / Index start | 2.8% / −21.3% | 22.1% / 14.6% | 9.8% / −5.2% | 8.8% / 2.2% (STOXX50E) |
| DD 30%, cap 1 | 3.8% (+24.4) | 26.2% (+11.8) | 12.6% (+16.9) | 9.5% (+0.5 vs DAX) |
| DD 30%, cap 4 (spec) | 7.1% (+14.8) | 24.5% (+10.9) | 16.3% (+16.1) | 13.4% (+3.1 vs DAX) |
| Def A: skip leg 1 | 9.3% (+10.7) | 17.0% (+6.4) | 20.1% (+16.1) | 18.2% (+7.5 vs DAX) |
| Def B: same bear (<SMA200) | 14.1% (+14.8) | 10.2% (−1.2) | 36.3% (+33.4) | 23.7% (+11.9 vs DAX) |
| **Single DD 45%, cap 4** | **12.0% (+13.7)** | **31.6% (+16.9)** | **28.2% (+27.2)** | **18.4% (+6.0 vs DAX)** |
| **Single DD 50%, cap 4** | **12.2% (+13.0)** | **25.0% (+10.1)** | **32.3% (+31.1)** | **20.5% (+8.0 vs DAX)** |

- **Eurozone blue chips (2007–26)** mirror the US pattern cleanly: leg 1 barely beats DAX TR (+0.5 pt), while Def A (+7.5), DD 45% cap 4 (+6.0), DD 50% cap 4 (+8.0), and Def B (+11.9) all add substantial deployed IRR.
- **2000–03 dot-com bust:** skipping leg 1 or requiring −45%/−50% avoids buying the initial 2000 drop (`QQQ same days` improves from −20.6% to −0.7% / −1.7%).
- **2003–06 warning:** on Nasdaq, `Def B` fired only 9 trades and trailed QQQ (10.2% vs. 11.4%). On non-Nasdaq, `Def B` printed an extreme **104.8%** across 13 trades because two near-bankruptcy survivors happened to stay listed (`EHC` −99.5% → +4,923%, `ATI` −85.6% → +3,096%) while real bankruptcies disappeared from Yahoo.

---

## 7. Survivorship audit & delisted-zero stress test (Check #3C)

Missing S&P 500 members in Yahoo data (from `sp500-membership.csv`): **51.4%** in 2000–03, **47.2%** in 2003–06, **40.6%** in 2007–10, **30.8%** in 2011–14, **24.0%** in 2015–18, **12.5%** in 2019–22, **6.0%** in 2023–26. Missing distressed/bankrupt members include `ENRNQ`, `LEHMQ`, `BSC`, `WAMUQ`, `MTLQQ`, `SHLD`, `BBBY`, `SIVB`, `FRC`, and `SBNY`.

Sensitivity on the 25 random draws (2007–26) when traded stocks go to \$0 (100% loss of all buys in that stock):

| Universe | Variant | Index SD | 0 zeros | 1 zero/draw | 2 zeros/draw | Cost of 1st zero | Monte Carlo break-even $p^*$ |
|---|---|---|---|---|---|---|---|
| Nasdaq | Spec: DD 30% cap 4 | 16.8% | 22.5% | 19.0% | 15.7% | −3.5 pts | ~10.8% |
| Nasdaq | Def A: skip leg 1 | 15.1% | 30.3% | 20.1% | 4.6% | −10.2 pts | ~18.4% |
| Nasdaq | Def B: same bear (<SMA200) | 13.5% | 46.7% | **1.0%** | **−33.5%** | **−45.7 pts** | >25% |
| Nasdaq | Single DD 45% cap 4 | 17.4% | 27.0% | 17.2% | 1.9% | −9.8 pts | ~14.9% |
| Nasdaq | Systemic Def A (idx ≥ 15%) | 22.0% | 35.1% | −4.1% | −20.9% | −39.2 pts | ~13.2% |
| Non-Nasdaq | Spec: DD 30% cap 4 | 14.4% | 15.1% | 11.3% | 7.4% | −3.8 pts | ~1.4% |
| Non-Nasdaq | Def A: skip leg 1 | 14.8% | 15.1% | 1.0% | −11.2% | −14.2 pts | ~0.4% |
| Non-Nasdaq | Def B: same bear (<SMA200) | 15.4% | 14.1% | −21.2% | −50.0% | −35.4 pts | 0% (no edge) |
| Non-Nasdaq | Single DD 45% cap 4 | 15.8% | 18.7% | 4.3% | −24.6% | −14.5 pts | ~5.5% |
| Non-Nasdaq | **Systemic Def A (idx ≥ 15%)** | 18.7% | **27.9%** | 0.0% | −17.0% | −27.9 pts | **~11.3%** |

- **Concentration magnifies zero-risk:** the sparser the rule, the larger each zero's blow. In a 20-stock portfolio, `Def B` loses **45.7 points** from a single zeroed stock because calm periods only hold 1–3 names.
- **Unconstrained non-Nasdaq has almost no survivorship margin** ($p^* = 0.4\%–1.4\%$): a realistic ~2–5% failure rate among double-crashed S&P 500 stocks erases it completely. Adding either the **systemic index filter** ($p^* = 11.3\%$) or **DD 45% cap 4** ($p^* = 5.5\%$) is required for a credible margin of safety.

---

## 8. Few, strong signals (outside-funded, separate from `Trend + Bear`)

When Comeback stays completely separate from `Trend + Bear` and is funded on demand from outside savings, idle cash is irrelevant. The right benchmark is whether each outside dollar put into a Comeback signal beats putting that exact same dollar into the index (`QQQ`, `SPY`, or `^GDAXI`) on that exact same day over a fixed **3-year holding period** (removing calendar-boundary XIRR artifacts like Dec 2018). Full 16-rule tables in [`out/strong-signals.md`](out/strong-signals.md).

### Cross-universe 3-year forward excess vs. index (same entry & exit dates)

`p*` is the unobserved stock-level bankruptcy rate (total −100% loss) at which the rule's 3-year mean return drops to the index's:

| Rule | 20-stock NQ pace | NQ 2007–26 3y ex (med) | SPx 2007–26 3y ex (med) | Euro 2007–26 3y ex (med) | 2000–06 NQ / SPx ex | Break-even $p^*$ NQ / SPx / EU |
|---|---|---|---|---|---|---|
| Spec: DD 30%, cap 4 (baseline) | 8.9/yr | −6.7% (−28.5%) | +4.9% (−6.3%) | +12.2% (+3.4%) | +39.5% / +53.5% | 0% / 3% / 8% |
| Def A: skip leg 1 (unconstrained) | 5.0/yr | −0.9% (−26.1%) | +15.9% (−4.8%) | +18.0% (+8.3%) | +25.6% / +60.5% | 0% / 9% / 11% |
| Idx < SMA 200 + Def A (legs 2–4) | 2.8/yr | +10.4% (−18.1%) | +27.8% (+5.0%) | +19.4% (+10.5%) | +32.0% / +67.4% | 5% / 15% / 12% |
| **Idx < SMA 200 + Def B (same bear, cap 2)** | **1.5/yr** | **+34.9% (−11.1%)** | **+37.5% (+8.4%)** | **+16.1% (+4.0%)** | **+37.3% / +214.4%** | **16% / 20% / 11%** |
| **Idx DD ≥ 15% (90d) + Def B (same bear, cap 2)** | **1.5/yr** | **+30.6% (−9.1%)** | **+45.3% (+19.4%)** | **+19.0% (+7.8%)** | **+28.4% / +223.5%** | **15% / 23% / 12%** |
| Idx DD ≥ 15% (90d) + DD 45%, cap 2 | 2.4/yr | +13.3% (−20.2%) | +27.8% (+5.6%) | +18.9% (+8.3%) | +69.5% / +111.9% | 7% / 15% / 12% |
| **Idx DD ≥ 15% (90d) + DD 50%, cap 2** | **1.8/yr** | **+20.4% (−14.9%)** | **+39.8% (+16.1%)** | **+22.9% (+8.1%)** | **+47.6% / +176.9%** | **10% / 20% / 14%** |
| Idx DD ≥ 20% (90d) + Def B (same bear, cap 2) | 1.3/yr | +28.1% (−11.1%) | +53.8% (+22.8%) | +16.1% (+5.7%) | +31.1% / +228.4% | 13% / 26% / 11% |

### Year-by-year outside cash demand on a 20-stock Nasdaq watchlist (2007–26)

| Period / metric | Spec 30% c4 | Idx≥15% + Def A | **Idx≥15% + Def B c2** | **Idx≥15% + DD 50% c2** | Idx≥20% + Def B c2 |
|---|---|---|---|---|---|
| 2008–09 (GFC) | 44.8 buys | 29.6 buys | **19.7 buys** | **17.3 buys** | 18.8 buys |
| 2011 (Euro debt sell-off) | 11.5 buys | 2.1 buys | **1.4 buys** | **1.4 buys** | 0 buys |
| 2012–19 (8 calm years total) | 39.3 buys | 1.1 buys | **0.4 buys** | **1.5 buys** | 0 buys |
| 2020 (COVID crash) | 17.9 buys | 7.3 buys | **1.9 buys** | **4.5 buys** | 1.6 buys |
| 2022–23 (rate-hike bear) | 27.9 buys | 12.5 buys | **5.0 buys** | **8.1 buys** | 4.7 buys |
| 2025 (tariff sell-off) | 9.9 buys | 5.5 buys | **1.9 buys** | **2.5 buys** | 1.8 buys |
| **Total buys over 20 years** | **177.0** | **60.9** | **30.4** | **35.5** | **26.8** |
| **Peak single-year bill (\$500/buy)** | **\$18,657** | **\$11,791** | **\$8,060** | **\$7,313** | **\$7,612** |
| **Normal bear-year bill (2020 / 2022 / 2025)** | \$5k–\$9k | \$2.8k–\$6k | **\$950–\$2,350** | **\$1,250–\$2,250** | \$800–\$2,200 |

### Practical takeaway for choosing between the two winners

- **`Idx DD ≥ 15% (90d) + Same-Bear 2 Beatdowns (cap 2)`** (or `Idx < SMA 200 + Same-Bear 2 Beatdowns, cap 2`) is the highest-conviction rule on US stocks: **~1.5 signals/year**, zero noise in bull years, **+30.6% to +34.9%** 3-year excess on Nasdaq (**+10% to +13%** even after 10% unobserved zeros), **+38% to +45%** outside Nasdaq (55%–58% of individual trades beat SPY).
- **`Idx DD ≥ 15% (90d) + Single DD 50% (cap 2)`** is the simpler rule with zero extra state machine: **~1.8 signals/year**, lowest peak crash bill (\$7,313 in 2008), stronger in Europe (+22.9% vs. +19.0%) and the 2000–06 dot-com bust (+47.6% vs. +28.4%), and slightly lower on 2007–26 Nasdaq (+20.4% vs. +30.6%, break-even $p^* = 10\%$).
- **Both require buying the basket, not cherry-picking 1 stock:** capping at **2 buys per stock** limits any single bankruptcy loss, while funding every signal across a 20-stock watchlist during a crash captures the convex winners that drive the mean excess over QQQ.

## Ideas to test next

1. **Test on a curated / quality-filtered watchlist** (e.g., excluding unprofitable or high-debt firms before the crash, or testing on the leaders list) to see if median 3-year excess on Nasdaq turns positive and zombie rates fall further.
2. **Exit / hold horizon check:** compare holding forever vs. selling after 3–5 years or trailing stops once recovered above SMA 200 (including tax drag).
3. **Survivorship-free check:** validate `Idx DD ≥ 15% + Same-Bear 2 Beatdowns (cap 2)` and `Idx DD ≥ 15% + DD 50% (cap 2)` against historical S&P 500 delisted-inclusive data (e.g., Norgate / Sharadar) if acquired later.

## Comeback v1: the app's template on random lists

The app's *Comeback* template, through `research/backtest`. Its spec and conclusion were removed on 2026-12-14 (in git history); [v1-report.md](v1-report.md) is the write-up. Its runs in `research/out/comeback-*` still feed [research/combined/](../combined/README.md).

**The comeback on random Nasdaq lists:** `python research/comeback/nasdaq_draws.py [--draws 5] [--size 20] [--per-trade 200]` draws random lists from each period's S&P 500 members listed on the Nasdaq, runs the comeback with every signal paid, and compares it with the list bought at the period's start and with QQQ (`research/out/comeback-nasdaq-draws.md`); `--edge 10` keeps only lists that end 10% above the period's average member, drawing again otherwise (`research/out/comeback-nasdaq-draws-edge10.md`). `--repeat` lets a stock buy again: a comeback ends with its trade, and a new 30% fall from the highest close since then, below the SMA 200, followed by a new turn, buys again (the backtest's `"repeat": true`; `out/comeback-nasdaq-draws[-edge10]-repeat.md`); `--cap 4` caps the comebacks a stock). `--market other` draws from the S&P 500 members not listed on the Nasdaq instead and compares with SPY (`research/out/comeback-sp500x-draws*.md`).
