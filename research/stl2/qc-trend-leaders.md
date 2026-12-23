# STL2 Trend + Leaders v2 in QuantConnect (official `QQQ ∩ SPY`, survivorship-free)

Run of [`research/stl2/qc_trend_leaders.py`](qc_trend_leaders.py) in QuantConnect Cloud (LEAN `v2.5.0.0.18354`, AlgoSeek US equities with delistings, official `QQQ` and `SPY` ETF holdings intersected each January, Oanda `DE30EUR` × `EURUSD` for DAX). Rules: `$5,000` start + `$600/month`, `$1,000` reserve, 3% cash interest, Trend (`SPY 45% / DAX 30%` trend-managed, `QQQ 25%` always in), Spain 2025 progressive savings tax (19–30%, 4-year FIFO carryforward, paid each July). QuantConnect data runs **2010-01-01 to 2026-09-21**. Only the summary table leaves QuantConnect (terms, section 2.6).

Backtest ID: `469026177b9aa35cee36d55573fec8ea`.

## Conclusions

1. **`Trend + Leaders (1/stk + Leave)` is the clear winner inside STL2's shared budget — and stronger on official `QQQ ∩ SPY` than on Yahoo.**
   - **`3% (300–5,000), sell+add`:** **19.4% held / 17.1% sold (+4.4 pts/yr over `SPY`, +5.4 over `Trend alone`)**, **$656,846** after-tax wealth vs $417,514 `SPY` (+57%) and $376,850 `Trend alone` (+74%) on the exact same **$125,000 deposits ($0 extra deposits)**.
   - **Self-limiting book size:** `1/stk` fires only **36 buys** (2 delisted, max 26 open) and peaks at **41% of cost** (65% of value), so a 50% cost cap never even binds (`cap 50%` is identical).
   - **Lower interim tax than Trend alone:** **$12,272** vs $14,563 for Trend alone — moving capital once from Trend into tax-deferred Leaders cuts Trend's taxable churn.
   - **Broad, not just `NVDA`:** `ex-NVDA` still returns **15.1% sold (+2.4 pts/yr over `SPY`, +3.4 over Trend, $534,717)** with **$0 extra deposits** and **−32.8% max DD** (smaller than `SPY`'s −33.7%).
   - **At Ernest's current `3% (300–1,000)` sizing:** **15.2% sold (+2.5 pts/yr over `SPY`, +3.5 over Trend)**, **$539,098**, **$0 extra deposits**, only $16k sold from Trend, **−31.4% max DD** (2.3 pts smaller than `SPY`'s −33.7%), peak cost share 28%.
2. **`Trend + Leaders (Naive 12m)` works cleanly as a low-drawdown booster on official `QQQ ∩ SPY`.**
   - The tighter `QQQ ∩ SPY` pool (59 buys, 0 delisted, max 13 open lots, **37.9% LD IRR vs 16.3% `SPY`**) fixes Yahoo's dilution:
   - **`3% (300–5,000)`:** **13.3% sold (+0.6 over `SPY`, +1.6 over Trend)**, **$444,190**, **$0 extra deposits**, **−26.8% max DD** (6.9 pts smaller than `SPY`'s −33.7%).
   - **`5% (300–5,000)`:** **13.5% sold (+0.9 over `SPY`, +1.8 over Trend)**, **$455,944**, **$0 extra deposits**, **−27.9% max DD** (2022 −25.1%), peak share 35%.
   - Still trails `1/stk + Leave` by 3.6–3.8 pts/yr after tax because annual selling + $148k–$179k of Trend sales realize taxable gains on both legs ($21.8k–$24.0k interim tax).
3. **`Leave 252d` (unlimited lots per stock) maximizes wealth at higher concentration.**
   - **19.5% sold (+6.8 over `SPY`, $852,632)** with only $4,741 extra deposits and $10,799 interim tax, but Leaders reaches **89% of cost / 84% of value** (max 48 lots) with −41.5% max DD (2022 −35.9%).
4. **Replacing Trend's always-in `QQQ 25%` (`60/40 SPY/DAX + 1/stk Leave`) trims drawdown below `SPY`.**
   - **15.8% sold (+3.1 over `SPY`, $575,123)** with **$0 extra deposits**, **−32.3% max DD**, and **2022 −27.5%** (vs −35.6% / −31.2% with `QQQ 25%` kept).

## Raw table (`QQQ_AND_SPY`, DAX CFD, backtest `469026177b9aa35cee36d55573fec8ea`)

Pool sizes each January: `2009:65, 2010:70, 2011:75, 2012:73, 2013:77, 2014:77, 2015:82, 2016:83, 2017:84, 2018:84, 2019:87, 2020:85, 2021:79, 2022:77, 2023:80, 2024:83, 2025:84, 2026:87`

| Variant | Held | Sold (vs SPY) | End Sold $ | Max DD | 2022 | Put in (extra) | Sold Trend | Tax (paid/exit) | LD buys (del/max) | LD share (c/v) | LD IRR (SPY) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Trend alone | 13.1% | 11.7% (-1.0) | $376,850 | -24.0% | -21.8% | $125,000 ($0) | $6,739 | $14,563/$59,522 | 0 (0/0) | 0%/0% | - |
| Trend + LD Naive12m 3% (300-1k) sell+add | 13.6% | 12.1% (-0.5) | $396,126 | -24.6% | -22.3% | $125,000 ($0) | $27,268 | $17,041/$62,988 | 59 (0/13) | 28%/33% | 35.9% (15.5%) |
| Trend + LD Naive12m 3% (300-5k) sell+add | 14.8% | 13.3% (+0.6) | $444,190 | -26.8% | -24.2% | $125,000 ($0) | $147,789 | $21,846/$74,002 | 59 (0/13) | 28%/33% | 37.9% (16.3%) |
| Trend + LD Naive12m 5% (300-5k) sell+add | 15.0% | 13.5% (+0.9) | $455,944 | -27.9% | -25.1% | $125,000 ($0) | $178,848 | $23,966/$75,482 | 59 (0/13) | 35%/35% | 35.6% (15.8%) |
| Trend + LD Naive12m 3% (300-5k) add | 14.5% | 12.8% (+0.2) | $671,787 | -25.5% | -22.8% | $288,999 ($163,999) | $0 | $25,019/$96,493 | 59 (0/13) | 28%/33% | 36.9% (16.1%) |
| Trend + LD 1/stk Leave 3% (300-1k) sell+add | 17.2% | 15.2% (+2.5) | $539,098 | -31.4% | -27.7% | $125,000 ($0) | $16,047 | $13,229/$129,242 | 36 (2/26) | 28%/43% | 29.1% (14.3%) |
| Trend + LD 1/stk Leave 3% (300-5k) sell+add | 19.4% | 17.1% (+4.4) | $656,846 | -35.6% | -31.2% | $125,000 ($0) | $72,746 | $12,272/$181,168 | 36 (2/26) | 41%/65% | 31.2% (14.7%) |
| Trend + LD 1/stk Leave 3% (300-5k) cap 50% | 19.4% | 17.1% (+4.4) | $656,846 | -35.6% | -31.2% | $125,000 ($0) | $72,746 | $12,272/$181,168 | 36 (2/26) | 41%/65% | 31.2% (14.7%) |
| Trend + LD 1/stk Leave 3% (300-5k) add | 19.2% | 16.8% (+4.2) | $781,984 | -34.1% | -30.0% | $205,432 ($80,432) | $0 | $14,011/$197,668 | 36 (2/26) | 30%/58% | 31.3% (14.8%) |
| Trend + LD 1/stk Leave 3% (300-5k) exNVDA | 17.2% | 15.1% (+2.4) | $534,717 | -32.8% | -29.4% | $125,000 ($0) | $72,334 | $12,645/$128,231 | 35 (2/25) | 40%/55% | 26.9% (14.7%) |
| Trend + LD Leave 252d 3% (300-5k) sell+add | 22.1% | 19.5% (+6.8) | $852,632 | -41.5% | -35.9% | $129,741 ($4,741) | $134,280 | $10,799/$265,160 | 59 (2/48) | 89%/84% | 33.1% (15.3%) |
| Trend(60/40 noQQQ) + LD 1/stk Leave 3% 300-5k | 17.9% | 15.8% (+3.1) | $575,123 | -32.3% | -27.5% | $125,000 ($0) | $79,814 | $17,440/$137,816 | 36 (2/26) | 37%/79% | 31.3% (14.7%) |
| Trend + LD 1/stk Leave 3% (300-5k) pre-tax | 19.8% | 19.8% (+7.1) | $872,389 | -35.4% | -31.1% | $125,000 ($0) | $68,497 | $0/$0 | 36 (2/26) | 39%/64% | 31.3% (14.7%) |
| SPY same deposits | 14.8% | 12.7% (+0.0) | $417,514 | -33.7% | -18.2% | $125,000 ($0) | $0 | $0/$99,477 | - | - | - |
