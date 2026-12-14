# Clean Regime Analysis & Outlier-Skew Diagnostics

## 1. Systemic vs. idiosyncratic (excluding trades <60 days before period end)

Removes the December 26–28, 2018 single-trade XIRR artifact where a 3–4 day return annualized to −72%/−90% vs +64%/+118%.

| Strategy | Regime | NQ n (per) | NQ IRR | QQQ SD | NQ edge | NQ win | SPx n (per) | SPx IRR | SPY SD | SPx edge | SPx win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Spec (DD 30%, legs 1–4) | Unconstrained | 873 (5p) | 19.3% | 16.9% | +2.4 | 68.8% | 2169 (5p) | 16.3% | 14.3% | +2.0 | 72.8% |
| Spec (DD 30%, legs 1–4) | Index < SMA 200 (signal day) | 444 (5p) | 23.4% | 19.7% | +3.8 | 76.1% | 1306 (5p) | 19.3% | 16.3% | +3.0 | 80.1% |
| Spec (DD 30%, legs 1–4) | Index < SMA 200 (within 90d) | 658 (5p) | 21.2% | 18.5% | +2.7 | 73.7% | 1848 (5p) | 17.2% | 15.0% | +2.2 | 76.0% |
| Spec (DD 30%, legs 1–4) | Index down >= 15% (within 90d) | 546 (5p) | 22.5% | 19.2% | +3.2 | 75.8% | 1417 (4p) | 21.1% | 17.3% | +3.8 | 81.8% |
| Spec (DD 30%, legs 1–4) | Index down >= 20% (within 90d) | 445 (3p) | 24.2% | 20.1% | +4.1 | 76.4% | 947 (3p) | 24.3% | 18.3% | +6.0 | 84.7% |
| Spec (DD 30%, legs 1–4) | Idiosyncratic ONLY (bull market) | 296 (5p) | 11.9% | 11.0% | +0.9 | 55.7% | 607 (5p) | 7.9% | 8.7% | -0.8 | 55.8% |
| Def A (skip leg 1, legs 2–4) | Unconstrained | 476 (5p) | 23.7% | 16.3% | +7.4 | 66.0% | 1136 (5p) | 19.9% | 14.8% | +5.1 | 69.7% |
| Def A (skip leg 1, legs 2–4) | Index < SMA 200 (signal day) | 242 (5p) | 33.1% | 19.1% | +14.0 | 69.8% | 697 (5p) | 24.5% | 17.4% | +7.1 | 77.8% |
| Def A (skip leg 1, legs 2–4) | Index < SMA 200 (within 90d) | 339 (5p) | 26.8% | 17.7% | +9.1 | 69.0% | 929 (5p) | 21.8% | 15.7% | +6.1 | 73.2% |
| Def A (skip leg 1, legs 2–4) | Index down >= 15% (within 90d) | 270 (5p) | 32.1% | 18.7% | +13.4 | 71.9% | 701 (4p) | 28.1% | 18.6% | +9.5 | 81.0% |
| Def A (skip leg 1, legs 2–4) | Index down >= 20% (within 90d) | 223 (3p) | 36.7% | 19.7% | +17.0 | 74.4% | 534 (3p) | 31.6% | 18.8% | +12.8 | 85.2% |
| Def A (skip leg 1, legs 2–4) | Idiosyncratic ONLY (bull market) | 188 (5p) | 10.8% | 10.2% | +0.7 | 58.0% | 364 (5p) | 7.0% | 8.6% | -1.5 | 53.3% |
| Def B (same bear <SMA200) | Unconstrained | 199 (5p) | 32.8% | 16.4% | +16.5 | 72.9% | 534 (5p) | 21.9% | 15.2% | +6.8 | 77.3% |
| Def B (same bear <SMA200) | Index < SMA 200 (signal day) | 123 (5p) | 40.2% | 18.2% | +22.1 | 73.2% | 377 (5p) | 28.1% | 17.7% | +10.4 | 83.0% |
| Def B (same bear <SMA200) | Index < SMA 200 (within 90d) | 162 (5p) | 32.7% | 17.4% | +15.3 | 73.5% | 465 (5p) | 24.3% | 15.9% | +8.3 | 80.0% |
| Def B (same bear <SMA200) | Index down >= 15% (within 90d) | 136 (5p) | 35.4% | 18.0% | +17.3 | 75.0% | 362 (4p) | 32.3% | 18.6% | +13.8 | 86.2% |
| Def B (same bear <SMA200) | Index down >= 20% (within 90d) | 115 (3p) | 45.8% | 18.1% | +27.7 | 76.5% | 290 (3p) | 39.1% | 19.0% | +20.1 | 91.7% |
| Def B (same bear <SMA200) | Idiosyncratic ONLY (bull market) | 57 (5p) | 21.7% | 10.8% | +10.9 | 68.4% | 135 (5p) | 7.3% | 9.4% | -2.2 | 60.7% |
| Single DD 45% (cap 4) | Unconstrained | 347 (5p) | 23.0% | 17.7% | +5.2 | 66.3% | 833 (5p) | 20.6% | 15.5% | +5.1 | 74.2% |
| Single DD 45% (cap 4) | Index < SMA 200 (signal day) | 199 (5p) | 26.9% | 20.1% | +6.9 | 73.4% | 604 (5p) | 24.7% | 17.1% | +7.6 | 81.1% |
| Single DD 45% (cap 4) | Index < SMA 200 (within 90d) | 285 (5p) | 24.1% | 18.9% | +5.2 | 70.5% | 741 (5p) | 22.0% | 16.1% | +5.9 | 77.5% |
| Single DD 45% (cap 4) | Index down >= 15% (within 90d) | 244 (5p) | 27.6% | 20.1% | +7.4 | 71.7% | 618 (4p) | 26.7% | 18.4% | +8.3 | 82.4% |
| Single DD 45% (cap 4) | Index down >= 20% (within 90d) | 206 (3p) | 31.5% | 21.3% | +10.2 | 72.8% | 465 (3p) | 29.9% | 19.3% | +10.6 | 86.9% |
| Single DD 45% (cap 4) | Idiosyncratic ONLY (bull market) | 92 (5p) | 10.6% | 11.1% | -0.6 | 51.1% | 167 (5p) | 7.5% | 9.0% | -1.4 | 51.5% |
| Single DD 50% (cap 1) | Unconstrained | 158 (5p) | 19.4% | 17.8% | +1.6 | 67.1% | 389 (5p) | 16.8% | 15.5% | +1.3 | 74.0% |
| Single DD 50% (cap 1) | Index < SMA 200 (signal day) | 96 (5p) | 23.1% | 20.0% | +3.2 | 76.0% | 291 (5p) | 19.1% | 16.8% | +2.2 | 81.1% |
| Single DD 50% (cap 1) | Index < SMA 200 (within 90d) | 141 (5p) | 21.0% | 18.8% | +2.2 | 71.6% | 358 (5p) | 17.5% | 15.8% | +1.7 | 76.5% |
| Single DD 50% (cap 1) | Index down >= 15% (within 90d) | 126 (4p) | 24.8% | 20.7% | +4.1 | 73.0% | 296 (4p) | 22.5% | 18.3% | +4.1 | 83.1% |
| Single DD 50% (cap 1) | Index down >= 20% (within 90d) | 110 (3p) | 27.5% | 20.9% | +6.6 | 75.5% | 236 (3p) | 25.5% | 18.9% | +6.6 | 87.3% |
| Single DD 50% (cap 1) | Idiosyncratic ONLY (bull market) | 29 (5p) | 8.7% | 11.4% | -2.6 | 41.4% | 72 (5p) | 6.3% | 9.2% | -3.0 | 45.8% |

## 2. Mean vs. median IRR across the 25 random draws (right-tail skew check)

| Variant | NQ Mean IRR | NQ Median IRR | NQ Med edge | SPx Mean IRR | SPx Median IRR | SPx Med edge |
|---|---|---|---|---|---|---|
| Spec: DD 30% cap 4 | 22.5% | 19.9% | +6.8 | 15.1% | 18.1% | -0.4 |
| Def A: skip leg 1 (legs 2–4) | 30.3% | 26.6% | +13.9 | 15.1% | 17.5% | +1.6 |
| Def B: same bear (<SMA200) | 46.7% | 32.3% | +14.5 | 14.1% | 20.2% | +1.7 |
| Def C: same DD (<52wH) | 29.8% | 28.2% | +11.7 | 15.4% | 17.3% | -0.8 |
| Single DD 45% cap 4 | 27.0% | 25.4% | +7.3 | 18.7% | 19.1% | +1.2 |
| Single DD 50% cap 4 | 31.5% | 29.5% | +10.7 | 18.4% | 20.2% | +2.0 |
| Single DD 50% cap 1 | 23.7% | 20.1% | +3.8 | 14.4% | 17.2% | +1.4 |

## 3. Right-tail concentration in `Def B` (Nasdaq 2023–26, 47 trades: median 26.6% vs. mean 117.8%)

| Stock | Fill date | Max 52w DD | Return to 2026-12-04 |
|---|---|---|---|
| MU | 2025-04-10 | -57.6% | +903.6% |
| MRNA | 2025-09-23 | -85.8% | +846.2% |
| MRNA | 2025-05-20 | -85.8% | +842.7% |
| MRNA | 2025-02-19 | -81.7% | +620.1% |
| AMD | 2025-04-14 | -57.5% | +363.6% |
| LUMN | 2024-07-02 | -58.4% | +257.6% |
| LUMN | 2023-11-06 | -86.8% | +227.3% |
| TER | 2025-04-10 | -58.2% | +214.4% |
| LUMN | 2026-11-11 | -63.8% | -19.0% |
| XRAY | 2025-08-05 | -60.2% | -41.9% |
| ENPH | 2025-05-12 | -67.5% | -59.7% |
| ENPH | 2025-03-06 | -60.7% | -62.0% |
| ENPH | 2024-12-09 | -56.7% | -69.8% |
