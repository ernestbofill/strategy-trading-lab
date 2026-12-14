# Comeback: buying large caps after a fall and a turn

> **Comeback v1, obsolete (2026-12-14).** The app's *Comeback* template on random Nasdaq lists. Its spec and conclusion were removed (in git history); Comeback v2 is [comeback.spec.md](comeback.spec.md).

*A backtest study, December 2026. Not investment advice.*

## 1. The question

Is it better to buy a stock after it has fallen hard and started to recover than to buy it at a random date? The
Comeback strategy watches a list of 20 large-cap US stocks and buys a fixed amount of one each time it gives a signal: a
deep fall, then a turn up on rising volume. It never sells. The question is whether this timing beats owning the same
stocks, and whether it beats putting the same money into an index fund on the same days.

It was designed on S&P 500 members listed on the Nasdaq and then tested, unchanged, on the S&P 500 members that are not.

## 2. The rules

Daily closes, adjusted for splits and dividends. A signal is read on the close and bought at the next day's open.

**Beaten down.** A close at least 30% below the stock's 52-week high, and below its 200-day moving average (SMA 200),
makes it a candidate for the next 90 trading days. Each new beaten-down close restarts the 90 days.

**The turn (the buy signal).** A candidate signals on a close that:

- is 10% to 22% above its 90-day low: off the bottom, but not chased;
- is higher than the previous close (an up day);
- comes with 5-day average volume at least 1.2 times the 50-day average. A pullback into the window from above needs
  no volume test.

**The trade.** 200 of the stock, as one purchase.

**Repeats.** After a buy the stock stays watched. A new beatdown is measured from the highest close since that buy
(30% below it, and below the SMA 200), and a new turn buys again. A stock buys at most 4 times, so one that keeps
falling takes at most 800. After a buy, no new signal for 10 calendar days.

**No budget.** Each signal asks for 200 and the tests fund every one, so the money invested depends on how often stocks
fall. Nothing is sold during a test.

## 3. How it was tested

- **Periods:** five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26, the last to December 2026), so the
  2008, 2011, 2015–16, 2018, 2020, 2022 and 2025 sell-offs are all inside.
- **Lists:** at each period's start, 5 random lists of 20 stocks drawn from the S&P 500 members of that date with
  Yahoo prices. In the design universe, the 67 to 142 members listed on the Nasdaq. Out of sample, the 228 to 328
  members not listed on the Nasdaq, mostly the NYSE.
- **Costs:** 0.1% fee and 0.1% spread on each buy. No tax: every position is valued at the period's end.
- **Benchmark, *the list at the start*:** 200 of each of the same 20 stocks bought on the period's first day and held.
  Same stocks, no timing.
- **Benchmark, *the index fund, same days*:** each comeback buy's 200 put into QQQ (Nasdaq lists) or SPY (other lists)
  on the same day. Same timing, no stock selection.
- **Benchmark, *the index fund at the start*:** 4,000 into QQQ or SPY on the first day.

**The measure.** IRR, the money-weighted yearly return on the money actually put in, from each buy to the period's end.
It does **not** count money waiting for a signal. That is how the strategy is meant to be used (a watch list funded from
income), but it is not the return on a fixed capital (see section 6).

## 4. Results on the design universe: Nasdaq-listed S&P 500 members

Averages of 5 random lists a period.

| Period | Buys | Put in | Comeback (repeats, cap 4): IRR | The list at the start | QQQ, same days | QQQ at the start |
|---|---|---|---|---|---|---|
| 2007–10 | 53.4 | 10,680 | 20.9% | 2.8% | 17.8% | 6.5% |
| 2011–14 | 19.4 | 3,880 | 31.8% | 16.3% | 22.3% | 18.3% |
| 2015–18 | 20.0 | 4,000 | 10.5% | 11.6% | 12.4% | 11.7% |
| 2019–22 | 43.4 | 8,680 | 18.9% | 15.4% | 10.3% | 15.2% |
| 2023–26 | 41.6 | 8,320 | 30.4% | 22.3% | 21.0% | 26.6% |
| **All** | **35.6** | | **22.5%** | **13.7%** | **16.8%** | **15.7%** |

| Variant (random lists) | Buys a period | IRR | QQQ, same days | Lists ahead of QQQ, same days |
|---|---|---|---|---|
| One comeback a stock | 15.6 | 16.8% | 16.6% | 14 of 25 |
| Repeats, at most 3 | 32.0 | 20.7% | 16.7% | 15 of 25 |
| **Repeats, at most 4 (the rules)** | **35.6** | **22.5%** | **16.8%** | **19 of 25** |
| Repeats, no cap | 38.9 | 23.8% | 16.7% | 20 of 25 |

- **Against the same stocks bought at the start:** +3.1 points with one comeback a stock, +8.8 with repeats.
- **Against QQQ on the same days:** one comeback a stock is even. The edge over buying the index on those days comes
  from the repeats, the second and later falls of the same stock, mostly in 2008–09, 2020, 2022 and 2025.
- **The weak period is 2015–18,** a steady rise with few deep falls.
- **The money follows the falls:** about 10,000 a period in 2007–10, 2019–22 and 2023–26, and about 4,000 in calmer
  periods.

## 5. Out of sample: S&P 500 members not on the Nasdaq

The same rules, seed and method on the other S&P 500 members, a universe the rules were never looked at on.

| Period | One comeback a stock: IRR | Repeats, cap 4: IRR | The list at the start | SPY, same days (repeats) | SPY at the start |
|---|---|---|---|---|---|
| 2007–10 | 8.8% | 21.9% | 0.5% | 12.4% | −0.9% |
| 2011–14 | 20.3% | 19.7% | 16.4% | 19.7% | 15.1% |
| 2015–18 | 2.3% | −0.9% | 4.3% | 8.2% | 7.1% |
| 2019–22 | 16.6% | 20.9% | 13.3% | 13.8% | 13.0% |
| 2023–26 | 14.2% | 13.8% | 13.1% | 17.8% | 19.3% |
| **All** | **12.5%** | **15.1%** | **9.6%** | **14.4%** | **10.7%** |

| Universe | One comeback a stock | Repeats, cap 4 | The list at the start | Lists ahead of the list (repeats) | Index fund, same days (repeats) |
|---|---|---|---|---|---|
| Nasdaq members (design) | 16.8% | 22.5% | 13.7% | 20 of 25 | 16.8% (QQQ) |
| Other members (out of sample) | 12.5% | 15.1% | 9.6% | 20 of 25 | 14.4% (SPY) |

- **The edge over the same stocks held holds out of sample:** +2.9 points with one comeback a stock (+3.1 on the Nasdaq
  lists) and +5.5 with repeats (+8.8). It is ahead in 20 of 25 lists in both universes.
- **The edge over the index fund on the same days mostly disappears:** +0.7 points with repeats (against +5.7 on the
  Nasdaq), and −1.0 with one comeback a stock (SPY on those days earns 13.5%).
- **The repeats add less:** +2.6 points over one comeback a stock, against +5.7 on the Nasdaq.
- **The pattern by period is the same:** strongest in 2007–10 and 2019–22, weakest in 2015–18 and 2023–26, steady
  rises with few deep falls.

## 6. What a sceptical reader should weigh

1. **IRR on the money put in, not on capital.** The strategy has no budget, and its money arrives in the sell-offs
   (about 4,000 a period in calm years, up to 10,700 in 2007–10). Part of its IRR advantage over *the list at the
   start* is timing the market, not the stocks. The *index fund, same days* benchmark removes that: it puts the same
   money into the index on the same days. Against it the edge is +5.7 points on the Nasdaq lists and +0.7 elsewhere.
2. **Few periods, one regime.** Five 4-year periods, with much of the edge from 2008–09 and the 2020 and 2022
   rebounds. The 5 lists a period overlap in stocks and share the same market moves, so 25 lists are not 25
   independent trials.
3. **Universe and survivorship.** The lists are drawn from the S&P 500 members of each period's start, so later
   failures are included. Members without Yahoo prices (some delisted or acquired companies) are left out, which
   flatters both the strategy and the list held. The Nasdaq/not-Nasdaq split uses today's listing.
4. **Mean reversion is a known effect.** Buying large caps after a 30%+ fall is close to long-horizon reversal (De Bondt
   and Thaler). The volume and turn filters may add little beyond it; they were not tested separately.
5. **No sales, no tax, no risk measure.** Positions are held to the period's end. The 4-buy cap limits a falling
   stock's loss to 800, but drawdowns were not measured.

## 7. Conclusion

- **Stock timing holds out of sample, but less.** Buying a beaten-down large cap after it turns beats buying the same
  stocks at a random start in both universes: +5.5 to +8.8 points a year with repeats, ahead in 4 of 5 lists. The edge
  is about two thirds as large outside the Nasdaq.
- **Beating the index is not robust.** On the Nasdaq lists the strategy beat QQQ bought on the same days by 5.7 points.
  On the other S&P 500 stocks it is about even with SPY bought on those days. Part of the design-sample result came
  from the Nasdaq's sharper falls and rebounds.
- **It depends on sell-offs.** It earns most, and asks for the most money, right after broad sell-offs. In a steady rise
  (2015–18) it trails the same stocks held, in both universes.

*Code and full tables: `research/comeback/nasdaq_draws.py`, `research/backtest`, `research/out/comeback-*-draws*.md`.*
