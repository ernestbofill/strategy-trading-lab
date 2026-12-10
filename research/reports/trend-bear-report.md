# Trend + Bear: a trend filter that buys crashes

*A backtest study, December 2026. Not investment advice.*

## 1. The question

Can a simple rule on a broad stock index keep most of the index's return while avoiding most of its crashes? Trend +
Bear is a monthly-savings plan (an initial sum, then a fixed deposit each month) that decides each day whether the money
sits in the index fund or in cash. It was built and tuned on the Nasdaq 100 (QQQ) and the German DAX, then checked on the
S&P 500, the Nikkei 225 and the KOSPI, and finally run unchanged on 9 markets it had never seen.

## 2. The rules

Everything is read on the daily close of the index fund and its 200-day simple moving average (SMA 200).

**Trend state (the default).**

- **Buy** all the cash when the close is more than 3% above the SMA 200, but not more than 20% above it (no chasing a
  stretched market). While in this zone, each deposit is invested the day it arrives.
- **Sell** everything when the close is more than 3% below the SMA 200.
- Between −3% and +3% nothing trades (a band against whipsaw); above +20% deposits wait.

**Bear state (a crash).** When the close falls 25% below the SMA 200 the strategy is already in cash, since the trend
rule sold earlier. Instead of waiting for the price to recover the SMA, it buys the crash in steps:

- **First leg:** at the first 5% rebound off the crash low, buy 1/5 of half the cash, then another 1/5 every 10 trading
  days whatever the price (5 steps over about two months).
- **Second leg:** if the close then falls 20% below the close that started the crash, the remaining steps are dropped,
  and at the next 5% rebound 5 new steps invest all the cash. Holding half back is aimed at bears that come in two
  waves, such as 2000–02 and 2008.
- **End of the bear:** when the close is back 3% above the SMA 200, the trend rules take over. There are no sales
  during a bear.

The strategy is long-only, unleveraged and needs about 10 trades a year (steps and deposit buys included). It is
invested about 80% of the days.

## 3. How it was tested

- **Deposits:** 3,000 at the start and 500 on the first trading day of each month, in the index's own currency (no
  conversion).
- **Cash** earns 3% a year. **Costs:** 0.15% a trade on QQQ and SPY, 0.1% on the out-of-sample funds and 0 on the
  DAX, Nikkei and KOSPI indexes. A separate run with the real ETFs' fees and spreads changed results by 0.3 points or
  less.
- **Tax:** 20% of each year's realized gains (net of losses, carried 4 years) and interest, paid each July from
  outside money. At the end the account is valued, not sold, so the always-in investor's deferred tax is never charged.
  That favours always in.
- **Benchmark (always in):** the same deposits, each bought the day it arrives and never sold.
- **Windows:** 9 five-year periods starting every 3 years from 1999 (so they overlap), plus one account from 1999 to
  December 2026. The KOSPI starts in 2007 and some out-of-sample funds start later (see section 6).
- **Prices:** Yahoo Finance daily closes, with dividends reinvested where the series has them. The Nikkei and the
  KOSPI are price indexes, without dividends; that costs the always-in investor about 1.5–2 points a year more than the
  strategy, which is in cash part of the time.

**The measures.**

- **IRR** (internal rate of return): the money-weighted yearly return on what was deposited, the natural measure for a
  savings plan. *Average IRR* is the mean over the 9 periods. Because the deposits grow the balance, the one-account
  IRR weights the later years more.
- **Worst calendar year** and **largest fall** (maximum drawdown, from peak to trough). Both are time-weighted, with the
  deposits taken out, so they measure the investment, not the savings.
- **Ahead:** the number of periods in which the strategy's IRR beat always in.

## 4. Results on the markets used to design it

| Market | Always in: average IRR | Trend + Bear | After tax | Ahead | Worst year: always in / T+B | Largest fall: always in / T+B | One account 1999–2026: always in / T+B (after tax) |
|---|---|---|---|---|---|---|---|
| DAX | 7.4% | **10.4%** | 9.8% | 4 of 9 | −44% / −17% | −73% / −39% | 7.8% / 9.7% (8.4%) |
| Nasdaq 100 (QQQ) | 13.3% | 12.8% | 12.3% | 3 of 9 | −42% / −21% | −83% / −64% | 14.1% / 11.9% (10.4%) |
| S&P 500 (SPY) | 10.1% | 10.8% | 10.3% | 3 of 9 | −37% / −16% | −55% / −27% | 10.7% / 9.6% (8.1%) |
| Nikkei 225 | 7.8% | 4.6% | 4.3% | 2 of 9 | −42% / −15% | −63% / −38% | 8.5% / 4.8% (4.2%) |
| KOSPI (from 2007) | 8.2% | 8.8% | 8.3% | 4 of 6 | −41% / −14% | −55% / −37% | 8.4% / 9.6% (9.0%) |

- **Protection is consistent:** the worst year is cut by half or more on every index, and the largest fall by 18 to 34
  points.
- **Return is not:** ahead on the DAX, about even on SPY and the KOSPI, behind on QQQ (−0.5 points) and the Nikkei
  (−3.2).
- **The edge comes from a few crashes** (2000–03, 2008, 2020, 2022). In steadily rising periods the strategy trails by 1
  to 7 points, through whipsaw sales and tax on realized gains. On the Nikkei, a sideways market, it sold and bought
  back at a loss many times.
- **Over 27 years, after tax, only the DAX stays ahead.** On QQQ always in ends with 1.69 million of profit against 0.90
  million, because the tax paid along the way compounds.
- **A static 70% stock / 30% cash mix,** rebalanced yearly and the obvious low-risk alternative, loses to Trend + Bear
  on return and on falls over the periods on the DAX, QQQ and SPY. Over 27 years on QQQ the mix ends slightly ahead after
  tax.

**Its parts.** The trend rule alone gives the mildest falls but costs return on QQQ and the Nikkei. The bear state adds
0.1 to 1.3 points: it puts the cash saved during the fall back into the market near the low, instead of waiting for the
price to recover the SMA.

## 5. Sensitivity to the parameters

Each parameter was moved one at a time on QQQ and the DAX.

- **Flat:** the rebound (3–10%), the number of steps (3–10), the days between steps (5–20), the chase limit, the first
  leg's share (30–70%) and the crash line at 20% each move the DAX's average IRR by 0.4 points or less. The crash line at
  30% costs 0.8.
- **Sensitive:** the SMA length. 175–210 days keep the DAX's edge at +2.7 to +3.0 points, while 150 or 250 days cut it to
  +0.4 and +1.0. The band matters too: 1% instead of 3% costs the DAX 1.4 points.
- **Practical frictions:** trading one day late changes the result by 0.5 points or less. Cash at 0% instead of 3%
  costs 0.6–0.8 points, which matters because rates were near zero from 2009 to 2021.
- **The second-leg bar (20%)** rests on 3–5 bears per index. At 25% second legs almost never fire; at 15% they fire
  too early in 2000–02. Read 20% as reasonable, not optimal.

The parameters were chosen after looking at QQQ and the DAX, which is why section 6 matters most.

## 6. Out of sample: 9 markets never used to design it

The spec, unchanged, on dollar funds that include dividends (European tech in euros), with 0.1% a trade. Each test
starts the January after the fund has 200 days of prices.

| Market (fund, first year) | Always in: average IRR | Trend + Bear | Ahead | Worst year: always in / T+B | Largest fall: always in / T+B | One account: always in / T+B (after tax) |
|---|---|---|---|---|---|---|
| UK (EWU, 1999) | 6.2% | 6.9% | 6 of 9 | −46% / −16% | −64% / −38% | 5.9% / 4.4% (3.7%) |
| France (EWQ, 1999) | 6.5% | 7.3% | 4 of 9 | −42% / −16% | −61% / −42% | 6.1% / 4.7% (3.4%) |
| Sweden (EWD, 1999) | 9.4% | 8.2% | 3 of 9 | −47% / −25% | −74% / −52% | 8.1% / 4.5% (3.4%) |
| Europe tech (EXV3.DE, 2009) | 10.2% | 5.0% | 1 of 5 | −28% / −18% | −40% / −32% | 10.7% / 4.4% (3.0%) |
| China (FXI, 2006) | 3.1% | 5.2% | 4 of 6 | −48% / −23% | −73% / −41% | 1.1% / 4.4% (3.8%) |
| Brazil (EWZ, 2002) | 6.4% | 11.8% | 5 of 8 | −55% / −27% | −73% / −50% | 5.3% / 7.7% (5.1%) |
| India (EPI, 2010) | 9.7% | 6.9% | 1 of 5 | −40% / −18% | −53% / −41% | 7.3% / 5.7% (4.6%) |
| Israel (EIS, 2010) | 7.0% | 4.6% | 2 of 5 | −33% / −17% | −42% / −28% | 9.1% / 7.6% (7.5%) |
| Turkey (TUR, 2010) | 2.8% | −0.9% | 1 of 5 | −41% / −25% | −59% / −47% | 0.1% / −1.5% (−1.9%) |

- **Protection holds on all 9:** the worst year is −16% to −27% instead of −28% to −55%, and the largest fall is 8 to
  32 points smaller.
- **Return does not:** over the periods, the average gap to always in is −0.7 points (range −5.2 to +5.4). As one
  account it is −1.3 points before tax (−6.3 to +3.3), and worse after it.
- **It wins only where the sample holds a long bear** (China 2008 and 2021–22, Brazil 2008 and 2011–15). Brazil is about
  even after tax.
- **It loses most on steady risers** (European tech) **and choppy markets** (Turkey). India, Israel and Turkey start in
  2010 and so miss 2008, the crash that pays most.

## 7. What a sceptical reader should weigh

1. **Few independent events.** Each market has 3 to 5 bears since 1999, and they are global and correlated (2000–02,
   2008, 2020, 2022). The 9 periods overlap, so they are not 9 observations. No confidence interval is reported; one
   would be wide.
2. **Selection on the design markets.** The DAX's +3.0 points is the in-sample high, and out of sample it does not
   repeat. Treat it as partly luck of the sample.
3. **Measurement favours the strategy in two ways:** 3% on cash every year, and price-only indexes for the Nikkei and
   the KOSPI. It costs the strategy in one: realized-gains tax against a benchmark whose deferred tax is never charged.
4. **Currency and tax regime.** Returns are in each fund's currency, with no exchange-rate effect for a euro saver. The
   tax model is a flat 20% yearly on realized gains.
5. **No risk-adjusted statistic** (Sharpe, Sortino) is reported. The falls are measured directly, but a volatility
   comparison would be the natural next check.

## 8. Conclusion

Trend + Bear behaves like **insurance**. On 14 markets it makes the worst calendar year 10 to 30 points milder and the deepest
fall 8 to 34 points smaller, consistently and out of sample. Its premium is roughly 1 to 4 points a year of return on most markets
(more on a steadily rising one, and more after tax), and it pays back only in a deep, long bear. The return advantage
seen on the DAX does not survive out of sample.

It suits a saver who values smaller drawdowns, or who would otherwise sell in a panic. It is not a way to beat the
index.

*Code and full tables: `research/trend_bear.py`, `research/trend_bear_tests.py`, `research/out/trend-bear-tests.md`.*
