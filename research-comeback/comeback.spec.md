# Comeback spec (v2 — deep crash turnarounds)

Buys large-cap Nasdaq stocks after a deep market-wide sell-off once they turn up on rising volume. No fixed budget: each signal is funded from outside money when it fires.

Status: draft buy rules settled (2026-12-12); sell rules open (next to test, likely capped around 2 years).

## Parameters

Values are defaults.
Days are trading days.
A signal is read on a day's adjusted close and its trade is made at the next trading day's adjusted open.

- `reference_index`: `QQQ` The index used for the market-crash gate (`SPY` in out-of-sample tests on non-Nasdaq stocks)
- `index_drawdown_pct`: `15%` How far below its 52-week high the reference index must have been to allow buys
- `index_window_days`: `90` days How long after an index `index_drawdown_pct` close the market-crash gate stays open
- `drawdown_pct`: `60%` How far below its 52-week high (252 days) the stock's close must be to count as beaten down *(tighter option: `65%` to cut buys from ~3.5/yr to ~2.6/yr)*
- `below_sma200`: `yes` A beaten-down close must also be below the stock's SMA 200
- `candidate_days`: `90` days How long a stock stays a candidate after its last beaten-down close
- `low_days`: `90` days The period of the recent low the turn is measured from
- `above_low_pct`: `10%` The buy line: this far above the `low_days` low
- `max_chase_pct`: `12%` How far above the buy line a turn can still be bought (the buy window is 10% to 22% above the low)
- `volume_ratio`: `1.2` The 5-day average volume over the 50-day average, at least
- `repeat_cooldown_days`: `252` days (1 year) At most 1 buy per stock per crash; a stock can signal again only in a later crash
- `per_trade`: `200` The amount of each trade (results scale linearly with any fixed per-signal amount)

## Stocks

**Candidate pool:** the complete **Nasdaq-100 (`QQQ`)** (~100 large-cap US tech and growth stocks, no personal stock-picking bias).

Because historical Nasdaq-100 constituent dates are not in the repo yet, tests use **all eligible S&P 500 members listed on the Nasdaq** (`62–151` stocks, refreshed each 1 January from `research/data/draft-6y-refresh12m.json`), matching `research/leaders.spec.md`.

Why the complete pool instead of a 20-stock list:
- **Captures the crash winners:** In 2022–23, the −60% rule caught NVDA (+881% 2y), META (+445%), NFLX (+225%), TSLA (+247%), and AMD (+90%) alongside losers (PENN, PYPL, MTCH, MRNA, ILMN). On a 20-stock subset, missing those leaders hurts badly; watching the complete pool guarantees catching them.
- **Enough signals at −60% / −65%:** On 20 stocks, −60% fires only ~0.7 buys/yr (~15 in 20 years). On the complete Nasdaq pool it fires **71 buys in 20 years (~3.5/yr)** at −60% and **53 (~2.6/yr)** at −65%—selective, yet diversified across each crash.
- **Out of sample:** On the complete non-Nasdaq S&P 500 pool (`228–355` stocks, vs. `SPY`), −60% earns **+13.6 pts/yr** over 3 years (87% winning trades, 67% beat SPY) and −65% earns **+18.3 pts/yr** (85% winning, 66% beat SPY). On Eurozone blue chips (`79–83` stocks, vs. `^GDAXI` TR), −60% earns **+6.5 pts/yr** over 3 years. In the 2000–06 dot-com bust and recovery (Nasdaq S&P 500), −60% earns **+23.2 pts/yr** over 3 years vs. `QQQ`.

## Budget

None. Each signal asks for `per_trade` from outside money; idle cash is not counted. Separate from `Trend + Bear` so the trend account is never compromised.

Signal pace on the complete Nasdaq pool (2007–26):
- **−60%:** **71 buys in 20 years** (~3.5/yr). Zero buys in 10 of 20 years; fires almost exclusively in crashes: 2008–09 (34), 2011 (3), 2020 (11), 2022–23 (18), 2025 (2).
- **−65%:** **53 buys in 20 years** (~2.6/yr). Peak crash year (2008) drops from 25 buys to 17; 2020 (7), 2022–23 (14), 2025 (2).

## Test settings

These are not rules of the strategy, only of the tests.

- Four views, matching `research/leaders.spec.md` plus fixed holding horizons:
  - Fixed holding horizons: **1, 2, and 3 years** after each buy on the continuous 20-year run (2007–26, pool refreshed each 1 January).
  - Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26 to 4 December 2026).
  - Five 6-year periods with 2-year overlap (2005–10, 2009–14, 2013–18, 2017–22, 2021–26).
  - One continuous 20-year run (2007–26, pool refreshed each 1 January), held to end.
- Costs: 0.1% fee and 0.1% spread (0.2% total) on each buy. No tax in buy-rule tests.
- Prices: Yahoo's closes and opens adjusted for splits and dividends, in dollars.
- Compared with: `QQQ` (`SPY` out of sample) bought with the exact same amount on the exact same trade days (*same days*), held for the exact same horizon.

## Strategy

### 1. Market-crash gate

The reference index (`QQQ`) must have closed at least `index_drawdown_pct` (**15%**) below its 52-week high at least once in the last `index_window_days` (**90**) trading days (including the signal day).

This blocks lone failing businesses during bull markets (idiosyncratic −60% drops in bull markets are value traps) while keeping the gate open through the initial rebound off a market low.

### 2. Beaten down

A close at least `drawdown_pct` (**60%**, or **65%** for tighter filtering) below the stock's 52-week high, and below its SMA 200, makes the stock a candidate for the next `candidate_days` (**90**) trading days. Each new beaten-down close restarts that count.

### 3. The turn (buy signal)

When the market-crash gate is open, a candidate gives a buy signal on a close that:

- is between the buy line (`above_low_pct` = **10%** above the `low_days` = **90**-day low) and `max_chase_pct` (**12%**) above the buy line (10% to 22% above the low);
- is above the previous close (an up day);
- comes with a 5-day average volume at least `volume_ratio` (**1.2**) times the 50-day average. A close that pulls back into the window from above the chase limit needs no volume test, only the up day.

The signal is bought at the next trading day's open, `per_trade`, as one trade.

### 4. One buy per crash

After a buy, no new signal on that stock for `repeat_cooldown_days` (**252** trading days / 1 year). Capping at **1 buy per stock per crash** bounds single-stock bankruptcy exposure; adding a 2nd buy on a stock already down 60%+ adds concentration risk without improving the signal.

### Tested and dropped

All in `research-comeback/out/`:
- **v1 spec (`−30%`, cap 4, no index gate):** 977 buys over 20 years on the complete Nasdaq pool; trails `QQQ` on 3-year forward holds (\$1,685 vs. \$1,748 per \$1,000, −1.5 pts/yr, only 34% of trades beat QQQ). Leg 1 at −30% has negative edge in both US universes.
- **2-beatdown state machines (`Def A`: skip leg 1; `Def B`: 2 × −30% drops in the same bear below SMA 200):** On the complete Nasdaq pool, `Def B` (1 buy + QQQ −15%) earns **+6.6 pts/yr** over 3 years (\$2,108 vs. \$1,797) and **+3.0 pts/yr** on a 20-year hold—beaten at every horizon (1y, 2y, 3y, 6y, 20y) and in every out-of-sample universe by the simpler single **−60%** or **−65%** drop, with no extra state machine.
- **Single `−50%` (1 buy):** Too shallow for a single-buy rule (+0.6 pts/yr over 3 years on Nasdaq; needs a 2nd −50% buy to catch up).
- **Single `−70%` (1 buy):** Strongest 1y–2y pops (+44 pts / +24.6 pts/yr) and 20y IRR (+7.0 pts/yr), but only 40 buys in 20 years (and drops in Year 3); kept as a reference ceiling, while −60% / −65% keep broader crash diversification.
- **Standalone fixed cash budget:** Sitting in 3% cash through 10+ calm bull years loses to buy-and-hold; outside funding per signal (or parking idle money in the index) is required.

### Sells (open)

Put aside while locking in the buy rules. Fixed-horizon checks (`research-comeback/out/qqq-pool-test.md`, `one-buy-test.md`) show a clear pattern across Nasdaq, non-Nasdaq S&P 500, and Europe:

- **Nearly all excess return happens in Years 1 and 2.** On −60% (Nasdaq), every \$1,000 grows to **\$1,698** at Year 1 (QQQ \$1,393), **\$2,277** at Year 2 (QQQ \$1,701), and **\$2,367** at Year 3 (QQQ \$1,873). From Year 2 to Year 3 the stock gains only +4.0% while QQQ gains +10.1%.
- On −65%, −70%, non-Nasdaq S&P 500, and Europe, Year 3 is flat to negative while the index keeps rising.

**Hypothesis for next study:** exit no later than **2 years** after the buy (testing fixed time exits at 12, 18, 24 months, trailing stops, `Close < SMA 200` after recovery, and `RS` decay, plus whether rotating proceeds into `QQQ` beats holding forever after costs and tax).

## Results so far

Complete Nasdaq S&P 500 pool (`62–151` stocks), outside-funded per signal, no tax, compared against `QQQ` bought on the exact same days (`research-comeback/out/qqq-pool-test.md`):

### Fixed holding horizons (continuous 20-year run, 2007–26)

| Rule | 20y buys | After 1 year (\$1k vs. QQQ) | After 2 years (\$1k vs. QQQ) | After 3 years (\$1k vs. QQQ) | 3y Win / Beat QQQ | 3y break-even zero rate $p^*$ |
|---|---:|---|---|---|---|---:|
| **Default: −60% + QQQ −15% (1 buy)** | **71 (3.5/yr)** | **\$1,698 vs. \$1,393 (+30.6 pts)** | **\$2,277 vs. \$1,701 (+20.5 pts/yr)** | **\$2,367 vs. \$1,873 (+10.0 pts/yr)** | **77% / 51%** | **21%** |
| Tighter: −65% + QQQ −15% (1 buy) | 53 (2.6/yr) | \$1,738 vs. \$1,384 (+35.4 pts) | \$2,361 vs. \$1,714 (+22.7 pts/yr) | \$2,476 vs. \$1,898 (+11.5 pts/yr) | 78% / 51% | 23% |

### Leaders-spec windows (held to window end, IRR vs. QQQ same days)

| Rule | Five 4y periods (2007–26) | Five 6y periods (2005–26) | Continuous 20y (2007–26) |
|---|---|---|---|
| **Default: −60% + QQQ −15% (1 buy)** | 33.0% vs. 21.2% (**+11.8**, 4/5) | 30.0% vs. 21.2% (**+8.8**, 5/5) | 24.1% vs. 19.3% (**+4.7**) |
| Tighter: −65% + QQQ −15% (1 buy) | 25.0% vs. 22.1% (+2.9, 3/4) | 31.9% vs. 22.1% (**+9.8**, 4/4) | 24.5% vs. 19.3% (**+5.1**) |

### Complementarity with `Leaders`

On the same 2007–26 Nasdaq pool, `Leaders` (`research/leaders.spec.md`, 84 buys) and `Comeback −60%` (71 buys) fire in opposite regimes: `Leaders` buys bull-market pullbacks (0 buys in 2008; 11 in 2010; 12 in 2021; 26 in 2025–26), while `Comeback −60%` buys crash turnarounds (34 in 2008–09; 11 in 2020; 18 in 2022–23; 0 in 10 bull years).

### Survivorship note

`draft-6y-refresh12m.json` uses point-in-time S&P 500 membership, but Yahoo lacks price histories for delisted bankruptcies (e.g., Enron, Lehman, WaMu, BBBY, SVB, First Republic). Stocks down 60%–65% carry higher distress risk than −30% drops; however, **21%–23%** of bought Nasdaq stocks (and **28%–35%** outside Nasdaq) would have to go completely to \$0 to erase the 3-year edge over the index.

## Still to test

1. **Exit rules (next):** Fixed time exits (12, 18, 24 months), trailing stops, `Close < SMA 200` after recovery, and milestone/target exits—comparing pre-tax and after 20% Spanish tax, and rotating proceeds into `QQQ` vs. holding forever.
2. **Historical Nasdaq-100 membership:** Verify against true historical `QQQ` constituents (including delisted names) once available.
3. **Combined `Leaders` + `Comeback` calendar:** Measure combined yearly cash demand and return when both run on the same `QQQ` pool.
