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
| **Nasdaq 2000–26 (27y)** | Yahoo (survivors) | 91 | +67.4% / +51.4% | — | 64% / 63% | 18.6% vs 5.5% (+13.1) |
| **Nasdaq 2000–26 (27y)** | **QC `NASDAQ_TOP100`** | **195 (3)** | **+13.6% / −10.1%** | **+0.0%** | **48% / 47%** | **4.4% vs 0.0% (+4.4)** |
| **Non-Nasdaq 2000–02** | Yahoo (survivors) | 24 | +24.8% / +6.8% | −0.1% | 62% / 62% | 14.7% vs −0.1% (+14.7) |
| **Non-Nasdaq 2000–02** | **QC `US_TOP500_NON_NASDAQ`** | **86 (2)** | **+19.3% / −4.4%** | **−1.5%** | **48% / 49%** | **10.1% vs −0.9% (+11.0)** |
| **Non-Nasdaq 2007–26** | Yahoo (S&P 500 non-NQ) | 172 | +105.0% / +89.0% | — | 85% / 74% | 43.3% vs 18.5% (+24.8) |
| **Non-Nasdaq 2007–26** | **QC `US_TOP500_NON_NASDAQ`** | **240 (5)** | **+73.0% / +64.3%** | **+34.0%** | **84% / 69%** | **40.7% vs 18.1% (+22.6)** |
| **Non-Nasdaq 2000–26 (27y)** | **QC `US_TOP500_NON_NASDAQ`** | **332 (7)** | **+58.7% / +50.0%** | **+24.7%** | **75% / 64%** | **21.0% vs 9.9% (+11.2)** |

### Key Conclusions

1. **Official `QQQ` constituents trailed `QQQ` over the entire 17-year post-GFC window (2010–26):** On `QQQ_ETF` (31 buys, zero survivorship bias, zero Morningstar dependency), `Comeback v2` at 18m returned **20.3% vs. 24.4% `QQQ` (−4.1 pts/yr)**, with only **29% of trades beating `QQQ`** (+38.7% avg / +17.0% med vs. +46.2% `QQQ`). Even in 2022's tech bear (18 buys), median return was **−10.7%** and only **22% (4 of 18)** beat `QQQ` (16.6% vs. 21.1%, −4.5 pts). Only 2020 (4 buys, +8.2 pts) and 2016 (2 buys, +31.4 pts) beat `QQQ`.
2. **2008 alone carried almost the entire 20-year Nasdaq edge:** On `NASDAQ_TOP100`, 2007–26 still beat `QQQ` by **+20.1 pts/yr** (49.2% vs. 29.1%)—but **2008** (26 buys, 100% win, 85% beat, +97.1% avg, **56.5% vs. 27.8% QQQ, +28.7 pts**) accounted for virtually all of it. Every active year after 2008 except 2016 (`2009`, `2011`, `2020`, `2022`, `2023`, `2025`) trailed `QQQ`.
3. **2000–02 dot-com survivorship bias was severe on Nasdaq:** Adding the missing dot-com casualties expanded 2000–02 Nasdaq buys from 33 → **125**, cutting 18m IRR from **+6.0% → −4.7%** (2000 entries: +3.6% → **−40.8%** avg; 2001 entries: **−60.7%** avg, **2% win rate** / 1 of 47). Peak open load hit **82 lots ($16,400)** on `2001-10-09` with **−57.8% unrealized open MTM drawdown** on `2002-07-02`. Even holding **36m** barely broke even (+0.8% IRR, **−32.3% median**, 36% win).
4. **Why Yahoo's 2007–26 Nasdaq looked much better than `QQQ_ETF`:** Our Yahoo Nasdaq pool came from `sp500-membership.csv`, which implicitly applied an **S&P 500 GAAP profitability filter** and excluded non-S&P-500 `QQQ` high-flyers/ADRs (e.g., 2021 bubble IPOs and Nasdaq-listed ADRs) that were inside `QQQ` in 2022 and dragged official `QQQ_ETF` below `QQQ`.
5. **Broad non-Nasdaq (`US_TOP500_NON_NASDAQ` vs. `SPY`) was far stronger and steadier across all 27 years:** **21.0% vs. 9.9% `SPY` (+11.2 pts/yr)** across 332 buys (**+50.0% median**, 75% win / 64% beat), beating `SPY` in 2000–02 (+11.0 pts), 2008–09 (+23.5 pts on 178 buys), and 2020 (+39.9 pts on 29 buys, 100% win), while still trailing `SPY` in 2022–25 (catching `SIVB` −54.8% and `FRC` −93.9%). The 2007–26 exit half-life matched Daniel & Moskowitz cleanly (`12m`: +32.0 → `18m`: +22.6 → `24m`: +18.5 → `36m`: +9.9).
6. **Morningstar 2008 data caveat on `US_TOP500_NON_NASDAQ`:** While AlgoSeek's daily prices are survivorship-free back to 1998 and caught `NCC` (−79.8%), `SIVB` (−54.8%), `FRC` (−93.9%), `CPQ`, `SCI`, `RATL`, and `JAVA`, QuantConnect's forum documents a known **Morningstar** gap where some pre-2010 delisted firms (specifically including `BSC` Bear Stearns) no longer have Morningstar fundamental rows (`has_fundamental_data == False`), so `select_fundamental` may have omitted some 2008 financial failures (`BSC`/`LEH`/`WM`/`WB`/`MER`). `QQQ_ETF` (2010–26) does not use Morningstar fundamentals and has no such gap.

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
