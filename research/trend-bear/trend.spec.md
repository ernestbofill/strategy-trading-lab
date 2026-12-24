# Trend spec

From [trend-bear.spec.md](trend-bear.spec.md), with Bear's rules taken out: STL2 builds Trend only (Ernest, 2026-12-13).
STL2 (https://github.com/ernestbofill/stl2) keeps a copy in `docs/trend.spec.md`; change this file first and refresh
that copy. The rules STL2 adds on top of the research:

- **No Bear.** No crash check and no bear state: Trend's rules alone, as the research's *Trend only* runs. Why: with
  STL2's shared cash, a fixed step buys a small share of the money Trend has sold (2,000 of 34,600 on SPY in October
  2008, 500 of 135,000 in March 2020), so it added little (*STL2's funds, tested* below). Bear's rules and their tests
  stay in `trend-bear.spec.md`.
- **Shared cash** (STL2's `docs/stl2-plan.md`, sections 3 and 5): a trend buy invests the fund's free money (its weight ×
  Trend's capital, less its holding), not cash of its own.
- **One parameter for the trade size, `trend_pct`,** per fund, in place of the research's `trend_sell_pct` and
  `trend_buy_pct` (both 100% in every test). The fund's target is its weight × Trend's capital; its always-in part is
  (100% − `trend_pct`) of the target.
  - In the uptrend zone the fund buys up to its whole target.
  - In the no-trade, expensive and downtrend zones it buys up to its always-in part only.
  - On the close it enters the downtrend zone, it sells down to its always-in part. Once per downtrend: it doesn't
    sell again each day as prices and deposits move the target.
  - At 40%, a downtrend sells the fund down to 60% of its target and the uptrend buys it back to 100%: 60% is always in.
  - At 100% it is the research's *Trend only*; at 0% its *Always in* (a held fund: bought with every deposit, never
    sold). Values in between weren't tested.
- **The funds:** QQQ 15% and gold 10% at `trend_pct` 0% (held); SPY 45% and the DAX 30% at 100% (Ernest, 2026-12-24;
  QQQ was 25% with no gold).
- **Gold is crash protection,** paid from QQQ's share because Leaders also buys the Nasdaq. Tested in the full plan on
  market-data (STL2's `research/trend/held.md`), new / grown account: 6 / 9 points less lost in 2007–09 and 2 / 2 in
  2020, for 0.5 / 0.6 points a year less in the 10-year accounts started from 2010. It only protects while it is never
  sold to pay for stocks. On Trend alone: +2% in 2007–09 against −8%.
- **The KOSPI is dropped:** Trend alone
  trailed holding it by 0.9 points a year over 5-year periods and still fell 41%.
- **QQQ tested better always in** (`out/trend-bear-tests.md`, section 1): 13.3% a year against 12.2% for
  Trend only over the 5-year periods, and 14.1% against 10.1% after tax as one account from 1999. Trend only halves its
  largest fall (−44% against −83%), but costs it more than on any other fund in the plan.

The research's results in this file and in `trend-bear-conclusion.md` are per index, with cash of its own. Its *Trend
only* and *Always in* runs are the reference for the golden-figure tests.

### STL2's funds, tested

Before gold: QQQ at 25%. STL2's golden figures use these weights too.

Run on 2026-12-13 with `trend_bear.py` (Trend only and Always in, at commit 614a76f; the script that adds the funds'
accounts together isn't in the repo yet) and the eToro costs of `trend-bear-conclusion.md` (*With the costs of eToro's ETFs*): each fund its own account with its weight of 3,000
to start and 500 a month, the accounts added day by day, each in its index's currency. Tax per fund; deposits split by
the weights, not steered to the furthest-below fund as in the app. One account from 1999 (170,500 put in) and 9 periods
of 5 years from 1999.

| Mix | 5-year periods: IRR (after tax) | One account: IRR | After tax | Profit after tax | Worst year | Largest fall |
|---|---|---|---|---|---|---|
| **QQQ 25% held, SPY 45%, DAX 30% on Trend** | **10.7% (10.4%)** | **10.6%** | **9.7%** | **743k** | **−21% (2022)** | **−35%** |
| The same weights, all always in | 10.1% (10.1%) | 11.1% | 11.1% | 896k | −39% (2008) | −65% |
| The same weights, all on Trend | 10.4% (9.9%) | 9.6% | 8.2% | 541k | −12% (2022) | −21% |
| QQQ 20% held; SPY 40%, DAX 25%, KOSPI 15% on Trend | 10.3% (10.0%) | 10.2% | 9.3% | 675k | −19% (2022) | −30% |
| The same, with Bear's research sizing | 11.4% (11.0%) | 10.8% | 9.8% | 778k | −18% (2022) | −30% |
| The same, with Bear's steps of 500 | 10.8% (10.4%) | 10.2% | 9.3% | 683k | −19% (2022) | −29% |
| The same, with Bear's steps of 1,000 | 11.2% (10.8%) | 10.3% | 9.4% | 691k | −19% (2022) | −30% |

- **STL2's mix keeps 83% of always in's profit after tax over 27 years for about half the largest fall** (−35% against
  −65%) and its worst year (−21% against −39%). From 2007 (no 2000–02 bear): 11.1% after tax against 13.3%, with
  falls of −23% against −54%.
- **The QQQ weight is the main choice:** each 10 points more held adds about 0.8 points a year after tax and deepens
  the largest fall by about 10 points. The split between the Trend funds moves the results by 0.3 points at most.
- **Weights drift to QQQ,** which is never sold: 46% QQQ, 34% SPY and 19% the DAX by 2026 with deposits split by
  weight. The app steers deposits to the funds below their weight, which slows the drift.
- **Its weak year is a slow, shallow bear:** in 2022 QQQ fell 33%, and Trend sold SPY and the DAX and bought them back
  higher.
- **Each fund alone** (5-year periods / one account after tax / largest fall): SPY Trend 10.2% / 7.7% / −21% against
  held 10.0% / 10.6% / −55%; the DAX Trend 8.7% / 6.9% / −21% against held 7.1% / 7.6% / −73%. Trend is insurance:
  it trails holding after tax over 27 years on both.

## Parameters

Values are defaults.
Days are trading days, not calendar days.
Prices on close: a signal is read on a day's close and its trade is made at that close.

- `trend_sma_period`: 200 days The period of the SMA to use for trend detection
- `trend_buy_sma_pct`: 3% Percentage above the SMA at which to buy
- `trend_sell_sma_pct`: 3% Percentage below the SMA at which to sell
- `trend_pct`: 100% Per fund, the share of the fund that follows the trend: sold in the downtrend, bought back in the
  uptrend. The rest is always in. Replaces the research's `trend_sell_pct` and `trend_buy_pct` (STL2 block above).
- `trend_max_chase_pct`: 20% Maximum percentage above the SMA to chase a trend

## Index

Nasdaq 100 (QQQ), SPY and German DAX
Prices from Yahoo Finance: QQQ's adjusted closes (dividends included), and before QQQ's first day (10 March 1999) the
Nasdaq-100 index scaled to it, so that 1999 has an SMA 200; the DAX (^GDAXI), a total-return index.

I will invest 20% spy, 25% dax, 40% qqq and 15% KOSPI. But the tests are run on each index separately.

STL2 (Ernest, 2026-12-24): QQQ 15% and gold 10% always in (`trend_pct` 0%), SPY 45% and the DAX 30% on Trend (100%); no
KOSPI. From 2026-12-13 until then, QQQ 25% and no gold.

Out of sample (Trend + Bear on 9 markets never used to tune the rules: the UK, France, Sweden, European tech, China,
Brazil, India, Israel and Turkey), the protection holds on all of them; the return beats always in only where a long bear is in the
sample (China, Brazil) and otherwise costs 1.4 to 6.3 points a year (`trend-bear-conclusion.md`).

## Budget and deposits

In the index currency for simplicity (qqq dollars, dax euros).

Default budget for the tests:
- Initial budget: 3000, on the first trading day.
- Monthly deposits: 500, on the first trading day of each later month.

The trades are made based on the available cash at the time of the trade. A trend buy invests all the cash.

## Test settings

These are not rules of the strategy, only of the tests.

- Idle cash earns 3% a year, by calendar day.
- Costs a buy or sale: 0.15% on QQQ, 0 on the DAX. A second run uses the eToro ETFs' TER and spread (below).
- Tax: 20% of each calendar year's gains less losses on the sales plus the interest, losses carried 4 years, paid on the
  first trading day of July of the next year from outside money. At the end of a test the account is held, not sold:
  only the tax paid along the way counts.
- Compared with the same deposits always in the same index (each deposit bought that day, never sold).

## Strategy

Trend has 4 states:
- downtrend when the price is below the SMA by `trend_sell_sma_pct`
- uptrend when the price is above the SMA by `trend_buy_sma_pct`
- stable or no-trade zone when the price is between the two above
- expensive zone when the price is above the SMA by `trend_max_chase_pct`

Trend rules: Buy when the price is above the `trend_sma_period` SMA by `trend_buy_sma_pct` up to `trend_max_chase_pct` and sell when it is below the SMA by `trend_sell_sma_pct`. The band in the middle is a no-trade zone, made to prevent whipsawing.

- A buy invests all the available cash. On every day in the uptrend zone the cash is bought, so a deposit that arrives then
  is bought the same day.
- In the no-trade, downtrend and expensive zones, deposits wait in cash.
- A sale sells everything (at `trend_pct` 100%; other values in the STL2 block above).
- Each day: first the sale (if in the downtrend zone), then the buy.

### Start conditions

The state on the first day comes from applying the rules to the prices before it (with no money). The initial budget is
then invested by the trend rules: bought on the first day in the uptrend zone, otherwise it waits in cash. The
always-in part (100% − `trend_pct`) is bought on the first day.

## Etoro
tickers:
- EQQS.L for nasdaq
- CSPX.L for S&P 500
- CG1.PA for DAX
- IGLN.L for gold

USD cash gives 3% on etoro so I'll use USD tickers except for the DAX, which is in euros.

| Index / Region | Ticker (Exchange) | Trading Currency | Annual TER | eToro spread (bid–ask) |
| :--- | :--- | :--- | :--- | :--- |
| **Nasdaq-100** | **EQQS.L** (LSE) | **USD** | **0.20%** | not measured |
| **S&P 500** *(Physical)* | **CSPX.L** (LSE) | **USD** | **0.07%** | 0.01% – 0.02% |
| **DAX 40** | **CG1.PA** (Euronext Paris) | **EUR** | **0.10%** | 0.02% |
| **Gold** *(iShares Physical Gold ETC)* | **IGLN.L** (LSE) | **USD** | **0.12%** | 0.02% (24 December 2026) |

Spreads from eToro's quotes on 8 December 2026 at midday, two quotes 5 minutes apart. They widen at the open, the close
and in a crash. The tests charge more on each trade, as a margin: 0.08% on CNDX.L (the research's Nasdaq-100 fund,
standing in for EQQS.L), 0.06% on CSPX.L and 0.12% on CG1.PA. The KOSPI fund (FLXK.L, 0.09% TER, 0.13% spread) and the
S&P 500 swap fund (SP5C) were dropped from STL2's funds.
