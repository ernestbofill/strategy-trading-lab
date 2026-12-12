# Comeback spec (v1 — obsolete)

> **Obsolete (2026-12-12):** Replaced by **Comeback v2** in [`research-comeback/comeback.spec.md`](../research-comeback/comeback.spec.md). Kept here as the v1 research archive (`research/comeback-conclusion.md`).

Buys a stock that was beaten down when it turns up on heavier volume, and buys it again after each new beatdown. A watch
list with no budget: every signal is funded, or not, by hand.

## Parameters

Values are defaults.
Days are trading days, except the cooldown (calendar days).
A signal is read on a day's close and its trade is made at the next day's open.

- `drawdown_pct`: 30% How far below its 52-week high (252 days) the close must be to count as beaten down
- `below_sma200`: yes A beaten-down close must also be below the SMA 200
- `candidate_days`: 90 days How long a stock stays a candidate after its last beaten-down close
- `low_days`: 90 days The period of the recent low the turn is measured from
- `above_low_pct`: 10% The buy line: this far above the `low_days` low
- `max_chase_pct`: 12% How far above the buy line a turn can still be bought (the buy window is 10% to 22% above the low)
- `volume_ratio`: 1.2 The 5-day average volume over the 50-day average, at least
- `cooldown_days`: 10 days After a trade, no new signal on that stock for this long
- `per_trade`: 200 The amount of each trade
- `comebacks_a_stock`: 4 At most this many comeback trades on one stock while watched

## Stocks

A watch list of 20 stocks. The tests draw it from the S&P 500 members listed on the Nasdaq at each period's start, at
random or 10% better than random (see the conclusion).
Out of sample, on random lists of S&P 500 members not on the Nasdaq, the edge over the same stocks bought at the
start holds (+5.5 points a year with repeats, against +8.8 on the Nasdaq).

## Budget

None. Each signal asks for `per_trade`; the tests fund every one. Nothing is ever sold.

## Test settings

These are not rules of the strategy, only of the tests.

- 4-year periods from 2007: 2007–10, 2011–14, 2015–18, 2019–22, 2023–26 (to the last price, December 2026).
- 5 lists of 20 stocks a period.
- Costs: 0.1% fee and 0.1% spread on each buy.
- Prices: Yahoo's closes adjusted for splits and dividends, in dollars.
- IRR: money-weighted on the money put in, a year; the money waiting for a signal is left out.
- Compared with:
  - each stock on the list bought with `per_trade` at the period's first close and held;
  - QQQ bought with the same 20 × `per_trade` at the first close and held;
  - QQQ bought with each comeback trade's money on its day (*same days*).

## Strategy

A stock has two states: watching and bought. Every stock starts watching.

### Beaten down

- **Watching:** a close at least `drawdown_pct` below its 52-week high, and below the SMA 200, makes the stock a candidate
  for `candidate_days`. Each new beaten-down close restarts that count.
- **After a trade:** the comeback ends with its trade. The beatdown is then measured from the highest close since the
  trade, not the 52-week high: a close at least `drawdown_pct` below that high, and below the SMA 200, makes the stock a
  candidate again.

### The turn

A candidate gives a buy signal on a close that:

- is between the buy line (`above_low_pct` above the `low_days` low) and `max_chase_pct` above the buy line;
- is above the last close (an up day);
- comes with a 5-day average volume at least `volume_ratio` times the 50-day one. A close that is back in the window from
  above it (a pullback after the turn ran) needs no volume, only the up day.

The signal is bought at the next open, `per_trade`, as one trade.

### Repeats

- Each comeback is one trade. There are no later steps.
- After a trade the stock stays watched, for a new beatdown from the highest close since that trade and a new turn.
- `cooldown_days` after a trade, no new signal.
- After `comebacks_a_stock` trades the stock is only held: a stock that keeps falling stops buying.

Tested: repeats add 5 to 7 points of IRR a year over one comeback a stock; a cap of 4 keeps most of it while a falling stock
takes 800 at most, and a cap of 3 costs more (`research/comeback-conclusion.md`).
