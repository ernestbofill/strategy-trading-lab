# Comeback v2 Simplification / Parameter Ablation Study



Complete annual-refreshed Nasdaq S&P 500 pool (`67–151` stocks, 2007–26, vs. `QQQ`) and out-of-sample complete non-Nasdaq S&P 500 pool (`228–355` stocks, vs. `SPY`). Outside-funded per signal, 1 buy per stock per crash (1y cooldown), no idle cash, no tax. Results are **annualized portfolio IRR** at **1 year** and **2 years** after entry vs. buying the index on the exact same days.

## Nasdaq S&P 500 (vs. QQQ) — −60% drop

| Variant (−60%) | 20y buys | 1y IRR vs idx (edge) | 2y IRR/yr vs idx (edge) | 2y Win/Beat | 2y p* |
|---|---|---|---|---|---|
| Full spec v2 (baseline) | 84 (4.2/yr) | 64.1% vs 36.1% (+28.0) | 49.2% vs 29.5% (+19.7) | 81% / 52% | 25% |
| − No volume rule | 101 (5.0/yr) | 49.8% vs 35.1% (+14.7) | 41.4% vs 28.8% (+12.6) | 77% / 51% | 17% |
| − No below SMA 200 | 84 (4.2/yr) | 64.1% vs 36.1% (+28.0) | 49.2% vs 29.5% (+19.7) | 81% / 52% | 25% |
| − No 90d candidate window (down ≥DD% today) | 52 (2.6/yr) | 69.0% vs 34.7% (+34.3) | 51.6% vs 29.8% (+21.8) | 77% / 55% | 27% |
| − No volume, no SMA 200 | 101 (5.0/yr) | 49.8% vs 35.1% (+14.7) | 41.4% vs 28.8% (+12.6) | 77% / 51% | 17% |
| − No volume, no SMA 200, no 90d cand | 68 (3.4/yr) | 61.9% vs 34.6% (+27.3) | 49.8% vs 29.2% (+20.6) | 77% / 60% | 26% |
| − Same + no up-day & no chase cap (just ≥+10% off 90d low) | 69 (3.5/yr) | 62.7% vs 34.3% (+28.4) | 49.4% vs 28.6% (+20.7) | 75% / 59% | 26% |
| − Same (with 90d cand), no vol/SMA/up/chase | 97 (4.8/yr) | 50.3% vs 34.7% (+15.5) | 42.3% vs 28.3% (+14.0) | 75% / 51% | 19% |
| − No turn at all: buy immediately on −DD% drop | 89 (4.5/yr) | 54.8% vs 35.1% (+19.7) | 43.3% vs 28.2% (+15.1) | 74% / 56% | 20% |
| − No turn & no index filter (bare −DD% drop) | 117 (5.8/yr) | 47.8% vs 32.5% (+15.3) | 38.1% vs 27.1% (+11.0) | 73% / 51% | 15% |

## Nasdaq S&P 500 (vs. QQQ) — −65% drop

| Variant (−65%) | 20y buys | 1y IRR vs idx (edge) | 2y IRR/yr vs idx (edge) | 2y Win/Beat | 2y p* |
|---|---|---|---|---|---|
| Full spec v2 (baseline) | 60 (3.0/yr) | 69.3% vs 35.9% (+33.4) | 53.7% vs 30.1% (+23.6) | 78% / 53% | 28% |
| − No volume rule | 70 (3.5/yr) | 58.6% vs 35.8% (+22.7) | 47.4% vs 29.1% (+18.3) | 74% / 54% | 23% |
| − No below SMA 200 | 60 (3.0/yr) | 69.3% vs 35.9% (+33.4) | 53.7% vs 30.1% (+23.6) | 78% / 53% | 28% |
| − No 90d candidate window (down ≥DD% today) | 39 (1.9/yr) | 71.1% vs 36.7% (+34.5) | 51.5% vs 30.4% (+21.1) | 78% / 50% | 26% |
| − No volume, no SMA 200 | 70 (3.5/yr) | 58.6% vs 35.8% (+22.7) | 47.4% vs 29.1% (+18.3) | 74% / 54% | 23% |
| − No volume, no SMA 200, no 90d cand | 48 (2.4/yr) | 64.4% vs 36.0% (+28.4) | 48.2% vs 29.5% (+18.8) | 76% / 53% | 24% |
| − Same + no up-day & no chase cap (just ≥+10% off 90d low) | 52 (2.6/yr) | 67.6% vs 35.3% (+32.3) | 49.6% vs 29.1% (+20.5) | 75% / 52% | 26% |
| − Same (with 90d cand), no vol/SMA/up/chase | 67 (3.4/yr) | 55.8% vs 34.7% (+21.1) | 47.6% vs 28.5% (+19.0) | 71% / 52% | 24% |
| − No turn at all: buy immediately on −DD% drop | 65 (3.2/yr) | 62.0% vs 34.7% (+27.3) | 49.6% vs 29.6% (+19.9) | 77% / 52% | 25% |
| − No turn & no index filter (bare −DD% drop) | 81 (4.0/yr) | 56.2% vs 32.0% (+24.2) | 44.6% vs 27.9% (+16.7) | 73% / 49% | 22% |

## Non-Nasdaq S&P 500 — Out of Sample (vs. SPY) — −60% drop

| Variant (−60%) | 20y buys | 1y IRR vs idx (edge) | 2y IRR/yr vs idx (edge) | 2y Win/Beat | 2y p* |
|---|---|---|---|---|---|
| Full spec v2 (baseline) | 222 (11.1/yr) | 79.2% vs 29.8% (+49.4) | 46.2% vs 22.4% (+23.8) | 85% / 70% | 30% |
| − No volume rule | 239 (11.9/yr) | 77.9% vs 29.1% (+48.8) | 44.9% vs 22.1% (+22.8) | 86% / 70% | 29% |
| − No below SMA 200 | 226 (11.3/yr) | 77.8% vs 29.5% (+48.4) | 45.4% vs 22.2% (+23.2) | 84% / 70% | 29% |
| − No 90d candidate window (down ≥DD% today) | 155 (7.8/yr) | 89.0% vs 30.2% (+58.8) | 52.6% vs 22.9% (+29.6) | 89% / 75% | 35% |
| − No volume, no SMA 200 | 243 (12.2/yr) | 76.7% vs 28.8% (+47.9) | 44.2% vs 21.9% (+22.3) | 85% / 70% | 28% |
| − No volume, no SMA 200, no 90d cand | 178 (8.9/yr) | 85.7% vs 29.9% (+55.8) | 49.7% vs 22.6% (+27.1) | 89% / 73% | 33% |
| − Same + no up-day & no chase cap (just ≥+10% off 90d low) | 193 (9.7/yr) | 77.4% vs 30.3% (+47.1) | 47.2% vs 22.8% (+24.4) | 86% / 71% | 30% |
| − Same (with 90d cand), no vol/SMA/up/chase | 244 (12.2/yr) | 67.6% vs 28.9% (+38.7) | 41.7% vs 21.9% (+19.8) | 85% / 67% | 26% |
| − No turn at all: buy immediately on −DD% drop | 236 (11.8/yr) | 72.7% vs 28.8% (+43.9) | 43.2% vs 21.9% (+21.3) | 85% / 73% | 28% |
| − No turn & no index filter (bare −DD% drop) | 295 (14.8/yr) | 62.7% vs 25.7% (+37.0) | 38.4% vs 20.6% (+17.9) | 80% / 69% | 24% |

## Non-Nasdaq S&P 500 — Out of Sample (vs. SPY) — −65% drop

| Variant (−65%) | 20y buys | 1y IRR vs idx (edge) | 2y IRR/yr vs idx (edge) | 2y Win/Beat | 2y p* |
|---|---|---|---|---|---|
| Full spec v2 (baseline) | 165 (8.2/yr) | 95.0% vs 32.0% (+63.0) | 54.0% vs 23.5% (+30.5) | 88% / 74% | 36% |
| − No volume rule | 179 (8.9/yr) | 94.8% vs 31.6% (+63.2) | 52.4% vs 23.1% (+29.3) | 89% / 74% | 35% |
| − No below SMA 200 | 167 (8.3/yr) | 94.0% vs 31.8% (+62.2) | 53.3% vs 23.3% (+30.1) | 87% / 73% | 35% |
| − No 90d candidate window (down ≥DD% today) | 116 (5.8/yr) | 100.9% vs 30.4% (+70.5) | 58.3% vs 23.1% (+35.2) | 87% / 72% | 40% |
| − No volume, no SMA 200 | 181 (9.1/yr) | 93.9% vs 31.4% (+62.4) | 51.9% vs 22.9% (+28.9) | 88% / 74% | 34% |
| − No volume, no SMA 200, no 90d cand | 132 (6.6/yr) | 104.4% vs 31.2% (+73.2) | 58.1% vs 23.2% (+34.8) | 88% / 75% | 39% |
| − Same + no up-day & no chase cap (just ≥+10% off 90d low) | 143 (7.2/yr) | 89.4% vs 31.1% (+58.3) | 53.7% vs 23.1% (+30.6) | 87% / 75% | 36% |
| − Same (with 90d cand), no vol/SMA/up/chase | 187 (9.3/yr) | 80.6% vs 31.4% (+49.2) | 48.4% vs 22.9% (+25.5) | 86% / 71% | 31% |
| − No turn at all: buy immediately on −DD% drop | 181 (9.1/yr) | 86.9% vs 31.4% (+55.5) | 50.1% vs 23.0% (+27.1) | 87% / 80% | 33% |
| − No turn & no index filter (bare −DD% drop) | 208 (10.4/yr) | 74.3% vs 27.5% (+46.8) | 46.1% vs 21.6% (+24.5) | 83% / 75% | 31% |
