# Trend + Bear spec

It unifies the Trend and Bear strategies.

## Parameters

Values are defaults.
Days are trading days, not calendar days.
Prices on close.

- `trend_sma_period`: 200 days The period of the SMA to use for trend detection
- `trend_buy_sma_pct`: 3% Percentage above the SMA at which to buy
- `trend_sell_sma_pct`: 3% Percentage below the SMA at which to sell
- `trend_sell_pct`: 100% Percentage of the investment to sell when the trend is down
- `trend_buy_pct`: 100% Percentage of the investment to buy when the trend is up
- `trend_max_chase_pct`: 20% Maximum percentage above the SMA to chase a trend

- `crash_pct`: 25% The percentage drop from the last high to consider a crash
- `crash_sma_period`: 200 days The period of the SMA to use for crash detection
- `crash_rebound_pct`: 5% The percentage increase from the last low to consider a rebound
- `crash_rebound_steps`: 5 How many steps to buy after a rebound is detected
- `crash_step_every_days`: 10 days between steps (total spread of 40 days for 5 steps)
- `crash_ends`: `trend_buy_sma_pct` of the `trend_sma_period` (it ends when the price is back to the buy zone of the trend strategy, at this point the trend rules take over)
- `crash_low`: the lowest price after the crash started.

Variation to test: crash below the recent high of 126 days instead of the SMA.

## Index

Nasdaq 100 (QQQ) and German DAX
Prices from Yahoo Finance

## Budget and deposits

In the index currency for simplicity (qqq dollars, dax euros).

Default budget for the tests:
- Initial budget: 3000
- Monthly deposits: 500

The trades are made based on the available cash, for example 1 trade of 5 when the cash is 1000 will be 1000/5, but if by the next trade the cash has increased to 2000 because of a deposit, the trade will be 2000/5. The trades are always based on the available cash at the time of the trade.

## Strategy

Two states are possible: trend and bear market (or just bear). The trend state is the default state, and the bear state is entered when a crash is detected.

Trend then has 4 substates:
- downtrend when the price is below the SMA by `trend_sell_sma_pct`
- uptrend when the price is above the SMA by `trend_buy_sma_pct`
- stable or no-trade zone when the price is between the two above
- expensive zone when the price is above the SMA by `trend_max_chase_pct`

Trend rules: Buy when the price is above the `trend_sma_period` SMA by `trend_buy_sma_pct` up to `trend_max_chase_pct` and sell when it is below the SMA by `trend_sell_sma_pct`. The band in the middle is a no-trade zone, made to prevent whipsawing.

Bear has 2 substates:
- crash when the price drops by `crash_pct` from the `crash_sma_period` SMA
- rebound when the price rebounds by `crash_rebound_pct` from the `crash_low`. The rebound can break back into a crash if the price falls to a lower `crash_low`.

Bear market rules: A crash is detected when the price drops by `crash_pct` from the crash `crash_sma_period` SMA. The budget is then divided into `crash_rebound_steps` and invested in equal steps when the price rebounds by `crash_rebound_pct` from the `crash_low`. After the first rebound step, the remaining steps are invested every `crash_step_every_days` days until all steps are invested or the bear market ends. The bear market ends when the price is back to the buy zone of the trend strategy, at which point the trend rules take over.

### Steps

A deposit during a rebound is not invested immediately, but is added to the available cash for the remaining steps to invest.

### Start conditions

Define how the initial budget is invested. If the budget is invested in the trend state, it will be invested according to the trend rules. But if the budget is invested in the bear market state, there are diffrent possibilities.

- In a crash state: wait for the rebound and then invest in steps according to the bear market rules.
- In a rebound state: invest the first step immediately and then the remaining steps every `crash_step_every_days` days until all steps are invested or the bear market ends.
