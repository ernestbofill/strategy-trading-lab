# Index trend with a Bear markets switch, on the Nasdaq

A study from 2026-12-07, after Ernest's idea: *Index trend* sells 3% under the SMA 200. In a crash, once the fall meets *Bear markets*' rules (25% under the recent high), buy back with Bear's rules, in 5 trades. When the bear market ends, go back to Index trend's rules.

**Answer: not as specified.** On the Nasdaq the switch helps in V-shaped crashes (1987, 1990, 2008, 2020, 2022) but buys too early in long bear markets (1973–74, 2000–02). Those falls cost more than the quick ones give. On QQQ since 2000 it earns less than Index trend alone (+6.1% against +8.0% a year), and its deepest fall is −77% against −40%. No variant tried fixes this; see *Variants*.

Files: [study.py](study.py) (the replay), [fetch.py](fetch.py) (downloads the prices), [results.md](results.md) (every table the script prints).

## The rules replayed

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

It is a study, not the engine: one fund, all in or all out, no monthly limit, no dividends on the indexes, no interest on cash (which flatters both hybrids and holding against Index trend, out of the market 28% of the time). Few episodes decide each figure: 7 to 13 switches per series. The S&P 500 isn't tested: its crashes are shallower, so a 25% switch would fire less often.

## If Ernest wants to take it further

The switch pays only when the bottom is near. What it lacks is a sign that the fall has ended, not a deeper threshold. Candidates to test next, each against Index trend on these same three series: Bear's 5 trades only once the SMA 50 turns up again; or Bear with half the cash, Trend's rules for the other half. Neither is worth building into the app before a study shows it beats Index trend on the Nasdaq and the S&P 500.

## Running it

```
mkdir data && python3 fetch.py data && python3 study.py data > results.md
```

`data/` is gitignored. Yahoo revises old prices now and then, so a later run may differ in the last decimal.
