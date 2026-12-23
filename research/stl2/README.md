# STL2: Trend and Comeback on one budget

Tests STL2's money model (stl2 repo, `docs/stl2-plan.md` draft 7, sections 3–5) from 2007: Trend and Comeback v2 sharing one cash pool, Trend as the bank, Comeback's 70% cap counted on invested amounts (D20, D23). It answers finding 16 of the plan review: the core money model was untested and the cap's cost unknown. December 2026. Not investment advice.

```bash
python3 research/stl2/combined.py       # results.md and results.csv here, offline from research/yahoo-dataset
python3 research/stl2/golden.py         # STL2's golden figures for Trend: golden/ (prices, trades, summary)
python3 research/stl2/golden_comeback.py  # and for Comeback on the same account: golden/comeback/
python3 research/stl2/periods.py        # 4-year overlapping periods: periods.md and periods.csv
python3 research/stl2/trend_leaders.py  # Trend + Leaders v2 (+ Comeback v2): trend-leaders.md
python3 research/stl2/fetch.py --refresh  # only to re-download from Yahoo and update research/yahoo-dataset
```

The rules, defaults and costs are in `combined.py`'s docstring. In short: 5,000 to start, 600 a month, a 1,000 reserve, cash at 3%; Trend on SPY 45% and the DAX 30% (trend share 100%) and QQQ 25% (always in), in USD; Comeback v2 on the S&P 500 members of the day, 250 a trade, one lot per stock, the 30% sector cap, sold after 24 months. Before tax. Full tables: [results.md](results.md).

## What it says

1. **The money model works.** Trend sells SPY and the DAX early in a crash, and that cash pays Comeback's buys when its signals come (SPY 15% down). Under the 70% cap no buy was ever short of cash from any start year: the cap binds before the cash runs out, so the plan's three choices (sell Trend, add funds, borrow) never came up.
2. **The plan beats Trend alone from every start (2006–2022), by 0.6 to 5.3 points a year,** and beat SPY with the same deposits from 2006–07 and 2016–20 starts. From 2007: **13.1% IRR, 675k from 148k put in**, against 12.3% for Trend alone and 12.7% for SPY.
3. **The 70% cap costs almost nothing, because it hardly ever binds.** It binds only when a deep crash hits a young account: 2008–09 for starts in 2006–09 (it dropped 229 of 361 buys that passed the sector cap, from 2007) and 2020 for a 2019–20 start. From any other start Comeback's peak share was 9–46% and the cap changed nothing. Against no cap without borrowing, it cost 0.2–0.3 points a year from 2006–09 starts and gained 0.4 from 2020.
4. **But 70% doesn't limit the risk much.** In 2008 Comeback reached 70% of a 2-year-old account and its lots fell about 50%: the plan's largest fall from 2007 was **−48%, against −25% for Trend alone and −55% for SPY**. In November 2008 the account held 10,500 against 18,200 put in. A **30% cap** kept the fall at −32%, for 0.4 points a year less from 2007 (12.7%) and 2.4 less from a 2019 start (13.8% against 16.2%).
5. **Without a cap the account runs out of cash in 2008–09** with nothing left to sell: SPY and the DAX are already sold and QQQ is never sold for cash. Only *Add funds* or *Borrow* remain: borrowing went down to −14,400, which turned 13.1% into 14.7% as leverage.
6. **Comeback's trades** (from 2007, 70% cap): 132 buys, 29.3% IRR against 14.7% for SPY on the same days. Its year is the crash: 70 buys in 2008–09, 35 in 2020, 11 in 2022, and none in 10 of 20 years. The 2022 lots were weak (median −16%, 36% won).
7. **Trend alone trails SPY in a bull market** (10–11% against 13–14% from 2017–2020 starts) and keeps the largest fall near −20% to −25% against −34% to −55%. Holding the three funds without the trend rules made 12.8% from 2007 with a −53% fall.

8. **Every signal filled at 200 a trade, with an extra deposit for each shortfall (no cap).** From 2007: 190 buys, peak 129 lots ($25,800), and only **8,154 of extra deposits** (756 in 2008, 7,398 in 2009): Trend's crash sales paid for the rest. **14.0% IRR** (683k profit from 156.6k put in) against 13.1% for the plan and 13.0% for SPY with the same deposits; largest fall −43%. Extra deposits by start: 1,262 (2006), 13,984 (2008), 17,796 (2009), 1,171 (2020), none from any other start. From 2010–2019 starts it trails the 250 plan by 0.2–1.0 points, the smaller trade size.

9. **300 a trade when the cash covers it, 200 with an extra deposit when it doesn't (no cap).** From 2007: 190 buys (70 of them at 200), **13,705 of extra deposits** (5,707 in 2008, 7,998 in 2009), peak $31,700 in Comeback, **14.1% IRR** (752k profit), largest fall −51%. Extra deposits by start: 9,157 (2006), 17,623 (2008), 19,497 (2009), 345 (2019), 2,772 (2020), none from 2010–18 or 2021–22. It beats 200 for every trade by 0.1–1.6 points a year, most from 2015–2020 starts, when every buy is 300.

10. **1% of the account a trade (at least 100), an extra deposit when short, no cap** (Ernest, 2026-12-14): Comeback then holds 7% of the account on average instead of 1.6%. From 2007: **16.4% IRR against 12.8% for SPY with the same deposits**, largest fall −43%, **35,645 of extra deposits** (2,759 in 2009, 15,479 in 2023, 17,407 in 2025: in bull years Trend has invested the cash, and each buy is now 1% of a large account), peak $96,000 in Comeback (88% of the account in 2009). It beats SPY by 2–4 points a year from every start before 2020, and trails 300/200 from 2019–20 starts (the trades are at the 100 minimum). Yahoo only: needs the QuantConnect run.

11. **Comeback at 30–70% of the account in crashes** (Ernest's aim, 2026-12-14): the trade size is a share of the account, scaled down linearly to the 100 minimum as Comeback's share (cost, D23) nears 70%, with extra deposits when short. **3%** keeps its peak at 62% in 2020 and 48% in 2022–23 (19% in 2025, few signals); in 2008–09 it reaches 85% of a 2-year-old account. From 2007: **16.9% against 12.7% for SPY**, fall −47%, 68,500 of extra deposits (mostly 24k in 2023 and 43k in 2025, bull years when Trend has invested the cash). From 2010: 16.7% against 13.5%, fall −28%, 38,900 extra. 2% peaks at 54% and 43% (16.4% from 2007, 47,300 extra). Without the taper, 2% needs 355,000 of extra deposits from 2007 (113k in 2020). Yahoo only.

12. **Ernest's scaling** (2026-12-15): the trade is a % of the account's invested amounts + cash, by Comeback's share (cost): 3.5% below 20%, 3% down to 1% from 20% to 60%, 1% from 60% to 75%, no buy at 75% or more; at least 150; an extra deposit when short. From 2007: **16.9% against 12.7% for SPY**, largest fall −53% (SPY −55%); 126 buys, 242 signals skipped at 75% in 2008–09; Comeback's peak share 76% (2008–09), 71% (2020), 56% (2022–23), 16% (2025); **62,963 of extra deposits**, all in 2023 (24.5k) and 2025 (38.4k). From 2010: 17.3% against 13.5%, fall −28%, 40,000 extra. It beats SPY by 3–6 points a year from every start 2006–2022 (Yahoo; on QuantConnect, expect less).

13. **Ernest's scaling v2** (2026-12-15): the same, but from 2.5% rising to 3% at a 20% share (the first crash buys are weaker). From 2007: 16.7% (v1 16.9%), fall −53%, 56,700 of extra deposits; 0.2–0.5 points below v1 from every start, with the same peaks. **Selling Trend first** (SPY or the DAX furthest above its weight, its trend share only), then an extra deposit for the rest: **no extra deposit was ever needed** from any start; from 2007 it sold 54,000 of Trend in 6 sales (2023 and 2025) and made 16.8%, 0.1–0.3 points above v2 with extra deposits.

So the cap is a choice between return in a crash that hits early and the account's largest fall; the 70% default buys little protection. That choice is Ernest's.

## On QuantConnect

[`qc_stl2.py`](qc_stl2.py) runs the same rules on QuantConnect's survivorship-free data: paste it into a new Python project on QuantConnect Cloud as `main.py` and run a backtest; each variant's results are printed in the log at the end. It keeps its own books for every variant in one run and places no orders. A lot in a stock that is delisted is closed at the delisting price. Settings at the top: `POOL` (`US_TOP500_COARSE`, the 500 US stocks with the highest dollar volume drawn each quarter, from 2007; or `SPY_ETF`, SPY's holdings, from 2010), `DAX` (`CFD`: Oanda's DE30EUR with EURUSD; or `EWG` if the CFD data isn't available), and `VARIANTS`.

**First run** (Ernest, 2026-12-14: `US_TOP500_COARSE`, DAX from the CFD, 2007-01-01 to 2026-09-15, the end of QuantConnect's data):

| Variant | Put in (extra) | IRR | SPY same deposits | Largest fall | 2008 | Comeback buys, peak lots | Comeback IRR vs SPY same days |
|---|---|---|---|---|---|---|---|
| 300 from cash, 200 with an extra deposit, no cap | 190,346 (43,746: 29,856 in 2008, 13,799 in 2009) | 14.7% | 14.2% | −67.2% | −51.5% | 482, 288 ($64,500) | 27.4% vs 16.1% |
| 200, extra deposit when short, no cap | 184,005 (37,405) | 14.7% | 14.2% | −61.8% | −43.3% | 482, 288 ($57,600) | 30.1% vs 16.8% |
| Plan: 250, cap 70% | 146,600 | 13.4% | 13.6% | −57.2% | −43.4% | 271 (816 capped), 84 | 15.8% vs 13.0% |
| 250, cap 30% | 146,600 | 13.6% | 13.6% | −35.0% | −26.3% | 233 (992 capped), 84 | 17.3% vs 15.7% |
| Trend alone | 146,600 | 13.3% | 13.6% | −25.1% | −11.3% | | |

- **Survivorship-free, 2008–09 needs about 3 times the money of the Yahoo test:** 288 lots at once and 43,746 of extra deposits at 300/200 (Yahoo: 129 lots, 13,705). The 2008 lots averaged +51% (Yahoo +77%).
- **The 70% cap fills the early-2008 signals and misses the 2009 ones:** its 2008 lots lost 9% on average, so the plan makes 0.1 points a year more than Trend alone, with a −57% fall against −25%. The 30% cap makes 0.3 points more, with −35%.
- **Every signal filled makes 1.4 points a year more than Trend alone** (14.7% against 13.3%), but needs 37–44k of extra money in 2008–09, when the account held about 20k, and falls −62% to −67%.
- The run closed no lot as delisted: the delisting events came in slices without SPY's bar and were skipped. Those lots were held at their last price and sold after 24 months, so the money is about right but late. Fixed in the script after the run.

**Third run** (Ernest, 2026-12-15, to 2026-09-16; delistings closed at their price): the scaled trades (2.5% rising to 3% at a 20% share, 3% down to 1% from 20% to 60%, 1% to 75%, none above; at least 150; sell Trend's SPY or DAX first, then an extra deposit):

| Variant | Put in (extra) | IRR | Largest fall | 2008 | 2022 |
|---|---|---|---|---|---|
| Scaled trades | 155,455 (8,855: 8,310 in 2022) | **16.6%** | −64.1% | −49.0% | −26.5% |
| The three funds always in | 146,600 | 13.9% | −55.7% | −40.2% | −24.0% |
| SPY alone | 146,600 | 13.4% | −55.2% | −36.9% | −18.2% |
| Trend alone | 146,600 | 13.3% | −25.1% | −11.3% | −22.9% |

Comeback: 223 buys (average 2,898), 900 signals skipped at 75%, 20 delisted; 76,711 sold from Trend for cash; peak 81 lots and 294,215 invested; 23.6% IRR against 18.2% for SPY on the same days; 399,919 of the 880,372 profit. Its share sat at the 75% limit in 2008–10, 2020 and 2022–24. Lots by buy year: 2008 −12%, 2009 +91%, 2020 +191%, 2022 +23%.

**Flat 2%** (Ernest, 2026-12-15): 2% of invested amounts + cash a trade (at least 150), no buy at a 70% share or more, an extra deposit when short (no Trend sale). Yahoo, from 2007: 16.3% against 12.7% for SPY, fall −51%, 41,400 of extra deposits (21.2k in 2023, 20.2k in 2025), peaks 72% / 72% / 61% (2008–09, 2020, 2022–23). From 2010: 16.7%, fall −25%. It trails the scaled trades with Trend sales by 0.4–1.3 points from every start, with falls 1–2 points smaller.

**Fourth run** (Ernest, 2026-12-15, same data): a flat 2% of the account a trade (at least 150), no buy at a 70% share, an extra deposit when cash is short (Trend never sold):

| Variant | IRR | Largest fall | 2008 | Extra deposits | Sold from Trend | Comeback buys | Comeback IRR (SPY same days) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Flat 2%, none at 70% | 16.2% | −61.5% | −47.4% | 62,759 (49,500 in 2025) | 0 | 171 | 22.9% (17.9%) |
| Scaled trades, sell then add | 16.6% | −64.1% | −49.0% | 8,855 | 76,711 | 223 | 23.6% (18.2%) |
| Trend alone | 13.3% | −25.1% | −11.3% | 0 | | | |
| SPY alone | 13.4% | −55.2% | −36.9% | 0 | | | |
| Three funds always in | 13.9% | −55.7% | −40.2% | 0 | | | |

The flat 2% reaches the 70% limit in 2008–10, 2020 and 2022–24, and skips 1,080 signals there. Its 2025 deposit pays for 2025's signals while Trend held the cash in SPY and the DAX, because this variant never sells Trend.

**Flat 2% at 300 to 5,000** (Ernest, 2026-12-15): 2% of invested amounts plus cash a trade, at least 300 and at most 5,000, no buy at a 70% share. On Yahoo from 2007: 16.0% a year (SPY 12.7%), largest fall −52%, 108 buys. With an extra deposit when short it needs 20k of new money; selling Trend first covers all of it (20k sold, no extra deposit). From 2010 to 2019 starts: 16.5% to 19.6%, against SPY 13.4% to 13.9%. Both versions are in `qc_stl2.py` for the survivorship-free check.

**Fifth run** (Ernest, 2026-12-15, QuantConnect, same data): the flat 2% at 300 to 5,000, none at 70%.

| Variant | IRR | Value | Put in | Largest fall | 2008 | Extra deposits | Sold from Trend | Comeback buys | Comeback IRR (SPY same days) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flat 2% 300–5,000, sell Trend then add | 16.0% | 943,796 | 146,600 | −60.0% | −45.8% | 0 | 46,059 | 189 | 22.5% (17.9%) |
| Flat 2% 300–5,000, add only | 16.0% | 1,045,475 | 204,681 | −60.0% | −45.8% | 58,081 | 0 | 193 | 22.7% (18.0%) |
| Scaled trades, sell then add | 16.6% | 1,035,828 | 155,455 | −64.1% | −49.0% | 8,855 | 76,711 | 223 | 23.6% (18.2%) |
| Three funds always in | 13.9% | 721,451 | 146,600 | −55.7% | −40.2% | 0 | | | |
| SPY alone | 13.4% | 684,221 | 146,600 | −55.2% | −36.9% | 0 | | | |

With Trend sold first, the flat 2% at 300–5,000 never needed new money, and ended 222k above the three funds always in on the same deposits.

## The rolling cap

Ernest (2026-12-16): the 70% limit fills in the first weeks of a crash (early 2008) and leaves no room for a second wave (2009). Tested: besides the 70% limit, Comeback's buys in any trailing 4, 6 or 9 months at most 33%, 50% or 67% of the limit (23%, 35% or 47% of invested amounts + cash); a buy is cut to the room left, dropped under 300. Trade: the flat 2% at 300 to 5,000, Trend sold first when short. [`rolling_cap.py`](rolling_cap.py), tables in [rolling-cap.md](rolling-cap.md).

**On Yahoo, the rolling cap costs return from every start and buys a smaller fall only from 2006–08 starts.** From 2007: 16.0% now, 15.3% with 6 months at 50%, largest fall −52% → −41%. It does move buys from 2008 to 2009 (39/9 → 27/20), but it also cuts 2020 from 33 buys to 19: that crash was one wave, inside 4 months, and its lots made +198%. From 2010–2020 starts it trails by 1–3 points a year with the same fall. The window (4, 6 or 9 months) changes nothing after 2009; only the share does.

Yahoo flatters 2008: its 2008 lots average +35%, QuantConnect's −12% (the bankruptcies are missing here). Moving money from 2008 to 2009 is worth more on QuantConnect, so the verdict needs the survivorship-free run: `qc_stl2.py`'s `VARIANTS` now hold the current rule, the nine rolling caps and the 6 months / 50% without the 70% limit, one line each.

**Sixth run** (Ernest, 2026-12-16, QuantConnect, same data, before the compact log): the flat 2% at 300 to 5,000, none at 70%, Trend sold first, with and without a rolling cap. 1,754 signals in every variant.

| Variant | IRR | Value | Largest fall | 2008 | Buys | Dropped at 70% / by rolling cap | Comeback IRR (SPY same days) | Lots 2008 / 2009 / 2020 (count, average) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Now: no rolling cap | 16.2% | 961,691 | −60.0% | −45.8% | 189 | 1,034 / 0 | 22.6% (17.9%) | 44 −30% / 15 +63% / 33 +193% |
| 6 months, 50% | 16.1% | 957,321 | −53.7% | −39.1% | 174 | 167 / 914 | 24.6% (18.8%) | 37 −9% / 20 +77% / 23 +172% |
| **6 months, 33%** | **16.1%** | 951,026 | **−44.0%** | **−29.9%** | 139 | 0 / 1,130 | 25.7% (18.7%) | 23 −32% / 25 +74% / 17 +174% |
| 6 months, 67% | 15.8% | 917,012 | −57.3% | −43.1% | 188 | 659 / 387 | 22.4% (18.3%) | 44 −19% / 14 +74% / 32 +164% |
| 4 months, 50% | 15.3% | 866,694 | −58.5% | −44.9% | 174 | 654 / 417 | 21.0% (18.3%) | 44 −19% / 13 +56% / 23 +172% |
| 9 months, 50% | 15.7% | 913,532 | −44.7% | −29.1% | 161 | 3 / 1,181 | 24.2% (19.1%) | 31 −8% / 24 +70% / 21 +195% |
| SPY alone | 13.5% | 691,977 | −55.2% | −36.9% | | | | |

- **Survivorship-free, the rolling cap costs almost nothing and cuts the fall:** 6 months at 33% (23% of invested amounts + cash) makes 16.1% against 16.2%, with a largest fall of −44% against −60% (SPY −55%) and 2008 at −30% against −46%. It buys 23 lots in 2008 and 25 in 2009, against 44 and 15.
- 6 months at 50% (Ernest's proposal) keeps the same return with a −54% fall. 9 months at 50% falls −45% for 0.5 points less.
- The results are not smooth in the window (4 months at 50% is worse than 6 or 9): which signals a cap lets through decides a lot, so read the neighbourhood, not one cell.
- On Yahoo (above) the same cap looked costly, because Yahoo's 2008 lots lack the bankruptcies.

**Decision** (Ernest, 2026-12-16): no cap, rolling or fixed. The user gets an alert when Comeback reaches 30%, 50% and 70% of the book value, and can pause Comeback's buy signals: pacing and risk are the user's call. Test for it: no cap, 2% a trade at 300 to 1,000, Trend sold first, then an extra deposit.

On Yahoo (in `rolling-cap.md`): from 2007, **15.9% against 16.0% with the 70% limit** (300 to 5,000: 17.7%), largest fall −55% (−52%), 190 buys against 108, peak 129 lots and 82,240 invested, Comeback's share 91% in 2008 and 96% in 2009, and **63,526 of extra deposits** (20,597 in 2008, 42,930 in 2009): Trend had already sold SPY and the DAX, so only 399 came from Trend. From 2010: 14.5% against 16.5% (the 1,000 maximum limits the 2020 lots), no extra deposit, share at most 37%. The QuantConnect run (`qc_stl2.py`'s `VARIANTS`) holds both maxima, the 70% limit and Trend alone.

*Fixed 2026-12-16:* `combined.py` counted extra deposits as gains in the time-weighted figures (largest fall, years), so the falls of the runs above with extra deposits were too small; IRR and value were right. `qc_stl2.py` was not affected.

## After Spanish tax

Ernest (2026-12-16): [`taxes.py`](taxes.py), tables in [taxes.md](taxes.md). Each year's realized gains (Trend sales on average cost, Comeback lots on cost) and interest, net of losses carried 4 years, taxed at Spain's savings scale (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above; the 2025 scale for every year, USD as EUR), paid each July from cash (short: Trend sold, then an extra deposit). *Held*: the account kept at the end; *sold*: after the tax on every unrealized gain. SPY with the same deposits is never sold, so it is taxed only at the end. Dividends sit untaxed in the adjusted prices.

On Yahoo, IRR held / sold:

| Start | No cap, 2% (300–5,000) | No cap, 300–1,000 | 70% cap | Trend alone | SPY, same deposits |
| --- | --- | --- | --- | --- | --- |
| 2007 | 16.3% / 15.0% | 14.7% / 13.3% | 14.7% / 13.7% | 11.7% / 10.5% | 14.1% / 12.1% |
| 2010 | 15.6% / 14.5% | 13.6% / 12.5% | 15.3% / 14.2% | 11.6% / 10.3% | 13.5% / 11.5% |
| 2015 | 16.9% / 15.7% | 15.8% / 14.7% | 16.5% / 15.3% | 10.7% / 9.5% | 13.4% / 11.3% |
| 2020 | 17.6% / 16.2% | 16.8% / 15.4% | 16.1% / 14.5% | 9.8% / 8.6% | 14.1% / 11.7% |

- **Tax costs the plan 1.2–1.7 points a year held** (from 2007: 17.7% before tax, 16.3% held, 15.0% sold) **and still leaves it 2.9–4.5 points a year ahead of SPY sold.** Comeback's lots are taxed every 24 months, and Trend's sales in each downtrend realize gains; SPY's tax waits until the end.
- Trend alone falls behind SPY after tax (10.5% against 12.1% sold, from 2007): its yearly sales realize gains that SPY defers.
- `qc_stl2.py`'s `VARIANTS` hold the same runs with `tax=True` for the survivorship-free check.

**Seventh run** (Ernest, 2026-12-16, QuantConnect `US_TOP500_COARSE`, 2007-01-01 to 2026-09-17), after Spanish tax unless noted. IRR held / sold; SPY with the same deposits in brackets.

| Variant | IRR held / sold (SPY) | Put in (extra) | Largest fall | 2008 | Peak share | Buys | Tax paid |
| --- | --- | --- | --- | --- | --- | --- | --- |
| No cap, 2% (300–5,000) | 15.7% / 14.2% (15.2% / 13.1%) | 877,691 (731,091: 341,694 in 2008, 384,999 in 2009) | −72.5% | −58.7% | 100% | 482 | 875,243 |
| No cap, 2% (300–1,000) | 14.9% / 13.4% (14.7% / 12.7%) | 352,649 (206,049: 134,788 / 71,261) | −73.5% | −60.1% | 99% | 482 | 205,020 |
| 70% cap, 2% (300–5,000) | 14.9% / 13.7% (13.7% / 11.7%) | 161,381 (14,781 in 2023) | −60.0% | −45.8% | 75% | 185 | 67,498 |
| Trend alone | 12.8% / 11.4% (13.6% / 11.7%) | 146,600 | −25.2% | −11.3% | | | 22,734 |
| No cap, 300–5,000, before tax | 17.2% (15.2%) | 877,691 | −72.5% | −58.7% | 100% | 482 | |

- **Survivorship-free, no cap is a stress test the account can't pay for:** 2008–09 raise 287 buys (Yahoo: 128) and ask for 731,000 of extra deposits at 300–5,000, or 206,000 at 300–1,000, when the account held about 20,000. The 2% grows with each extra deposit (it is 2% of the book value), so the bill feeds on itself. Comeback reaches 99–100% of the book value and the account falls −73%.
- **Those buys were good:** 205 lots in 2008 averaged +48% and 82 in 2009 +130% (the 70% cap's first 44 lots in 2008: −30%). Comeback's IRR 44.5% against 23.8% for SPY on the same days.
- **Per dollar put in, the edge over SPY is small after tax:** no cap at 300–1,000 makes 13.4% sold against 12.7% for SPY with the same deposits, the 70% cap 13.7% against 11.7%. The cap's run beats SPY by more, with a −60% fall against −73%.
- **So in a 2008, the alerts, *Pause buys* and *Ignore* do the cap's work.** Without them, the plan's choices when cash is short (sell Trend, add funds, borrow) run out within weeks.

## 4-year periods every 2 years

Ernest (2026-12-17): over 20 years the growing account dwarfs the early Comeback trades. [`periods.py`](periods.py) runs 9 fresh 4-year accounts starting every 2 years from 2007–10 to 2023–26 (5,000 + 600/month, no cap, Comeback at **3%** of book value with min 300 and max 1,000, extra deposit when cash is short; pass `--pct 2` for the 2% test), offline on the committed Yahoo dataset ([`../yahoo-dataset/`](../yahoo-dataset/README.md)). Full tables: [periods.md](periods.md).

| Period | 3% IRR (SPY) | Extra deposits | Largest fall (SPY) | Trend alone (SPY) | 3% after tax, sold (SPY sold) | Peak share (cost) | Buys |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2007–10 | 44.0% (19.4%) | 89,362 | −57.9% (−55.2%) | 10.6% (4.8%) | 36.0% (15.7%) | 97% | 129 |
| 2009–12 | 34.0% (19.1%) | 71,449 | −35.2% (−27.1%) | 10.7% (13.4%) | 27.5% (15.6%) | 99% | 120 |
| 2011–14 | 15.4% (17.3%) | 0 | −15.0% (−18.6%) | 14.3% (17.3%) | 12.6% (14.2%) | 11% | 4 |
| 2013–16 | 7.4% (11.3%) | 0 | −11.3% (−13.0%) | 7.4% (11.3%) | 6.1% (9.2%) | 0% | 0 |
| 2015–18 | 7.3% (6.6%) | 0 | −10.7% (−19.3%) | 7.3% (6.6%) | 6.0% (5.4%) | 0% | 0 |
| 2017–20 | 33.7% (19.7%) | 10,345 | −26.7% (−33.7%) | 13.8% (16.8%) | 28.0% (16.2%) | 84% | 38 |
| 2019–22 | 25.4% (9.4%) | 4,553 | −26.3% (−33.7%) | 4.8% (8.2%) | 21.0% (7.6%) | 84% | 49 |
| 2021–24 | 14.2% (15.4%) | 0 | −18.3% (−24.5%) | 13.2% (15.4%) | 11.6% (12.6%) | 32% | 14 |
| 2023–26 (to 12-17) | 17.2% (15.2%) | 0 | −13.2% (−18.8%) | 10.4% (15.2%) | 14.2% (12.5%) | 19% | 10 |
| **Mean (all 9, 3%)** | **22.1% (14.8%)** | | **−57.9% worst** | **10.3% (12.1%)** | **18.1% (12.1%)** | | |
| **Mean (all 9, 2%)** | **20.7% (14.3%)** | | **−55.1% worst** | **10.3% (12.1%)** | **17.0% (11.7%)** | | |

- **Fresh 4-year periods confirm the hypothesis:** weighing every start alike raises the combined plan's edge over SPY to **+7.3 pts/yr** at 3% (**+6.4 pts/yr** at 2%) before tax and **+6.0 pts/yr** (**+5.3 pts/yr** at 2%) after Spanish tax sold, against **−1.8 pts/yr** for Trend alone. Every 4-year period finished positive (worst **7.3%** before tax, **6.0%** after tax sold).
- **Even excluding the survivorship-flattered 2007–10 and 2009–12 periods**, the 7 post-GFC periods (2011–26, where Yahoo coverage at period starts is 69–94%) average **17.2% vs 13.6% SPY (+3.7 pts/yr)** at 3% (**15.5% vs 13.0%, +2.5 pts/yr** at 2%), with a worst fall of **−26.7% vs −33.7%** for SPY.
- **Extra deposits cluster in 2008–09:** `89,362` in 2007–10 and `71,449` in 2009–12 at 3% (`63,526` / `51,355` at 2%; `2009–12` starts with an empty book, so 2009 fills 115 buys instead of 46 when 2008 lots are still open). Both periods still carry Yahoo's GFC survivorship bias (see QuantConnect's seventh run above for the survivorship-free 2008–09 bill).

### 5-year periods from 2011 every 2 years (3-year overlap)

Ernest (2026-12-17): `python3 research/stl2/periods.py --length 5 --step 2 --start-year 2011 --out periods-5y` ([periods-5y.md](periods-5y.md)). Same rules (3% default, 300–1,000), post-GFC starts only (`2011–15` to `2021–25`, plus partial `2023–27` to `2026-12-17`).

| Period | 3% IRR (SPY) | Extra deposits | Largest fall (SPY) | Trend alone (SPY) | 3% after tax, sold (SPY sold) | Peak share (cost) | Buys |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2011–15 | 10.5% (12.2%) | 0 | −15.0% (−18.6%) | 9.8% (12.2%) | 8.7% (10.0%) | 11% | 4 |
| 2013–17 | 12.7% (14.3%) | 0 | −11.3% (−13.0%) | 12.7% (14.3%) | 10.4% (11.8%) | 0% | 0 |
| 2015–19 | 11.6% (13.5%) | 0 | −10.7% (−19.3%) | 11.3% (13.5%) | 9.5% (11.1%) | 8% | 3 |
| 2017–21 | 33.7% (22.5%) | 10,345 | −26.7% (−33.7%) | 16.2% (20.2%) | 28.3% (18.7%) | 84% | 38 |
| 2019–23 | 25.7% (14.2%) | 4,952 | −26.3% (−33.7%) | 10.9% (13.4%) | 21.3% (11.7%) | 84% | 52 |
| 2021–25 | 16.2% (16.2%) | 0 | −18.3% (−24.5%) | 15.3% (16.2%) | 13.4% (13.4%) | 32% | 19 |
| 2023–27 (to 12-17) | 17.2% (15.2%) | 0 | −13.2% (−18.8%) | 10.4% (15.2%) | 14.2% (12.5%) | 19% | 10 |
| **Mean (all 7, 3%)** | **18.2% (15.5%)** | | **−26.7% worst** | **12.4% (15.0%)** | **15.1% (12.7%)** | | |
| **Mean (6 complete, 3%)** | **18.4% (15.5%)** | | **−26.7% worst** | **12.7% (15.0%)** | **15.3% (12.8%)** | | |
| **Mean (all 7, 2%)** | **16.8% (15.0%)** | | **−25.0% worst** | **12.4% (15.0%)** | **14.0% (12.4%)** | | |

- **Decision** (Ernest, 2026-12-17): **`3%` is now the default `trade_pct`** (raised from `2%`, updated in [`research/comeback/comeback.spec.md`](../comeback/comeback.spec.md) and `docs/decisions.md`), because most years have no or few buys and each signal needs meaningful size; in reality the user lowers it manually once the account grows past comfort.
- **Ahead of SPY on average with smaller falls in every single period:** **+2.8 pts/yr** across all 7 (**+2.9 pts/yr** across the 6 complete 5-year periods) before tax, **+2.4 pts/yr** (**+2.5 pts/yr** complete) after Spanish tax sold; worst fall **−26.7% vs −33.7%**, worst 5-year period **10.5%** (**8.7%** after tax).
- **The edge is crash-driven:** Trend alone trailed SPY in all 7 periods (**−2.7 pts/yr**). At 3%, Comeback adds +11.2 and +11.5 pts over SPY in the COVID periods (`2017–21`, `2019–23`), ties SPY in `2021–25`, and beats SPY by +1.9 pts in `2023–27` with 0 extra deposit. Extra cash at 3% is only needed in the two COVID periods (`10,345` in `2017–21`, `4,952` in `2019–23`; 0 in the other 5).

## Trend + Leaders v2

[`trend_leaders.py`](trend_leaders.py) tests STL2's Trend (`SPY 45% / DAX 30% / QQQ 25%`) paired with Leaders v2 (`SPY >= SMA 200`, `RS >= 70%`, `15–25%` pullback, Nasdaq-listed S&P 500 proxy for `QQQ ∩ SPY`) after Spanish progressive tax ([trend-leaders.md](trend-leaders.md)); [`qc_trend_leaders.py`](qc_trend_leaders.py) verifies the same variants survivorship-free on official `QQQ ∩ SPY` in QuantConnect Cloud ([qc-trend-leaders.md](qc-trend-leaders.md)).

- **Official QuantConnect run (`469026177b9aa35cee36d55573fec8ea`, `QQQ ∩ SPY`, DAX CFD, 2010-01-01 to 2026-09-21, after Spanish tax sold):**
  - **`Trend + LD 1/stk Leave 3% (300–5,000), sell+add`:** **17.1% sold (+4.4 pts/yr over `SPY`'s 12.7%, +5.4 over Trend alone's 11.7%)**, **$656,846** vs $417,514 `SPY` on **$0 extra deposits**, **−35.6%** max DD (2022 −31.2%), peak cost share **41%** (36 buys, 2 delisted, max 26 open — a 50% cap never binds), interim tax **$12,272** (below Trend alone's $14,563). **`ex-NVDA`:** **15.1% (+2.4 vs `SPY`)**, −32.8% max DD.
  - **`Trend + LD 1/stk Leave 3% (300–1,000), sell+add`:** **15.2% sold (+2.5 vs `SPY`)**, **$539,098**, **$0 extra deposits**, **−31.4% max DD** (smaller than `SPY`'s −33.7%), peak cost share 28%.
  - **`Trend + LD Naive 12m (300–5,000), sell+add`:** **13.3% (+0.6 vs `SPY`, −26.8% DD)** at 3% and **13.5% (+0.9 vs `SPY`, −27.9% DD)** at 5% (59 buys, 0 delisted, max 13 lots, LD IRR 37.9% vs 16.3% `SPY`, **$0 extra deposits**).
  - **`Trend (60/40 no QQQ) + LD 1/stk Leave 3% (300–5,000)`:** **15.8% sold (+3.1 vs `SPY`)**, **$575,123**, **−32.3% max DD** (2022 −27.5%), $0 extra deposits.
- **Offline Yahoo 5-year periods (`2011–27`, 3% 300–1,000, after tax sold, [trend-leaders.md](trend-leaders.md)):** Leaders lifts every quiet bull period where Comeback is idle (`2013–17`, `2015–19`, `2021–25`, `2023–27`); `Trend + Comeback + Leaders (1/stk + Leave)` averages **17.0% (+4.4 pts/yr over SPY)** vs 15.2% for `Trend + Comeback`, 13.1% for `Trend + Leaders`, and 10.2% for `Trend alone`, with worst DD **−28.7%** (SPY −33.7%).

## Why no QuantConnect signal set to replay locally

A run that logs every uncapped signal, for replaying caps locally, was tried (2026-12-16) and dropped: QuantConnect's terms forbid exporting dataset information through logs or the Object Store (downloads are Institution tier only, and never raw prices), and a free account logs 10KB a backtest and 10KB a day, about 40 signals. So variants are replayed inside QuantConnect: `qc_stl2.py` keeps books for every variant in one run and, with `COMPACT` (default), logs one line per variant, so 13 variants fit in about 5KB.

## Limits

- **Survivorship:** the committed Yahoo dataset (`research/yahoo-dataset/`) uses point-in-time S&P 500 membership (`sp500-membership.csv` + `symbol-map.csv`) and filters reused tickers via membership overlap and Wikipedia name checks (40 symbols filtered out, including `CCU`, `KG`, `SII` and later ETFs), keeping fallen angels that stayed listed/OTC (`FMCC`, `FNMA`, `MTG`, etc.). Yahoo still has no prices for 247 of the 905 members since 2006 (Lehman, Bear Stearns, Washington Mutual, SVB and the other delisted names), so Comeback's 2008–09 results are flattered and its falls understated. Its 2008 lots here have a median of +63%, close to the survivorship-free QuantConnect run with the sector cap (`research/comeback/out/qc-survivorship-free.md`, *GFC_2008_COARSE*: +61.8%), but the bankruptcies that run absorbed are missing here. On `market-data`, which has them, the flat 2% from 2007 makes 15.0% a year instead of 15.9%, with a −58.5% largest fall instead of −51.5% ([dataset-check](../dataset-check/README.md)).
- **The end date:** SPY entered the downtrend zone on 2026-11-20 and was sold, so every Trend run ends with most of SPY's share in cash.
- **Simplified:** trades happen at the rule's price (no trading window, no price check, no approval delay); interest is posted monthly but not taxed; the DAX is held as the index times EUR/USD, with the ETF's TER and spread; a stock with no more prices on Yahoo is held at its last price until its 24 months are up; the pool is the membership of the signal day, not a list refreshed every 3 months; sectors are Yahoo's today.
- A study in Python, not the app's engine.

## Golden figures for STL2's engine

`golden.py` (2026-12-20) runs `combined.py`'s Trend alone with STL2's app settings: a reserve of 6% of the book value, a $100 minimum trade, no trading costs or TER (the app records eToro's fills), from 2018-01-02 to 2024-12-31. It writes `golden/`: each series' closes (SPY and QQQ adjusted, ^GDAXI, EUR/USD), all 218 trades and the end figures (54,800 put in, 88,685 at the end, IRR 12.5%). STL2 copies `golden/` into its tests, and its engine must give the same trades to the cent. Rerun it, and refresh STL2's copy, when Trend's rules or the app's defaults change.

`golden_comeback.py` (2026-12-22) puts Comeback on the same account, with the app's rules: the book value counts Trend's and Comeback's invested amounts, a buy is 3% of it (300 to 5,000) with eToro's $1 fee in it, one Trend fund is sold for a buy short of cash and the rest is borrowed, and a lot is sold after 24 calendar months. It writes `golden/comeback/`: the 64 signalling stocks' closes and volumes, all 181 signals with what happened to each (a stock without a lot, on each close where its checks hold), the 52 buys and 49 sales, Trend's trades beside them, the days the share and spending alerts fire, and the end figures. It is the app's rules on frozen prices, not a forecast: with every signal bought, Comeback reached 108% of the book value in 2020, with 5,942 USD borrowed. Rerun it, and refresh STL2's copy, when Comeback's rules or the app's defaults change.

**A signal on every close the checks hold** (Ernest, 2026-12-22), in place of only the close they turn true: with Comeback turned on mid-crash, stocks that already meet the rules can be bought. Same account, both rules, prices to 2026-12-17:

| Start | End | Buys (both) | IRR, on the turn | IRR, while they hold |
| --- | --- | --- | --- | --- |
| 2006-01 | 2026-12 | 190 | 20.4% | 20.4% |
| 2008-01 | 2014-12 | 133 | 30.4% | 30.0% |
| 2009-01 | 2026-12 | 177 | 22.2% | 22.4% |
| 2014-01 | 2020-12 | 38 | 23.8% | 23.9% |
| 2018-01 (golden) | 2024-12 | 52 | 25.5% | 26.0% |
| 2020-01 | 2026-12 | 51 | 22.3% | 23.7% |
| 2020-04-15 | 2026-12 | 37 | 19.0% | 19.2% |

The sector cap decides how many are bought, so the number stays the same and some stocks change. Bought at the next open and held 24 months, the first close of a signal returned 140% on average, the 2nd and 3rd 142%, the 4th to 7th 153% and the 8th to 14th 178% (before costs; no prices for members delisted since, so all are flattered).
