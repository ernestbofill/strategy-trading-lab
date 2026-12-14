# Trend + Bear spec

It unifies the Trend and Bear strategies. The rules `trend_bear.py` tests. STL2 builds Trend only, without Bear: its spec
is [trend.spec.md](trend.spec.md).

## Parameters

Values are defaults.
Days are trading days, not calendar days.
Prices on close: a signal is read on a day's close and its trade is made at that close.

- `trend_sma_period`: 200 days The period of the SMA to use for trend detection
- `trend_buy_sma_pct`: 3% Percentage above the SMA at which to buy
- `trend_sell_sma_pct`: 3% Percentage below the SMA at which to sell
- `trend_sell_pct`: 100% Percentage of the investment to sell when the trend is down
- `trend_buy_pct`: 100% Percentage of the available cash to buy when the trend is up
- `trend_max_chase_pct`: 20% Maximum percentage above the SMA to chase a trend

- `crash_pct`: 25% The percentage drop below the `crash_sma_period` SMA to consider a crash
- `crash_sma_period`: 200 days The period of the SMA to use for crash detection
- `crash_sma`: the `crash_sma_period` SMA on the day the crash is detected. The ladder's steps are measured from it.
- `crash_ladder_pct`: 25%, 31.25%, 37.5%, 43.75%, 50% One step at each of these drops below `crash_sma`. The first is
  `crash_pct`, so it is bought on the crash day.
- `crash_ends`: `trend_buy_sma_pct` above the `trend_sma_period` SMA (it ends when the price is back to the buy zone of the trend strategy, at this point the trend rules take over). The SMA of that day, not of the crash's day: tested, the crash's SMA kept QQQ's 2000 bear until 2014 and gave up the sales of 2002 and 2008 (`research/trend-bear/trend-bear-conclusion.md`).

## Index

Nasdaq 100 (QQQ), SPY and German DAX
Prices from Yahoo Finance: QQQ's adjusted closes (dividends included), and before QQQ's first day (10 March 1999) the
Nasdaq-100 index scaled to it, so that 1999 has an SMA 200; the DAX (^GDAXI), a total-return index.

I will invest 20% spy, 25% dax, 40% qqq and 15% KOSPI. But the tests are run on each index separately.

Out of sample (9 markets never used to tune the rules: the UK, France, Sweden, European tech, China, Brazil, India,
Israel and Turkey), the protection holds on all of them; the return beats always in only where a long bear is in the
sample (China, Brazil) and otherwise costs 1.4 to 6.3 points a year (`research/trend-bear/trend-bear-conclusion.md`).

## Budget and deposits

In the index currency for simplicity (qqq dollars, dax euros).

Default budget for the tests:
- Initial budget: 3000, on the first trading day.
- Monthly deposits: 500, on the first trading day of each later month.

The trades are made based on the available cash at the time of the trade. A trend buy invests all the cash.

A bear step invests the cash divided by the steps left, so the 5th step invests all of it: with 1000 of cash, the
25% step is 1000/5 = 200; if a deposit has brought the cash to 1300 by the 31.25% step, it is 1300/4 = 325.

## Test settings

These are not rules of the strategy, only of the tests.

- Idle cash earns 3% a year, by calendar day.
- Costs a buy or sale: 0.15% on QQQ, 0 on the DAX. A second run uses the eToro ETFs' TER and spread (below).
- Tax: 20% of each calendar year's gains less losses on the sales plus the interest, losses carried 4 years, paid on the
  first trading day of July of the next year from outside money. At the end of a test the account is held, not sold:
  only the tax paid along the way counts.
- Compared with the same deposits always in the same index (each deposit bought that day, never sold).

## Strategy

Two states are possible: trend and bear market (or just bear). The trend state is the default state, and the bear state is entered when a crash is detected.

Trend then has 4 substates:
- downtrend when the price is below the SMA by `trend_sell_sma_pct`
- uptrend when the price is above the SMA by `trend_buy_sma_pct`
- stable or no-trade zone when the price is between the two above
- expensive zone when the price is above the SMA by `trend_max_chase_pct`

Trend rules: Buy when the price is above the `trend_sma_period` SMA by `trend_buy_sma_pct` up to `trend_max_chase_pct` and sell when it is below the SMA by `trend_sell_sma_pct`. The band in the middle is a no-trade zone, made to prevent whipsawing.

- A buy invests all the available cash. On every day in the uptrend zone the cash is bought, so a deposit that arrives then
  is bought the same day.
- In the no-trade, downtrend and expensive zones, deposits wait in cash.
- A sale sells everything.
- Each day in the trend state: first the sale (if in the downtrend zone), then the crash check, then the buy.

Bear market rules (a price ladder, since 2026-12-10; evenly spaced since 2026-12-12):

- A crash is detected, from the trend state only, when the price drops by `crash_pct` below the `crash_sma_period` SMA.
  By then the trend rules have already sold everything, so the bear starts in cash. `crash_sma` is fixed that day.
- One step is bought at the first close at or below each level of `crash_ladder_pct` under `crash_sma`: 25% (the crash
  day), 31.25%, 37.5%, 43.75% and 50%, evenly spaced. If a close passes several levels at once, each of their steps is bought that day, in order.
- There is no rebound to wait for and no days between steps. A level the price never reaches is not bought.
- The bear market ends when the price is back to the buy zone of the trend strategy (more than `trend_buy_sma_pct` above
  the SMA of that day), at which point the trend rules take over the same day: the cash is bought unless the price is in
  the expensive zone. Steps not reached are dropped. No sales in the bear state.

Tested (`research/trend-bear/trend-bear-conclusion.md`, *A price ladder instead of the legs*): over 14 markets the ladder with
deposits bought after its 5th step averages 7.5% against 7.4% waiting and 7.3% for the two legs it replaced, and 11.21%
on the plan's mix against 11.20%. It has a smaller largest fall on 7 of 14 markets (the DAX −30% against −39%) but a
deeper one on 5, QQQ among them (−66% against −64%), where the price kept falling after the 50% step.
Measuring the ladder from the 52-week high instead (25–50% or 35–60% below it) didn't help: the same return within
0.1 points on the plan's mix, with larger falls on 10 of 14 markets at 25–50%; bears end 26% to 70% below the crash
day's SMA, too wide for any fixed ladder.
The even steps (since 2026-12-12) replaced 25, 35, 40, 45 and 50%: 7.56% against 7.54% on the 14 markets, 11.29%
against 11.21% on the plan's mix and 9.32% against 9.21% after tax as one account, with falls 1 to 3 points deeper
on 6 of 14 markets (QQQ −67% against −66%, the DAX's worst year −11% against −9%). 4 even steps (25, 33.3, 41.7 and
50%) did about the same (11.37% on the plan's mix). 5 even steps to 55% (25, 32.5, 40, 47.5 and 55%) had the smallest
falls (smaller than 25–50% on 7 of 14 markets, larger on none; QQQ −64%) for 0.14 points less on the plan's mix.
With the even steps, letting deposits after the 5th step wait for the bear's end is the same on the plan's mix
(11.29%) and 0.11 points behind on the 14 markets, for QQQ's largest fall 3 points smaller (−64% against −67%).

The rules it replaced, kept for the record: the first leg bought 50% of the cash in 5 steps, 10 days apart, from the
first 5% rebound off the crash low; a close 20% below the crash day's close started a second leg, whose 5 steps, from a
new rebound, bought all the cash.

Tested before the ladder:
Tested: holding back half softens multi-leg bears for a small cost; a second leg at 20% gave QQQ more return and the
same smaller falls as 25%, while 15% lost most of the protection (`research/trend-bear/trend-bear-conclusion.md`).
A third leg (20% below the second leg's start, all the cash plus 1,000 of outside money) fired 3 times in 27 years on
5 indexes and changed the results by 0.1 points at most, so it isn't in the spec.
Tighter bars with a third leg (crash/second/third at 20/15/10 or 25/10/10) asked for up to 3,000 and made QQQ's
falls in 2000–02 worse (largest fall −68% to −72%), so the spec keeps 25/20 and two legs.
One leg (all the cash in 5 steps, deposits after them bought) with the crash at 25%, 30%, 35% or 40% is within 0.5
points of the spec on the plan's mix; only 25% is ahead (+0.1), and only 40% keeps QQQ's 2000–02 fall as small. Two
legs stay for that protection; one leg at 40% is the simpler option (`research/trend-bear/trend-bear-conclusion.md`).
A price ladder instead of the legs (one step each at 25, 35, 40, 45 and 50% below the crash day's SMA 200, the
cash divided by the steps left, deposits after them waiting) matches the spec: +0.1 points on 14 markets, −0.05 on the
plan's mix, a smaller largest fall on 8 of 14, and −0.4 points on QQQ.
A tighter ladder (25, 30, 35, 40 and 45%) is within 0.1 points on the plan's mix but has larger falls than the
25–50 ladder on 9 of 14 markets.
Buying the deposits after the ladder's 5th step adds about 0.1 points on the 14 markets and makes QQQ's largest
fall 2 to 4 points deeper.

### Steps

- A deposit while steps remain is not invested immediately, but is added to the available cash for the remaining steps to invest.
- After the 5th step (the 50% level), each deposit is bought the day it arrives, until the bear market ends.
- Each new bear market has its 5 steps again, measured from its own `crash_sma`.

### Start conditions

Define how the initial budget is invested. The state on the first day comes from applying the rules to the prices before it (with no money). If the budget is invested in the trend state, it will be invested according to the trend rules. But if the budget is invested in the bear market state, there are different possibilities.

- In the bear state, the ladder starts again for the new budget: on the first day it buys a step for each level the
  price is already at or below (each the cash divided by the steps left), and the other levels as the price reaches them.

## Etoro
tickers: 
- EQQS.L for nasdaq
- CSPX.L for S&P 500
- CG1.PA for DAX
- FLXK.L for KOSPI

USD cash gives 3% on etoro so I'll use USD tickers except for the DAX, which is in euros.

| Index / Region | Ticker (Exchange) | Trading Currency | Annual TER | eToro spread (bid–ask) |
| :--- | :--- | :--- | :--- | :--- |
| **Nasdaq-100** | **EQQS.L** (LSE) | **USD** | **0.20%** | xxx |
| **S&P 500** *(Physical)* | **CSPX.L** (LSE) | **USD** | **0.07%** | 0.01% – 0.02% |
| **S&P 500** *(Swap)* | **SP5C.L** (LSE) / **SP5C.PA** (Paris) | **USD** / **EUR** | **0.05%** | 0.06% / 0.41% |
| **DAX 40** | **CG1.PA** (Euronext Paris) | **EUR** | **0.10%** | 0.02% |
| **KOSPI / Korea** | **FLXK.L** (LSE) / **FLXK.DE** (Xetra) | **USD** / **EUR** | **0.09%** | 0.13% / 0.12% |

Spreads from eToro's quotes on 8 December 2026 at midday, two quotes 5 minutes apart. They widen at the open, the close
and in a crash. The tests charge more on each trade, as a margin: 0.08% on CNDX.L, 0.06% on CSPX.L, 0.12% on CG1.PA and
0.15% on FLXK.L. FLXK.DE trades in whole units only.
