# Bear markets: the first trade, the spread and later trades

A study from 2026-12-07, on Ernest's question (his new default drop is 25%; STL's was 20% until #303): once the market is down 25%, should *Bear markets* wait for a +5% bounce off the low before its first trade, or start at once? Falling further, the next trades buy cheaper; recovering, they buy into the recovery. The +5% costs that much and the market can still fall after it. Then: how many trades, and how far apart (*The spread*); and whether a later trade under the last one should wait for a new bounce. The script is [bear-entry-study.py](bear-entry-study.py).

## Method

- **Indices:** QQQ (Nasdaq-100, 1999–2026), KOSPI (`^KS11`, 1997–2026) and DAX (`^GDAXI`, 1988–2026). Yahoo's daily closes and opens, fetched 2026-12-07.
- **Rules:** a replay of `BearRules` with its defaults except the drop: 25% under the 126-day high, 5 trades of 600 every 10 trading days, rearm on (a second leg once the trades are done and the drop is 126 trading days old). A signal fills at the next day's open, as the engine does.
- **Each drop gets fresh money** (3,000), so drops compare one to one. The app keeps one budget for the strategy's life.
- **Variants:**
  - **Wait** (today): the first trade once the close is 5% above the drop's low, then every 10 days.
  - **Wait for +10% or +15%:** a deeper bounce, to find a lower bottom.
  - **Buy on the drop:** the first trade on the day the close is 25% down, then every 10 days.
  - **Buy on the drop, every 20 days:** the same, spread over 4 months.
  - **Ladder:** a trade at −25, −30, −35, −40 and −45% from the peak; rungs not reached stay cash.
- **Measures:** the average cost of the 5 trades against Wait's (the same money, so 1% cheaper is about 1% more shares and 1% more value at any later date); the value of the 3,000, unspent cash included, 1 and 3 years after the drop began; the worst paper loss on the money in.

A study, not the engine: no fees, no budget across drops, no index fund to compare with, price indices without dividends (the DAX includes them).

## Results

30 drops of 25%: 10 on QQQ, 12 on KOSPI, 8 on DAX.

| Variant | Drops | Average cost vs Wait: mean | median | range | Cheaper in | Value 1 year on | 3 years on | Worst paper loss (mean / worst) | Left in cash |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Wait** for +5%, every 10 days (today) | 30 | – | – | – | – | +13.3% | +33.5% | −25% / −77% | 0% |
| Wait for +10% | 30 | +0.3% | +1.5% | −19.3% to +7.0% | 7 of 30 | +12.7% | +32.9% | −24% / −77% | 0% |
| Wait for +15% | 27 | +1.0% | +3.0% | −16.4% to +9.2% | 8 of 27 | +13.1% | +32.4% | −23% / −77% | 0% |
| **Buy on the drop**, every 10 days | 30 | +0.2% | 0.0% | −5.6% to +8.2% | 15 of 30 | +12.7% | +33.1% | −26% / −77% | 0% |
| Buy on the drop, every 20 days | 30 | +0.7% | +1.0% | −9.8% to +10.1% | 11 of 30 | +11.6% | +31.8% | −26% / −78% | 0% |
| Ladder, −25% to −45% | 20 | −7.5% | −6.8% | −24.8% to +20.9% | 18 of 20 | +12.4% (Wait: +16.3%) | +23.9% (Wait: +29.5%) | −20% / −73% | 27% |

The ladder's drops are the 20 it shares with Wait; its value columns compare with Wait on those 20.

Buy on the drop against Wait, by index (average cost mean / median, cheaper in): QQQ +0.3% / +0.5%, 4 of 10; KOSPI −0.5% / −0.8%, 8 of 12; DAX +1.2% / +1.0%, 3 of 8.

**Other drops.** At 20% (the template's default until #303, 48 drops) Buy on the drop costs 0.0% on average (median −0.8%, cheaper in 31 of 48); at 30% (22 drops) −0.3% (median −0.5%, 13 of 22). The ladder buys 9% cheaper and leaves about 30% in cash both times, again worse 1 and 3 years on.

**A deeper bounce** is dearer in most drops (median +1.5% at +10%, +3.0% at +15%) and much cheaper in a few (up to 19% when the market fell far after the drop, as KOSPI 1998); the mean is the same. At 20% and 30% drops: medians +1.6% and +0.6% (+10%), +2.4% and +1.3% (+15%).

**Wait's first trade** came a median 5 trading days after the drop, 2.0% above the drop's price (above it in 19 of 30). It is 5% above the *low*, not above the drop's price, and the market often fell further before bouncing.

### Each drop

"Avg cost vs drop": the 5 trades' average against the close on the day of the drop. "Shares": how many more Buy on the drop gets for the same money. "2nd leg next": the cycle rearmed, and a later row is the same bear market's next fall.

**QQQ**

| Drop began | Fell to (low) | Wait: 1st trade | Wait: avg cost vs drop | On the drop: avg cost vs drop | Shares, on the drop vs Wait | 3 years on: Wait / on the drop |
| --- | --- | --- | --- | --- | --- | --- |
| 2000-04-13 (2nd leg next) | −36% (2000-05-23) | day 2, +1.7% | +1.1% | −1.0% | +2.2% | −69% / −69% |
| 2000-10-30 (2nd leg next) | −67% (2001-04-04) | day 1, +4.6% | −10.4% | −9.3% | −1.3% | −48% / −49% |
| 2001-05-03 (2nd leg next) | −66% (2001-09-21) | day 9, +1.4% | −4.8% | −2.9% | −1.9% | −22% / −24% |
| 2001-11-07 (2nd leg next) | −44% (2002-05-07) | day 5, +2.7% | +4.4% | +4.9% | −0.5% | −5% / −5% |
| 2002-05-13 (2nd leg next) | −53% (2002-10-09) | day 1, +4.3% | −9.0% | −11.4% | +2.8% | +28% / +32% |
| 2002-11-11 (2nd leg next) | −28% (2003-03-11) | day 3, +6.5% | +7.7% | +6.3% | +1.3% | +55% / +57% |
| 2008-03-10 (2nd leg next) | −25% (2008-03-10) | day 6, +5.5% | +11.6% | +10.0% | +1.4% | +24% / +26% |
| 2008-09-29 (2nd leg next) | −49% (2008-11-20) | day 10, −4.4% | −18.6% | −15.1% | −4.1% | +77% / +70% |
| 2020-03-12 | −29% (2020-03-16) | day 1, −1.8% | +13.2% | +13.7% | −0.5% | +48% / +47% |
| 2022-05-09 (2nd leg next) | −36% (2022-11-03) | day 6, +1.5% | −2.2% | −0.7% | −1.5% | +78% / +76% |

**KOSPI**

| Drop began | Fell to (low) | Wait: 1st trade | Wait: avg cost vs drop | On the drop: avg cost vs drop | Shares, on the drop vs Wait | 3 years on: Wait / on the drop |
| --- | --- | --- | --- | --- | --- | --- |
| 1997-10-16 (2nd leg next) | −56% (1997-12-12) | day 4, +4.1% | −17.4% | −20.4% | +3.7% | +16% / +20% |
| 1998-04-27 (2nd leg next) | −54% (1998-06-16) | day 22, −17.8% | −23.9% | −17.6% | −7.6% | +102% / +87% |
| 2000-04-17 (2nd leg next) | −52% (2000-10-17) | day 1, +8.4% | +6.9% | +4.8% | +2.1% | −21% / −19% |
| 2000-10-25 (2nd leg next) | −42% (2001-04-10) | day 5, +0.3% | +0.3% | −3.9% | +4.3% | +41% / +47% |
| 2001-09-17 | −26% (2001-09-17) | day 10, +6.6% | +19.3% | +12.7% | +5.9% | +51% / +59% |
| 2002-06-26 (2nd leg next) | −38% (2002-10-10) | day 2, +3.0% | +3.9% | +3.4% | +0.5% | +46% / +46% |
| 2003-03-05 | −31% (2003-03-17) | day 10, −1.2% | +3.7% | +3.0% | +0.7% | +130% / +132% |
| 2008-09-01 (2nd leg next) | −50% (2008-10-24) | day 5, +3.9% | −10.1% | −8.3% | −1.9% | +39% / +36% |
| 2009-03-06 | −30% (2009-03-06) | day 3, +6.8% | +20.7% | +17.8% | +2.5% | +59% / +63% |
| 2011-09-26 (2nd leg next) | −26% (2011-09-26) | day 1, +5.9% | +10.6% | +9.7% | +0.8% | +6% / +6% |
| 2020-03-17 | −36% (2020-03-19) | day 3, −11.8% | +7.0% | +9.0% | −1.9% | +40% / +38% |
| 2026-07-13 (still open) | −48% (2026-11-25) | day 2, +2.3% | −3.9% | −2.4% | −1.5% | – |

**DAX**

| Drop began | Fell to (low) | Wait: 1st trade | Wait: avg cost vs drop | On the drop: avg cost vs drop | Shares, on the drop vs Wait | 3 years on: Wait / on the drop |
| --- | --- | --- | --- | --- | --- | --- |
| 1990-09-20 (2nd leg next) | −33% (1991-01-15) | day 7, −1.2% | −2.4% | −1.1% | −1.3% | +35% / +34% |
| 1998-09-17 (2nd leg next) | −38% (1998-10-08) | day 4, +3.7% | −1.3% | −2.5% | +1.2% | +2% / +3% |
| 2001-09-10 (2nd leg next) | −40% (2001-09-21) | day 10, −13.6% | −1.7% | −3.5% | +1.9% | −16% / −14% |
| 2002-07-15 (2nd leg next) | −52% (2002-10-09) | day 10, −1.5% | −10.7% | −4.8% | −6.1% | +32% / +24% |
| 2003-01-15 (2nd leg next) | −46% (2003-03-12) | day 23, −11.2% | −15.2% | −15.8% | +0.7% | +111% / +113% |
| 2008-10-06 (2nd leg next) | −49% (2009-03-06) | day 5, −4.7% | −12.6% | −10.5% | −2.4% | +10% / +8% |
| 2011-08-10 (2nd leg next) | −33% (2011-09-12) | day 2, +8.2% | −1.7% | −1.0% | −0.7% | +67% / +65% |
| 2020-03-12 (2nd leg next) | −39% (2020-03-18) | day 6, −6.8% | +9.4% | +11.8% | −2.1% | +53% / +50% |

## What it says

1. **Waiting for +5% neither helps nor hurts.** Over 30 drops the two cost the same on average (+0.2%, median 0.0%), each cheaper in half of them. It holds at 20% and 30% drops and on each index (within about 1%).
2. **Why it washes out.** Wait only moves the whole schedule a few days (median 5). Its first trade, a fifth of the money, costs 2% more when the market bounces straight away. When the market keeps falling after the drop (KOSPI 1998, DAX 2002, QQQ autumn 2008), it buys lower, and those cases are the larger ones (up to 7.6% more shares).
3. **Waiting longer finds a lower bottom only rarely.** A bear market has many 5–15% rallies before its low, and a bounce rule buys into the first one. +10% or +15% pays more in most drops for a big saving in a few; on average the same again.
4. **Per drop the gap is small next to the market:** within ±8% of cost, where a drop's 3-year result runs from −69% to +132%.
5. **A 20-day pace doesn't help** (+0.7% dearer on average, worse 1 and 3 years on).
6. **A price ladder buys cheaper and ends with less.** Its trades cost 7.5% less, but 27% of the money is never invested when the market turns before −45%, and it is 4 to 6 points behind Wait 1 and 3 years on.
7. **The real loss is buying too early in a long bear market,** and neither rule changes it: QQQ's 2000 drop is −69% three years on under both. The rearm buys every leg of 2000–2002 (six cycles on QQQ).

## The spread: how many trades, how far apart

Ernest's second question: the trades are spread so the first signal isn't taken as the best price. Does the number of trades or their pace matter? The same 3,000 in 1 to 10 trades, 5 to 40 trading days apart, after either first trade; drops of 25%. Run `bear-entry-study.py --spread DIR 25` for the full tables (also at 20% and 30%).

**Measures:** the average cost against 5 trades every 10 days (today's), per drop; how far the average cost is above the lowest close of the year after the drop (the bottom no rule knows); the value 1 and 3 years on.

| Trades × every | Over | Cost vs 5 × 10: mean, wait / on the drop | Above the year's low: mean / worst (wait) | Value 1 year on, wait / on the drop | 3 years on |
| --- | --- | --- | --- | --- | --- |
| 1 (all at once) | 1 day | +2.0% / +2.8% (range −18% to +26%) | +43.5% / +185% | +13.2% / +10.3% | +32.9% / +30.5% |
| 3 × 10 | 20 days | +0.3% / +1.2% | +40.7% / +163% | +13.7% / +11.5% | +33.5% / +31.7% |
| 5 × 5 | 20 days | +0.5% / +1.2% | +41.0% / +160% | +13.4% / +11.6% | +33.3% / +31.8% |
| 3 × 20 | 40 days | +0.6% / 0.0% | +40.5% / +165% | +12.6% / +12.8% | +32.7% / +33.2% |
| **5 × 10** (today) | 40 days | – | +39.8% / +161% | +13.3% / +12.7% | +33.5% / +33.1% |
| 10 × 5 | 45 days | +0.1% / +0.3% | +39.6% / +160% | +12.9% / +12.4% | +33.2% / +32.7% |
| 8 × 10 | 70 days | +0.8% / +0.5% | +40.4% / +168% | +12.0% / +11.8% | +32.0% / +32.1% |
| 5 × 20 | 80 days | +1.2% / +0.6% | +40.7% / +170% | +11.2% / +11.6% | +31.0% / +31.8% |
| 10 × 10 | 90 days | +0.8% / +0.6% | +39.9% / +169% | +11.5% / +11.4% | +31.5% / +31.6% |
| 5 × 40 | 160 days | +2.9% / +2.5% (19 drops) | +39.5% / +143% | +4.9% / +5.4% (5 × 10: +9.2% / +9.0%) | +25.9% / +26.5% (5 × 10: +30.1% / +30.0%) |
| 10 × 20 | 180 days | +1.5% / +0.9% (17 drops) | +40.1% / +144% | +3.6% / +3.9% (5 × 10: +6.6% / +5.9%) | +21.4% / +21.7% (5 × 10: +23.0% / +22.3%) |

Every figure is on the drops a spread shares with 5 × 10 (same start, all trades bought by both). The longest spreads end some cycles later (rearm, data end), so they share only 19 and 17; their value columns give 5 × 10's figures on those same drops.

1. **About 40 days is best on average, by a small margin.** Against 5 × 10 (40 days), each of the other spans costs more on average in 29 of 30 comparisons (5 spans × both first trades × drops of 20, 25 and 30%). But the margin is 0.2% to 1.2% over 20 days and 0.6% to 2.8% over one trade, within the noise: per drop the gap's standard error is 0.7% to 2.4%, and a 20-day span is cheaper in about half the drops. A consistent lean, not a proven winner.
   The low came within 40 days of the drop in 13 of 30 drops, and 76 to 245 days after it in the other 17. No span catches both: a short one buys before the late lows, a long one into the recovery after the early lows. 40 days sits between.
2. **The number of trades hardly matters; the time span does.** Over about 40 days, 3 × 20, 5 × 10 and 10 × 5 cost the same within 0.6%.
3. **Spans of 70 days or more cost more** (+0.5% to +3%) and are behind 5 × 10 on the same drops in all 30 comparisons 1 year on (by 0.6 to 4.3 points), and by 0.1 to 4.2 points 3 years on. After a 25% drop the index was usually higher months later, and the money still waiting missed it. Cash earns nothing here; interest on it would close little of the gap.
4. **One trade shows what the spread is for.** Its average is about the same (+2.0%), but per drop it runs from 18% cheaper to 26% dearer than 5 × 10, and its worst is 185% above the year's low (QQQ 2000) against 161%. Spreading doesn't lower the average cost; it limits how much a bad first signal costs.
5. **The longest spreads lower the worst case** (143% above the low): they were still buying as QQQ fell for 2½ years after 2000. Every other drop pays for that.

## A new bounce before each later trade

Ernest's third question: when the market has fallen under the last trade, should the next trade wait for a new +5% bounce, so a further fall gets bought lower? The variant: trades come every 10 days as today, but a trade due while the close is under the last trade's close waits until the close is 5% above the lowest close since that trade. Compared with the same first trade without the rule (5 trades, drops of 25%):

| First trade | Average cost vs no new bounce: mean | median | standard error | cheaper in | dearer in | Value 1 year on (with / without) | 3 years on |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wait for +5% | +0.9% | +0.3% | 0.4% | 6 of 30 | 16 of 30 | +12.1% / +13.3% | +32.2% / +33.5% |
| Buy on the drop | +0.8% | +0.8% | 0.3% | 4 of 30 | 18 of 30 | +11.8% / +12.7% | +32.0% / +33.1% |

At 30% drops it is dearer again (+1.1% and +0.7%); at 20% it makes no difference (+0.2% and +0.1%). It held back 41 of 120 later trades; the 5 trades then took a median 45 days instead of 40, at most 83.

1. **It makes the trades dearer, not cheaper.** The only rule in this study that is worse by more than its noise (about twice its standard error at 25%).
2. **Why:** without the rule, a trade due in a falling market buys at the falling price. With it, the trade waits for the bounce and buys 5% above the new low, which is usually above where the pace would have bought. A further fall after that bounce is not avoided either. It is the first trade's bounce applied to every trade, and it loses a little each time it applies.

## Options

- **Keep the bounce.** Same results, no change.
- **Buy on the drop** (recommended): same results with one rule and one setting fewer (*Bounce off the low*), and the first signal comes on the day of the drop, which is easier to explain ("Down 25%: first trade"). An engine change, so high risk: the stock page's *Buy signal* check, the chart's bounce line and the backtest's figures change with it.

Later trades: no new bounce; buy on the pace, falling or not.

The spread: keep about 40 days, as today's 5 trades every 10 days. Shorter spans are a little worse on average; 70 days or more, clearly worse.

The drop: 25%, STL's default since #303 (it was 20%). The results above are the same at both.

## Limits

- **Few drops, and related:** 30 across three indices, many in the same years (2000–03, 2008, 2020), and second legs of the same bear market.
- **No fees and no dividends** (QQQ and KOSPI are price only); both affect the variants alike, except that more trades pay more fixed fees.
- **No interest on cash** waiting for its trade, which slightly favours short spreads.
- **Not the engine** (see *Method*): STL's backtest can confirm a change on SPY and these funds before it ships.

## Selling the Bear markets buys

An earlier study, on the runs of `research/index_tests.py`. They write to the shared `research/out/` and read the prices and list drafts in `research/data/` (see [research/README.md](../README.md)).

**Selling the Bear markets buys:** `python research/bear/bear_sell.py [--settings bear-indexes-6y] [--only SPY,^IXIC,^KS11,^GDAXI] [--sma 200] [--above 3]` takes each period's bear buys from `out/<settings>-runs/` (run `research/index_tests.py` first), makes them a sell candidate once the index closes back at the drop's peak, and compares two exits with holding to the period's end, by IRR and in money: sold at once, or at the first close below the SMA 200 + 3% (`out/bear-sell-6y[-<indexes>].md` and `.csv`).
