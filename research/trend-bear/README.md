# Index trend with a Bear markets switch

A study from 2026-12-07, after Ernest's idea: *Index trend* sells 3% under the SMA 200. In a crash, once the fall meets *Bear markets*' rules (25% under the recent high), buy back with Bear's rules, in 5 trades. When the bear market ends, go back to Index trend's rules.

**Answer: it depends on whether a long bear market like 2000–02 is in the test.**

- **From 2007, with monthly deposits** (6-year periods, QQQ, SPY, DAX and KOSPI; see *6-year periods from 2007*): the switch beats Index trend on average on all four funds (+13.8% against +12.6% a year on QQQ, +11.0% against +9.8% on SPY). By period it is ahead in 13 of 20, level in 6 (no 25% fall) and 0.7 points behind in 1. The cost: a deeper fall in 2007–12 (SPY −30% against −13%).
- **From 1972 to 2026 on the Nasdaq** (one sum, no deposits; the sections after the 6-year one): it loses to Index trend, because it buys too early in long bear markets (1973–74, 2000–02). On QQQ since 2000: +6.1% a year against +8.0%, deepest fall −77% against −40%.

- **With Spanish tax, on 6 markets from 1999** (see *Spanish tax, Japan and Denmark*): a little under holding (+6.3% against +6.7% a year after tax, or +6.8% against +8.3% if holding is never sold), with largest falls of −30% against −42%. Better on the DAX, level on the S&P 500, worse on the Nikkei and Denmark.

- **Which index** (from 2007, in euros, after tax; see *Which index, from 2007*): the Nasdaq-100 first (+13.8% a year from 2011), then the S&P 500 (+10.2%) and the DAX (+7.7%, where the switch matches holding with half the falls). From 1999 the DAX ties the Nasdaq-100 (+8.4% each after tax, in local currency). Europe tech, Denmark and Japan are last: Index trend whipsaws there.

Both hold: the switch pays in falls that end within months (1987, 1990, 2008, 2020, 2022) and costs a lot in the rare fall that lasts years. 2007–2026 has no fall like 2000–02, so it can't show that risk.

Files: [study.py](study.py) (the long replay), [periods.py](periods.py) (the 6-year periods with deposits), [fetch.py](fetch.py) (downloads the prices), [results.md](results.md) and [results-6y.md](results-6y.md) (every table the scripts print; [results-6y-cash0.md](results-6y-cash0.md) with no interest on cash, [results-6y-from1999.md](results-6y-from1999.md) from 1999, with tax, Japan and Denmark).

## 6-year periods from 2007

Ernest's check (2026-12-07), in the research branch's conventions (`trend_deposits.py`, `bear-indexes-6y.json`): 3,000 at the start and 500 a month; 6-year periods starting every 4 years from 2007 (2007–12, 2011–16, 2015–20, 2019–24, and 2023 to 2026-12-04); costs 1 + 0.05% a trade; cash at 3% a year; no tax; IRR (money-weighted) on the money put in.

The accounts, each on the templates' defaults (see *The rules replayed*):

- **Always in:** each deposit bought at once.
- **Index trend:** deposits bought while in, cash while out.
- **Bear markets:** idle cash until a 25% fall; each of its 5 trades buys the cash divided by the trades left; never sells.
- **Trend + Bear (switch):** as below; deposits are bought while in and spread over Bear's trades still to come.
- **Two budgets:** half the money on Index trend, half on Bear markets, side by side.

IRR by period:

| Fund | Account | 2007–12 | 2011–16 | 2015–20 | 2019–24 | 2023–26 | Average |
| --- | --- | --- | --- | --- | --- | --- | --- |
| QQQ | Always in | +11.3% | +14.7% | +25.6% | +20.4% | +19.8% | +18.3% |
| | Index trend | +5.8% | +4.9% | +18.4% | +21.2% | +12.7% | +12.6% |
| | Bear markets | +12.9% | +3.0% | +15.3% | +17.8% | +3.0% | +10.4% |
| | **Trend + Bear** | +7.8% | +4.9% | +20.3% | +23.1% | +12.7% | **+13.8%** |
| | Two budgets | +9.6% | +3.9% | +16.9% | +19.5% | +8.1% | +11.6% |
| SPY | Always in | +7.0% | +12.1% | +15.1% | +16.1% | +16.4% | +13.3% |
| | Index trend | +8.1% | +7.0% | +10.0% | +13.3% | +10.7% | +9.8% |
| | Bear markets | +8.7% | +3.0% | +12.0% | +11.3% | +3.0% | +7.6% |
| | **Trend + Bear** | +8.8% | +7.0% | +13.8% | +14.8% | +10.7% | **+11.0%** |
| | Two budgets | +8.4% | +5.0% | +11.0% | +12.3% | +7.0% | +8.8% |
| DAX | Always in | +6.0% | +10.0% | +5.5% | +11.2% | +14.6% | +9.5% |
| | Index trend | +7.7% | +7.6% | +0.7% | +8.3% | +11.5% | +7.1% |
| | Bear markets | +11.5% | +7.7% | +11.4% | +9.1% | +3.0% | +8.5% |
| | **Trend + Bear** | +13.8% | +9.0% | +6.6% | +10.4% | +11.5% | **+10.2%** |
| | Two budgets | +9.7% | +7.6% | +6.5% | +8.7% | +7.4% | +8.0% |
| KOSPI | Always in | +5.7% | +0.5% | +9.3% | −0.3% | +26.8% | +8.4% |
| | Index trend | +0.7% | −4.8% | +9.2% | +1.2% | +30.4% | +7.3% |
| | Bear markets | +8.7% | +2.7% | +16.0% | +4.5% | −7.2% | +4.9% |
| | **Trend + Bear** | +4.1% | −4.2% | +14.7% | +3.3% | +29.7% | **+9.5%** |
| | Two budgets | +5.0% | −0.8% | +12.8% | +2.9% | +14.6% | +6.9% |

- **Against Index trend:** ahead in 13 periods, level in 6 (no 25% fall, so no switch), behind in 1 (KOSPI 2023–26, −0.7 points).
- **Against Bear alone:** ahead on average on every fund, but not in every period. Bear alone wins when its idle cash buys one crash at the bottom (QQQ 2007–12, DAX 2015–20) and loses when no crash comes (2011–16, 2023–26: the cash rate).
- **Against always in:** behind on QQQ and SPY (−4.5 and −2.3 points a year), ahead on the DAX and KOSPI.
- **Two budgets** lands between Index trend and Bear, below the switch on every fund.
- **The price:** the switch holds through the fall after its first trade, so 2007–12's largest fall is deeper than Index trend's: QQQ −34% against −24%, SPY −30% against −13%, DAX −27% against −20%, KOSPI −42% against −25%. On QQQ 2019–24 its worst year is −19% against −11%.
- **With no interest on cash** ([results-6y-cash0.md](results-6y-cash0.md)) the order is the same: switch against Index trend, on average, QQQ +13.3% / +12.0%, SPY +10.5% / +9.2%, DAX +9.5% / +6.3%, KOSPI +8.2% / +6.0%.

**KOSPI's data.** The research branch left KOSPI's 2026 prices out as wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31). Two other instruments, priced on other exchanges, follow the same path: the KODEX 200 ETF (069500.KS, Seoul) and EWY (iShares MSCI South Korea, New York, in dollars). Month ends 2026: KOSPI 5,224 (January), 8,476 (May), 6,595 (July), 5,224 (December); KODEX 200 77,305, 134,815, 108,820, 81,760; EWY 122, 206, 157, 148. On 2026-07-31 KOSPI closed +17.9% and KODEX 200 +24.2%, after EWY's +11.8% in New York the evening before. The prices are kept as they are. KOSPI is a price index, so its accounts get no dividends (about 2% a year).

**One bug found while building this:** when Bear handed back before its 5th trade (2020), the cash for the trades left wasn't bought on Trend's next buy. Fixed before these figures; `study.py` never had it.

## From 1999: always in against the switch

Ernest's second check (2026-12-07): the same accounts and periods, 8 years earlier, so 7 periods per fund (1999–04, 2003–08, then as above). QQQ before 1999-03-10 is the Nasdaq-100 index (^NDX, price only), scaled to QQQ. All tables: [results-6y-from1999.md](results-6y-from1999.md).

Averages over the 7 periods. "Largest fall" and "worst year" are time-weighted (deposits taken out). "Under money put in" is the account's lowest value against the money put in by that day: the loss a depositor sees.

| Fund | IRR: always in / switch | Largest fall | Worst year | Under money put in |
| --- | --- | --- | --- | --- |
| QQQ | +12.2% / +10.2% | −41.8% / −33.9% | −20.9% / −16.4% | −22.5% / −16.2% |
| SPY | +9.1% / +9.2% | −37.0% / −21.8% | −15.8% / −8.6% | −22.2% / −11.2% |
| DAX | +6.7% / +10.3% | −43.4% / −22.1% | −23.8% / −6.3% | −29.4% / −11.7% |
| KOSPI | +7.6% / +8.5% | −45.6% / −34.0% | −28.0% / −18.3% | −25.5% / −14.7% |
| All 28 | +8.9% / +9.5% | −41.9% / −28.0% | −22.1% / −12.4% | −24.9% / −13.4% |

- **Returns:** the switch is ahead in 14 of 28 periods. It wins most periods that hold 2000–02 or 2008 (DAX 1999–04: +7.5% against −2.0%; SPY 2003–08: +6.2% against −5.9%) and loses in bull runs, where Index trend's exits cost (QQQ 2011–16: +4.9% against +14.7%). On QQQ it is 2 points a year behind; on the DAX 3.6 ahead.
- **Falls:** shallower in 24 of 28 periods, level in 1; on average −28% against −42%. The exception is the Nasdaq in 2000–02: QQQ 1999–04 falls −80% against −83%, and its worst year is −44% against −38%, because Bear bought from autumn 2000 into the rest of the fall (see *Each time Bear took over*).
- **Money under water:** the account's worst point is 13% under the money put in, against 25% for always in, and better in 21 of 28 periods.

So from 1999 the switch earns about what holding earns (ahead on the S&P 500, the DAX and KOSPI, behind on the Nasdaq-100) with a third less of the falls, except in a 2000-style Nasdaq crash, where it protects almost nothing.

## Spanish tax, Japan and Denmark

Ernest's third check (2026-12-07): approximate Spanish tax, and the Nikkei 225 and the OMX Copenhagen 20 (Denmark's main index) next to the four funds. Same periods from 1999. All tables: [results-6y-from1999.md](results-6y-from1999.md).

The tax, as in the research branch's `trend_deposits.py`:

- Gains on sales and the cash's interest are taxed at the savings rates (19% to 6,000, 21% to 50,000, 23% to 200,000, 27% to 300,000, 30% above).
- Losses offset gains, carried 4 years.
- The tax is paid on 1 July of the next year from outside money, counted as money put in.
- At the end, two cases:
  - **sold**: everything is sold and taxed;
  - **kept**: the holding is kept and its gains are left untaxed. This is holding's best case: always in never pays tax, while the switch pays on each of Trend's exits.

Averages over the periods (switch / always in):

| Fund | Periods | IRR | After tax, sold | After tax, kept | Largest fall | Under money put in |
| --- | --- | --- | --- | --- | --- | --- |
| QQQ | 7 | +10.2% / +12.2% | +8.4% / +10.0% | +9.1% / +12.2% | −33.9% / −41.8% | −16.2% / −22.5% |
| SPY | 7 | +9.2% / +9.1% | +7.5% / +7.4% | +8.2% / +9.1% | −21.8% / −37.0% | −11.2% / −22.2% |
| DAX | 7 | +10.3% / +6.7% | +8.4% / +5.4% | +9.0% / +6.7% | −22.1% / −43.4% | −11.7% / −29.4% |
| KOSPI | 7 | +8.5% / +7.6% | +6.6% / +6.3% | +6.9% / +7.6% | −34.0% / −45.6% | −14.7% / −25.5% |
| Nikkei 225 | 7 | +3.3% / +6.4% | +2.2% / +4.9% | +2.5% / +6.4% | −37.1% / −43.4% | −22.2% / −28.5% |
| OMX Copenhagen 20 | 4 | +4.6% / +7.4% | +3.3% / +5.7% | +3.5% / +7.4% | −28.6% / −35.3% | −11.3% / −18.8% |
| All 39 | | +7.9% / +8.3% | +6.3% / +6.7% | +6.8% / +8.3% | −29.7% / −41.5% | −14.8% / −24.9% |

- **Tax** takes about 1.6 points a year from both when everything is sold at the end. When the holding is kept, the switch trails holding by 1.5 points instead of 0.4: Trend's exits make taxable sales.
- **Japan and Denmark** are worse for the switch than holding: Index trend whipsaws there. Nikkei 2019–24: +0.3% against +12.8%. OMX Copenhagen 20 2015–20: +5.5% against +12.4%. Falls are still shallower: the Nikkei −37% against −43%, Denmark −29% against −35%. Both are in Denmark's 2023–26 Novo Nordisk fall (−42% against −54%), with returns level (−6.1% against −6.3%).
- **Against Index trend alone** (from 2007, after tax, sold), the switch is ahead on five of the six: QQQ +11.4% against +10.4%, SPY +9.1% against +8.1%, DAX +8.4% against +5.8%, KOSPI +7.4% against +5.5%, Nikkei +4.5% against +3.8%. Denmark is the exception: +3.3% against +4.4%.

So with tax, across 6 markets, the switch earns a little less than holding: 0.4 points a year less if everything is sold at the end, 1.5 if the holding is kept. Its largest falls are about 30% smaller (−30% against −42%), and shallower in 33 of 39 periods. It is clearly better on the DAX, level on the S&P 500, and worse on the Nikkei and Denmark.

Data notes:

- The Nikkei 225 and the OMX Copenhagen 20 are price indexes: there are no dividends in either account.
- The OMX Copenhagen 20's history (the Nasdaq index site's export) starts on 2008-11-17, so Denmark has 4 periods, from 2011.
- The Copenhagen export has no opening prices, so its trades fill at the next day's close.
- Its 3 zero closes are dropped.
- The Nikkei's 2026 prices were checked against the 1321.T fund.

## Which index, from 2007

Ernest's fourth question (2026-12-07): with Trend + Bear chosen, which index has worked best since 2007? Two funds were added:

- **Europe tech:** iShares STOXX Europe 600 Technology (EXV3.DE). Yahoo has it from 2008, and the index's own history is behind STOXX's licence, so it has the 4 periods from 2011.
- **China tech:** Invesco China Technology (CQQQ), from 2010, the longest China tech series found. It also has the 4 periods from 2011. KWEB (2013) and the Hang Seng TECH fund (2020) are shorter, and they confirm its 2026 fall: about −40% from January.

A Spanish investor buys in euros, so `periods.py --eur` turns each series into euros at the day's rate ([results-6y-eur.md](results-6y-eur.md)). The DAX and Europe tech are already in euros, and Denmark's krone is pegged to the euro.

The table is in euros, after Spanish tax, with everything sold at the end. "From 2011" is the 4 periods every fund has; "since 2007" adds 2007–12 where the fund has it. The falls are the averages over all periods, then the deepest.

| Index | Trend + Bear, from 2011 | Always in, from 2011 | Trend + Bear, since 2007 | Largest fall: Trend + Bear / always in | Deepest fall: Trend + Bear / always in |
| --- | --- | --- | --- | --- | --- |
| Nasdaq-100 (QQQ) | **+13.8%** | +18.2% | +12.7% | −25% / −31% | −28% / −46% |
| S&P 500 (SPY) | +10.2% | +13.7% | +8.9% | −26% / −32% | −42% / −51% |
| DAX | +7.7% | +8.5% | +8.4% | −19% / −36% | −27% / −55% |
| KOSPI | +7.1% | +7.6% | +6.9% | −37% / −45% | −68% / −69% |
| China tech (CQQQ) | +5.0% | +4.4% | – | −43% / −50% | −63% / −71% |
| Nikkei 225 | +4.0% | +9.4% | +2.6% | −27% / −32% | −39% / −52% |
| OMX Copenhagen 20 | +3.6% | +5.8% | – | −29% / −35% | −42% / −54% |
| TecDAX | +3.1% | +8.1% | +3.6% | −30% / −36% | −59% / −61% |
| Europe tech (EXV3.DE) | +2.2% | +9.3% | – | −29% / −33% | −36% / −40% |

- **The Nasdaq-100 is first by a wide margin from 2011,** in euros and in dollars, with Trend + Bear and with holding. In euros it gains more still: the dollar rose against the euro from 2011.
- **The window decides most of that lead.** For Trend + Bear on QQQ:

  | Window | Currency | Tax | Trend + Bear | Always in |
  | --- | --- | --- | --- | --- |
  | From 1999 | Dollars | Before tax | +10.2% | +12.2% |
  | From 1999 | Dollars | After tax | +8.4% | +10.0% |
  | From 2007 | Dollars | After tax | +11.4% | +15.3% |
  | From 2011 | Dollars | After tax | +12.6% | +16.8% |
  | From 2011 | Euros | After tax | +13.8% | +18.2% |

  Dropping 1999–04 and 2003–08 (the dot-com crash and its aftermath) adds about 4 points. Euros add about 1.2, and tax takes away about 2.

  From 1999 (in dollars, after tax), the DAX ties the Nasdaq-100 for Trend + Bear: +8.4% each, against +7.5% for the S&P 500. The DAX does it with half the falls. So the Nasdaq-100's lead depends on the US tech run of 2009–2026.
- **Holding gains more than Trend + Bear the later the start:** the gap is 1.6 points from 1999 and 4.2 from 2011, because only the early periods have the long crashes where Trend + Bear helped.
- **The S&P 500 is second.** It has the same ranking with less concentration: 500 stocks against 100, and less tech.
- **The DAX suits the switch best.** It is the only index where Trend + Bear roughly matches holding (+8.4% against +7.8% since 2007), and it has the smallest falls of all: −19% on average against −36%.
- **Europe tech and Japan are where the switch does worst:**
  - **Europe tech:** +2.2% against +9.3% for holding. Index trend sold and bought back again and again (2023–26: −6.2% against +7.8%), and no fall reached 25%, so Bear had nothing to buy.
  - **Japan:** +4.0% against +9.4%, for the same reason (see *Spanish tax, Japan and Denmark*).
- **TecDAX (German tech, 30 stocks)** does worse than the DAX on every measure. It is on Yahoo from 1998 (the years before its 2003 launch are back-calculated) and matches its iShares fund within fees from 2008.
  - **From 2011:** +3.1% against +8.1% for holding, because Index trend whipsawed (2019–24: −1.2%; 2023–26: −5.1%).
  - **From 1999:** −0.3% a year against +8.4% on the DAX. In 2000–02 it fell 97%, and Bear bought into that fall (1999–04: −14.3%).
  - **Index trend alone** did better there: +3.9% from 1999.
- **China tech:** the switch is ahead of holding (+5.0% against +4.4%), but both are low, and the falls are the deepest in the table (−63% against −71%).

Caveats:

- **Few periods:** each figure is 4 or 5 overlapping periods. The Nasdaq-100's lead is the US tech boom of 2009–2026, which these rules can't predict will continue.
- **Dividends:** the Nikkei, KOSPI and the OMX Copenhagen 20 are price indexes, so their accounts miss about 1.5 to 2 points a year of dividends. The DAX (a total-return index) and the funds (QQQ, SPY, EXV3, CQQQ) have their dividends in.
- **Costs:** fund fees and the cost of changing currency aren't in.

## The rules replayed (one sum, 1972–2026)

The templates' defaults, as `Engine/TrendRules.cs` and `Engine/BearRules.cs` decide them:

- **Index trend:** all in when the close is more than 3% above the SMA 200 and at most 10% above it (the chase limit), all out when it closes more than 3% under. 10 calendar days after a trade before the next buy.
- **The switch:** once Trend has sold, a close 25% or more under the 126-day high hands the cash to Bear. The drop's low counts from that high.
- **Bear:** the first trade when the close is 5% above the drop's low, then one every 10 trading days, 5 trades of a fifth of the cash each. Bear never sells.
- **Back to Trend:** when the close is more than 3% above the SMA 200 (Trend's buy line). From then Trend can sell again, and any cash Bear hadn't spent is bought on Trend's rules.

Signals at the close, trades at the next open, 0.2% a trade (fee and spread, as `docs/backtest.md`). One account, starting all in cash. Idle cash earns nothing. Each period starts fresh.

**Data:** Yahoo's daily prices, to 2026-12-04. QQQ (the Nasdaq-100 fund, dividends in) from 2000. For more crashes, the indexes, price only, for every variant alike: the Nasdaq-100 (^NDX) from 1987 and the Nasdaq Composite (^IXIC) from 1972.

## Results

"A year" is the compound growth a year. "Deepest fall" is the largest drop from a high (drawdown).

| QQQ | All, 2000–2026 | 2000–2012 | 2013–2019 | 2020–2026 |
| --- | --- | --- | --- | --- |
| Hold the fund | +8.2% · worst year −41.7% · fall −83% | −2.2% · −41.7% | +19.1% · −0.1% | +18.2% · −32.6% |
| Index trend | **+8.0%** · −21.5% · −40% | **+1.9%** · −21.5% | +12.8% · −9.1% | +15.1% · −13.2% |
| Trend + Bear at −25% | +6.1% · −43.2% · −77% | −2.7% · −43.2% | +12.8% · −9.1% | **+17.2%** · −20.2% |

| Index (price only) | Hold | Index trend | Trend + Bear at −25% |
| --- | --- | --- | --- |
| Nasdaq-100, 1987–2026 | +14.0% · fall −83% | +10.6% · −55% | +10.8% · −80% |
| Nasdaq Composite, 1972–2026 | +10.2% · −78% | +9.5% · −57% | +9.5% · −75% |

Over 40 and 55 years it earns what Index trend earns and gives back most of its protection. 2013–2019 had no 25% fall, so the two match.

### Each time Bear took over (QQQ)

The change from the switch to the hand-back. Index trend is in cash all that time (+0%).

| Switch | Hand-back | The fund | Trend + Bear |
| --- | --- | --- | --- |
| 2000-08 | 2000-08 | +6.7% | +2.3% |
| 2000-09 | 2001-12 | −51.2% | **−48.3%** |
| 2002-04 | 2003-03 | −17.5% | −10.2% |
| 2008-09 | 2009-05 | −7.0% | +13.9% |
| 2020-03 | 2020-04 | +25.4% | +7.6% |
| 2022-05 | 2023-02 | +1.9% | +3.9% |

In September 2000 the Nasdaq-100 was 25% under its high, bounced 5%, and Bear bought 5 trades on the way to an 83% fall. A 25% fall can't tell 2020 (back in 4 months) from 2000 (back in 15 years). The Composite repeats it in 1973 (−33% before the hand-back).

## Variants

All on QQQ, 2000–2026 (the other two indexes in [results.md](results.md)).

| Variant | A year | Worst year | Deepest fall | Trades |
| --- | --- | --- | --- | --- |
| Index trend | +8.0% | −21.5% | −40.0% | 48 |
| Switch at −20% | +5.3% | −42.8% | −81.2% | 78 |
| Switch at −25% | +6.1% | −43.2% | −77.1% | 67 |
| Switch at −30% | +6.5% | −33.6% | −71.9% | 64 |
| −25%, Bear ends at the old high (not Trend's buy line) | +5.9% | −45.7% | −83.1% | 32 |
| −25%, sell when a close goes under the drop's low | +5.4% | −36.4% | −70.7% | 133 |
| −25%, sell 10% under the drop's low | +5.5% | −38.6% | −75.7% | 107 |
| −25%, crashes only (the high at most 40 trading days old) | +6.1% | −38.5% | −73.1% | 54 |

- **A deeper switch** helps a little and still falls 72%.
- **Selling under the drop's low** keeps most failed bounces to a 1–4% loss, but there are many: 18 in 2000–02 and 4 in 2022, two of them −24% and −12% (`results.md`, the switch logs).
- **Crashes only** keeps the fastest falls (1987, 2020) and skips 2008 and 2022. On QQQ and the Nasdaq-100 it still switched in October 2000, a fast second leg of the long bear market. On the Composite it beats Index trend (+10.3% against +9.5% a year, the same −57% fall) only because there the high it measured from in October 2000 was July's, too old to count.
- **On the indexes** a few variants beat Index trend by up to 0.8 points a year, all but that one with a fall 17 to 31 points deeper.

## What it leaves out

It is a study, not the engine: one fund, all in or all out, no monthly limit, no dividends on the indexes, no tax (except in the 6-year periods), no interest on cash (which flatters both hybrids and holding against Index trend, out of the market 28% of the time). Few episodes decide each figure: 7 to 13 switches per series. The S&P 500 isn't tested: its crashes are shallower, so a 25% switch would fire less often.

## If Ernest wants to take it further

From 2007 the switch is worth having: it beats Index trend on every fund tested. Its risk is a fall that lasts years, which only the longer test shows (2000–02 on the Nasdaq). Before it becomes a template or a setting of Index trend:

- **A guard for long bear markets,** tested on both windows: Bear's trades only once the SMA 50 turns up again, or Bear with half the cash and Trend's rules for the rest. A guard that keeps most of 2007–2026's gain and avoids most of 2000–02's loss is the one to build.
- **Tax:** approximate Spanish tax is in `periods.py` (see *Spanish tax, Japan and Denmark*). The open question is whether the switch's taxable exits are worth their cost against a holding kept for decades.

## Running it

```
mkdir data && python3 fetch.py data && python3 study.py data > results.md
python3 periods.py data && python3 periods.py data --cash-rate 0 && python3 periods.py data --start 1999
python3 periods.py data --eur
```

`data/` is gitignored. Yahoo revises old prices now and then, so a later run may differ in the last decimal.

## The Trend + Bear spec and its tests

After this study (2026-12-08 on): the rules as a spec, tested with monthly deposits and tax. `trend_bear.py`, `trend_bear_tests.py` and `trend_deposits.py` write to the shared `research/out/` and download through `research/stl_data.py`.

**Index trend with deposits:** `python research/trend-bear/trend_deposits.py [--cash-rate 3]` runs 3,000 + 500 a month in QQQ and SPY, always in against the Index trend rules (cash at the rate while out), with Spanish tax (`out/trend-deposits.md`). `python research/trend-bear/trend_bear.py` tests the Trend + Bear rules of [trend-bear.spec.md](trend-bear.spec.md) on QQQ and the DAX against always in, 5-year periods from 1999, cash at `--cash-rate` (3%), with and without a 20% tax paid each July (`out/trend-bear.md`, the trades in `trend-bear-trades.csv`). `python research/trend-bear/trend_bear_tests.py` tests its parts (trend only), SPY and the Nikkei, one account from 1999, and each rule's value one at a time (`out/trend-bear-tests.md`); the verdict is in [trend-bear-conclusion.md](trend-bear-conclusion.md), written up for a reader in [trend-bear-report.md](trend-bear-report.md). STL2's Trend (Trend only, its funds and weights, one trend share per fund) is in [trend.spec.md](trend.spec.md).
