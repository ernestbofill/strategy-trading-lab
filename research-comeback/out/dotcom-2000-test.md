# Comeback v2: 2000–02 Dot-Com Bear Test, Survivorship Audit & Beta Analysis

Rules tested: `comeback.spec.md` (`QQQ`/`SPY` −15% 90d + stock −60% today + ≥ +10% off 90d low + `vol5/vol50 ≥ 1.2`, 1 buy/stock/year, 18-month default exit, $200/trade, 0.2% cost each way). Pre-1999-03-10 `QQQ` warm-up splices scaled `^NDX` (already in `comeback_engine.py`).

## 1. Survivorship Audit (Point-in-Time S&P 500 vs. Yahoo Coverage)

| Jan 1 | S&P 500 total | Eligible w/ Yahoo | Nasdaq / Non-NQ | Missing/delisted | Warm-up (<15m) | Missing removed <2y |
|---|---|---|---|---|---|---|
| 2000 | 492 | 237 (48%) | 48 / 189 | 203 (41%) | 52 | 54 |
| 2001 | 492 | 244 (50%) | 52 / 192 | 195 (40%) | 53 | 32 |
| 2002 | 496 | 252 (51%) | 56 / 196 | 198 (40%) | 46 | 23 |
| 2003 | 494 | 260 (53%) | 57 / 203 | 189 (38%) | 44 | 18 |
| 2007 | 497 | 294 (59%) | 67 / 227 | 174 (35%) | 28 | 46 |
| 2008 | 497 | 312 (63%) | 71 / 241 | 164 (33%) | 20 | 39 |
| 2009 | 498 | 321 (64%) | 74 / 247 | 158 (32%) | 19 | 32 |
| 2010 | 499 | 336 (67%) | 82 / 254 | 150 (30%) | 13 | 32 |
| 2015 | 499 | 379 (76%) | 94 / 285 | 106 (21%) | 14 | 39 |
| 2020 | 505 | 448 (89%) | 123 / 325 | 46 (9%) | 11 | 17 |
| 2022 | 505 | 464 (92%) | 139 / 325 | 32 (6%) | 9 | 17 |
| 2023 | 503 | 472 (94%) | 145 / 327 | 20 (4%) | 11 | 11 |
| 2026 | 503 | 490 (97%) | 154 / 336 | 3 (1%) | 10 | 3 |

- **2000–02 missing/delisted stocks removed in 2000–03 (79 names):** `RNB` (2000), `NLV` (2000), `CNG` (2000), `FLTWQ` (2000), `FWLT` (2000), `PBY` (2000), `PNU` (2000), `ARC` (2000), `RLM` (2000), `JOS` (2000), `SMS` (2000), `TMC` (2000), `TMC.A` (2000), `UMG` (2000), `CSR` (2000), `WLA` (2000), `SGID` (2000), `IKN` (2000), `MZIAQ` (2000), `USW` (2000), `KSU` (2000), `UPR` (2000), `RAD` (2000), `NCE` (2000), `GAPTQ` (2000), `OWENQ` (2000), `BFO` (2000), `MKG` (2000), `UCM` (2000), `PWJ` (2000), `ACKH` (2000), `FJ` (2000), `AFS.A` (2000), `FPC` (2000), `BHMSQ` (2000) ...
- **2008–09 missing/delisted stocks removed in 2008–10 (53 names):** `SNV` (2008), `HET` (2008), `CBH` (2008), `CCTYQ` (2008), `BSC` (2008), `ABKFQ` (2008), `OMX` (2008), `CFC` (2008), `CCU` (2008), `IAC` (2008), `EDS` (2008), `LEHMQ` (2008), `SAF` (2008), `WAMUQ` (2008), `WWY` (2008), `GGP` (2008), `HPC` (2008), `KATE` (2008), `AW` (2008), `BRL` (2008), `MER` (2009), `NCC` (2009), `WB` (2009), `SOV` (2009), `WFT` (2009), `ACAS` (2009), `JNY` (2009), `NE` (2009), `DDR` (2009), `ROH` (2009), `MTLQQ` (2009), `COV` (2009), `CITGQ` (2009), `CTX` (2009), `CBE` (2009) ...
- **2022–23 missing/delisted stocks removed in 2022–24 (23 names):** `XLNX` (2022), `VIAC` (2022), `INFO` (2022), `PBCT` (2022), `DISCK` (2022), `CERN` (2022), `CTXS` (2022), `DRE` (2022), `NLSN` (2022), `TWTR` (2022), `NLOK` (2022), `ABMD` (2022), `SIVB` (2023), `FRC` (2023), `DISH` (2023), `ATVI` (2023), `SEE` (2023), `CDAY` (2024), `PXD` (2024), `CMA` (2024), `WRK` (2024), `MRO` (2024), `CTLT` (2024)

## 2. 2000–02 Nasdaq S&P 500 (vs. QQQ) (Surviving Yahoo Pool Only)

| Exit rule | Buys | Trade ret avg / med | QQQ ret avg / med | Win / Beat idx | Held IRR vs QQQ (edge) | Profit ($200/buy) |
|---|---|---|---|---|---|---|
| 6 months | 33 | -4.4% / -6.1% | -19.0% / -22.1% | 42% / 61% | -7.8% vs -26.7% (+18.9) | $-288 |
| 12 months | 33 | +2.0% / -13.2% | -20.8% / -32.4% | 45% / 64% | 1.6% vs -15.5% (+17.1) | $135 |
| 18 months (spec default) | 33 | +11.1% / -19.9% | -24.8% / -50.3% | 39% / 73% | 6.0% vs -13.2% (+19.2) | $733 |
| 24 months | 33 | +5.9% / -20.1% | -22.2% / -38.5% | 39% / 64% | 2.4% vs -9.5% (+11.9) | $392 |
| 36 months | 33 | +32.4% / +12.1% | -11.3% / -20.8% | 58% / 64% | 8.6% vs -3.4% (+12.0) | $2,137 |
| Hold forever (to 2026) | 33 | +8322.6% / +994.2% | +1748.4% / +1693.9% | 82% / 33% | 19.0% vs 12.1% (+6.9) | $549,294 |
| 18 months (cooldown = until sell / 548d) | 29 | +5.5% / -17.9% | -25.8% / -51.1% | 41% / 69% | 3.1% vs -13.6% (+16.7) | $320 |

### 2000–02 Nasdaq S&P 500 (vs. QQQ): Breakdown by Entry Year (18-Month Exit)

| Entry year (18m exit) | Buys | Trade ret avg / med | QQQ ret avg / med | Win / Beat idx | Held IRR vs QQQ (edge) |
|---|---|---|---|---|---|
| 2000 | 11 | +3.6% / +2.3% | -63.2% / -61.9% | 55% / 91% | 2.3% vs -47.9% (+50.2) |
| 2001 | 12 | -46.1% / -41.2% | -43.2% / -49.4% | 0% / 58% | -33.4% vs -30.2% (-3.2) |
| 2002 | 10 | +88.0% / +82.9% | +39.6% / +39.5% | 70% / 70% | 50.9% vs 24.4% (+26.5) |

### 2000–02 Nasdaq Excluding Non-Tech NYSE→Nasdaq Switchers (`GT`, `MAT`, `CAR`, `XRX`, `XEL`)

Yahoo reports each stock's *current* exchange, so non-tech stocks that switched from NYSE to Nasdaq years later appear in the raw Nasdaq S&P 500 pool (similarly, `ORCL`/`CIEN` switched Nasdaq→NYSE later). Excluding the 5 non-tech switchers isolates the 2000–02 tech/semiconductor cohort:

| Pure 2000–02 tech cohort (excl. 5 non-tech NYSE→NQ switchers) | Buys | Trade ret avg / med | QQQ ret avg / med | Win / Beat idx | Held IRR vs QQQ (edge) |
|---|---|---|---|---|---|
| 6 months | 26 | -8.6% / -7.7% | -20.6% / -25.2% | 42% / 62% | -14.5% vs -28.6% (+14.0) |
| 12 months | 26 | -3.0% / -18.4% | -19.9% / -29.9% | 38% / 62% | -2.3% vs -15.4% (+13.1) |
| 18 months (spec default) | 26 | +3.7% / -29.9% | -24.2% / -45.0% | 35% / 69% | 2.0% vs -13.4% (+15.4) |
| 24 months | 26 | -3.7% / -32.2% | -20.6% / -35.1% | 27% / 58% | -1.5% vs -9.0% (+7.5) |
| 36 months | 26 | +23.2% / +4.5% | -8.2% / -17.9% | 54% / 62% | 6.3% vs -2.5% (+8.8) |
| 18m exit — 2000 entries only | 7 | -9.5% / -9.2% | -60.9% / -60.2% | 43% / 86% | -6.3% vs -46.2% (+39.9) |
| 18m exit — 2001 entries only | 11 | -48.1% / -42.0% | -42.6% / -48.4% | 0% / 55% | -34.9% vs -29.7% (-5.3) |
| 18m exit — 2002 entries only | 8 | +86.6% / +82.9% | +33.3% / +35.8% | 75% / 75% | 49.5% vs 20.6% (+28.9) |

### All 2000–02 Nasdaq S&P 500 Trades (Surviving Yahoo Pool)

| Fill date | Stock | 52w DD | 12m ret | 18m ret | QQQ 18m | 24m ret | 36m ret |
|---|---|---|---|---|---|---|---|
| 2000-02-16 | GT (NYSE in 2000) | -63% | +3.0% | +11.8% | -61.9% | +4.9% | -81.2% |
| 2000-03-10 | XRX (NYSE in 2000) | -64% | -72.6% | -59.6% | -72.9% | -53.9% | -61.8% |
| 2000-03-16 | MAT (NYSE in 2000) | -64% | +70.0% | +59.7% | -72.1% | +95.4% | +111.5% |
| 2000-04-10 | PTC | -66% | -20.7% | -50.9% | -65.5% | -52.4% | -80.1% |
| 2000-09-08 | QCOM | -64% | -26.1% | -34.9% | -60.2% | -53.9% | -33.7% |
| 2000-10-16 | AAPL | -69% | -18.1% | +13.8% | -58.3% | -36.6% | +4.4% |
| 2000-10-16 | TER | -66% | -35.1% | +2.3% | -58.3% | -73.8% | -44.2% |
| 2000-10-20 | CAR (NYSE in 2000) | -63% | +41.0% | +93.4% | -61.9% | +28.6% | +108.8% |
| 2000-10-20 | KLAC | -64% | +16.8% | +92.7% | -61.9% | -4.1% | +78.6% |
| 2000-10-20 | MU | -64% | -36.5% | -9.2% | -61.9% | -58.6% | -62.5% |
| 2000-12-05 | NTAP | -61% | -69.7% | -80.2% | -60.1% | -81.0% | -66.0% |
| 2001-01-05 | AMAT | -61% | -0.5% | -19.9% | -56.6% | -31.6% | +4.7% |
| 2001-01-10 | VIAV | -70% | -77.8% | -91.9% | -57.7% | -91.8% | -89.6% |
| 2001-03-02 | TXN | -65% | +5.9% | -40.4% | -51.5% | -48.4% | -0.3% |
| 2001-03-14 | CSCO | -73% | -18.7% | -36.7% | -48.4% | -35.6% | +12.1% |
| 2001-03-22 | ADBE | -61% | +21.4% | -42.0% | -51.1% | -4.8% | +21.9% |
| 2001-03-23 | INTC | -62% | +0.9% | -52.8% | -51.1% | -39.4% | -10.1% |
| 2001-04-20 | XRX (NYSE in 2000) | -67% | +5.5% | -23.5% | -50.3% | +6.0% | +62.9% |
| 2001-06-18 | SANM | -64% | -64.7% | -81.0% | -40.6% | -69.5% | -58.2% |
| 2001-06-22 | ADI | -60% | -24.4% | -36.6% | -41.6% | -20.1% | +12.9% |
| 2001-10-18 | PTC | -61% | -68.9% | -59.0% | -18.0% | -45.3% | -11.5% |
| 2001-11-06 | AMD | -62% | -46.8% | -44.1% | -25.9% | +29.7% | +29.9% |
| 2001-12-12 | NTAP | -75% | -47.9% | -25.0% | -26.0% | -5.5% | +49.0% |
| 2002-03-07 | VIAV | -78% | -58.6% | -37.7% | -9.9% | -32.9% | -71.3% |
| 2002-05-10 | QCOM | -60% | +7.8% | +62.8% | +18.1% | +124.7% | +152.0% |
| 2002-07-30 | SANM | -84% | +97.5% | +214.5% | +51.9% | +79.5% | +18.3% |
| 2002-07-31 | XEL (NYSE in 2000) | -78% | +121.7% | +188.6% | +54.5% | +191.7% | +244.7% |
| 2002-10-02 | GT (NYSE in 2000) | -67% | -22.9% | -1.2% | +75.6% | +19.3% | +81.1% |
| 2002-10-14 | TER | -76% | +118.0% | +163.3% | +60.2% | +45.5% | +54.3% |
| 2002-10-31 | MU | -60% | -13.2% | -17.9% | +43.1% | -28.9% | -22.5% |
| 2002-11-04 | NVDA | -80% | +17.9% | +43.3% | +35.6% | +1.5% | +131.0% |
| 2002-11-13 | PTC | -78% | +61.5% | +103.1% | +35.9% | +165.9% | +195.4% |
| 2002-11-20 | AMD | -72% | +201.7% | +161.3% | +31.4% | +271.2% | +388.0% |

## 3. 2000–02 Non-Nasdaq S&P 500 (vs. SPY) (Surviving Yahoo Pool Only)

| Exit rule | Buys | Trade ret avg / med | SPY ret avg / med | Win / Beat idx | Held IRR vs SPY (edge) | Profit ($200/buy) |
|---|---|---|---|---|---|---|
| 6 months | 24 | -0.2% / -11.4% | -6.4% / -7.8% | 46% / 50% | -0.6% vs -12.3% (+11.7) | $-10 |
| 12 months | 24 | +15.7% / -16.4% | -5.2% / -11.4% | 38% / 33% | 15.4% vs -4.9% (+20.3) | $753 |
| 18 months (spec default) | 24 | +24.8% / +6.8% | -0.1% / -6.7% | 62% / 62% | 14.7% vs -0.1% (+14.7) | $1,191 |
| 24 months | 24 | +37.0% / +29.7% | +4.8% / +2.1% | 62% / 54% | 15.9% vs 2.2% (+13.7) | $1,775 |
| 36 months | 24 | +77.0% / +37.6% | +18.4% / +11.9% | 71% / 62% | 20.3% vs 5.6% (+14.7) | $3,695 |
| Hold forever (to 2026) | 24 | +1165.4% / +665.7% | +984.8% / +935.1% | 100% / 38% | 10.7% vs 10.1% (+0.7) | $55,937 |
| 18 months (cooldown = until sell / 548d) | 23 | +40.3% / +7.8% | +0.3% / -4.9% | 61% / 61% | 22.0% vs 0.2% (+21.9) | $1,855 |

### 2000–02 Non-Nasdaq S&P 500 (vs. SPY): Breakdown by Entry Year (18-Month Exit)

| Entry year (18m exit) | Buys | Trade ret avg / med | SPY ret avg / med | Win / Beat idx | Held IRR vs SPY (edge) |
|---|---|---|---|---|---|
| 2000 | 1 | +137.4% / +137.4% | -24.4% / -24.4% | 100% / 100% | 77.5% vs -16.9% (+94.4) |
| 2001 | 9 | -6.4% / +3.2% | -20.9% / -24.6% | 56% / 67% | -3.9% vs -14.2% (+10.3) |
| 2002 | 14 | +36.8% / +10.0% | +14.9% / +22.3% | 64% / 57% | 22.1% vs 9.5% (+12.6) |

## 4. Full 27-Year Run (2000–26) vs. 20-Year Baseline (2007–26)

| Window & pool (18m exit) | Buys | Trade ret avg / med | Win / Beat idx | Held IRR vs idx (edge) | Rotate→idx IRR (edge) |
|---|---|---|---|---|---|
| Nasdaq 2000–26 (27y, sp500-membership) | 91 | +67.4% / +51.4% | 64% / 63% | 18.6% vs 5.5% (+13.1) | 16.1% vs 14.3% (+1.8) |
| Nasdaq 2007–26 (20y, sp500-membership) | 57 | +95.7% / +81.8% | 77% / 56% | 53.0% vs 25.9% (+27.1) | 21.2% vs 19.0% (+2.2) |
| Nasdaq 2007–26 (20y, spec baseline pool) | 57 | +95.7% / +81.8% | 77% / 56% | 53.0% vs 25.9% (+27.1) | 21.2% vs 19.0% (+2.2) |
| Non-Nasdaq 2000–26 (27y, sp500-membership) | 201 | +89.2% / +85.5% | 85% / 73% | 29.4% vs 13.7% (+15.7) | 14.8% vs 13.0% (+1.8) |
| Non-Nasdaq 2007–26 (20y, sp500-membership) | 174 | +98.3% / +89.0% | 87% / 74% | 43.3% vs 18.5% (+24.8) | 16.6% vs 14.4% (+2.2) |
| Non-Nasdaq 2007–26 (20y, spec baseline pool) | 172 | +98.7% / +89.0% | 88% / 74% | 43.3% vs 18.5% (+24.8) | 16.6% vs 14.4% (+2.2) |

## 5. Survivorship Sensitivity (Adding Synthetic −90% Delisted Failures)

| Dataset (18m exit, −90% fail at 9m, same-day bench) | Added failure rate | Total buys | Adj avg ret vs idx | Held IRR vs idx (edge) |
|---|---|---|---|---|
| Nasdaq 2000–02 | 0% (+0 fails) | 33 | +11.1% vs -24.8% | 6.0% vs -13.2% (+19.2) |
| Nasdaq 2000–02 | 10% (+4 fails) | 37 | +0.2% vs -24.8% | 0.1% vs -14.0% (+14.1) |
| Nasdaq 2000–02 | 20% (+8 fails) | 41 | -8.6% vs -24.3% | -4.8% vs -14.2% (+9.4) |
| Nasdaq 2000–02 | 25% (+11 fails) | 44 | -14.2% vs -23.9% | -8.1% vs -14.4% (+6.3) |
| Nasdaq 2007–26 (baseline) | 0% (+0 fails) | 57 | +95.7% vs +49.2% | 53.0% vs 25.9% (+27.1) |
| Nasdaq 2007–26 (baseline) | 10% (+6 fails) | 63 | +78.0% vs +46.9% | 42.3% vs 25.4% (+16.8) |
| Nasdaq 2007–26 (baseline) | 20% (+14 fails) | 71 | +59.1% vs +44.0% | 33.4% vs 26.0% (+7.4) |
| Nasdaq 2007–26 (baseline) | 25% (+19 fails) | 76 | +49.3% vs +42.2% | 28.7% vs 25.6% (+3.1) |
| Nasdaq 2000–26 (full 27y) | 0% (+0 fails) | 91 | +67.4% vs +22.1% | 18.6% vs 5.5% (+13.1) |
| Nasdaq 2000–26 (full 27y) | 10% (+10 fails) | 101 | +51.8% vs +20.8% | 14.2% vs 5.4% (+8.8) |
| Nasdaq 2000–26 (full 27y) | 20% (+23 fails) | 114 | +35.7% vs +19.6% | 10.1% vs 5.3% (+4.8) |
| Nasdaq 2000–26 (full 27y) | 25% (+30 fails) | 121 | +28.4% vs +18.6% | 8.2% vs 5.1% (+3.0) |
| Non-Nasdaq 2007–26 (baseline) | 0% (+0 fails) | 172 | +98.7% vs +41.4% | 43.3% vs 18.5% (+24.8) |
| Non-Nasdaq 2007–26 (baseline) | 10% (+19 fails) | 191 | +80.0% vs +39.4% | 34.8% vs 18.5% (+16.3) |
| Non-Nasdaq 2007–26 (baseline) | 20% (+43 fails) | 215 | +61.0% vs +37.4% | 26.4% vs 18.4% (+8.0) |
| Non-Nasdaq 2007–26 (baseline) | 25% (+57 fails) | 229 | +51.8% vs +36.7% | 22.3% vs 18.5% (+3.8) |

## 6. Empirical Beta Leverage & Crash Funding Profile

Daily basket returns are regressed against the benchmark using **capital-weighted WLS** (weighted by open portfolio value each day so a 29-lot crash day carries 29× the weight of a 1-lot quiet day). *`β·idx + resid` is a linear trade-level illustration multiplying capital-weighted β by average matched 18-month index return.*

| Pool (18m exit, capital-weighted WLS β) | Realized β (up / dn) | Ann vol vs idx | Avg trade = β·idx + resid* | Peak open funding | Worst open MTM P/L |
|---|---|---|---|---|---|
| Nasdaq 2007–26 (spec baseline, 57 buys) | 1.38 (up 1.32 / dn 1.49) | 48% vs 23% (R²=0.44) | +95.7% vs +67.8% β·idx (+27.9% resid) | 29 lots ($5,800, 2009-07-22) | -44.2% (4 lots, 2020-03-18) |
| Non-Nasdaq 2007–26 (spec baseline, 172 buys) | 1.67 (up 1.61 / dn 1.64) | 44% vs 22% (R²=0.69) | +98.7% vs +68.9% β·idx (+29.8% resid) | 114 lots ($22,800, 2009-06-17) | -51.9% (55 lots, 2008-11-20) |
| Nasdaq 2000–02 (dot-com crash) | 0.91 (up 0.86 / dn 0.73) | 45% vs 42% (R²=0.71) | +11.1% vs -22.5% β·idx (+33.6% resid) | 20 lots ($4,000, 2001-06-22) | -48.7% (11 lots, 2002-10-09) |
| Nasdaq 2000–26 (full 27y) | 1.11 (up 1.03 / dn 1.02) | 47% vs 29% (R²=0.49) | +67.4% vs +24.5% β·idx (+42.9% resid) | 29 lots ($5,800, 2009-07-22) | -48.7% (11 lots, 2002-10-09) |
| Non-Nasdaq 2000–26 (full 27y) | 1.62 (up 1.57 / dn 1.61) | 43% vs 22% (R²=0.68) | +89.2% vs +59.1% β·idx (+30.1% resid) | 114 lots ($22,800, 2009-06-17) | -51.9% (55 lots, 2008-11-20) |

### Per-Crash Beta & Unrealized Drawdown (2007–26 Baseline)

| Crash window (18m exit, capital-weighted WLS β) | Realized β (up / dn) | Ann vol vs idx | Peak open funding | Worst open MTM P/L |
|---|---|---|---|---|
| Nasdaq (vs QQQ) — GFC 2008–10 | 1.57 (up 1.48 / dn 1.59) | 44% vs 24% (R²=0.75) | 29 lots ($5,800, 2009-07-22) | -41.1% (12 lots, 2008-11-20) |
| Nasdaq (vs QQQ) — COVID 2020–21 | 0.74 (up 0.59 / dn 1.16) | 48% vs 24% (R²=0.13) | 9 lots ($1,800, 2020-03-31) | -44.2% (4 lots, 2020-03-18) |
| Nasdaq (vs QQQ) — Bear 2022–24 | 1.22 (up 1.29 / dn 1.17) | 38% vs 21% (R²=0.45) | 12 lots ($2,400, 2023-06-14) | -31.9% (3 lots, 2022-06-16) |
| Non-Nasdaq (vs SPY) — GFC 2008–10 | 1.68 (up 1.62 / dn 1.65) | 45% vs 25% (R²=0.86) | 114 lots ($22,800, 2009-06-17) | -51.9% (55 lots, 2008-11-20) |
| Non-Nasdaq (vs SPY) — COVID 2020–21 | 1.62 (up 1.54 / dn 1.57) | 44% vs 18% (R²=0.43) | 41 lots ($8,200, 2020-05-11) | -21.0% (15 lots, 2020-03-18) |
| Non-Nasdaq (vs SPY) — Bear 2022–24 | 1.69 (up 1.61 / dn 1.61) | 37% vs 15% (R²=0.49) | 11 lots ($2,200, 2023-06-15) | -17.9% (3 lots, 2022-06-16) |
