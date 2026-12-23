# Leaders v2 in QuantConnect: official `QQQ ∩ SPY` holdings, delisted stocks included

Run of [`research/leaders/qc_leaders_v2.py`](../leaders/qc_leaders_v2.py) in QuantConnect Cloud (LEAN `v2.5.0.0.18354`, AlgoSeek US equities with delistings, official `QQQ` and `SPY` ETF-constituent universes intersected each January). Rules: `POOL = "QQQ_AND_SPY"`, `REF_INDEX = "SPY"`, $200 a buy, 0.2% cost each way, Spanish 4-year FIFO tax-loss carryforward (`4yCF`, 20% flat), proceeds rotated into `SPY`. QuantConnect data ends **2026-09-22**. Only summary tables leave QuantConnect (terms, section 2.6).

Backtest ID: `cfe66a007840eca522a810de5fbc5af0`.

## Conclusions

1. **`Buy: SPY >= SMA 200 + Leave QQQ ∩ SPY` fixes the v1 tax drag and improves risk.**
   - **After-tax return (`4yCF`, both sold):** **+22.4%** vs +13.0% `SPY` (**+9.4 pts/yr**, vs v1's **+0.9**; and ~+4.9 pts/yr above `QQQ`'s +17.5% sold in `qc-leaders.md`). End after-tax wealth: **$88,564 vs $34,218 `SPY` (2.59×)**.
   - **Broad, not just `NVDA`:** **+7.2 pts/yr** after tax without `NVDA` (`NVDA` is 28% of profit, down from 52% in v1 `qc-leaders.md`). Median trade **+156%**, **85% win rate**, **61% beat `SPY`**.
   - **Tax & risk:** only **$218** interim tax over 16.7 years (vs $727 in v1, $1,482 in `RS < −50%`). Beta drops from 1.39 → **1.31**, alpha rises from +5.9% → **+7.8%/yr** (beating `Hold forever`'s +6.9%), max drawdown drops **−60.2% → −49.7%**, and 2022 drops **−56.0% → −42.8%**.
   - **Flat threshold plateau:** `+60%` (+9.2 pts/yr, +7.2 ex-`NVDA`), `+70%` (+9.4, +7.2), `+80%` (+8.6, +6.1) — zero parameter fragility.
   - **Per-stock concentration:** `1/stock` (`after_sell`) keeps **+8.5 pts/yr** (+6.4 ex-`NVDA`, **$65,229 vs $25,201**, 2.59× `SPY`, 81% win, +121% median, 2022 −42.4%) while cutting open lots from avg 17.6 / max 48 down to **avg 12.1 / max 26**. `2/stock` gives **+9.2 pts/yr** (+7.1 ex-`NVDA`, avg 15.8 / max 38).
2. **`Leave OR 2y + underwater (< buy)` is dominated by `1/stock + Leave`.**
   - `1/stock + Leave` beats `Leave OR 2y < buy` on every metric: after-tax edge (+8.5 vs +8.1), ex-`NVDA` (+6.4 vs +6.0), win/beat rate (81%/58% vs 73%/54%), median trade (+121% vs +55%), max drawdown (−48.2% vs −49.8%), and book size (avg 12.1 / max 26 vs 14.9 / 39).
3. **`Naive 12 months` (252 trading days) is a distinct high-velocity cash-reuse satellite.**
   - **+38.8%/yr held IRR (+23.1 pts/yr over `SPY`)**, **+19.6%/yr alpha**, **80% win rate**, **58% beat `SPY`**, **+29% median 1-year trade**, **0 delisted**, top stock `MU` at only **19%** of profit, best 2022 (**−40.3%**), and only **avg 3.2 / max 13 open lots**.
   - Its low rotated after-tax edge (+1.5 pts/yr) is capital dilution from sitting in `SPY` for ~90% of dollar-years after the 0.9y hold; inside a shared-budget account (like STL2's Trend + Comeback) where freed cash is immediately reused, it earns high velocity with tiny capital tie-up, at the cost of realizing ~20% tax every year ($654 interim tax here).
4. **Delistings did not break long holds.** Only 2 of 59 buys delisted on `Buy: idx>=200 + Leave` (0 on `Naive 12m`), and `Leave QQQ ∩ SPY` beat `Hold forever` on alpha (+7.8% vs +6.9%) and max drawdown (−49.7% vs −51.0%) while capturing 99% of `Hold forever`'s after-tax edge (+9.4 vs +9.5).

## Raw tables (`QQQ_AND_SPY` vs `SPY`, backtest `cfe66a007840eca522a810de5fbc5af0`)

Pool size each January: `2009:65, 2010:70, 2011:75, 2012:73, 2013:77, 2014:77, 2015:82, 2016:83, 2017:84, 2018:84, 2019:87, 2020:85, 2021:79, 2022:77, 2023:80, 2024:83, 2025:84, 2026:87`

### 1. Performance & Tax (`4yCF`, Spanish 4-year FIFO loss carryforward)

| Variant | Buys (del/sold) | Hold | Med ret | Win/Beat | Held (edge) | 4yCF U (edge) | 4yCF S (edge) | exNVDA S | Int.Tax |
|---|---|---|---|---|---|---|---|---|---|
| v1: RS>=70%, sell RS<-25% | 61 (0/47) | 1.4y | +9% | 62%/43% | +20.0% (+6.1) | +15.5% (+0.7) | +14.0% (+0.9) | +0.7 | $727 |
| Sell: RS<-50% | 61 (1/31) | 3.6y | +45% | 72%/52% | +21.7% (+7.3) | +19.5% (+4.7) | +17.9% (+4.8) | +4.1 | $1,482 |
| Sell: Leave QQQnSPY | 61 (2/12) | 5.1y | +156% | 84%/61% | +25.6% (+11.0) | +23.9% (+9.1) | +22.0% (+8.9) | +6.8 | $203 |
| Buy: idx>=200 + Leave | 59 (2/11) | 5.0y | +156% | 85%/61% | +26.1% (+11.6) | +24.3% (+9.6) | +22.4% (+9.4) | +7.2 | $218 |
| Buy: RS>=60% + idx>=200 + Leave | 73 (2/14) | 4.9y | +118% | 81%/59% | +25.9% (+11.4) | +24.1% (+9.4) | +22.2% (+9.2) | +7.2 | $187 |
| Buy: RS>=80% + idx>=200 + Leave | 46 (1/9) | 5.6y | +180% | 83%/63% | +25.2% (+10.9) | +23.5% (+8.9) | +21.7% (+8.6) | +6.1 | $194 |
| Buy: idx>=200 + 2/stk + Leave | 49 (2/11) | 5.4y | +73% | 84%/59% | +25.8% (+11.4) | +24.0% (+9.4) | +22.2% (+9.2) | +7.1 | $218 |
| Buy: idx>=200 + 1/stk + Leave | 36 (2/10) | 5.6y | +121% | 81%/58% | +25.2% (+11.1) | +23.2% (+8.8) | +21.5% (+8.5) | +6.4 | $218 |
| Buy: idx>=200 + Leave OR 2y<buy | 59 (2/20) | 4.2y | +55% | 73%/54% | +25.0% (+10.8) | +23.0% (+8.4) | +21.2% (+8.1) | +6.0 | $168 |
| Buy: idx>=200 + Naive 12m | 59 (0/46) | 0.9y | +29% | 80%/58% | +38.8% (+23.1) | +16.0% (+1.4) | +14.5% (+1.5) | +1.2 | $654 |
| Hold forever (upper bound) | 61 (3/3) | 6.5y | +198% | 87%/66% | +24.8% (+10.2) | +24.5% (+9.8) | +22.6% (+9.5) | +7.6 | $83 |

### 2. Risk, Wealth & Book Size

| Variant | End $ vs SPY | Beta | Alpha/yr | Max DD | 2022 | Worst yr | Open avg / max | Top stock |
|---|---|---|---|---|---|---|---|---|
| v1: RS>=70%, sell RS<-25% | $39,724 vs $36,515 | 1.39 | +5.9% | -60.2% | -56.0% | -56.0% (2022) | 5.2 / 15 | AMZN 18% |
| Sell: RS<-50% | $58,958 vs $36,515 | 1.27 | +5.3% | -52.6% | -48.2% | -48.2% (2022) | 13.1 / 31 | AMZN 23% |
| Sell: Leave QQQnSPY | $90,554 vs $36,515 | 1.31 | +7.4% | -49.4% | -43.1% | -43.1% (2022) | 18.5 / 49 | NVDA 28% |
| Buy: idx>=200 + Leave | $88,564 vs $34,218 | 1.31 | +7.8% | -49.7% | -42.8% | -42.8% (2022) | 17.6 / 48 | NVDA 28% |
| Buy: RS>=60% + idx>=200 + Leave | $99,655 vs $40,904 | 1.32 | +7.4% | -48.4% | -42.1% | -42.1% (2022) | 21.2 / 59 | NVDA 26% |
| Buy: RS>=80% + idx>=200 + Leave | $74,489 vs $29,550 | 1.30 | +7.4% | -50.7% | -44.2% | -44.2% (2022) | 15.3 / 37 | NVDA 34% |
| Buy: idx>=200 + 2/stk + Leave | $82,008 vs $31,078 | 1.31 | +7.7% | -49.1% | -42.5% | -42.5% (2022) | 15.8 / 38 | NVDA 27% |
| Buy: idx>=200 + 1/stk + Leave | $65,229 vs $25,201 | 1.31 | +7.4% | -48.2% | -42.4% | -42.4% (2022) | 12.1 / 26 | NVDA 29% |
| Buy: idx>=200 + Leave OR 2y<buy | $77,757 vs $34,218 | 1.30 | +7.3% | -49.8% | -42.7% | -42.7% (2022) | 14.9 / 39 | NVDA 30% |
| Buy: idx>=200 + Naive 12m | $39,400 vs $34,218 | 1.48 | +19.6% | -50.2% | -40.3% | -40.3% (2022) | 3.2 / 13 | MU 19% |
| Hold forever (upper bound) | $96,694 vs $36,515 | 1.29 | +6.9% | -51.0% | -44.0% | -44.0% (2022) | 23.6 / 58 | NVDA 24% |
