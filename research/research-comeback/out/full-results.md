# Comeback 2-Beatdown Research — Full Tables

## 0. Engine validation against `research/backtest`

| Check | Buys/period | Comeback IRR | Bench same days | List held | Ahead bench |
|---|---|---|---|---|---|
| Nasdaq, cap 1 (research/ ref: 15.6 / 16.8% / 16.6%) | 15.6 | 16.8% | 16.6% | 13.7% | 14 of 25 |
| Nasdaq, cap 4 (research/ ref: 35.6 / 22.5% / 16.8%) | 35.6 | 22.5% | 16.8% | 13.7% | 19 of 25 |
| SP500x, cap 1 (research/ ref: 14.9 / 12.5% / 13.5%) | 14.6 | 12.5% | 13.5% | 9.6% | 10 of 25 |
| SP500x, cap 4 (research/ ref: 31.3 / 15.1% / 14.4%) | 31.3 | 15.1% | 14.4% | 9.6% | 11 of 25 |

## 1. Leg-by-leg anatomy (full S&P 500 pools, 2007–26)

| Universe | Leg | Total trades (5 periods) | Avg period IRR | Index same days | Edge (pts) | Win rate | Median trade ret | Median 52w DD |
|---|---|---|---|---|---|---|---|---|
| Nasdaq (full pool) | Leg 1 | 402 | 15.5% | 16.5% | -1.0 | 71.9% | 36.2% | -37.8% |
| Nasdaq (full pool) | Leg 2 | 262 | 19.9% | 16.5% | +3.5 | 65.3% | 22.5% | -43.5% |
| Nasdaq (full pool) | Leg 3 | 161 | 25.4% | 15.2% | +10.2 | 59.6% | 11.2% | -48.0% |
| Nasdaq (full pool) | Leg 4 | 97 | 29.9% | 13.3% | +16.7 | 62.9% | 10.4% | -54.3% |
| Nasdaq (full pool) | Legs 2–4 combined | 520 | 23.5% | 16.1% | +7.4 | 63.1% | 17.1% | -46.8% |
| Nasdaq (full pool) | All legs (1–4) | 922 | 19.2% | 16.8% | +2.4 | 66.9% | 25.0% | -42.2% |
| Non-Nasdaq S&P 500 (full pool) | Leg 1 | 1045 | 12.4% | 13.3% | -0.9 | 76.0% | 37.7% | -37.7% |
| Non-Nasdaq S&P 500 (full pool) | Leg 2 | 643 | 15.9% | 14.7% | +1.3 | 68.0% | 26.8% | -44.8% |
| Non-Nasdaq S&P 500 (full pool) | Leg 3 | 367 | 23.6% | 14.0% | +9.6 | 67.0% | 19.1% | -51.3% |
| Non-Nasdaq S&P 500 (full pool) | Leg 4 | 194 | 28.6% | 13.3% | +15.3 | 70.1% | 27.3% | -57.7% |
| Non-Nasdaq S&P 500 (full pool) | Legs 2–4 combined | 1204 | 19.8% | 14.6% | +5.2 | 68.0% | 24.6% | -47.0% |
| Non-Nasdaq S&P 500 (full pool) | All legs (1–4) | 2249 | 16.3% | 14.2% | +2.0 | 71.7% | 31.8% | -41.7% |

### Worst Leg 2+ trades during calm bull periods (2011–14, 2015–18, full Nasdaq pool)

| Period | Stock | Leg | Fill date | Max 52w DD | Reclaimed SMA200? | Return to period end |
|---|---|---|---|---|---|---|
| 2011–14 | AMD | 2 | 2011-08-04 | -34.5% | Yes | -62.2% |
| 2015–18 | FOSL | 2 | 2015-11-19 | -71.5% | No | -55.3% |
| 2011–14 | AMD | 3 | 2011-11-03 | -52.0% | No | -51.8% |
| 2015–18 | MAT | 2 | 2015-10-08 | -35.3% | Yes | -49.4% |
| 2015–18 | FOSL | 3 | 2016-08-08 | -66.1% | No | -48.7% |
| 2015–18 | APA | 2 | 2015-08-13 | -55.9% | No | -42.6% |
| 2015–18 | VTRS | 2 | 2016-07-28 | -48.0% | Yes | -41.6% |
| 2011–14 | AMD | 4 | 2012-08-09 | -51.9% | Yes | -39.6% |
| 2015–18 | BKR | 2 | 2015-08-28 | -33.7% | Yes | -38.9% |
| 2015–18 | WDC | 3 | 2018-09-24 | -47.7% | Yes | -37.4% |
| 2015–18 | APA | 4 | 2017-10-17 | -42.2% | Yes | -36.7% |
| 2015–18 | MAT | 3 | 2017-10-31 | -55.0% | Yes | -35.7% |

## 2. Comparing definitions of "2nd beatdown" (Check #4)

### Nasdaq (25 random draws, 2007–26)

| Variant | Buys/period | Empty draws | IRR | QQQ same days | Edge (pts) | Ahead QQQ | Buys 11–14 / 15–18 |
|---|---|---|---|---|---|---|---|
| Baseline: 1 buy/stock (cap 1) | 15.6 | 0 of 25 | 16.8% | 16.6% | +0.3 | 14 of 25 | 12.0 / 11.2 |
| Baseline: repeats cap 4 (spec) | 35.6 | 0 of 25 | 22.5% | 16.8% | +5.7 | 19 of 25 | 19.4 / 20.0 |
| Def A: skip leg 1, legs 2–4 (3 buys) | 19.9 | 0 of 25 | 30.3% | 15.1% | +15.2 | 21 of 25 | 7.4 / 8.8 |
| Def A1: leg 2 only (1 buy) | 10.4 | 0 of 25 | 23.9% | 15.3% | +8.6 | 18 of 25 | 4.2 / 5.0 |
| Def B: same bear (<SMA200), up to 3 buys | 9.0 | 0 of 25 | 46.7% | 13.5% | +33.3 | 23 of 25 | 1.6 / 3.2 |
| Def B1: same bear (<SMA200), 1 buy | 5.5 | 0 of 25 | 36.8% | 13.6% | +23.2 | 19 of 25 | 1.6 / 2.4 |
| Def C: same drawdown (<old 52w high), up to 3 | 15.0 | 0 of 25 | 29.8% | 15.9% | +13.9 | 21 of 25 | 6.4 / 7.4 |
| Def D: 2 drops (no turn1 vol), unconstrained | 20.5 | 0 of 25 | 31.2% | 15.3% | +15.9 | 23 of 25 | 8.6 / 9.8 |
| Def D2: 2 drops (no turn1 vol), same bear <SMA200 | 12.1 | 0 of 25 | 39.6% | 14.0% | +25.6 | 21 of 25 | 3.8 / 5.8 |

### Non-Nasdaq S&P 500 (25 random draws, 2007–26)

| Variant | Buys/period | Empty draws | IRR | SPY same days | Edge (pts) | Ahead SPY | Buys 11–14 / 15–18 |
|---|---|---|---|---|---|---|---|
| Baseline: 1 buy/stock (cap 1) | 14.6 | 0 of 25 | 12.5% | 13.5% | -1.0 | 10 of 25 | 8.6 / 10.0 |
| Baseline: repeats cap 4 (spec) | 31.3 | 0 of 25 | 15.1% | 14.4% | +0.7 | 11 of 25 | 13.8 / 18.8 |
| Def A: skip leg 1, legs 2–4 (3 buys) | 16.8 | 0 of 25 | 15.1% | 14.8% | +0.3 | 14 of 25 | 5.2 / 8.8 |
| Def A1: leg 2 only (1 buy) | 9.2 | 0 of 25 | 13.2% | 14.7% | -1.6 | 13 of 25 | 3.0 / 5.2 |
| Def B: same bear (<SMA200), up to 3 buys | 8.2 | 1 of 25 | 14.1% | 15.4% | -1.3 | 14 of 24 | 2.4 / 4.6 |
| Def B1: same bear (<SMA200), 1 buy | 4.6 | 1 of 25 | 9.7% | 15.1% | -5.4 | 11 of 24 | 1.2 / 2.4 |
| Def C: same drawdown (<old 52w high), up to 3 | 13.2 | 0 of 25 | 15.4% | 15.3% | +0.1 | 12 of 25 | 3.8 / 7.2 |
| Def D: 2 drops (no turn1 vol), unconstrained | 16.5 | 0 of 25 | 14.0% | 14.7% | -0.7 | 13 of 25 | 5.2 / 9.0 |
| Def D2: 2 drops (no turn1 vol), same bear <SMA200 | 10.1 | 1 of 25 | 16.0% | 14.7% | +1.3 | 12 of 24 | 3.6 / 5.4 |

### Full S&P 500 pools (zero sampling variance, 2007–26)

| Variant | NQ buys/20 | NQ IRR | NQ vs QQQ | SP500x buys/20 | SP500x IRR | SP500x vs SPY |
|---|---|---|---|---|---|---|
| Baseline: 1 buy/stock (cap 1) | 15.4 | 15.5% | -1.0 | 14.7 | 12.4% | -0.9 |
| Baseline: repeats cap 4 (spec) | 35.4 | 19.2% | +2.4 | 32.1 | 16.3% | +2.0 |
| Def A: skip leg 1, legs 2–4 (3 buys) | 20.0 | 23.5% | +7.4 | 17.3 | 19.8% | +5.2 |
| Def A1: leg 2 only (1 buy) | 10.0 | 19.9% | +3.5 | 9.1 | 15.9% | +1.3 |
| Def B: same bear (<SMA200), up to 3 buys | 9.1 | 32.7% | +16.5 | 8.4 | 21.8% | +6.7 |
| Def B1: same bear (<SMA200), 1 buy | 5.5 | 26.1% | +9.9 | 5.0 | 16.9% | +1.8 |
| Def C: same drawdown (<old 52w high), up to 3 | 15.3 | 22.4% | +5.6 | 14.0 | 20.9% | +5.9 |
| Def D: 2 drops (no turn1 vol), unconstrained | 20.6 | 24.8% | +8.5 | 17.3 | 19.4% | +4.9 |
| Def D2: 2 drops (no turn1 vol), same bear <SMA200 | 12.3 | 29.6% | +13.6 | 10.6 | 22.0% | +7.1 |

### Per-period IRR (avg buys/draw) on Nasdaq 25 draws

| Period | Spec cap 4 | Def A (skip leg 1) | Def B (same bear <SMA200) | Def C (same DD <52wH) |
|---|---|---|---|---|
| 2007–10 | 20.9% (53.4) | 30.7% (34.2) | 31.0% (24.4) | 30.9% (32.8) |
| 2011–14 | 31.8% (19.4) | 45.8% (7.4) | 62.6% (1.6) | 43.7% (6.4) |
| 2015–18 | 10.5% (20.0) | 9.6% (8.8) | 12.0% (3.2) | 5.8% (7.4) |
| 2019–22 | 18.9% (43.4) | 21.9% (24.6) | 39.7% (8.8) | 28.2% (13.2) |
| 2023–26 | 30.4% (41.6) | 43.6% (24.6) | 88.4% (7.0) | 40.4% (15.2) |

## 3. Simpler alternative: single deeper drawdown vs. 2-beatdown state machine (Check #1)

### Full S&P 500 pools (2007–26)

| Variant | NQ buys/20 | NQ IRR | QQQ SD | NQ edge | SPx buys/20 | SPx IRR | SPY SD | SPx edge |
|---|---|---|---|---|---|---|---|---|
| DD 30%, cap 1 | 15.4 | 15.5% | 16.5% | -1.0 | 14.7 | 12.4% | 13.3% | -0.9 |
| DD 35%, cap 1 | 13.0 | 16.4% | 17.0% | -0.6 | 12.5 | 12.8% | 14.0% | -1.1 |
| DD 40%, cap 1 | 10.8 | 16.7% | 17.4% | -0.7 | 10.1 | 14.2% | 14.5% | -0.3 |
| DD 45%, cap 1 | 8.8 | 18.0% | 17.7% | +0.4 | 7.8 | 15.3% | 15.0% | +0.3 |
| DD 50%, cap 1 | 6.6 | 19.4% | 17.8% | +1.7 | 5.9 | 16.7% | 15.4% | +1.3 |
| DD 55%, cap 1 | 5.1 | 25.1% | 18.6% | +6.5 | 4.4 | 20.4% | 15.7% | +4.7 |
| DD 60%, cap 1 | 3.8 | 26.7% | 19.3% | +7.4 | 3.5 | 23.3% | 16.0% | +7.3 |
| DD 30%, cap 4 | 35.4 | 19.2% | 16.8% | +2.4 | 32.1 | 16.3% | 14.2% | +2.0 |
| DD 35%, cap 4 | 26.8 | 20.9% | 17.2% | +3.7 | 24.1 | 17.5% | 14.7% | +2.8 |
| DD 40%, cap 4 | 19.9 | 21.5% | 17.5% | +4.1 | 17.7 | 19.2% | 15.0% | +4.1 |
| DD 45%, cap 4 | 14.7 | 22.8% | 17.6% | +5.2 | 12.7 | 20.5% | 15.4% | +5.1 |
| DD 50%, cap 4 | 10.5 | 24.5% | 17.6% | +6.9 | 8.9 | 21.6% | 15.6% | +5.9 |
| DD 55%, cap 4 | 7.1 | 26.9% | 18.1% | +8.8 | 6.4 | 24.4% | 15.9% | +8.4 |
| DD 60%, cap 4 | 4.9 | 27.6% | 19.0% | +8.7 | 4.7 | 25.6% | 16.3% | +9.3 |
| >> Def A: 2 beatdowns (skip leg 1, cap 4) | 20.0 | 23.5% | 16.1% | +7.4 | 17.3 | 19.8% | 14.6% | +5.2 |
| >> Def B: 2 beatdowns same bear (<SMA200) | 9.1 | 32.7% | 16.2% | +16.5 | 8.4 | 21.8% | 15.1% | +6.7 |

### 25 random draws (2007–26)

| Variant | NQ buys | NQ empty | NQ IRR | NQ vs QQQ | NQ ahead | SPx buys | SPx empty | SPx IRR | SPx vs SPY | SPx ahead |
|---|---|---|---|---|---|---|---|---|---|---|
| DD 30%, cap 1 | 15.6 | 0 of 25 | 16.8% | +0.3 | 14 of 25 | 14.6 | 0 of 25 | 12.5% | -1.0 | 10 of 25 |
| DD 35%, cap 1 | 12.9 | 0 of 25 | 17.5% | +0.4 | 13 of 25 | 12.1 | 0 of 25 | 11.7% | -2.4 | 8 of 25 |
| DD 40%, cap 1 | 11.2 | 0 of 25 | 18.3% | +1.0 | 13 of 25 | 10.1 | 0 of 25 | 13.3% | -1.4 | 13 of 25 |
| DD 45%, cap 1 | 9.0 | 0 of 25 | 20.7% | +3.4 | 14 of 25 | 7.3 | 0 of 25 | 15.5% | +0.5 | 12 of 25 |
| DD 50%, cap 1 | 6.5 | 0 of 25 | 23.7% | +7.0 | 14 of 25 | 5.6 | 1 of 25 | 14.4% | -1.1 | 12 of 24 |
| DD 55%, cap 1 | 4.8 | 0 of 25 | 31.4% | +14.9 | 19 of 25 | 3.9 | 4 of 25 | 10.8% | -2.3 | 12 of 21 |
| DD 60%, cap 1 | 3.5 | 4 of 25 | 26.6% | +13.3 | 14 of 21 | 3.2 | 9 of 25 | 15.4% | +1.9 | 9 of 16 |
| DD 30%, cap 4 | 35.6 | 0 of 25 | 22.5% | +5.7 | 19 of 25 | 31.3 | 0 of 25 | 15.1% | +0.7 | 11 of 25 |
| DD 35%, cap 4 | 26.3 | 0 of 25 | 23.8% | +6.6 | 19 of 25 | 22.4 | 0 of 25 | 14.6% | -0.2 | 11 of 25 |
| DD 40%, cap 4 | 19.7 | 0 of 25 | 24.8% | +7.3 | 18 of 25 | 17.3 | 0 of 25 | 15.8% | +0.3 | 14 of 25 |
| DD 45%, cap 4 | 14.5 | 0 of 25 | 27.0% | +9.5 | 20 of 25 | 11.6 | 0 of 25 | 18.7% | +3.0 | 13 of 25 |
| DD 50%, cap 4 | 10.0 | 0 of 25 | 31.5% | +14.6 | 20 of 25 | 8.4 | 1 of 25 | 18.4% | +2.3 | 13 of 24 |
| DD 55%, cap 4 | 6.7 | 0 of 25 | 36.0% | +19.3 | 20 of 25 | 5.5 | 4 of 25 | 14.8% | +1.0 | 11 of 21 |
| DD 60%, cap 4 | 4.5 | 4 of 25 | 31.5% | +17.9 | 16 of 21 | 4.2 | 9 of 25 | 17.4% | +3.7 | 8 of 16 |
| >> Def A: 2 beatdowns (skip leg 1, cap 4) | 19.9 | 0 of 25 | 30.3% | +15.2 | 21 of 25 | 16.8 | 0 of 25 | 15.1% | +0.3 | 14 of 25 |
| >> Def B: 2 beatdowns same bear (<SMA200) | 9.0 | 0 of 25 | 46.7% | +33.3 | 23 of 25 | 8.2 | 1 of 25 | 14.1% | -1.3 | 14 of 24 |

## 4. Systemic crash vs. idiosyncratic collapse (Check #2, full S&P 500 pools 2007–26)

| Strategy | Regime | NQ trades | NQ/20 | NQ IRR | QQQ SD | NQ edge | SPx trades | SPx/20 | SPx IRR | SPY SD | SPx edge |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Spec (DD 30%, legs 1–4) | Unconstrained | 922 | 35.4 | 19.2% | 16.8% | +2.4 | 2249 | 32.1 | 16.3% | 14.2% | +2.0 |
| Spec (DD 30%, legs 1–4) | Index < SMA 200 (signal day) | 475 | 19.4 | 23.3% | 19.5% | +3.8 | 1350 | 20.0 | 19.2% | 16.2% | +3.0 |
| Spec (DD 30%, legs 1–4) | Index < SMA 200 (within 90d) | 697 | 27.4 | 21.1% | 18.4% | +2.7 | 1909 | 27.5 | 17.1% | 14.9% | +2.2 |
| Spec (DD 30%, legs 1–4) | Index down >= 15% (within 90d) | 567 | 22.7 | 22.5% | 19.2% | +3.2 | 1445 | 21.1 | -1.1% | 26.6% | -27.7 |
| Spec (DD 30%, legs 1–4) | Index down >= 20% (within 90d) | 460 | 17.9 | 0.1% | 44.5% | -44.4 | 972 | 14.3 | 24.2% | 18.3% | +6.0 |
| Spec (DD 30%, legs 1–4) | Idiosyncratic ONLY (bull market) | 314 | 11.2 | 11.8% | 10.9% | +0.9 | 640 | 8.7 | 7.9% | 8.6% | -0.7 |
| Def A (skip leg 1, legs 2–4) | Unconstrained | 520 | 20.0 | 23.5% | 16.1% | +7.4 | 1204 | 17.3 | 19.8% | 14.6% | +5.2 |
| Def A (skip leg 1, legs 2–4) | Index < SMA 200 (signal day) | 271 | 11.3 | 32.8% | 18.8% | +14.0 | 734 | 11.0 | 24.3% | 17.2% | +7.0 |
| Def A (skip leg 1, legs 2–4) | Index < SMA 200 (within 90d) | 373 | 15.1 | 26.4% | 17.3% | +9.1 | 982 | 14.4 | 21.7% | 15.6% | +6.1 |
| Def A (skip leg 1, legs 2–4) | Index down >= 15% (within 90d) | 289 | 12.2 | 32.0% | 18.6% | +13.4 | 728 | 11.0 | 4.5% | 27.7% | -23.2 |
| Def A (skip leg 1, legs 2–4) | Index down >= 20% (within 90d) | 236 | 9.9 | 9.5% | 44.1% | -34.6 | 558 | 8.6 | 31.6% | 18.8% | +12.8 |
| Def A (skip leg 1, legs 2–4) | Idiosyncratic ONLY (bull market) | 203 | 6.8 | 10.6% | 9.9% | +0.7 | 392 | 5.2 | 7.1% | 8.5% | -1.4 |
| Def B (same bear <SMA200) | Unconstrained | 211 | 9.1 | 32.7% | 16.2% | +16.5 | 545 | 8.4 | 21.8% | 15.1% | +6.7 |
| Def B (same bear <SMA200) | Index < SMA 200 (signal day) | 131 | 6.2 | 40.0% | 17.8% | +22.1 | 383 | 6.2 | 28.0% | 17.7% | +10.3 |
| Def B (same bear <SMA200) | Index < SMA 200 (within 90d) | 173 | 7.8 | 32.5% | 17.1% | +15.4 | 472 | 7.5 | 24.2% | 15.9% | +8.3 |
| Def B (same bear <SMA200) | Index down >= 15% (within 90d) | 141 | 6.6 | 35.3% | 17.9% | +17.4 | 367 | 6.0 | 32.3% | 18.5% | +13.7 |
| Def B (same bear <SMA200) | Index down >= 20% (within 90d) | 120 | 5.6 | 45.7% | 17.9% | +27.8 | 295 | 4.9 | 39.0% | 18.9% | +20.0 |
| Def B (same bear <SMA200) | Idiosyncratic ONLY (bull market) | 61 | 2.1 | 21.6% | 10.7% | +10.9 | 140 | 1.9 | 7.2% | 9.4% | -2.2 |
| Single DD 45% (cap 4) | Unconstrained | 373 | 14.7 | 22.8% | 17.6% | +5.2 | 858 | 12.7 | 20.5% | 15.4% | +5.1 |
| Single DD 45% (cap 4) | Index < SMA 200 (signal day) | 216 | 9.2 | 26.7% | 19.9% | +6.8 | 620 | 9.5 | 24.6% | 17.1% | +7.6 |
| Single DD 45% (cap 4) | Index < SMA 200 (within 90d) | 306 | 12.4 | 23.9% | 18.7% | +5.2 | 761 | 11.4 | 21.9% | 16.0% | +5.9 |
| Single DD 45% (cap 4) | Index down >= 15% (within 90d) | 253 | 10.4 | 27.5% | 20.1% | +7.4 | 631 | 9.5 | 18.7% | 27.5% | -8.8 |
| Single DD 45% (cap 4) | Index down >= 20% (within 90d) | 212 | 8.6 | 5.6% | 45.3% | -39.8 | 476 | 7.3 | 29.8% | 19.2% | +10.6 |
| Single DD 45% (cap 4) | Idiosyncratic ONLY (bull market) | 101 | 3.6 | 10.4% | 11.0% | -0.5 | 176 | 2.4 | 7.5% | 8.9% | -1.4 |
| Single DD 50% (cap 1) | Unconstrained | 166 | 6.6 | 19.4% | 17.8% | +1.7 | 397 | 5.9 | 16.7% | 15.4% | +1.3 |
| Single DD 50% (cap 1) | Index < SMA 200 (signal day) | 103 | 4.4 | 23.0% | 19.8% | +3.2 | 297 | 4.5 | 18.9% | 16.7% | +2.2 |
| Single DD 50% (cap 1) | Index < SMA 200 (within 90d) | 149 | 5.9 | 21.0% | 18.8% | +2.2 | 364 | 5.4 | 17.4% | 15.8% | +1.7 |
| Single DD 50% (cap 1) | Index down >= 15% (within 90d) | 130 | 5.2 | 24.8% | 20.6% | +4.1 | 299 | 4.5 | 22.5% | 18.3% | +4.1 |
| Single DD 50% (cap 1) | Index down >= 20% (within 90d) | 114 | 4.5 | 27.5% | 20.8% | +6.6 | 239 | 3.6 | 25.5% | 18.9% | +6.6 |
| Single DD 50% (cap 1) | Idiosyncratic ONLY (bull market) | 30 | 1.2 | 9.3% | 11.3% | -2.0 | 74 | 1.0 | 6.3% | 9.2% | -2.9 |

## 5A. Fixed budget ($4,000/period, idle cash counted, 2007–26)

| Universe | Variant ($4,000 fixed budget) | Avg budget in stocks | Total IRR (3% cash) | Total IRR (idle in index) | Paid / unpaid | Avg max DD (3% cash) |
|---|---|---|---|---|---|---|
| Nasdaq 25 draws | QQQ bought at start ($4,000) | 100% | 15.6% | 15.6% | – | – |
| Nasdaq 25 draws | List bought at start ($4,000) | 100% | 13.7% | 13.7% | – | – |
| Nasdaq 25 draws | Spec: DD 30% cap 4 | 71% | 14.1% | 18.0% | 19.3 / 16.2 | -31.9% |
| Nasdaq 25 draws | Spec: DD 30% cap 1 | 59% | 11.1% | 15.8% | 15.6 / 0.0 | -24.7% |
| Nasdaq 25 draws | Def A: skip leg 1 (legs 2–4) | 39% | 11.8% | 19.0% | 15.6 / 4.3 | -24.6% |
| Nasdaq 25 draws | Def B: same bear (<SMA200) | 23% | 10.7% | 18.9% | 8.1 / 0.9 | -17.4% |
| Nasdaq 25 draws | Single DD 45% cap 1 | 31% | 8.5% | 16.4% | 9.0 / 0.0 | -17.3% |
| Nasdaq 25 draws | Single DD 45% cap 4 | 38% | 11.2% | 18.3% | 12.4 / 2.2 | -23.1% |
| Nasdaq 25 draws | Single DD 50% cap 1 | 22% | 7.5% | 16.6% | 6.5 / 0.0 | -13.6% |
| Nasdaq 25 draws | Systemic Def A (idx DD>=15% 90d) | 25% | 8.9% | 17.6% | 10.0 / 2.4 | -17.9% |
| Nasdaq 25 draws | Systemic DD 45% cap 4 (idx DD>=15% 90d) | 31% | 11.1% | 17.9% | 9.6 / 0.9 | -17.9% |
| Non-Nasdaq 25 draws | SPY bought at start ($4,000) | 100% | 10.7% | 10.7% | – | – |
| Non-Nasdaq 25 draws | List bought at start ($4,000) | 100% | 9.6% | 9.6% | – | – |
| Non-Nasdaq 25 draws | Spec: DD 30% cap 4 | 65% | 8.9% | 10.5% | 18.0 / 13.3 | -30.5% |
| Non-Nasdaq 25 draws | Spec: DD 30% cap 1 | 54% | 8.3% | 10.5% | 14.6 / 0.0 | -21.1% |
| Non-Nasdaq 25 draws | Def A: skip leg 1 (legs 2–4) | 34% | 8.0% | 12.3% | 14.0 / 2.8 | -22.1% |
| Non-Nasdaq 25 draws | Def B: same bear (<SMA200) | 22% | 7.0% | 11.7% | 7.5 / 0.7 | -16.2% |
| Non-Nasdaq 25 draws | Single DD 45% cap 1 | 25% | 6.3% | 11.3% | 7.3 / 0.0 | -12.6% |
| Non-Nasdaq 25 draws | Single DD 45% cap 4 | 31% | 7.8% | 11.8% | 10.1 / 1.5 | -18.0% |
| Non-Nasdaq 25 draws | Single DD 50% cap 1 | 19% | 5.9% | 11.5% | 5.6 / 0.0 | -10.2% |
| Non-Nasdaq 25 draws | Systemic Def A (idx DD>=15% 90d) | 24% | 8.7% | 12.9% | 9.2 / 1.9 | -15.7% |
| Non-Nasdaq 25 draws | Systemic DD 45% cap 4 (idx DD>=15% 90d) | 25% | 8.3% | 12.4% | 8.0 / 1.1 | -14.2% |

## 5B. Opportunistic Comeback sleeve inside `Trend + Bear` shared cash (Check #3A)

| Window | Architecture ($3k + $500/mo) | Avg sleeve buys | Deposited | End value | Account IRR | Max DD |
|---|---|---|---|---|---|---|
| 2007–26 (20y, QQQ) | Always-in QQQ (same deposits) | – | 122,500 | 958,997 | 17.5% | – |
| 2007–26 (20y, QQQ) | Pure Trend + Bear (QQQ spec) | 0 | 122,500 | 577,796 | 13.5% | -27.2% |
| 2007–26 (20y, QQQ) | T+B + Spec cap 4 (hold) | 53.2 | 122,500 | 904,523 | 16.9% | -29.6% |
| 2007–26 (20y, QQQ) | T+B + Def A skip leg 1 (hold) | 37.2 | 122,500 | 939,179 | 17.1% | -29.4% |
| 2007–26 (20y, QQQ) | T+B + Def A skip leg 1 (sell on uptrend) | 51.2 | 122,500 | 572,274 | 13.4% | -27.1% |
| 2007–26 (20y, QQQ) | T+B + Def B same bear <SMA200 (hold) | 21.0 | 122,500 | 958,649 | 17.2% | -30.7% |
| 2007–26 (20y, QQQ) | T+B + Single DD 45% cap 4 (hold) | 31.0 | 122,500 | 1,092,262 | 17.9% | -31.9% |
| 2007–26 (20y, QQQ) | T+B + Single DD 50% cap 1 (hold) | 20.8 | 122,500 | 788,480 | 15.9% | -27.1% |
| 2000–26 (27y, QQQ) | Always-in QQQ (same deposits) | – | 164,500 | 1,781,979 | 14.6% | – |
| 2000–26 (27y, QQQ) | Pure Trend + Bear (QQQ spec) | 0 | 164,500 | 1,100,238 | 11.9% | -31.8% |
| 2000–26 (27y, QQQ) | T+B + Spec cap 4 (hold) | 47.6 | 164,500 | 2,556,008 | 16.3% | -35.5% |
| 2000–26 (27y, QQQ) | T+B + Def A skip leg 1 (hold) | 47.6 | 164,500 | 1,951,812 | 14.9% | -32.8% |
| 2000–26 (27y, QQQ) | T+B + Def A skip leg 1 (sell on uptrend) | 89.6 | 164,500 | 1,121,211 | 12.0% | -32.5% |
| 2000–26 (27y, QQQ) | T+B + Def B same bear <SMA200 (hold) | 43.6 | 164,500 | 1,660,872 | 14.1% | -32.3% |
| 2000–26 (27y, QQQ) | T+B + Single DD 45% cap 4 (hold) | 45.6 | 164,500 | 2,777,871 | 16.7% | -35.2% |
| 2000–26 (27y, QQQ) | T+B + Single DD 50% cap 1 (hold) | 29.2 | 164,500 | 2,242,685 | 15.6% | -33.3% |

## 6. Out-of-sample tests: 2000–03 dot-com bust, 2003–06, and European large caps (Check #3B)

### 2000–03 & 2003–06 on S&P 500 members (full drawable pools)

| Universe | Period | Variant | Trades (per 20) | Strategy IRR | Index same days | Edge (pts) |
|---|---|---|---|---|---|---|
| S&P 500 Nasdaq | 2000–03 | List held (48 stocks) / QQQ start | – | 2.8% | -21.3% | +24.1 |
| S&P 500 Nasdaq | 2000–03 | Baseline: DD 30% cap 1 | 47 (19.6/20) | 3.8% | -20.6% | +24.4 |
| S&P 500 Nasdaq | 2000–03 | Baseline: DD 30% cap 4 (spec) | 153 (63.8/20) | 7.1% | -7.7% | +14.8 |
| S&P 500 Nasdaq | 2000–03 | Def A: skip leg 1 (legs 2–4) | 106 (44.2/20) | 9.3% | -1.4% | +10.7 |
| S&P 500 Nasdaq | 2000–03 | Def B: same bear (<SMA200) | 61 (25.4/20) | 14.1% | -0.7% | +14.8 |
| S&P 500 Nasdaq | 2000–03 | Def C: same DD (<52wH) | 98 (40.8/20) | 8.7% | -1.9% | +10.6 |
| S&P 500 Nasdaq | 2000–03 | Single DD 45% cap 1 | 38 (15.8/20) | 3.8% | -13.9% | +17.7 |
| S&P 500 Nasdaq | 2000–03 | Single DD 45% cap 4 | 89 (37.1/20) | 12.0% | -1.7% | +13.7 |
| S&P 500 Nasdaq | 2000–03 | Single DD 50% cap 1 | 32 (13.3/20) | 2.5% | -13.9% | +16.4 |
| S&P 500 Nasdaq | 2000–03 | Single DD 50% cap 4 | 76 (31.7/20) | 12.2% | -0.8% | +13.0 |
| S&P 500 Nasdaq | 2000–03 | Systemic Def A (idx DD>=15% 90d) | 106 (44.2/20) | 9.3% | -1.4% | +10.7 |
| S&P 500 Nasdaq | 2003–06 | List held (57 stocks) / QQQ start | – | 22.1% | 14.6% | +7.5 |
| S&P 500 Nasdaq | 2003–06 | Baseline: DD 30% cap 1 | 45 (15.8/20) | 26.2% | 14.4% | +11.8 |
| S&P 500 Nasdaq | 2003–06 | Baseline: DD 30% cap 4 (spec) | 83 (29.1/20) | 24.5% | 13.6% | +10.9 |
| S&P 500 Nasdaq | 2003–06 | Def A: skip leg 1 (legs 2–4) | 38 (13.3/20) | 17.0% | 10.6% | +6.4 |
| S&P 500 Nasdaq | 2003–06 | Def B: same bear (<SMA200) | 9 (3.2/20) | 10.2% | 11.4% | -1.2 |
| S&P 500 Nasdaq | 2003–06 | Def C: same DD (<52wH) | 24 (8.4/20) | 16.9% | 10.5% | +6.4 |
| S&P 500 Nasdaq | 2003–06 | Single DD 45% cap 1 | 26 (9.1/20) | 32.8% | 14.9% | +17.9 |
| S&P 500 Nasdaq | 2003–06 | Single DD 45% cap 4 | 36 (12.6/20) | 31.6% | 14.7% | +16.9 |
| S&P 500 Nasdaq | 2003–06 | Single DD 50% cap 1 | 22 (7.7/20) | 26.4% | 15.1% | +11.3 |
| S&P 500 Nasdaq | 2003–06 | Single DD 50% cap 4 | 26 (9.1/20) | 25.0% | 14.9% | +10.1 |
| S&P 500 Nasdaq | 2003–06 | Systemic Def A (idx DD>=15% 90d) | 21 (7.4/20) | 22.4% | 11.6% | +10.8 |
| S&P 500 Non-Nasdaq | 2000–03 | List held (191 stocks) / SPY start | – | 9.8% | -5.2% | +15.0 |
| S&P 500 Non-Nasdaq | 2000–03 | Baseline: DD 30% cap 1 | 185 (19.4/20) | 12.6% | -4.3% | +16.9 |
| S&P 500 Non-Nasdaq | 2000–03 | Baseline: DD 30% cap 4 (spec) | 521 (54.6/20) | 16.3% | 0.2% | +16.1 |
| S&P 500 Non-Nasdaq | 2000–03 | Def A: skip leg 1 (legs 2–4) | 336 (35.2/20) | 20.1% | 4.0% | +16.1 |
| S&P 500 Non-Nasdaq | 2000–03 | Def B: same bear (<SMA200) | 125 (13.1/20) | 36.3% | 2.9% | +33.4 |
| S&P 500 Non-Nasdaq | 2000–03 | Def C: same DD (<52wH) | 269 (28.2/20) | 22.0% | 3.5% | +18.5 |
| S&P 500 Non-Nasdaq | 2000–03 | Single DD 45% cap 1 | 122 (12.8/20) | 17.3% | -2.1% | +19.4 |
| S&P 500 Non-Nasdaq | 2000–03 | Single DD 45% cap 4 | 211 (22.1/20) | 28.2% | 1.0% | +27.2 |
| S&P 500 Non-Nasdaq | 2000–03 | Single DD 50% cap 1 | 92 (9.6/20) | 18.2% | -1.3% | +19.4 |
| S&P 500 Non-Nasdaq | 2000–03 | Single DD 50% cap 4 | 145 (15.2/20) | 32.3% | 1.2% | +31.1 |
| S&P 500 Non-Nasdaq | 2000–03 | Systemic Def A (idx DD>=15% 90d) | 258 (27.0/20) | 20.0% | 9.3% | +10.7 |
| S&P 500 Non-Nasdaq | 2003–06 | List held (204 stocks) / SPY start | – | 20.0% | 13.6% | +6.4 |
| S&P 500 Non-Nasdaq | 2003–06 | Baseline: DD 30% cap 1 | 143 (14.0/20) | 23.5% | 15.4% | +8.2 |
| S&P 500 Non-Nasdaq | 2003–06 | Baseline: DD 30% cap 4 (spec) | 200 (19.6/20) | 30.1% | 15.2% | +14.9 |
| S&P 500 Non-Nasdaq | 2003–06 | Def A: skip leg 1 (legs 2–4) | 57 (5.6/20) | 65.7% | 14.0% | +51.7 |
| S&P 500 Non-Nasdaq | 2003–06 | Def B: same bear (<SMA200) | 13 (1.3/20) | 104.8% | 15.5% | +89.3 |
| S&P 500 Non-Nasdaq | 2003–06 | Def C: same DD (<52wH) | 31 (3.0/20) | 78.4% | 13.9% | +64.5 |
| S&P 500 Non-Nasdaq | 2003–06 | Single DD 45% cap 1 | 63 (6.2/20) | 29.8% | 15.6% | +14.2 |
| S&P 500 Non-Nasdaq | 2003–06 | Single DD 45% cap 4 | 72 (7.1/20) | 42.7% | 15.5% | +27.3 |
| S&P 500 Non-Nasdaq | 2003–06 | Single DD 50% cap 1 | 43 (4.2/20) | 29.7% | 15.6% | +14.0 |
| S&P 500 Non-Nasdaq | 2003–06 | Single DD 50% cap 4 | 48 (4.7/20) | 48.2% | 15.6% | +32.5 |
| S&P 500 Non-Nasdaq | 2003–06 | Systemic Def A (idx DD>=15% 90d) | 6 (0.6/20) | 108.6% | 15.3% | +93.3 |

### Eurozone large caps (EUR, 2007–26, 5 periods)

| Variant (Eurozone blue chips, 2007–26) | Buys/20 | Strategy IRR | ^STOXX50E same days | vs ^STOXX50E | vs ^GDAXI (TR) |
|---|---|---|---|---|---|
| Euro blue chips held (79–83 stocks) | – | 8.8% | 2.2% | +6.5 | – |
| Baseline: DD 30% cap 1 | 14.9 | 9.5% | 4.0% | +5.6 | 9.0% (+0.5) |
| Baseline: DD 30% cap 4 (spec) | 32.8 | 13.4% | 5.4% | +8.0 | 10.3% (+3.1) |
| Def A: skip leg 1 (legs 2–4) | 17.9 | 18.2% | 6.3% | +11.8 | 10.7% (+7.5) |
| Def B: same bear (<SMA200) | 9.1 | 23.7% | 7.4% | +16.3 | 11.7% (+11.9) |
| Def C: same DD (<52wH) | 15.1 | 19.1% | 6.5% | +12.6 | 10.8% (+8.3) |
| Single DD 45% cap 1 | 8.4 | 14.7% | 6.3% | +8.4 | 11.5% (+3.1) |
| Single DD 45% cap 4 | 12.4 | 18.4% | 7.1% | +11.3 | 12.3% (+6.0) |
| Single DD 50% cap 1 | 6.5 | 17.7% | 6.7% | +11.0 | 11.8% (+5.9) |
| Single DD 50% cap 4 | 8.8 | 20.5% | 7.4% | +13.1 | 12.5% (+8.0) |
| Systemic Def A (idx DD>=15% 90d) | 14.3 | 18.8% | 7.9% | +10.9 | 11.4% (+7.3) |

## 7. Survivorship audit & delisted-zero stress test (Check #3C)

### Missing S&P 500 members by period start

| Period start | S&P 500 members | Drawable | Nasdaq / Other | Missing from dataset | Delisted/no Yahoo | Reused ticker |
|---|---|---|---|---|---|---|
| 2000–03 | 492 | 239 | 48 / 191 | 253 (51.4%) | 197 | 4 |
| 2003–06 | 494 | 261 | 57 / 204 | 233 (47.2%) | 183 | 5 |
| 2007–10 | 497 | 295 | 67 / 228 | 202 (40.6%) | 168 | 5 |
| 2011–14 | 497 | 344 | 85 / 259 | 153 (30.8%) | 140 | 0 |
| 2015–18 | 499 | 379 | 94 / 285 | 120 (24.0%) | 106 | 0 |
| 2019–22 | 505 | 442 | 124 / 318 | 63 (12.5%) | 53 | 0 |
| 2023–26 | 503 | 473 | 145 / 328 | 30 (6.0%) | 20 | 0 |

Notable bankrupt / distressed delisted tickers missing from Yahoo in `sp500-membership.csv`: 2000–03: BBBY, BSC, ENRNQ, LEHMQ, MIR, MTLQQ, WAMUQ, 2007–10: BBBY, BSC, LEHMQ, MTLQQ, SHLD, WAMUQ, 2011–14: BBBY, SHLD, 2015–18: BBBY, 2019–22: SIVB, 2023–26: FRC, SBNY, SIVB

### Zero-injection sensitivity (1, 2, or 3 traded stocks go to $0 per 20-stock draw)

| Universe | Variant | Index SD | 0 zeros | 1 zero/draw | 2 zeros/draw | 3 zeros/draw | Cost of 1st zero (pts) |
|---|---|---|---|---|---|---|---|
| Nasdaq 25 draws | Spec: DD 30% cap 4 | 16.8% | 22.5% | 19.0% | 15.7% | 11.3% | -3.5 |
| Nasdaq 25 draws | Def A: skip leg 1 (legs 2–4) | 15.1% | 30.3% | 20.1% | 4.6% | -9.7% | -10.2 |
| Nasdaq 25 draws | Def B: same bear (<SMA200) | 13.5% | 46.7% | 1.0% | -33.5% | -46.6% | -45.7 |
| Nasdaq 25 draws | Single DD 45% cap 4 | 17.4% | 27.0% | 17.2% | 1.9% | -11.2% | -9.8 |
| Nasdaq 25 draws | Single DD 50% cap 1 | 16.6% | 23.7% | -4.8% | -22.2% | -36.9% | -28.4 |
| Nasdaq 25 draws | Systemic Def A (idx DD>=15%) | 22.0% | 35.1% | -4.1% | -20.9% | -31.6% | -39.2 |
| Non-Nasdaq 25 draws | Spec: DD 30% cap 4 | 14.4% | 15.1% | 11.3% | 7.4% | 2.9% | -3.8 |
| Non-Nasdaq 25 draws | Def A: skip leg 1 (legs 2–4) | 14.8% | 15.1% | 1.0% | -11.2% | -25.7% | -14.2 |
| Non-Nasdaq 25 draws | Def B: same bear (<SMA200) | 15.4% | 14.1% | -21.2% | -50.0% | -59.2% | -35.4 |
| Non-Nasdaq 25 draws | Single DD 45% cap 4 | 15.8% | 18.7% | 4.3% | -24.6% | -36.6% | -14.5 |
| Non-Nasdaq 25 draws | Single DD 50% cap 1 | 15.4% | 14.4% | -16.3% | -39.5% | -50.2% | -30.7 |
| Non-Nasdaq 25 draws | Systemic Def A (idx DD>=15%) | 18.7% | 27.9% | -0.0% | -17.0% | -27.8% | -27.9 |

### Parametric survivorship stress test (prob p that each traded stock goes to $0)

| Universe | Variant | Index SD | p=0% | p=5% | p=10% | p=15% | p=20% | p=25% | Break-even p* |
|---|---|---|---|---|---|---|---|---|---|
| Nasdaq 25 draws | Spec: DD 30% cap 4 | 16.8% | 22.5% | 19.8% | 17.3% | 14.1% | 11.7% | 8.1% | ~10.8% |
| Nasdaq 25 draws | Def A: skip leg 1 (legs 2–4) | 15.1% | 30.3% | 26.6% | 22.8% | 18.4% | 13.6% | 9.4% | ~18.4% |
| Nasdaq 25 draws | Def B: same bear (<SMA200) | 13.5% | 46.7% | 41.8% | 36.4% | 30.1% | 23.7% | 17.0% | >25% |
| Nasdaq 25 draws | Single DD 45% cap 4 | 17.4% | 27.0% | 24.1% | 20.7% | 17.4% | 13.5% | 10.1% | ~14.9% |
| Nasdaq 25 draws | Single DD 50% cap 1 | 16.6% | 23.7% | 20.1% | 16.7% | 12.8% | 8.3% | 6.3% | ~10.1% |
| Nasdaq 25 draws | Systemic Def A (idx DD>=15%) | 22.0% | 35.1% | 30.2% | 25.8% | 19.9% | 15.6% | 9.5% | ~13.2% |
| Non-Nasdaq 25 draws | Spec: DD 30% cap 4 | 14.4% | 15.1% | 12.6% | 9.9% | 7.6% | 4.7% | 1.5% | ~1.4% |
| Non-Nasdaq 25 draws | Def A: skip leg 1 (legs 2–4) | 14.8% | 15.1% | 11.5% | 7.7% | 4.4% | 0.1% | -4.3% | ~0.4% |
| Non-Nasdaq 25 draws | Def B: same bear (<SMA200) | 15.4% | 14.1% | 10.8% | 6.6% | 2.7% | -1.8% | -6.4% | 0% (no edge) |
| Non-Nasdaq 25 draws | Single DD 45% cap 4 | 15.8% | 18.7% | 16.1% | 12.7% | 9.6% | 5.8% | 1.7% | ~5.5% |
| Non-Nasdaq 25 draws | Single DD 50% cap 1 | 15.4% | 14.4% | 11.3% | 7.2% | 4.4% | 0.6% | -2.9% | 0% (no edge) |
| Non-Nasdaq 25 draws | Systemic Def A (idx DD>=15%) | 18.7% | 27.9% | 23.9% | 19.8% | 15.7% | 11.6% | 9.2% | ~11.3% |
