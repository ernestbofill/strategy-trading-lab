# Leaders in QuantConnect: official holdings, delisted stocks included

Runs of [`research/leaders/qc_leaders.py`](../leaders/qc_leaders.py) in QuantConnect Cloud (LEAN `v2.5.0.0.18331`, AlgoSeek US equities with delistings, ETF-constituent universes from June 2009). Rules as in `research/leaders/leaders.spec.md`: $200 a buy, 0.2% cost each way, the index bought and sold on the same days. QuantConnect's data ends **2026-09-15**. Only summary tables leave QuantConnect (its terms, section 2.6).

Compared with the local Yahoo proxy (`leaders-review.md`: Nasdaq-listed S&P 500, 2007–26).

## Summary

| Pool | Buys | Held XIRR vs index (edge) | After tax, index unsold | Beta / alpha a year | Max drawdown vs index lots | Worst year | Without NVDA |
|---|---|---|---|---|---|---|---|
| Local proxy, 2007–26 | 77 | +20.1% vs +16.0% (+4.0) | +17.5% vs +17.5% (+0.0) | 1.34 / +5.7% | −60.8% vs −53.4% | −47.4% (2008) | +2.7 |
| **`QQQ_ETF`, 2010–26** | **89** | **+22.1% vs +18.4% (+3.7)** | **+19.2% vs +19.2% (+0.0)** | **1.38 / +2.2%** | **−60.6% vs −35.3%** | **−56.0% (2022)** | **+1.9** |
| **`QQQ_AND_SPY`, 2010–26** | **51** | **+25.4% vs +18.8% (+6.5)** | **+19.9% vs +19.2% (+0.7)** | **1.40 / +5.1%** | **−57.2% vs −35.4%** | **−52.8% (2022)** | **+4.2** |
| **`SPY_ETF` (vs SPY), 2010–26** | **243** | **+14.0% vs +13.5% (+0.6)** | **+14.1% vs +14.5% (−0.4)** | **1.28 / −1.2%** | **−39.9% vs −34.5%** | **−26.4% (2018)** | +0.3 (without `PWR`) |

## Conclusions across the three pools

1. **Best pool: `QQQ ∩ SPY`.** +6.5 points a year held over `QQQ`, +0.7 after tax, +4.2 without `NVDA`. The raw `QQQ` holdings give +3.7 held and +0.0 after tax. The S&P 500 gives +0.6 held and −0.4 after tax. Momentum on +70% leaders works among large profitable tech and growth stocks, not across the whole market (outside tech it buys cyclicals, as the local tests and Europe showed).
2. **Unlike `Comeback`, the S&P 500 is the worst pool for `Leaders`.** Crash rebounds work in every sector; 12-month leadership doesn't.
3. **The edge is small after tax and comes with beta 1.3–1.4.** On the best pool: +0.7 a year after tax, a 2022 of −52.8% against −32.9% for the same buys in `QQQ`.
4. **+70% holds.** On every official pool +70% and +80% are at or near the top, with no sharp peak, so the threshold isn't a fit to one sample.
5. **The proxy was fair.** Delisted stocks didn't matter (0 on the `QQQ` pools, 2 of 243 on `SPY`), and the Nasdaq S&P 500 proxy (+4.0) sits between `QQQ` (+3.7) and `QQQ ∩ SPY` (+6.5).

## Findings, `SPY_ETF` (vs SPY)

1. **No edge.** 243 buys, +14.0% vs +13.5% held (+0.6), median trade +0.1%, beats `SPY` on 33% of trades. After tax −0.4. Alpha after beta −1.2% a year.
2. **2010 dominates.** 75 of 243 buys came in 2010 (post-crash leaders), +0.2 points; 2015–22 trails `SPY` in every window. Only 2023–26 is ahead (+26.2), on 61 buys.
3. **Spread out, not concentrated.** The top stock (`PWR`) makes 7% of the profit; peak 67 open lots in July 2010.
4. **Risk.** Beta 1.28, worst year 2018 at −26.4% vs −3.9%, max drawdown −39.9% vs −34.5%.

## Findings, `QQQ_ETF`

1. **The proxy holds up.** On the official Nasdaq-100 holdings, delisted stocks included, the spec rules beat `QQQ` by +3.7 points a year held, close to the proxy's +4.0. No lot was delisted while held. The 2021 growth stocks that the feedback warned about cost little: the 14 buys of 2021 trail `QQQ` by 2.0 points, the 3 of 2022 by 18.8 points.
2. **After tax the edge is gone.** With 20% tax on each sale and the proceeds into `QQQ`, Leaders ends level with `QQQ` held (+19.2% vs +19.2%), or +0.1 when both are sold at the end. This matches the proxy at every threshold (−0.2 to +0.1).
3. **Mostly beta.** Beta is 1.38; alpha after beta is +2.2% a year (+5.7% on the proxy, which includes 2007–09). Volatility is 33% against 21%. 2022: −56.0% against −32.8% for the same lots in `QQQ`, which is the max drawdown (−60.6% vs −35.3%).
4. **The threshold isn't fragile here.** The edge rises with the threshold (+2.7, +2.0, +3.7, +4.0 for +50% to +80%), so +70% is not a lone peak. Rebuying only after a sale gives +3.1.
5. **One stock.** `NVDA` makes 45% of the profit. Without it the edge is +1.9; without the 3 best trades, +2.1.
6. **Slow sell.** Lots sold by `RS < −25%` are a median 27.8% below their peak (worst −71.5%). Lots up 50% or more at their peak: median peak +153.6%, median at sale +61.0%.

## Findings, `QQQ_AND_SPY` (Nasdaq-100 stocks also in the S&P 500)

1. **Better than the raw `QQQ` holdings, as for `Comeback`.** The S&P 500 filter drops 15–25 stocks a year and cuts buys from 89 to 51, but the edge rises from +3.7 to **+6.5** points a year held, the median trade from +5.7% to **+28.8%**, and the beat rate from 43% to 49%.
2. **Less dependent on one stock.** `NVDA` still makes 52% of the profit, but without it the edge is +4.2 (+1.9 on `QQQ_ETF`), and +4.4 without the 3 best trades.
3. **A small after-tax edge.** +19.9% vs +19.2% with `QQQ` unsold (+0.7), +0.8 when both are sold at the end; every threshold is +0.4 to +0.8.
4. **Same risk.** Beta 1.40, alpha +5.1% a year, volatility 36% vs 21%, worst year 2022 at −52.8% vs −32.9%. Peak 14 open lots.
5. **Threshold.** +5.0, +4.9, +6.5, +6.7 for +50% to +80%: +70% and +80% are the best, with no sharp peak. Rebuying only after a sale gives +5.8.
6. **Slow sell.** A median 26.8% below the peak at sale (worst −63.7%, `AMD` 2019: +557% at peak, sold at +137%).

## Raw tables, `QQQ_ETF` vs `QQQ` (backtest `d955b5be32a034d8022dea1b4926c6db`)

Pool size each January: 2009:100, 2010:100, 2011:100, 2012:100, 2013:99, 2014:100, 2015:107, 2016:106, 2017:107, 2018:106, 2019:103, 2020:103, 2021:102, 2022:101, 2023:97, 2024:100, 2025:100, 2026:103

### Variants, all buys

| Variant | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| RS +50% | 137 (0) | +85.5% / +5.7% | +38.2% | 56% / 39% | +22.7% vs +20.0% (+2.7) | $23,422 vs $10,457 |
| RS +60% | 105 (0) | +60.4% / +5.6% | +32.1% | 54% / 38% | +20.8% vs +18.9% (+2.0) | $12,684 vs $6,738 |
| RS +70% (spec) | 89 (0) | +70.3% / +5.7% | +33.7% | 56% / 43% | +22.1% vs +18.4% (+3.7) | $12,512 vs $5,997 |
| RS +80% | 75 (0) | +77.2% / +5.7% | +33.7% | 55% / 43% | +22.2% vs +18.2% (+4.0) | $11,578 vs $5,049 |
| RS +70%, rebuy only after sale | 80 (0) | +61.3% / +4.9% | +32.1% | 54% / 41% | +21.3% vs +18.2% (+3.1) | $9,806 vs $5,139 |

### After 20% tax on realized gains (proceeds into the index)

| Variant | After tax, QQQ unsold (edge) | After tax, both sold at end (edge) |
|---|---|---|
| RS +50% | +19.3% vs +19.3% (+0.0) | +17.7% vs +17.6% (+0.1) |
| RS +60% | +19.0% vs +19.2% (-0.2) | +17.3% vs +17.5% (-0.2) |
| RS +70% (spec) | +19.2% vs +19.2% (+0.0) | +17.6% vs +17.4% (+0.1) |
| RS +80% | +19.2% vs +19.1% (+0.1) | +17.6% vs +17.5% (+0.2) |
| RS +70%, rebuy only after sale | +19.0% vs +19.2% (-0.1) | +17.4% vs +17.5% (-0.0) |

### Risk: daily book (open lots, idle cash left out)

| Variant | Beta (R²) | Alpha a year | Volatility vs same lots in QQQ | Max drawdown vs QQQ lots | Peak open lots | Three worst years (vs QQQ lots) |
|---|---|---|---|---|---|---|
| RS +50% | 1.33 (0.77) | +0.7% | 31% vs 21% | -54.0% vs -35.2% | 27 (2021-05-13) | 2022: -49.6% vs -32.7%; 2018: -17.4% vs +0.8%; 2015: -5.9% vs +9.1% |
| RS +60% | 1.36 (0.74) | +0.8% | 33% vs 21% | -59.4% vs -35.2% | 21 (2021-05-13) | 2022: -55.0% vs -32.7%; 2018: -18.3% vs +0.7%; 2011: -9.4% vs +3.1% |
| RS +70% (spec) | 1.38 (0.73) | +2.2% | 33% vs 21% | -60.6% vs -35.3% | 20 (2021-05-13) | 2022: -56.0% vs -32.8%; 2016: -11.2% vs +6.1%; 2018: -10.0% vs +0.8% |
| RS +80% | 1.43 (0.70) | +3.8% | 35% vs 21% | -63.4% vs -35.4% | 16 (2021-05-14) | 2022: -58.4% vs -32.9%; 2018: -12.6% vs +1.5%; 2016: -11.2% vs +6.1% |
| RS +70%, rebuy only after sale | 1.37 (0.75) | +1.5% | 33% vs 21% | -59.3% vs -35.1% | 17 (2021-05-13) | 2022: -54.9% vs -32.7%; 2016: -11.2% vs +6.1%; 2018: -10.0% vs +0.8% |

### RS +70% (spec): by buy window

| Window | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| 2010–14 | 26 (0) | +61.0% / +36.1% | +45.6% | 62% / 54% | +20.8% vs +18.4% (+2.4) | $3,174 vs $2,372 |
| 2015–19 | 13 (0) | +50.9% / +1.6% | +40.4% | 54% / 46% | +21.7% vs +20.1% (+1.6) | $1,323 vs $1,051 |
| 2020–22 | 23 (0) | +103.6% / -2.5% | +26.9% | 43% / 17% | +25.1% vs +13.4% (+11.7) | $4,765 vs $1,237 |
| 2023–26 | 27 (0) | +60.2% / +21.0% | +24.7% | 63% / 52% | +49.0% vs +25.6% (+23.4) | $3,251 vs $1,336 |

### RS +70% (spec): by buy year

| Year | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| 2010 | 15 (0) | +70.4% / +44.0% | +49.2% | 60% / 53% | +21.7% vs +18.7% (+3.0) | $2,112 vs $1,476 |
| 2011 | 4 (0) | +28.7% / +2.4% | +27.6% | 50% / 50% | +12.9% vs +14.8% (-1.9) | $230 vs $221 |
| 2012 | 1 (0) | +119.4% / +119.4% | +73.4% | 100% / 100% | +33.9% vs +22.7% (+11.2) | $239 vs $147 |
| 2013 | 1 (0) | +59.4% / +59.4% | +53.6% | 100% / 100% | +18.2% vs +16.6% (+1.6) | $119 vs $107 |
| 2014 | 5 (0) | +47.4% / +26.6% | +42.0% | 60% / 40% | +19.7% vs +20.1% (-0.4) | $474 vs $420 |
| 2015 | 1 (0) | -5.4% / -5.4% | +7.3% | 0% / 0% | -6.8% vs +9.2% (-16.1) | $-11 vs $15 |
| 2016 | 2 (0) | +107.4% / +107.4% | +65.3% | 50% / 50% | +26.6% vs +19.8% (+6.8) | $430 vs $261 |
| 2017 | 3 (0) | +27.1% / +38.2% | +19.6% | 67% / 67% | +21.5% vs +17.4% (+4.0) | $162 vs $118 |
| 2018 | 3 (0) | -10.2% / -12.8% | +10.6% | 33% / 0% | -9.2% vs +9.5% (-18.8) | $-61 vs $63 |
| 2019 | 4 (0) | +100.3% / +132.8% | +74.3% | 75% / 75% | +33.9% vs +28.6% (+5.2) | $803 vs $594 |
| 2020 | 6 (0) | +328.2% / +44.6% | +56.4% | 83% / 33% | +42.2% vs +16.0% (+26.2) | $3,938 vs $677 |
| 2021 | 14 (0) | +36.4% / -8.4% | +22.5% | 36% / 14% | +11.9% vs +13.9% (-2.0) | $1,020 vs $630 |
| 2022 | 3 (0) | -32.3% / -40.2% | -11.6% | 0% / 0% | -32.9% vs -14.2% (-18.8) | $-194 vs $-70 |
| 2023 | 3 (0) | +225.2% / +287.2% | +79.7% | 67% / 67% | +56.7% vs +31.7% (+25.0) | $1,351 vs $478 |
| 2024 | 4 (0) | +26.6% / +39.5% | +31.1% | 75% / 50% | +16.7% vs +20.7% (-4.0) | $213 vs $249 |
| 2025 | 9 (0) | +65.5% / +5.4% | +22.8% | 67% / 44% | +57.8% vs +23.6% (+34.2) | $1,180 vs $410 |
| 2026 | 11 (0) | +23.1% / +10.4% | +9.0% | 55% / 55% | +65.1% vs +24.4% (+40.8) | $507 vs $199 |

### RS +70% (spec): concentration and giveback

Total profit $12,512; top stocks: NVDA $5,636 (45%), PCLN $1,056 (8%), AMZN $781 (6%), MU $766 (6%), CEG $695 (6%)

| Variant | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| Without the 3 best trades | 86 (0) | +41.6% / +5.6% | +30.7% | 55% / 41% | +20.4% vs +18.4% (+2.1) | $7,156 vs $5,288 |
| Without NVDA | 84 (0) | +40.9% / +4.9% | +30.7% | 54% / 39% | +20.3% vs +18.4% (+1.9) | $6,876 vs $5,151 |

Sold by RS: 73; fall from peak to sale median -27.8% (worst -71.5%). Lots up 50%+ at peak: 37; median peak +153.6%, median at sale +61.0%.

## Raw tables, `QQQ_AND_SPY` vs `QQQ` (backtest `9c7833ae666d34d9135b24c11d786456`)

Pool size each January: 2009:65, 2010:70, 2011:75, 2012:73, 2013:77, 2014:77, 2015:82, 2016:83, 2017:84, 2018:84, 2019:87, 2020:85, 2021:79, 2022:77, 2023:80, 2024:83, 2025:84, 2026:87

### Variants, all buys

| Variant | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| RS +50% | 86 (0) | +121.5% / +21.1% | +44.2% | 64% / 42% | +25.7% vs +20.7% (+5.0) | $20,891 vs $7,607 |
| RS +60% | 61 (0) | +90.8% / +20.1% | +36.7% | 62% / 43% | +24.3% vs +19.5% (+4.9) | $11,073 vs $4,478 |
| RS +70% (spec) | 51 (0) | +105.3% / +28.8% | +38.5% | 65% / 49% | +25.4% vs +18.8% (+6.5) | $10,743 vs $3,926 |
| RS +80% | 42 (0) | +123.4% / +26.5% | +41.6% | 62% / 50% | +25.9% vs +19.2% (+6.7) | $10,362 vs $3,492 |
| RS +70%, rebuy only after sale | 44 (0) | +91.1% / +15.7% | +35.4% | 61% / 45% | +24.3% vs +18.6% (+5.8) | $8,021 vs $3,119 |

### After 20% tax on realized gains (proceeds into the index)

| Variant | After tax, QQQ unsold (edge) | After tax, both sold at end (edge) |
|---|---|---|
| RS +50% | +20.1% vs +19.4% (+0.6) | +18.4% vs +17.6% (+0.7) |
| RS +60% | +19.7% vs +19.3% (+0.4) | +18.0% vs +17.6% (+0.4) |
| RS +70% (spec) | +19.9% vs +19.2% (+0.7) | +18.2% vs +17.5% (+0.8) |
| RS +80% | +20.0% vs +19.2% (+0.8) | +18.4% vs +17.5% (+0.8) |
| RS +70%, rebuy only after sale | +19.6% vs +19.2% (+0.4) | +18.0% vs +17.5% (+0.5) |

### Risk: daily book (open lots, idle cash left out)

| Variant | Beta (R²) | Alpha a year | Volatility vs same lots in QQQ | Max drawdown vs QQQ lots | Peak open lots | Three worst years (vs QQQ lots) |
|---|---|---|---|---|---|---|
| RS +50% | 1.34 (0.73) | +2.8% | 32% vs 21% | -52.7% vs -35.2% | 19 (2026-01-20) | 2022: -45.1% vs -32.7%; 2018: -15.4% vs +0.9%; 2015: -12.7% vs +8.8% |
| RS +60% | 1.38 (0.67) | +3.3% | 35% vs 21% | -55.8% vs -35.1% | 16 (2026-04-01) | 2022: -51.5% vs -32.6%; 2018: -20.4% vs +1.1%; 2011: -11.6% vs +2.9% |
| RS +70% (spec) | 1.40 (0.66) | +5.1% | 36% vs 21% | -57.2% vs -35.4% | 14 (2026-02-10) | 2022: -52.8% vs -32.9%; 2018: -11.5% vs +1.2%; 2011: -11.2% vs +2.9% |
| RS +80% | 1.42 (0.65) | +5.9% | 37% vs 21% | -60.3% vs -35.4% | 13 (2026-04-08) | 2022: -54.1% vs -32.9%; 2018: -12.6% vs +1.5%; 2011: -11.1% vs +3.0% |
| RS +70%, rebuy only after sale | 1.39 (0.68) | +4.1% | 35% vs 21% | -55.3% vs -35.2% | 10 (2026-02-10) | 2022: -51.2% vs -32.7%; 2011: -13.6% vs +2.9%; 2018: -11.5% vs +1.2% |

### RS +70% (spec): by buy window

| Window | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| 2010–14 | 13 (0) | +73.7% / +26.6% | +48.8% | 54% / 46% | +23.5% vs +19.4% (+4.1) | $1,915 vs $1,268 |
| 2015–19 | 9 (0) | +44.6% / +1.6% | +32.5% | 56% / 44% | +20.4% vs +17.4% (+3.0) | $803 vs $585 |
| 2020–22 | 10 (0) | +236.5% / +15.8% | +47.6% | 60% / 20% | +33.5% vs +14.4% (+19.1) | $4,730 vs $952 |
| 2023–26 | 19 (0) | +86.7% / +45.0% | +29.5% | 79% / 68% | +59.8% vs +25.3% (+34.4) | $3,294 vs $1,122 |

### RS +70% (spec): by buy year

| Year | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| 2010 | 7 (0) | +96.5% / +71.3% | +54.7% | 57% / 57% | +27.4% vs +20.4% (+7.0) | $1,351 vs $765 |
| 2011 | 3 (0) | +26.3% / -31.4% | +29.7% | 33% / 33% | +10.1% vs +14.4% (-4.3) | $158 vs $178 |
| 2014 | 3 (0) | +67.8% / +26.6% | +54.1% | 67% / 33% | +22.2% vs +21.4% (+0.8) | $407 vs $324 |
| 2015 | 1 (0) | -5.4% / -5.4% | +7.3% | 0% / 0% | -6.8% vs +9.2% (-16.1) | $-11 vs $15 |
| 2016 | 1 (0) | +223.2% / +223.2% | +123.4% | 100% / 100% | +34.0% vs +22.2% (+11.8) | $446 vs $247 |
| 2017 | 3 (0) | +27.1% / +38.2% | +19.6% | 67% / 67% | +21.5% vs +17.4% (+4.0) | $162 vs $118 |
| 2018 | 2 (0) | -8.9% / -8.9% | +11.3% | 50% / 0% | -7.7% vs +9.7% (-17.4) | $-35 vs $45 |
| 2019 | 2 (0) | +60.2% / +60.2% | +40.2% | 50% / 50% | +19.7% vs +16.6% (+3.1) | $241 vs $161 |
| 2020 | 3 (0) | +565.1% / +60.3% | +87.6% | 100% / 33% | +41.6% vs +15.6% (+25.9) | $3,391 vs $526 |
| 2021 | 6 (0) | +112.0% / -1.1% | +35.8% | 50% / 17% | +24.6% vs +14.8% (+9.9) | $1,344 vs $430 |
| 2022 | 1 (0) | -2.5% / -2.5% | -1.6% | 0% / 0% | -1.6% vs -1.0% (-0.6) | $-5 vs $-3 |
| 2023 | 2 (0) | +347.6% / +347.6% | +107.0% | 100% / 100% | +65.1% vs +28.1% (+37.0) | $1,390 vs $428 |
| 2024 | 3 (0) | +24.1% / +45.0% | +26.1% | 67% / 67% | +16.5% vs +19.6% (-3.1) | $145 vs $156 |
| 2025 | 7 (0) | +89.4% / +73.2% | +27.1% | 86% / 57% | +71.8% vs +24.7% (+47.2) | $1,251 vs $379 |
| 2026 | 7 (0) | +36.3% / +21.0% | +11.3% | 71% / 71% | +94.6% vs +27.7% (+66.9) | $508 vs $158 |

### RS +70% (spec): concentration and giveback

Total profit $10,743; top stocks: NVDA $5,636 (52%), PCLN $1,056 (10%), AMZN $781 (7%), MU $766 (7%), CEG $695 (6%). `NVDA` was bought 4 times (2020, 2021, 2023, 2025), all still open.

| Variant | Buys (delisted) | Trade avg / med | QQQ avg | Win / Beat | Held XIRR vs QQQ (edge) | Profit vs QQQ |
|---|---|---|---|---|---|---|
| Without the 3 best trades | 48 (0) | +56.1% / +23.8% | +33.5% | 62% / 46% | +23.3% vs +18.9% (+4.4) | $5,386 vs $3,218 |
| Without NVDA | 46 (0) | +55.5% / +15.7% | +33.5% | 61% / 43% | +23.1% vs +18.9% (+4.2) | $5,106 vs $3,081 |

Sold by RS: 39; fall from peak to sale median -26.8% (worst -63.7%). Lots up 50%+ at peak: 21; median peak +191.5%, median at sale +67.5%.

## Raw tables, `SPY_ETF` vs `SPY` (backtest `a526b046b8dcf4c1c5259a75b8dd9a8d`)

The log hit QuantConnect's free-tier cap (10 KB a backtest) inside the trade list; every summary table arrived whole.

Pool size each January: 2009:498, 2010:498, 2011:497, 2012:498, 2013:497, 2014:497, 2015:501, 2016:501, 2017:504, 2018:502, 2019:504, 2020:503, 2021:504, 2022:504, 2023:502, 2024:502, 2025:502, 2026:502

### Variants, all buys

| Variant | Buys (delisted) | Trade avg / med | SPY avg | Win / Beat | Held XIRR vs SPY (edge) | Profit vs SPY |
|---|---|---|---|---|---|---|
| RS +50% | 417 (5) | +30.9% / +0.1% | +23.8% | 50% / 31% | +13.4% vs +13.9% (-0.5) | $25,811 vs $19,866 |
| RS +60% | 315 (4) | +35.3% / +1.3% | +24.6% | 51% / 33% | +14.1% vs +13.9% (+0.2) | $22,252 vs $15,495 |
| RS +70% (spec) | 243 (2) | +35.1% / +0.1% | +23.0% | 51% / 33% | +14.0% vs +13.5% (+0.6) | $17,048 vs $11,166 |
| RS +80% | 193 (2) | +35.6% / -4.3% | +22.5% | 48% / 34% | +13.9% vs +13.1% (+0.8) | $13,737 vs $8,696 |
| RS +70%, rebuy only after sale | 225 (2) | +37.9% / +1.2% | +23.7% | 52% / 34% | +14.4% vs +13.5% (+0.9) | $17,035 vs $10,676 |

### After 20% tax on realized gains (proceeds into the index)

| Variant | After tax, SPY unsold (edge) | After tax, both sold at end (edge) |
|---|---|---|
| RS +50% | +14.0% vs +14.6% (-0.5) | +12.6% vs +13.1% (-0.4) |
| RS +60% | +14.1% vs +14.5% (-0.4) | +12.7% vs +13.0% (-0.3) |
| RS +70% (spec) | +14.1% vs +14.5% (-0.4) | +12.7% vs +13.0% (-0.3) |
| RS +80% | +14.1% vs +14.4% (-0.4) | +12.7% vs +13.0% (-0.3) |
| RS +70%, rebuy only after sale | +14.1% vs +14.5% (-0.3) | +12.8% vs +13.0% (-0.2) |

### Risk: daily book (open lots, idle cash left out)

| Variant | Beta (R²) | Alpha a year | Volatility vs same lots in SPY | Max drawdown vs SPY lots | Peak open lots | Three worst years (vs SPY lots) |
|---|---|---|---|---|---|---|
| RS +50% | 1.27 (0.74) | -3.2% | 25% vs 17% | -39.7% vs -34.3% | 93 (2010-07-14) | 2018: -23.8% vs -4.5%; 2022: -16.3% vs -18.1%; 2011: -6.5% vs +1.7% |
| RS +60% | 1.29 (0.72) | -2.1% | 26% vs 17% | -37.4% vs -34.4% | 78 (2010-07-14) | 2018: -23.9% vs -4.4%; 2022: -18.6% vs -17.9%; 2011: -6.0% vs +1.5% |
| RS +70% (spec) | 1.28 (0.65) | -1.2% | 27% vs 17% | -39.9% vs -34.5% | 67 (2010-07-14) | 2018: -26.4% vs -3.9%; 2022: -12.5% vs -17.9%; 2015: -8.4% vs +1.0% |
| RS +80% | 1.31 (0.63) | +0.1% | 28% vs 17% | -39.3% vs -34.5% | 58 (2010-07-14) | 2018: -21.3% vs -3.6%; 2022: -15.1% vs -17.6%; 2011: -7.0% vs +1.4% |
| RS +70%, rebuy only after sale | 1.27 (0.65) | -0.6% | 27% vs 17% | -40.3% vs -34.5% | 67 (2010-07-14) | 2018: -26.4% vs -3.9%; 2022: -8.4% vs -18.0%; 2015: -8.1% vs +1.0% |

### RS +70% (spec): by buy window

| Window | Buys (delisted) | Trade avg / med | SPY avg | Win / Beat | Held XIRR vs SPY (edge) | Profit vs SPY |
|---|---|---|---|---|---|---|
| 2010–14 | 96 (2) | +39.5% / +1.4% | +33.3% | 53% / 27% | +13.2% vs +13.4% (-0.3) | $7,589 vs $6,393 |
| 2015–19 | 21 (0) | +24.6% / -12.7% | +19.3% | 38% / 24% | +12.5% vs +13.8% (-1.3) | $1,034 vs $811 |
| 2020–22 | 65 (0) | +15.5% / -8.0% | +12.5% | 40% / 29% | +9.2% vs +9.9% (-0.8) | $2,019 vs $1,629 |
| 2023–26 | 61 (0) | +52.5% / +17.3% | +19.1% | 62% / 49% | +47.8% vs +21.6% (+26.2) | $6,405 vs $2,333 |

### RS +70% (spec): by buy year

| Year | Buys (delisted) | Trade avg / med | SPY avg | Win / Beat | Held XIRR vs SPY (edge) | Profit vs SPY |
|---|---|---|---|---|---|---|
| 2010 | 75 (2) | +44.8% / +0.6% | +36.3% | 53% / 28% | +13.7% vs +13.5% (+0.2) | $6,720 vs $5,444 |
| 2011 | 8 (0) | +20.0% / -25.4% | +21.5% | 38% / 38% | +8.7% vs +11.9% (-3.2) | $320 vs $344 |
| 2013 | 5 (0) | +6.2% / +6.1% | +21.2% | 60% / 0% | +6.5% vs +23.0% (-16.6) | $62 vs $212 |
| 2014 | 8 (0) | +30.5% / +11.8% | +24.5% | 62% / 25% | +11.8% vs +11.5% (+0.4) | $487 vs $392 |
| 2015 | 2 (0) | +32.9% / +32.9% | +25.2% | 50% / 50% | +14.3% vs +12.3% (+1.9) | $132 vs $101 |
| 2016 | 5 (0) | +82.0% / -12.7% | +38.2% | 20% / 20% | +22.9% vs +18.4% (+4.5) | $820 vs $382 |
| 2017 | 8 (0) | +1.2% / -8.6% | +9.9% | 50% / 25% | +1.3% vs +12.3% (-11.1) | $19 vs $159 |
| 2018 | 5 (0) | +9.1% / -13.8% | +14.6% | 40% / 20% | +4.4% vs +9.3% (-4.9) | $91 vs $146 |
| 2019 | 1 (0) | -14.2% / -14.2% | +11.7% | 0% / 0% | -18.4% vs +15.8% (-34.2) | $-28 vs $23 |
| 2020 | 5 (0) | +13.6% / +13.2% | +27.5% | 80% / 0% | +6.7% vs +14.0% (-7.2) | $136 vs $275 |
| 2021 | 44 (0) | +23.0% / -8.1% | +11.6% | 39% / 32% | +12.2% vs +9.1% (+3.2) | $2,024 vs $1,020 |
| 2022 | 16 (0) | -4.4% / -9.7% | +10.4% | 31% / 31% | -4.0% vs +10.3% (-14.3) | $-141 vs $333 |
| 2023 | 6 (0) | +150.2% / +108.7% | +54.0% | 83% / 67% | +47.6% vs +23.5% (+24.1) | $1,803 vs $648 |
| 2024 | 9 (0) | +24.4% / -6.9% | +22.6% | 44% / 44% | +17.7% vs +20.3% (-2.6) | $438 vs $407 |
| 2025 | 19 (0) | +86.7% / +71.6% | +23.8% | 79% / 58% | +69.1% vs +21.5% (+47.6) | $3,295 vs $903 |
| 2026 | 27 (0) | +16.1% / +1.6% | +7.0% | 52% / 41% | +46.1% vs +19.7% (+26.4) | $869 vs $375 |

### RS +70% (spec): concentration and giveback

Total profit $17,048; top stocks: PWR $1,266 (7%), AMZN $1,225 (7%), NVDA $1,021 (6%), PCLN $869 (5%), MU $655 (4%)

| Variant | Buys (delisted) | Trade avg / med | SPY avg | Win / Beat | Held XIRR vs SPY (edge) | Profit vs SPY |
|---|---|---|---|---|---|---|
| Without the 3 best trades | 240 (2) | +29.2% / -0.1% | +21.9% | 50% / 32% | +13.2% vs +13.4% (-0.1) | $14,014 vs $10,508 |
| Without PWR | 242 (2) | +32.6% / +0.1% | +22.7% | 50% / 33% | +13.8% vs +13.5% (+0.3) | $15,781 vs $10,984 |

Sold by RS: 203; fall from peak to sale median -28.5% (worst -69.1%). Lots up 50%+ at peak: 78; median peak +130.2%, median at sale +58.6%.
