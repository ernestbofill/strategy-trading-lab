# Leaders in QuantConnect: official holdings, delisted stocks included

Runs of [`research/qc_leaders.py`](../qc_leaders.py) in QuantConnect Cloud (LEAN `v2.5.0.0.18331`, AlgoSeek US equities with delistings, ETF-constituent universes from June 2009). Rules as in `research/leaders.spec.md`: $200 a buy, 0.2% cost each way, the index bought and sold on the same days. QuantConnect's data ends **2026-09-15**. Only summary tables leave QuantConnect (its terms, section 2.6).

Compared with the local Yahoo proxy (`leaders-review.md`: Nasdaq-listed S&P 500, 2007–26).

## Summary

| Pool | Buys | Held XIRR vs index (edge) | After tax, index unsold | Beta / alpha a year | Max drawdown vs index lots | Worst year | Without NVDA |
|---|---|---|---|---|---|---|---|
| Local proxy, 2007–26 | 77 | +20.1% vs +16.0% (+4.0) | +17.5% vs +17.5% (+0.0) | 1.34 / +5.7% | −60.8% vs −53.4% | −47.4% (2008) | +2.7 |
| **`QQQ_ETF`, 2010–26** | **89** | **+22.1% vs +18.4% (+3.7)** | **+19.2% vs +19.2% (+0.0)** | **1.38 / +2.2%** | **−60.6% vs −35.3%** | **−56.0% (2022)** | **+1.9** |
| `QQQ_AND_SPY` | pending | | | | | | |
| `SPY_ETF` | pending | | | | | | |

## Findings, `QQQ_ETF`

1. **The proxy holds up.** On the official Nasdaq-100 holdings, delisted stocks included, the spec rules beat `QQQ` by +3.7 points a year held, close to the proxy's +4.0. No lot was delisted while held. The 2021 growth stocks that the feedback warned about cost little: the 14 buys of 2021 trail `QQQ` by 2.0 points, the 3 of 2022 by 18.8 points.
2. **After tax the edge is gone.** With 20% tax on each sale and the proceeds into `QQQ`, Leaders ends level with `QQQ` held (+19.2% vs +19.2%), or +0.1 when both are sold at the end. This matches the proxy at every threshold (−0.2 to +0.1).
3. **Mostly beta.** Beta is 1.38; alpha after beta is +2.2% a year (+5.7% on the proxy, which includes 2007–09). Volatility is 33% against 21%. 2022: −56.0% against −32.8% for the same lots in `QQQ`, which is the max drawdown (−60.6% vs −35.3%).
4. **The threshold isn't fragile here.** The edge rises with the threshold (+2.7, +2.0, +3.7, +4.0 for +50% to +80%), so +70% is not a lone peak. Rebuying only after a sale gives +3.1.
5. **One stock.** `NVDA` makes 45% of the profit. Without it the edge is +1.9; without the 3 best trades, +2.1.
6. **Slow sell.** Lots sold by `RS < −25%` are a median 27.8% below their peak (worst −71.5%). Lots up 50% or more at their peak: median peak +153.6%, median at sale +61.0%.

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
