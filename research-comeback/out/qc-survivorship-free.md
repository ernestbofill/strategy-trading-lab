# Comeback v2: QuantConnect Cloud Survivorship-Bias-Free Study (2000–2026)

Ran [`qc_comeback_v2.py`](../qc_comeback_v2.py) inside QuantConnect Cloud (LEAN Engine `v2.5.0.0.18331`) on AlgoSeek's delisted-inclusive US Equities daily dataset (1998–2026, adjusted OHLCV + actual `Delisting` events), Morningstar point-in-time fundamentals, and QuantConnect US ETF Constituents (`QQQ` from June 2009). All raw market data stayed inside QuantConnect Cloud per ToS §2.6.

Exact `comeback.spec.md` rules:
- Crash gate: `QQQ`/`SPY` closed ≤ −15% below 252d high at least once in last 90 trading days (splicing cash index `NDX` before `QQQ` has 252 bars)
- Stock checks (today's adjusted close): ≤ −60% below 252d high, ≥ +10% above 90d low, `vol5/vol50 ≥ 1.2`
- Fresh `False -> True` transition, 1-year (365-day) repeat cooldown per stock, `$200`/buy at next trading day's open, 0.2% cost each way, fixed time exit (default **18 months** / 548d; 12m / 24m / 36m tracked in parallel) or immediate close on `Delisting` events.

---

## Executive Summary: Yahoo Baseline vs. QuantConnect Survivorship-Free (18m Exit)

| Pool & Window | Source | Buys (delist) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---:|---:|---:|---:|---:|
| **Nasdaq 2000–02** | Yahoo (survivors) | 33 | +11.1% / −19.9% | −24.8% | 39% / 73% | 6.0% vs −13.2% (+19.2) |
| **Nasdaq 2000–02** | **QC `NASDAQ_TOP100`** | **125 (1)** | **−9.5% / −43.0%** | **−24.2%** | **32% / 45%** | **−4.7% vs −13.2% (+8.5)** |
| **Nasdaq 2007–26** | Yahoo (S&P 500 NQ) | 57 | +95.7% / +81.8% | +49.2% | 77% / 56% | 53.0% vs 25.9% (+27.1) |
| **Nasdaq 2007–26** | **QC `NASDAQ_TOP100`** | **63 (1)** | **+58.8% / +57.1%** | **+46.7%** | **79% / 51%** | **49.2% vs 29.1% (+20.1)** |
| **Official `QQQ` 2010–26** | **QC `QQQ_ETF`** | **31 (0)** | **+38.7% / +17.0%** | **+46.2%** | **55% / 29%** | **20.3% vs 24.4% (−4.1)** |
| **Official `QQQ ∩ SPY` 2010–26** | **QC `QQQ_AND_SPY`** | **17 (0)** | **+67.8% / +61.9%** | **+57.9%** | **65% / 35%** | **24.5% vs 29.2% (−4.7)\*** |
| **Official `QQQ ∩ SPY` 2020–26** | **QC `QQQ_AND_SPY`** | **13 (0)** | **+77.7% / +77.0%** | **+63.1%** | **69% / 38%** | **53.0% vs 45.3% (+7.6)** |
| **Nasdaq 2000–26 (27y)** | Yahoo (survivors) | 91 | +67.4% / +51.4% | — | 64% / 63% | 18.6% vs 5.5% (+13.1) |
| **Nasdaq 2000–26 (27y)** | **QC `NASDAQ_TOP100`** | **195 (3)** | **+13.6% / −10.1%** | **+0.0%** | **48% / 47%** | **4.4% vs 0.0% (+4.4)** |
| **Non-Nasdaq 2000–02** | Yahoo (survivors) | 24 | +24.8% / +6.8% | −0.1% | 62% / 62% | 14.7% vs −0.1% (+14.7) |
| **Non-Nasdaq 2000–02** | **QC `US_TOP500_NON_NASDAQ`** | **86 (2)** | **+19.3% / −4.4%** | **−1.5%** | **48% / 49%** | **10.1% vs −0.9% (+11.0)** |
| **Non-Nasdaq 2007–26** | Yahoo (S&P 500 non-NQ) | 172 | +105.0% / +89.0% | — | 85% / 74% | 43.3% vs 18.5% (+24.8) |
| **Non-Nasdaq 2007–26** | **QC `US_TOP500_NON_NASDAQ`** | **240 (5)** | **+73.0% / +64.3%** | **+34.0%** | **84% / 69%** | **40.7% vs 18.1% (+22.6)** |
| **Official `SPY` 2010–26** | **QC `SPY_ETF`** | **108 (7)** | **+106.9% / +89.3%** | **+57.3%** | **80% / 60%** | **41.5% vs 29.7% (+11.8)** |
| **Official `SPY` 2020–26** | **QC `SPY_ETF`** | **93 (6)** | **+121.5% / +94.5%** | **+61.6%** | **84% / 63%** | **87.3% vs 44.5% (+42.8)** |
| **2008–09 GFC (zero Morningstar)** | **QC `GFC_2008_COARSE`** | **302 (17)** | **+55.4% / +45.0%** | **+22.1%** | **72% / 64%** | **32.3% vs 14.1% (+18.2)** |
| **Non-Nasdaq 2000–26 (27y)** | **QC `US_TOP500_NON_NASDAQ`** | **332 (7)** | **+58.7% / +50.0%** | **+24.7%** | **75% / 64%** | **21.0% vs 9.9% (+11.2)** |

*\*On `QQQ_AND_SPY` (2010–26), total dollar profit beat `QQQ` (`+$2,305` vs `+$1,969` on 17 × `$200` buys; +67.8% avg / +61.9% med vs +57.9% `QQQ`), and every 2020–26 crash year (`2020`, `2022`, `2025`) beat `QQQ` (+7.6 pts IRR). The full-period XIRR trailed (`24.5%` vs `29.2%`) solely because the very first trade in `2011` (`−58.3%`) sits 9–14 years earlier than the 13 `2020–25` winners and dominates multi-decade XIRR discounting.*

### Key Conclusions

1. **Official `SPY_ETF` (full S&P 500, 2010–26, zero survivorship bias, zero Morningstar dependency) is the strongest, cleanest pool:** Across **108 buys** (with zero 2008 GFC boost and absorbing **every major S&P 500 collapse** — `CHK` −97.3%, `FRC` −93.9%, `DISH` −61.1%, `SIVB` −54.8%, `SBNY` −49.7%), `Comeback v2` at 18m returned **41.5% vs. 29.7% `SPY` (+11.8 pts/yr)**, **+106.9% avg / +89.3% med** vs. +57.3% `SPY`, **80% win / 60% beat**, and **87.3% vs. 44.5% (+42.8 pts)** in 2020–26. It beat `SPY` in `2010`, `2012`, `2020` (58 buys, 100% win, +166.9% avg), `2022` (+3.1 pts), and `2025` (+49.1 pts). Rotating 18m proceeds into `SPY` (held to `2026-09-15` on `$21,600` invested) compounded at **20.6% pre-tax ($90,460)** and **19.1% after 20% tax ($80,871)** vs. **17.5% ($71,699)** for `SPY` held to end (**+3.1 pts/yr pre-tax / +1.6 pts/yr after tax**; **+2.2 to +2.6 pts/yr after tax** at 12m/24m/36m). Peak open load was **63 lots ($12,600)** with only **−27.0% worst open MTM**, and **18 months** was the #1 exit horizon on held IRR (`12m`: +9.6 → `18m`: **+11.8** → `24m`: +11.2 → `36m`: +9.4).
2. **Official `QQQ_ETF` trailed `QQQ` over 2010–26 (−4.1 pts/yr), and S&P 500 membership (`QQQ_AND_SPY`) explained why:**
   - Raw `QQQ_ETF` (31 buys, 2010–26) returned **20.3% vs. 24.4% `QQQ` (−4.1 pts)**, +38.7% avg / +17.0% med, only 29% beat `QQQ` (2022: 18 buys, −10.7% med, −4.5 pts; 2025: −30.3 pts).
   - Restricting `QQQ` to stocks **also in `SPY`** (`QQQ_AND_SPY`, 70–87 stocks, 17 buys) removed the non-S&P-500 2021-bubble IPOs and foreign ADRs: median return jumped from **+17.0% → +61.9%**, average trade jumped from **+38.7% → +67.8%** (beating `QQQ`'s +57.9%), and **2020–26** flipped from **−3.5 pts → +7.6 pts** (`2020` +8.2, `2022` +4.8, `2025` +20.9). However, with only **17 buys in 17 years**, a single `2011` loser (`−58.3%`) still pulled full-window XIRR to −4.7 pts, showing the concentration risk of a tiny ~80-stock Nasdaq pool vs. the 500-stock `SPY_ETF` pool.
3. **2008 alone carried almost the entire 20-year `NASDAQ_TOP100` edge:** On `NASDAQ_TOP100` (2000–26, 195 buys), 2007–26 beat `QQQ` by **+20.1 pts/yr** (49.2% vs. 29.1%)—but **2008** (26 buys, 100% win, 85% beat, +28.7 pts) accounted for virtually all of it.
4. **2000–02 dot-com survivorship bias was severe on Nasdaq, much milder outside Nasdaq:** On `NASDAQ_TOP100`, 2000–02 expanded from 33 → **125 buys**, cutting 18m IRR from +6.0% → **−4.7%** (vs. −13.2% `QQQ`; 2001: −60.7% avg, **2% win**; peak **82 lots / $16,400**, **−57.8% MTM**; 36m barely broke even at +0.8% IRR / −32.3% med). On `US_TOP500_NON_NASDAQ`, 2000–02 stayed solidly positive (**10.1% vs. −0.9% `SPY`, +11.0 pts** across 86 buys).
5. **Broad non-Nasdaq (`US_TOP500_NON_NASDAQ`, 2000–26, 332 buys) reinforced `SPY_ETF`'s long-term edge:** **21.0% vs. 9.9% `SPY` (+11.2 pts/yr, +50.0% med)** across all 27 years (2007–26: **+22.6 pts**).
6. **Closed the pre-2010 Morningstar gap (`GFC_2008_COARSE`, zero Morningstar filter) — edge survived every 2008 bank failure:** Our coarse dollar-volume audit confirmed Morningstar dropped fundamental rows for **11 of 14** iconic 2008 failures (`LEH`, `BSC`, `WM`, `WB`, `MER`, `CFC`, `GM`, `FNM`, `FRE`, `CIT`, `ABK`) even though every single one ranked organically in the Jan 1, 2008 `top500`. After absorbing **all 17 delistings** (incl. `LEH` −99.5%, `WM` −98.9%, `NT` −97.3%, `CC` −94.2%, `GM` −93.3%, `NCC` −79.8%, `SOV` −70.1%, `WB` −63.4%, `MER` −57.9%) plus `CIT` (−95.9%), `AIG` (−94.1%), `FNM` (−92.6%), `FRE` (−90.9%), and `ABK` (−87.9%), the 2008–09 GFC edge took only a **23% haircut** from Run 2's +23.5 pts down to **+18.2 pts/yr** (**32.3% vs. 14.1% `SPY`** across 302 buys, +55.4% avg / +45.0% med, 72% win / 64% beat; **+18.0 pts** with `$0` delisting floor; **Rotate → `SPY` 16.2% vs. 11.1%, +5.1 pts/yr after 20% tax**). Nearly all total wipeouts were Financials, directly reinforcing the case for a 25%–30% sector cap.

---

## Run 1: `NASDAQ_TOP100` vs. `QQQ` (2000–2026)

- Backtest ID: `b5dfa920e6018ec218538077bdae54ac` (54,695,790 data points, 249.7s; data through `2026-09-15`)
- Pool sizes: `100` every Jan 1 from 1999 to 2026 (top 100 unique Nasdaq non-financials by point-in-time market cap)
- Total buys: **195** | 18m active days: `4,721 / 6,714` (70%) | Peak 18m open: **82 lots ($16,400 on `2001-10-09`)** | Worst open MTM: **−57.8% (61 lots on `2002-07-02`)**

### Key Windows (18m exit)

| Window | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2000–02 Dot-Com | 125 (1 delist / 0 ≤−70%) | −9.5% / −43.0% | −24.2% | 32% / 45% | −4.7% vs −13.2% (+8.5) |
| — 2000 entries | 40 (0 delist / 0 ≤−70%) | −40.8% / −59.7% | −59.9% | 25% / 50% | −28.6% vs −45.3% (+16.7) |
| — 2001 entries | 47 (0 delist / 0 ≤−70%) | −60.7% / −65.6% | −42.0% | 2% / 26% | −44.5% vs −29.3% (−15.2) |
| — 2002 entries | 38 (1 delist / 0 ≤−70%) | +86.6% / +77.5% | +35.3% | 76% / 63% | 45.9% vs 21.1% (+24.8) |
| 2007–26 (20y baseline window) | 63 (1 delist / 0 ≤−70%) | +58.8% / +57.1% | +46.7% | 79% / 51% | 49.2% vs 29.1% (+20.1) |
| 2007–26 ($0 floor on ≤−70% delist) | 63 (1 delist / 0 ≤−70%) | +58.8% / +57.1% | +46.7% | 79% / 51% | 49.2% vs 29.1% (+20.1) |
| 2008–09 GFC only | 34 (1 delist / 0 ≤−70%) | +84.7% / +83.3% | +48.2% | 94% / 74% | 50.5% vs 29.6% (+20.9) |
| 2020–26 Recent crashes | 25 (0 delist / 0 ≤−70%) | +23.5% / +17.0% | +47.6% | 64% / 20% | 15.5% vs 31.3% (−15.8) |
| Full run (all years) | 195 (3 delist / 0 ≤−70%) | +13.6% / −10.1% | +0.0% | 48% / 47% | 4.4% vs 0.0% (+4.4) |

### Exit Horizon Comparison

| Cohort & Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2007–26 @ 12m | 63 (0 delist / 0 ≤−70%) | +40.5% / +45.1% | +30.4% | 67% / 56% | 56.1% vs 33.5% (+22.6) |
| 2007–26 @ 18m | 63 (1 delist / 0 ≤−70%) | +58.8% / +57.1% | +46.7% | 79% / 51% | 49.2% vs 29.1% (+20.1) |
| 2007–26 @ 24m | 63 (1 delist / 0 ≤−70%) | +79.6% / +69.6% | +65.2% | 71% / 52% | 39.6% vs 29.0% (+10.6) |
| 2007–26 @ 36m | 63 (1 delist / 0 ≤−70%) | +114.7% / +80.3% | +83.9% | 75% / 56% | 27.5% vs 22.3% (+5.2) |
| 2000–02 @ 12m | 125 (1 delist / 0 ≤−70%) | −11.4% / −28.0% | −20.3% | 32% / 46% | −7.8% vs −15.5% (+7.7) |
| 2000–02 @ 18m | 125 (1 delist / 0 ≤−70%) | −9.5% / −43.0% | −24.2% | 32% / 45% | −4.7% vs −13.2% (+8.5) |
| 2000–02 @ 24m | 125 (3 delist / 1 ≤−70%) | −15.3% / −44.5% | −21.8% | 27% / 42% | −6.2% vs −9.5% (+3.3) |
| 2000–02 @ 36m | 125 (6 delist / 3 ≤−70%) | +2.8% / −32.3% | −10.6% | 36% / 42% | 0.8% vs −3.3% (+4.1) |

### By Entry Year (18m exit)

| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2000 | 40 (0) | −40.8% / −59.7% | −59.9% | 25% / 50% | −28.6% vs −45.3% (+16.7) |
| 2001 | 47 (0) | −60.7% / −65.6% | −42.0% | 2% / 26% | −44.5% vs −29.3% (−15.2) |
| 2002 | 38 (1) | +86.6% / +77.5% | +35.3% | 76% / 63% | 45.9% vs 21.1% (+24.8) |
| 2003 | 1 (1) | −51.1% / −51.1% | −0.1% | 0% / 0% | −99.9% vs −1.1% (−98.8) |
| 2004 | 4 (0) | +72.4% / +17.1% | +15.2% | 75% / 75% | 45.7% vs 9.9% (+35.8) |
| 2006 | 2 (0) | −44.7% / −44.7% | +14.4% | 0% / 0% | −34.2% vs 9.4% (−43.5) |
| 2008 | 26 (1) | +97.1% / +92.7% | +45.0% | 100% / 85% | 56.5% vs 27.8% (+28.7) |
| 2009 | 8 (0) | +44.3% / +47.7% | +58.7% | 75% / 38% | 27.3% vs 35.8% (−8.5) |
| 2011 | 3 (0) | −6.9% / −58.3% | +26.1% | 33% / 33% | −4.6% vs 16.6% (−21.3) |
| 2016 | 1 (0) | +258.4% / +258.4% | +34.3% | 100% / 100% | 133.7% vs 21.7% (+112.0) |
| 2020 | 2 (0) | +50.8% / +50.8% | +116.9% | 100% / 0% | 31.3% vs 67.2% (−35.8) |
| 2022 | 20 (0) | +28.1% / +14.4% | +38.6% | 65% / 20% | 17.1% vs 23.5% (−6.4) |
| 2023 | 1 (0) | −94.1% / −94.1% | +70.8% | 0% / 0% | −84.7% vs 42.6% (−127.2) |
| 2025 | 2 (0) | +9.2% / +9.2% | +56.1% | 50% / 50% | 6.3% vs 36.7% (−30.3) |

Delisted before 18m (3 of 195): `RATL` (`2002-07-05 -> 2003-02-21`, +23.8% vs −1.9% QQQ), `BMM` (`2003-07-10 -> 2003-08-19`, −51.1% vs −0.1%), `JAVA` (`2008-10-14 -> 2010-01-27`, +57.1% vs +23.1%).

---

## Run 2: `US_TOP500_NON_NASDAQ` vs. `SPY` (2000–2026)

- Backtest ID: `450b38b3983ae654614ff7f732a6d646` (56,928,609 data points, 350.3s; data through `2026-09-15`)
- Pool sizes: `346–389` non-Nasdaq stocks out of top 500 unique US companies every Jan 1 (1999–2026)
- Total buys: **332** | 18m active days: `4,304 / 6,714` (64%) | Peak 18m open: **177 lots ($35,400 on `2009-08-17`)** | Worst open MTM: **−43.0% (104 lots on `2008-11-20`)**

### Key Windows (18m exit)

| Window | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2000–02 Dot-Com | 86 (2 delist / 0 ≤−70%) | +19.3% / −4.4% | −1.5% | 48% / 49% | 10.1% vs −0.9% (+11.0) |
| — 2000 entries | 5 (0 delist / 0 ≤−70%) | +14.8% / −4.1% | −23.2% | 40% / 80% | 9.6% vs −16.0% (+25.7) |
| — 2001 entries | 41 (2 delist / 0 ≤−70%) | −36.5% / −53.1% | −22.4% | 27% / 32% | −26.0% vs −15.8% (−10.2) |
| — 2002 entries | 40 (0 delist / 0 ≤−70%) | +76.9% / +51.0% | +22.8% | 70% / 62% | 43.6% vs 13.5% (+30.0) |
| 2007–26 (20y baseline window) | 240 (5 delist / 2 ≤−70%) | +73.0% / +64.3% | +34.0% | 84% / 69% | 40.7% vs 18.1% (+22.6) |
| 2007–26 ($0 floor on ≤−70% delist) | 240 (5 delist / 2 ≤−70%) | +72.9% / +64.3% | +34.0% | 84% / 69% | 40.6% vs 18.1% (+22.5) |
| 2008–09 GFC only | 178 (1 delist / 1 ≤−70%) | +70.0% / +60.1% | +27.6% | 87% / 74% | 40.8% vs 17.2% (+23.5) |
| 2020–26 Recent crashes | 58 (4 delist / 1 ≤−70%) | +85.8% / +82.6% | +54.0% | 78% / 57% | 76.3% vs 41.3% (+35.0) |
| Full run (all years) | 332 (7 delist / 2 ≤−70%) | +58.7% / +50.0% | +24.7% | 75% / 64% | 21.0% vs 9.9% (+11.2) |
| Full run ($0 floor on ≤−70% delist) | 332 (7 delist / 2 ≤−70%) | +58.6% / +50.0% | +24.7% | 75% / 64% | 21.0% vs 9.9% (+11.2) |

### Exit Horizon Comparison

| Cohort & Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2007–26 @ 12m | 240 (5 delist / 2 ≤−70%) | +58.1% / +53.2% | +23.7% | 81% / 74% | 51.4% vs 19.3% (+32.0) |
| 2007–26 @ 18m | 240 (5 delist / 2 ≤−70%) | +73.0% / +64.3% | +34.0% | 84% / 69% | 40.7% vs 18.1% (+22.6) |
| 2007–26 @ 24m | 240 (8 delist / 3 ≤−70%) | +94.4% / +72.2% | +42.1% | 80% / 66% | 35.3% vs 16.8% (+18.5) |
| 2007–26 @ 36m | 240 (13 delist / 3 ≤−70%) | +98.9% / +71.2% | +48.6% | 79% / 61% | 23.2% vs 13.3% (+9.9) |
| 2000–02 @ 12m | 86 (2 delist / 0 ≤−70%) | +11.1% / −10.8% | −1.5% | 47% / 44% | 8.9% vs −1.3% (+10.2) |
| 2000–02 @ 18m | 86 (2 delist / 0 ≤−70%) | +19.3% / −4.4% | −1.5% | 48% / 49% | 10.1% vs −0.9% (+11.0) |
| 2000–02 @ 24m | 86 (2 delist / 0 ≤−70%) | +25.2% / −3.1% | +2.4% | 49% / 52% | 10.5% vs 1.1% (+9.4) |
| 2000–02 @ 36m | 86 (2 delist / 0 ≤−70%) | +66.7% / +16.2% | +16.5% | 58% / 48% | 17.5% vs 5.1% (+12.5) |

### By Entry Year (18m exit)

| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2000 | 5 (0) | +14.8% / −4.1% | −23.2% | 40% / 80% | 9.6% vs −16.0% (+25.7) |
| 2001 | 41 (2) | −36.5% / −53.1% | −22.4% | 27% / 32% | −26.0% vs −15.8% (−10.2) |
| 2002 | 40 (0) | +76.9% / +51.0% | +22.8% | 70% / 62% | 43.6% vs 13.5% (+30.0) |
| 2003 | 6 (0) | +49.6% / +45.1% | +26.6% | 100% / 67% | 30.6% vs 16.9% (+13.7) |
| 2008 | 130 (1) | +57.4% / +47.5% | +20.7% | 85% / 69% | 34.2% vs 13.2% (+21.0) |
| 2009 | 48 (0) | +104.1% / +106.2% | +46.0% | 94% / 85% | 60.7% vs 28.5% (+32.1) |
| 2011 | 3 (0) | +19.3% / −22.4% | +34.4% | 33% / 33% | 11.8% vs 21.7% (−9.9) |
| 2019 | 1 (0) | +31.7% / +31.7% | +24.3% | 100% / 100% | 20.1% vs 15.5% (+4.6) |
| 2020 | 29 (1) | +161.2% / +141.3% | +83.9% | 100% / 83% | 90.7% vs 50.8% (+39.9) |
| 2022 | 22 (1) | +9.2% / +7.0% | +20.7% | 59% / 32% | 6.1% vs 13.6% (−7.6) |
| 2023 | 4 (1) | +31.2% / −2.4% | +32.8% | 50% / 25% | 20.9% vs 26.8% (−5.9) |
| 2025 | 3 (1) | −8.6% / −38.3% | +36.6% | 33% / 33% | −6.5% vs 30.4% (−36.9) |

Delisted before 18m (7 of 332): `SCI` (`2001-03-16 -> 2001-12-07`, +82.4%), `CPQ` (`2001-09-26 -> 2002-05-04`, +26.0%), `NCC` (`2008-03-19 -> 2009-01-01`, −79.8%), `CXO` (`2020-03-16 -> 2021-01-16`, +76.4%), `SIVB` (`2022-11-11 -> 2023-03-28`, −54.8%), `FRC` (`2023-03-15 -> 2023-05-03`, −93.9%), `SGD` (`2025-05-05 -> 2025-12-19`, −69.6%).

---

## Run 3: `QQQ_ETF` vs. `QQQ` (Official Constituents, 2010–2026)

- Backtest ID: `d4f7e146bc4b801c98cb739dd05d94e7` (854,377 data points, 45.0s; data through `2026-09-15`)
- Pool sizes: `97–107` official `QQQ` holdings each Jan 1 (2009–2026); zero Morningstar dependency
- Total buys: **31** | 18m active days: `2,483 / 4,199` (59%) | Peak 18m open: **19 lots ($3,800 on `2023-01-24`)** | Worst open MTM: **−40.6% (3 lots on `2012-07-11`)**

### Exit Horizon Comparison (2010–26)

| Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 12m | 31 (0) | +33.3% / +29.6% | +26.3% | 52% / 52% | 18.9% vs 25.5% (−6.6) |
| **18m (spec default)** | **31 (0)** | **+38.7% / +17.0%** | **+46.2%** | **55% / 29%** | **20.3% vs 24.4% (−4.1)** |
| 24m | 31 (0) | +63.0% / +3.8% | +62.8% | 55% / 32% | 26.2% vs 25.0% (+1.2) |
| 36m | 31 (0) | +86.9% / +14.9% | +83.2% | 55% / 32% | 30.2% vs 22.6% (+7.6) |

### By Entry Year (18m exit)

| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2011 | 3 (0) | +0.6% / −42.7% | +26.0% | 33% / 33% | 0.4% vs 16.6% (−16.2) |
| 2016 | 2 (0) | +89.7% / +89.7% | +36.3% | 50% / 50% | 54.2% vs 22.9% (+31.4) |
| 2019 | 1 (0) | +21.7% / +21.7% | +63.6% | 100% / 0% | 14.0% vs 38.7% (−24.7) |
| 2020 | 4 (0) | +120.7% / +107.6% | +105.0% | 100% / 50% | 69.4% vs 61.2% (+8.2) |
| 2022 | 18 (0) | +28.0% / −10.7% | +34.6% | 50% / 22% | 16.6% vs 21.1% (−4.5) |
| 2023 | 1 (0) | −9.4% / −9.4% | +61.9% | 0% / 0% | −6.4% vs 37.8% (−44.1) |
| 2025 | 2 (0) | +9.2% / +9.2% | +56.1% | 50% / 50% | 6.3% vs 36.7% (−30.3) |

---

## Run 4: `SPY_ETF` vs. `SPY` (Official S&P 500 Constituents, 2010–2026)

- Backtest ID: `b97a751b633e123f12c2a372b6b820de` (3,906,312 data points, 151.8s; data through `2026-09-15`)
- Pool sizes: `497–504` official `SPY` holdings each Jan 1 (2009–2026); zero Morningstar dependency
- Total buys: **108** | 18m active days: `2,601 / 4,199` (62%) | Peak 18m open: **63 lots ($12,600 on `2020-05-11`)** | Worst open MTM: **−27.0% (25 lots on `2020-03-18`)**

### Key Windows & Exit Horizon Comparison (2010–26)

| Window / Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2010–26 @ 12m | 108 (5 delist / 1 ≤−70%) | +94.9% / +88.2% | +40.6% | 75% / 70% | 41.2% vs 31.6% (+9.6) |
| **2010–26 @ 18m (spec default)** | **108 (7 delist / 2 ≤−70%)** | **+106.9% / +89.3%** | **+57.3%** | **80% / 60%** | **41.5% vs 29.7% (+11.8)** |
| 2010–26 @ 18m ($0 floor on ≤−70%) | 108 (7 delist / 2 ≤−70%) | +106.8% / +89.3% | +57.3% | 80% / 60% | 41.5% vs 29.7% (+11.8) |
| 2020–26 @ 18m | 93 (6 delist / 1 ≤−70%) | +121.5% / +94.5% | +61.6% | 84% / 63% | 87.3% vs 44.5% (+42.8) |
| 2010–26 @ 24m | 108 (8 delist / 2 ≤−70%) | +133.9% / +90.8% | +63.2% | 78% / 56% | 37.0% vs 25.8% (+11.2) |
| 2010–26 @ 36m | 108 (9 delist / 2 ≤−70%) | +131.7% / +79.4% | +64.1% | 74% / 51% | 28.7% vs 19.2% (+9.4) |

### By Entry Year (18m exit)

| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2010 | 1 (0) | +128.5% / +128.5% | +18.4% | 100% / 100% | 73.2% vs 11.9% (+61.4) |
| 2011 | 6 (0) | +17.6% / +3.5% | +33.3% | 50% / 33% | 11.0% vs 21.0% (−10.0) |
| 2012 | 3 (0) | +52.0% / +58.5% | +32.8% | 67% / 67% | 32.5% vs 20.7% (+11.8) |
| 2018 | 1 (1) | −97.3% / −97.3% | +32.2% | 0% / 0% | −90.4% vs 19.8% (−110.1) |
| 2019 | 4 (0) | −10.8% / −12.1% | +26.9% | 50% / 25% | −7.4% vs 17.2% (−24.6) |
| 2020 | 58 (2) | +166.9% / +152.7% | +80.9% | 100% / 78% | 93.5% vs 49.3% (+44.2) |
| 2022 | 24 (2) | +33.0% / +5.7% | +27.5% | 54% / 33% | 21.2% vs 18.1% (+3.1) |
| 2023 | 6 (2) | +36.8% / +11.4% | +29.6% | 50% / 50% | 24.3% vs 26.4% (−2.2) |
| 2025 | 5 (0) | +120.1% / +82.1% | +39.6% | 80% / 60% | 76.2% vs 27.1% (+49.1) |

Delisted before 18m (7 of 108): `CHK` (`2018-12-31 -> 2020-07-18`, −97.3%), `CXO` (`2020-03-16 -> 2021-01-16`, +76.4%), `NBL` (`2020-03-16 -> 2020-10-06`, +41.3%), `DISH` (`2022-11-08 -> 2023-12-30`, −61.1%), `SIVB` (`2022-11-11 -> 2023-03-28`, −54.8%), `SBNY` (`2023-01-23 -> 2023-03-28`, −49.7%), `FRC` (`2023-03-15 -> 2023-05-03`, −93.9%).

### Rotate → `SPY` Compounding (Pre-Tax & After 20% Tax, Held to `2026-09-15`)

- Re-run backtest ID: `1d0b9b06d2b90f31986c09779ba9d78d` (`$21,600` total invested across 108 buys; same deposit dates as `SPY` held-to-end; 20% realized gains tax deducted on profitable exits before rotating proceeds into `SPY`)

| Exit | Buys | Rotate pre-tax IRR (end $) | Rotate after-20% tax IRR (end $) | SPY held-to-end IRR (end $) | Edge pre / tax |
|---|---:|---:|---:|---:|---:|
| Full run @ 12m | 108 | 21.1% ($93,985) | 19.7% ($84,500) | 17.5% ($71,699) | +3.6 / +2.2 |
| **Full run @ 18m (spec default)** | **108** | **20.6% ($90,460)** | **19.1% ($80,871)** | **17.5% ($71,699)** | **+3.1 / +1.6** |
| Full run @ 18m ($0 floor on ≤−70%) | 108 | 20.6% ($90,422) | 19.1% ($80,834) | 17.5% ($71,699) | +3.1 / +1.6 |
| Full run @ 24m | 108 | 21.7% ($98,487) | 20.1% ($87,063) | 17.5% ($71,699) | +4.2 / +2.6 |
| Full run @ 36m | 108 | 21.7% ($98,725) | 20.1% ($87,022) | 17.5% ($71,699) | +4.2 / +2.6 |

---

## Run 5: `QQQ_AND_SPY` vs. `QQQ` (Official `QQQ ∩ SPY` Overlap, 2010–2026)

- Backtest ID: `6ac30ebfb0f64909cbc16efaa6233f45` (2,275,929 data points, 49.7s; data through `2026-09-15`)
- Pool sizes: `65–87` official `QQQ` stocks that are *also* in `SPY` each Jan 1 (2009–2026); zero Morningstar dependency
- Total buys: **17** (0 delisted) | 18m active days: `2,399 / 4,199` (57%) | Peak 18m open: **8 lots ($1,600 on `2022-12-30`)** | Worst open MTM: **−18.1% (3 lots on `2022-06-30`)**

### Key Windows & Exit Horizon Comparison (2010–26)

| Window / Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2010–26 @ 12m | 17 (0) | +64.0% / +85.5% | +36.4% | 65% / 71% | 26.2% vs 32.3% (−6.1) |
| **2010–26 @ 18m (spec default)** | **17 (0)** | **+67.8% / +61.9%** | **+57.9%** | **65% / 35%** | **24.5% vs 29.2% (−4.7)** |
| **2020–26 @ 18m** | **13 (0)** | **+77.7% / +77.0%** | **+63.1%** | **69% / 38%** | **53.0% vs 45.3% (+7.6)** |
| 2010–26 @ 24m | 17 (0) | +99.6% / +41.0% | +71.4% | 59% / 41% | 28.1% vs 27.8% (+0.3) |
| 2010–26 @ 36m | 17 (0) | +107.0% / +57.5% | +87.7% | 59% / 35% | 21.6% vs 23.1% (−1.5) |

### By Entry Year (18m exit)

| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---|---|---|---|---|
| 2011 | 1 (0) | −58.3% / −58.3% | +27.5% | 0% / 0% | −44.1% vs 17.5% (−61.5) |
| 2016 | 2 (0) | +89.7% / +89.7% | +36.3% | 50% / 50% | 54.2% vs 22.9% (+31.4) |
| 2019 | 1 (0) | +21.7% / +21.7% | +63.6% | 100% / 0% | 14.0% vs 38.7% (−24.7) |
| 2020 | 4 (0) | +120.7% / +107.6% | +105.0% | 100% / 50% | 69.4% vs 61.2% (+8.2) |
| 2022 | 8 (0) | +54.7% / −11.2% | +43.1% | 50% / 25% | 30.8% vs 26.1% (+4.8) |
| 2025 | 1 (0) | +90.0% / +90.0% | +55.3% | 100% / 100% | 57.2% vs 36.3% (+20.9) |

---

## Run 6: `GFC_2008_COARSE` vs. `SPY` (2008–09 Financials Audit, Zero Morningstar Filter)

- Backtest ID: `1da6eadf9ea0ca9a2689fd13b679e1b3` (9,463,507 data points, 136.3s; window `2007-01-02` to `2011-12-31`)
- Pool sizes: `500–502` top US stocks by AlgoSeek coarse dollar volume (`price ≥ $5`, ETFs excluded, **zero** Morningstar `has_fundamental_data` filter) refreshed every Jan 1 (2007–2011)
- Total buys: **324** (302 in 2008–09 GFC) | 18m active days: `995 / 1,009` (99%) | Peak 18m open: **287 lots ($57,400 on `2009-07-22`)** | Worst open MTM: **−50.0% (179 lots on `2008-11-20`)**

### Key Windows & Exit Horizon Comparison

| Window / Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---:|---:|---:|---:|---:|
| **2008–09 GFC @ 18m (default)** | **302 (17 delist / 7 ≤−70%)** | **+55.4% / +45.0%** | **+22.1%** | **72% / 64%** | **32.3% vs 14.1% (+18.2)** |
| 2008–09 GFC @ 18m ($0 floor on ≤−70%) | 302 (17 delist / 7 ≤−70%) | +55.2% / +45.0% | +22.1% | 72% / 64% | 32.1% vs 14.1% (+18.0) |
| Full 2008–11 @ 12m | 324 (13 delist / 7 ≤−70%) | +34.9% / +33.3% | +13.6% | 67% / 62% | 33.6% vs 13.4% (+20.1) |
| Full 2008–11 @ 18m | 324 (17 delist / 7 ≤−70%) | +50.0% / +40.2% | +21.1% | 69% / 61% | 31.3% vs 14.1% (+17.2) |
| Full 2008–11 @ 24m | 324 (21 delist / 8 ≤−70%) | +64.3% / +48.4% | +29.3% | 66% / 57% | 28.8% vs 14.4% (+14.4) |
| Full 2008–11 @ 36m | 324 (34 delist / 12 ≤−70%) | +58.2% / +35.3% | +33.3% | 63% / 50% | 17.8% vs 11.2% (+6.7) |

### By Entry Year (18m exit)

| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |
|---|---:|---:|---:|---:|---:|
| 2008 | 216 (16 delist / 7 ≤−70%) | +39.7% / +29.7% | +13.4% | 66% / 60% | 23.8% vs 8.7% (+15.0) |
| 2009 | 86 (1 delist / 0 ≤−70%) | +94.7% / +85.1% | +44.2% | 88% / 76% | 56.4% vs 27.7% (+28.7) |
| 2010 | 3 (0) | −60.1% / −45.3% | +20.6% | 0% / 0% | −43.6% vs 13.4% (−57.0) |
| 2011 | 19 (0) | −18.4% / −21.2% | +5.3% | 21% / 16% | −55.9% vs 22.5% (−78.3) |

### Rotate → `SPY` Compounding (Pre-Tax & After 20% Tax, Held to `2011-12-31`)

| Exit | Buys | Rotate pre-tax IRR (end $) | Rotate after-20% tax IRR (end $) | SPY held-to-end IRR (end $) | Edge pre / tax |
|---|---:|---:|---:|---:|---:|
| **2008–09 GFC @ 18m** | **302** | **19.6% ($106,592)** | **16.2% ($97,296)** | **11.1% ($84,440)** | **+8.4 / +5.1** |
| 2008–09 GFC @ 18m ($0 floor) | 302 | 19.5% ($106,390) | 16.1% ($97,094) | 11.1% ($84,440) | +8.4 / +5.0 |
| Full run @ 12m | 324 | 17.1% ($104,513) | 14.3% ($96,861) | 11.2% ($89,157) | +6.0 / +3.1 |
| Full run @ 18m | 324 | 19.1% ($109,931) | 15.7% ($100,634) | 11.2% ($89,157) | +7.9 / +4.5 |
| Full run @ 24m | 324 | 19.8% ($111,974) | 16.0% ($101,530) | 11.2% ($89,157) | +8.6 / +4.8 |
| Full run @ 36m | 324 | 17.4% ($105,133) | 15.1% ($99,122) | 11.2% ($89,157) | +6.2 / +3.9 |

### 2008 Financials & Distressed Coarse Audit

Every iconic 2008 failure below ranked organically in the Jan 1, 2008 `top500` by coarse dollar volume; **11 of 14** had `has_fundamental_data == False` in Morningstar:

| Ticker | Jan 2008 coarse rank | Morningstar fund? | 2008–09 trade (18m vs. SPY) |
|---|---|---|---|
| `LEH` | `$405M/d` (`top500`) | **NO** | `2008-06-16 -> 2008-09-18` DELISTED **−99.5%** (SPY −14.1%) |
| `WM` | `$389M/d` (`top500`) | **NO** | `2008-01-23 -> 2008-09-27` DELISTED **−98.9%** (SPY −3.4%) |
| `CIT` | `$80M/d` (`top500`) | **NO** | `2008-01-28 -> 2009-07-30` TIME_548D **−95.9%** (SPY −23.4%) |
| `AIG` | `$562M/d` (`top500`) | Yes | `2008-07-17 -> 2010-01-20` TIME_548D **−94.1%** (SPY −5.6%) |
| `GM` | `$296M/d` (`top500`) | **NO** | `2008-09-15 -> 2009-06-02` DELISTED **−93.3%** (SPY −20.8%) |
| `FNM` | `$314M/d` (`top500`) | **NO** | `2008-03-12 -> 2009-09-14` TIME_548D **−92.6%** (SPY −19.2%) |
| `FRE` | `$205M/d` (`top500`) | **NO** | `2008-03-12 -> 2009-09-14` TIME_548D **−90.9%** (SPY −19.2%) |
| `ABK` | `$102M/d` (`top500`) | **NO** | `2008-01-23 -> 2009-07-27` TIME_548D **−87.9%** (SPY −20.4%) |
| `NCC` | `$96M/d` (`top500`) | Yes | `2008-03-19 -> 2009-01-01` DELISTED **−79.8%** (SPY −31.3%) |
| `WB` | `$536M/d` (`top500`) | **NO** | `2008-07-09 -> 2009-01-01` DELISTED **−63.4%** (SPY −28.4%) |
| `MBI` | `$178M/d` (`top500`) | Yes | `2008-01-23 -> 2009-07-27` TIME_548D **−63.1%** (SPY −20.4%) |
| `MER` | `$669M/d` (`top500`) | **NO** | `2008-07-17 -> 2009-01-01` DELISTED **−57.9%** (SPY −27.1%) |
| `CFC` | `$190M/d` (`top500`) | **NO** | `2008-05-06 -> 2008-07-01` DELISTED **−16.5%** (SPY −8.6%) |
| `BSC` | `$215M/d` (`top500`) | **NO** | `2008-03-19 -> 2008-05-31` DELISTED **+33.5%** (SPY +4.5%) |

Additional organic delistings caught in `top500` (not in audit list): `NT` (−97.3%), `CC` (−94.2%), `SOV` (−70.1%), `ALD` (−14.2%), `CTX` (−11.1%), `UBB` (+14.9%), `ESV` (+50.1%), `JAVA` (+57.1%), `PCZ` (+79.2%).

---

## Run 7: Updated Spec Retest — `SPY_ETF` (`24m` Exit, `18m` Cooldown, `30%` Sector Cap, 2010–2026)

- Backtest ID: `5e5a5d171a7ff5dbb6a219577355597a` (3,906,521 data points, 146.6s; data through `2026-09-15`)
- Config: `exit=24m (730d)` | `cooldown=18m (548d)` | `sector_cap=30% (min 3 lots, ranked by 50d avg dollar volume)`
- Sector lookup coverage: `113` Morningstar, `0` fallback, `7` unknown (`94%` direct Morningstar coverage)
- Total buys: **93** (uncapped: **108**, cap-blocked: **27**, of which 12 later re-entered on fresh signals) | 24m active days: `2,944 / 4,199` (70%)
- Peak 24m open: **55 lots ($11,000 on `2020-06-02`)** vs. uncapped **62 lots ($12,400 on `2020-05-11`)** | Worst open MTM: **−30.0%** (15 lots on `2020-03-18`) vs. uncapped **−27.0%** (25 lots)

### Capped vs. Uncapped & Blocked Counterfactual (`24m` Exit)

| Variant | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) | Rotate→`SPY` pre / after-20% tax (edge) |
|---|---:|---:|---:|---:|---:|---:|
| **Capped (30% cap)** | **93 (7 / 2 ≤−70%)** | **+132.9% / +88.5%** | **+62.1%** | **77% / 54%** | **38.2% vs 25.6% (+12.6)** | **21.5% ($85,879) / 20.0% ($76,032) (+4.2 / +2.6)** |
| Uncapped (18m cd only) | 108 (8 / 2 ≤−70%) | +133.9% / +90.8% | +62.4% | 78% / 56% | 37.0% vs 25.6% (+11.3) | 21.7% ($98,584) / 20.1% ($87,150) (+4.2 / +2.6) |
| Blocked by 30% cap | 27 (3 / 0 ≤−70%) | +204.0% / +187.2% | +66.3% | 81% / 70% | 42.9% vs 28.8% (+14.1) | — |

### Exit Horizon Comparison on Capped `SPY_ETF` (93 Buys, Held to `2026-09-15`)

| Exit | Held IRR vs `SPY` (edge) | Rotate pre-tax IRR (end $) | Rotate after-20% tax IRR (end $) | `SPY` held-to-end (end $) | Edge pre / tax |
|---|---:|---:|---:|---:|---:|
| 12m | 42.4% vs 31.4% (+11.0) | 20.8% ($81,288) | 19.5% ($73,134) | 17.4% ($62,155) | +3.5 / +2.1 |
| 18m | 44.4% vs 29.2% (+15.1) | 20.6% ($79,919) | 19.2% ($71,445) | 17.4% ($62,155) | +3.3 / +1.8 |
| **24m (spec default)** | **38.2% vs 25.6% (+12.6)** | **21.5% ($85,879)** | **20.0% ($76,032)** | **17.4% ($62,155)** | **+4.2 / +2.6** |
| 24m ($0 floor on ≤−70%) | 38.2% vs 25.6% (+12.6) | 21.5% ($85,841) | 20.0% ($75,994) | 17.4% ($62,155) | +4.2 / +2.6 |
| 36m | 29.0% vs 19.1% (+10.0) | 21.4% ($84,727) | 19.8% ($74,926) | 17.4% ($62,155) | +4.0 / +2.4 |

### Per-Sector Breakdown (`24m` Exit, 30% Cap)

| Sector | Buys (delist) | Blocked | Peak open (max % ≥10) | Avg / Med ret | Win % |
|---|---:|---:|---:|---:|---:|
| Consumer Cyclical (`Cyc`) | 22 (0) | 12 | 16 (36%) | +118.6% / +80.2% | 82% |
| Energy (`Engy`) | 16 (2) | 14 | 16 (31%) | +304.1% / +222.1% | 94% |
| Financials (`Fin`) | 13 (3) | 0 | 7 (26%) | +102.2% / +156.7% | 69% |
| Communication (`Comm`) | 7 (1) | 0 | 5 (30%) | +140.0% / +74.8% | 71% |
| Unknown (`Unk`) | 6 (1) | 1 | 3 (10%) | +34.8% / +6.0% | 50% |
| Healthcare (`Hlth`) | 6 (0) | 0 | 4 (30%) | +54.9% / −22.9% | 33% |
| Industrials (`Ind`) | 6 (0) | 0 | 5 (27%) | +58.6% / +55.7% | 100% |
| Technology (`Tech`) | 6 (0) | 0 | 2 (13%) | +43.4% / +29.6% | 67% |
| Basic Materials (`Mat`) | 4 (0) | 0 | 2 (13%) | +166.6% / +69.4% | 75% |
| Real Estate (`RE`) | 3 (0) | 0 | 2 (10%) | +169.2% / +152.7% | 100% |
| Consumer Defensive (`Def`) | 3 (0) | 0 | 2 (9%) | +60.9% / +82.1% | 100% |
| Utilities (`Util`) | 1 (0) | 0 | 1 (7%) | +65.8% / +65.8% | 100% |

---

## Run 8: Updated Spec Retest — `GFC_2008_COARSE` (`24m` Exit, `18m` Cooldown, `30%` Sector Cap, 2008–2011)

- Backtest ID: `e0ace6718004b869c2d200a1d79252de` (9,463,765 data points, 127.1s; window `2007-01-02` to `2011-12-31`)
- Config: `exit=24m (730d)` | `cooldown=18m (548d)` | `sector_cap=30% (min 3 lots, ranked by 50d avg dollar volume)`
- Sector lookup coverage: `219` Morningstar, `23` fallback, `108` unknown
- Total buys: **298** (288 in 2008–09 GFC; uncapped: **317**, cap-blocked: **52**) | 24m active days: `995 / 1,009` (99%)
- Peak 24m open: **276 lots ($55,200 on `2009-07-10`)** vs. uncapped **282 lots ($56,400 on `2009-07-10`)** | Worst open MTM: **−53.0%** (4 lots on `2011-08-02`)

### Capped vs. Uncapped & Blocked Counterfactual (`24m` Exit)

| Variant | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) | Rotate→`SPY` pre / after-20% tax (edge) |
|---|---:|---:|---:|---:|---:|---:|
| **Capped (30% cap)** | **298 (22 / 9 ≤−70%)** | **+71.9% / +61.8%** | **+31.9%** | **69% / 60%** | **31.0% vs 15.2% (+15.8)** | **21.2% ($108,017) / 17.3% ($97,612) (+9.5 / +5.6)** |
| **2008–09 GFC only (capped)** | **288 (22 / 9 ≤−70%)** | **+75.4% / +64.0%** | **+32.7%** | **70% / 62%** | **31.5% vs 15.2% (+16.3)** | **21.5% ($106,547) / 17.6% ($96,142) (+9.8 / +5.9)** |
| Uncapped (18m cd only) | 317 (21 / 8 ≤−70%) | +63.1% / +49.2% | +28.9% | 66% / 58% | 28.4% vs 14.2% (+14.2) | 19.6% ($109,055) / 15.8% ($98,952) (+8.5 / +4.7) |
| **Blocked by 30% cap** | **52 (9 / 5 ≤−70%)** | **−1.8% / −21.2%** | **+2.6%** | **37% / 35%** | **−1.2% vs 1.8% (−3.0)** | — |

### Exit Horizon Comparison on Capped `GFC_2008_COARSE` (298 Buys, Held to `2011-12-31`)

| Exit | Held IRR vs `SPY` (edge) | Rotate pre-tax IRR (end $) | Rotate after-20% tax IRR (end $) | `SPY` held-to-end (end $) | Edge pre / tax |
|---|---:|---:|---:|---:|---:|
| 12m | 38.6% vs 15.3% (+23.4) | 18.6% ($101,060) | 15.7% ($93,383) | 11.7% ($83,803) | +6.9 / +4.0 |
| 18m | 34.1% vs 14.9% (+19.2) | 20.5% ($106,100) | 17.0% ($96,841) | 11.7% ($83,803) | +8.8 / +5.3 |
| **24m (spec default)** | **31.0% vs 15.2% (+15.8)** | **21.2% ($108,017)** | **17.3% ($97,612)** | **11.7% ($83,803)** | **+9.5 / +5.6** |
| 24m ($0 floor on ≤−70%) | 30.9% vs 15.2% (+15.7) | 21.1% ($107,805) | 17.2% ($97,401) | 11.7% ($83,803) | +9.4 / +5.5 |
| 36m | 19.3% vs 11.6% (+7.7) | 18.8% ($101,492) | 16.5% ($95,454) | 11.7% ($83,803) | +7.1 / +4.8 |

### Per-Sector Breakdown (`24m` Exit, 30% Cap)

| Sector | Buys (delist) | Blocked | Peak open (max % ≥10) | Avg / Med ret | Win % |
|---|---:|---:|---:|---:|---:|
| Unknown (`Unk`) | 81 (5) | 27 | 76 (60%) | +59.3% / +36.0% | 60% |
| Financials (`Fin`) | 54 (10) | 21 | 46 (30%) | +37.7% / +44.4% | 56% |
| Consumer Cyclical (`Cyc`) | 35 (3) | 3 | 34 (30%) | +104.3% / +121.1% | 71% |
| Technology (`Tech`) | 27 (2) | 1 | 23 (30%) | +79.7% / +57.1% | 74% |
| Energy (`Engy`) | 25 (2) | 0 | 25 (11%) | +62.8% / +64.2% | 80% |
| Industrials (`Ind`) | 25 (0) | 0 | 24 (16%) | +83.5% / +64.6% | 80% |
| Real Estate (`RE`) | 14 (0) | 0 | 14 (21%) | +151.1% / +125.6% | 93% |
| Basic Materials (`Mat`) | 13 (0) | 0 | 12 (10%) | +98.3% / +82.0% | 85% |
| Communication (`Comm`) | 9 (0) | 0 | 9 (11%) | +50.9% / −10.1% | 44% |
| Healthcare (`Hlth`) | 7 (0) | 0 | 6 (10%) | +67.2% / +76.0% | 86% |
| Consumer Defensive (`Def`) | 5 (0) | 0 | 5 (10%) | +145.2% / +82.0% | 100% |
| Utilities (`Util`) | 3 (0) | 0 | 3 (8%) | +30.9% / +28.3% | 67% |

*Cap highlights in 2008 Financials:* Completely dodged `AIG` (−92.6%) and blocked early 2008 entries in `CIT` (−98.9%), `FNM` (−95.1%), `FRE` (−93.5%), `LEH` (−99.5%), `NCC` (−79.8%), `WB` (−63.4%), `MER` (−57.9%), and `CFC` (−16.5%), capping `Fin` strictly at `30%` max open share (`46` peak lots) while boosting median trade from **+49.2% → +61.8%** and Rotate→`SPY` after-20% tax edge from **+4.7 → +5.6 pts/yr**.



