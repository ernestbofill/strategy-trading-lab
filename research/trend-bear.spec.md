# Trend + Bear spec

It unifies the Trend and Bear strategies.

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
- `crash_rebound_pct`: 5% The percentage increase from the `crash_low` to consider a rebound
- `crash_rebound_steps`: 5 How many steps to buy after a rebound is detected
- `crash_step_every_days`: 10 days between steps (total spread of 40 days for 5 steps)
- `crash_ends`: `trend_buy_sma_pct` above the `trend_sma_period` SMA (it ends when the price is back to the buy zone of the trend strategy, at this point the trend rules take over). The SMA of that day, not of the crash's day: tested, the crash's SMA kept QQQ's 2000 bear until 2014 and gave up the sales of 2002 and 2008 (`research/trend-bear-conclusion.md`).
- `crash_low`: the lowest close of the current crash substate (since the crash started, or since the price fell back below the previous `crash_low`).
- `crash_point`: the close on the day the crash is detected.
- `crash_leg1_cash_pct`: 50% Share of the cash the first leg's steps invest, measured at its first step.
- `crash_leg2_drop_pct`: 20% The drop below the `crash_point` that starts a second leg, which invests all the cash.

## Index

Nasdaq 100 (QQQ), SPY and German DAX
Prices from Yahoo Finance: QQQ's adjusted closes (dividends included), and before QQQ's first day (10 March 1999) the
Nasdaq-100 index scaled to it, so that 1999 has an SMA 200; the DAX (^GDAXI), a total-return index.

I will invest 20% spy, 25% dax, 40% qqq and 15% KOSPI. But the tests are run on each index separately.

Out of sample (9 markets never used to tune the rules: the UK, France, Sweden, European tech, China, Brazil, India,
Israel and Turkey), the protection holds on all of them; the return beats always in only where a long bear is in the
sample (China, Brazil) and otherwise costs 1.4 to 6.3 points a year (`research/trend-bear-conclusion.md`).

## Budget and deposits

In the index currency for simplicity (qqq dollars, dax euros).

Default budget for the tests:
- Initial budget: 3000, on the first trading day.
- Monthly deposits: 500, on the first trading day of each later month.

The trades are made based on the available cash at the time of the trade. A trend buy invests all the cash.

A first-leg step invests the leg's budget left divided by the steps left: with 2000 of cash at the first step, the leg's
budget is 50% = 1000, and each of the 5 steps buys 200. A second-leg step invests the cash divided by the steps left, so
its last step invests all of it: with 1000 of cash, the first step is 1000/5 = 200; if a deposit has brought the cash to
1300 by the second step, it is 1300/4 = 325.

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

Bear has 2 substates:
- crash when the price drops by `crash_pct` below the `crash_sma_period` SMA
- rebound when the price rebounds by `crash_rebound_pct` from the `crash_low`. The rebound can break back into a crash if the price falls below the `crash_low`, which then becomes the new low; a new rebound is again `crash_rebound_pct` above it.

The substates only describe the price. The steps follow their own schedule: once the first step is bought, the rest follow every `crash_step_every_days` days whatever the substate. Going back into a crash doesn't stop or delay them, and a new rebound doesn't buy an extra step or restart the count.

Bear market rules: A crash is detected, from the trend state only, when the price drops by `crash_pct` below the `crash_sma_period` SMA. By then the trend rules have already sold everything, so the bear starts in cash. At the first rebound, the first step is bought; the remaining steps follow every `crash_step_every_days` days, whatever the price and the substate, until all steps are invested or the bear market ends. The bear market ends when the price is back to the buy zone of the trend strategy (more than `trend_buy_sma_pct` above the SMA), at which point the trend rules take over the same day: the cash is bought unless the price is in the expensive zone. No sales in the bear state.

### Two legs

A bear plans for up to 2 crash legs, since a bear often falls again after a first rebound (2000–02, 2008).

- **First leg**: its steps invest `crash_leg1_cash_pct` of the cash held at its first step. The rest of the cash, and the
  deposits during the bear, wait for a second leg.
- **Second leg**: it starts when the close is `crash_leg2_drop_pct` below the `crash_point`. The first leg's steps not yet
  bought are dropped, and the bear goes back to the crash substate, with this close as the new `crash_low`. At the next
  rebound a fresh `crash_rebound_steps` steps start and invest all the cash. There is no third leg.
- **No second leg**: the cash left waits until the bear market ends, when the trend rules buy it.

Tested: holding back half softens multi-leg bears for a small cost; a second leg at 20% gave QQQ more return and the
same smaller falls as 25%, while 15% lost most of the protection (`research/trend-bear-conclusion.md`).
A third leg (20% below the second leg's start, all the cash plus 1,000 of outside money) fired 3 times in 27 years on
5 indexes and changed the results by 0.1 points at most, so it isn't in the spec.
Tighter bars with a third leg (crash/second/third at 20/15/10 or 25/10/10) asked for up to 3,000 and made QQQ's
falls in 2000–02 worse (largest fall −68% to −72%), so the spec keeps 25/20 and two legs.
One leg (all the cash in 5 steps, deposits after them bought) with the crash at 25%, 30%, 35% or 40% is within 0.5
points of the spec on the plan's mix; only 25% is ahead (+0.1), and only 40% keeps QQQ's 2000–02 fall as small. Two
legs stay for that protection; one leg at 40% is the simpler option (`research/trend-bear-conclusion.md`).
A price ladder instead of the legs (one step each at 25, 35, 40, 45 and 50% below the crash day's SMA 200, the
cash divided by the steps left, deposits after them waiting) matches the spec: +0.1 points on 14 markets, −0.05 on the
plan's mix, a smaller largest fall on 8 of 14, and −0.4 points on QQQ.
A tighter ladder (25, 30, 35, 40 and 45%) is within 0.1 points on the plan's mix but has larger falls than the
25–50 ladder on 9 of 14 markets.
Buying the deposits after the ladder's 5th step adds about 0.1 points on the 14 markets and makes QQQ's largest
fall 2 to 4 points deeper.

### Steps

- A deposit while steps remain is not invested immediately, but is added to the available cash for the remaining steps to invest.
- After the second leg's last step, each deposit is bought the day it arrives, until the bear market ends. After the first
  leg's last step, deposits wait for a second leg.
- Tested: buying the deposits after either leg's steps, or waiting after both, changes the IRR by 0.1 points or
  less, except −0.3 on the Nikkei for buying after leg 1 (`research/trend-bear-conclusion.md`).
- Each new bear market has `crash_rebound_steps` steps again, for its first leg.

### Start conditions

Define how the initial budget is invested. The state on the first day comes from applying the rules to the prices before it (with no money). If the budget is invested in the trend state, it will be invested according to the trend rules. But if the budget is invested in the bear market state, there are different possibilities.

- In a crash state, including a rebound that has broken back into a crash: wait for the rebound and then invest in steps according to the bear market rules.
- In a rebound state: invest the first step immediately and then the remaining steps every `crash_step_every_days` days until all steps are invested or the bear market ends. The steps start again from `crash_rebound_steps`, as the budget is new.
- The leg is the one the rules reached on the prices before the first day: in a first leg, its steps invest
  `crash_leg1_cash_pct` of the budget; in a second leg, all of it.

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
