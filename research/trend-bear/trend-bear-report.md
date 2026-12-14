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
rule sold earlier. Instead of waiting for the price to recover the SMA, it buys the crash on a price ladder:

- **Five levels,** fixed on the crash day: 25%, 31.25%, 37.5%, 43.75% and 50% below that day's SMA 200. The first close
  at or below each level buys one step, so the 25% step is bought on the crash day itself.
- **Step size:** the cash divided by the steps left (1/5 at the first step, all of it at the fifth). Deposits during the
  bear add to the cash for the steps left; after the fifth step, each deposit is invested the day it arrives.
- **End of the bear:** when the close is back 3% above the SMA 200, the trend rules take over and levels not reached
  are dropped. There are no sales during a bear.

Spreading the cash over the depth of the fall, not over time, is aimed at bears whose depth is unknown in advance:
a 25–35% fall gets two or three steps, and only a 50% fall gets the whole cash.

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
| DAX | 7.4% | **11.2%** | 10.6% | 5 of 9 | −44% / −11% | −73% / −31% | 7.8% / 10.2% (8.7%) |
| Nasdaq 100 (QQQ) | 13.3% | 12.5% | 12.0% | 3 of 9 | −42% / −27% | −83% / −67% | 14.1% / 11.8% (10.4%) |
| S&P 500 (SPY) | 10.1% | 11.0% | 10.5% | 3 of 9 | −37% / −16% | −55% / −21% | 10.7% / 9.8% (8.2%) |
| Nikkei 225 | 7.8% | 4.9% | 4.6% | 2 of 9 | −42% / −15% | −63% / −34% | 8.5% / 5.1% (4.4%) |
| KOSPI (from 2007) | 8.2% | 8.6% | 8.1% | 4 of 6 | −41% / −14% | −55% / −37% | 8.4% / 9.5% (9.0%) |

- **Protection is consistent:** the worst year is 15 to 33 points milder on every index, and the largest fall 16 to 42
  points smaller. QQQ gains least: in 2000–02 it fell 83%, far past the ladder's last step.
- **Return is not:** ahead on the DAX (+3.8 points), about even on SPY and the KOSPI, behind on QQQ (−0.8) and the
  Nikkei (−2.9).
- **The edge comes from a few crashes** (2000–03, 2008, 2020, 2022). In steadily rising periods the strategy trails by 1
  to 7 points, through whipsaw sales and tax on realized gains. On the Nikkei, a sideways market, it sold and bought
  back at a loss many times.
- **Over 27 years, after tax, only the DAX and the KOSPI stay ahead.** On QQQ always in ends with 1.69 million of
  profit against 0.88 million, because the tax paid along the way compounds.
- **A static 70% stock / 30% cash mix,** rebalanced yearly and the obvious low-risk alternative, loses to Trend + Bear
  on return and on falls over the periods on the DAX, QQQ and SPY. Over 27 years on QQQ the mix ends slightly ahead after
  tax.

**Its parts.** The trend rule alone gives the mildest falls but costs return on QQQ and the Nikkei. The bear state adds
0.3 to 2.1 points of average IRR (most on the DAX): it puts the cash saved during the fall back into the market during
the fall, instead of waiting for the price to recover the SMA.

## 5. Sensitivity to the parameters

Each parameter was moved one at a time on QQQ and the DAX.

- **Flat:** the chase limit (10% or none) and the crash line (20% or 30%) move the average IRR by 0.2 points or less on
  both.
- **Sensitive:** the SMA length. 175–210 days keep the DAX's edge at +3.6 to +4.1 points, while 150 or 250 days cut it
  to +1.5 and +1.2; on QQQ 250 days costs 2.3 points. The band matters too: 1% instead of 3% costs the DAX 1.3 points,
  5% costs QQQ 1.8.
- **Practical frictions:** trading one day late changes the result by 0.6 points or less. Cash at 0% instead of 3%
  costs 0.6–0.8 points, which matters because rates were near zero from 2009 to 2021.
- **The ladder's shape** was chosen among about ten versions on 14 markets: uneven levels (25, 35, 40, 45, 50%), 4 even
  steps, steps to 45% or 55%, two legs bought on rebounds, deposits waiting after the last step. Their average IRR is
  within 0.2 points of each other; they differ in the falls (by up to 4 points on QQQ). With 2 to 6 bears per market,
  no shape is a robust best.

The parameters were chosen after looking at QQQ and the DAX, which is why section 6 matters most.

## 6. Out of sample: 9 markets never used to design it

The rules, unchanged, on dollar funds that include dividends (European tech in euros), with 0.1% a trade. Each test
starts the January after the fund has 200 days of prices.

| Market (fund, first year) | Always in: average IRR | Trend + Bear | Ahead | Worst year: always in / T+B | Largest fall: always in / T+B | One account: always in / T+B (after tax) |
|---|---|---|---|---|---|---|
| UK (EWU, 1999) | 6.2% | 7.4% | 6 of 9 | −46% / −16% | −64% / −37% | 5.9% / 5.0% (4.1%) |
| France (EWQ, 1999) | 6.5% | 7.7% | 5 of 9 | −42% / −16% | −61% / −39% | 6.1% / 5.0% (3.7%) |
| Sweden (EWD, 1999) | 9.4% | 8.8% | 3 of 9 | −47% / −25% | −74% / −47% | 8.1% / 5.2% (3.9%) |
| Europe tech (EXV3.DE, 2009) | 10.2% | 5.3% | 1 of 5 | −28% / −18% | −40% / −32% | 10.7% / 4.6% (3.2%) |
| China (FXI, 2006) | 3.1% | 5.2% | 4 of 6 | −48% / −25% | −73% / −53% | 1.1% / 4.6% (4.0%) |
| Brazil (EWZ, 2002) | 6.4% | 10.7% | 5 of 8 | −55% / −27% | −73% / −55% | 5.3% / 7.1% (4.8%) |
| India (EPI, 2010) | 9.7% | 7.7% | 1 of 5 | −40% / −18% | −53% / −43% | 7.3% / 6.3% (5.1%) |
| Israel (EIS, 2010) | 7.0% | 4.5% | 2 of 5 | −33% / −17% | −42% / −29% | 9.1% / 7.5% (7.4%) |
| Turkey (TUR, 2010) | 2.8% | 0.3% | 2 of 5 | −41% / −25% | −59% / −42% | 0.1% / −1.1% (−1.5%) |

- **Protection holds on all 9:** the worst year is −16% to −25% instead of −28% to −55%, and the largest fall is 8 to
  27 points smaller.
- **Return does not:** over the periods, the average gap to always in is −0.4 points (range −4.9 to +4.3). As one
  account it is −1.1 points before tax (−6.1 to +3.5), and worse after it.
- **It wins only where the sample holds a long bear** (China 2008 and 2021–22, Brazil 2008 and 2011–15). Brazil is
  behind after tax (4.8% against 5.3%). The UK and France are ahead over the periods but behind as one account.
- **It loses most on steady risers** (European tech) **and choppy markets** (Turkey). India, Israel and Turkey start in
  2010 and so miss 2008, the crash that pays most.

## 7. What a sceptical reader should weigh

1. **Few independent events.** Each market has 3 to 5 bears since 1999, and they are global and correlated (2000–02,
   2008, 2020, 2022). The 9 periods overlap, so they are not 9 observations. No confidence interval is reported; one
   would be wide.
2. **Selection on the design markets.** The DAX's +3.8 points is the in-sample high, and out of sample it does not
   repeat. Treat it as partly luck of the sample. The ladder itself was picked after the out-of-sample funds were
   seen, so they are no longer fully out of sample for it (the earlier two-leg version gave the same picture).
3. **Measurement favours the strategy in two ways:** 3% on cash every year, and price-only indexes for the Nikkei and
   the KOSPI. It costs the strategy in one: realized-gains tax against a benchmark whose deferred tax is never charged.
4. **Currency and tax regime.** Returns are in each fund's currency, with no exchange-rate effect for a euro saver. The
   tax model is a flat 20% yearly on realized gains.
5. **No risk-adjusted statistic** (Sharpe, Sortino) is reported. The falls are measured directly, but a volatility
   comparison would be the natural next check.

## 8. Conclusion

Trend + Bear behaves like **insurance**. On 14 markets it makes the worst calendar year 10 to 33 points milder and the deepest
fall 8 to 42 points smaller, consistently and out of sample. Its premium is roughly 1 to 4 points a year of return on most markets
(more on a steadily rising one, and more after tax), and it pays back only in a deep, long bear. The return advantage
seen on the DAX does not survive out of sample.

It suits a saver who values smaller drawdowns, or who would otherwise sell in a panic. It is not a way to beat the
index.

*Code and full tables: `research/trend-bear/trend_bear.py`, `research/trend-bear/trend_bear_tests.py`, `research/out/trend-bear-tests.md`.*
