# Comeback: conclusions

The rules are in `comeback.spec.md`. The tests are `research/nasdaq_draws.py`, through the app's backtest
(`research/backtest`), and the reports are `research/out/comeback-nasdaq-draws*.md`. Prices run to 4 December 2026.

## The strategy as tested

- **The list:** 20 stocks drawn at each period's start from the S&P 500 members listed on the Nasdaq (67 to 142 a period).
  - *Random*: any 20.
  - *10% better*: a list is kept only if, bought at the start and held, it ends at least 10% above the period's average
    member. Otherwise it is drawn again; 1 list in 3 to 9 passes.
- **The trades:** every signal is funded, 200 a trade. Repeat comebacks, at most 4 a stock (the spec).
- **The periods:** 5 periods of 4 years from 2007, with 5 lists each.

## Results

Averages of the 5 lists a period. IRR is a year, on the money put in.

| Lists | Trades a period | Comeback: IRR | List at the start: IRR | QQQ at the start: IRR | QQQ, same days: IRR | Ahead of QQQ, same days |
|---|---|---|---|---|---|---|
| Random | 35.6 | **22.5%** | 13.7% | 15.7% | 16.8% | 19 of 25 |
| 10% better | 34.6 | **25.2%** | 17.7% | 15.7% | 16.9% | 24 of 25 |

## Verdict

- **The comeback with repeats beats the Nasdaq** bought on the same days by 5.7 points a year on random lists, and 8.3
  on lists 10% better than random. It's ahead in 19 and 24 of 25 lists.
- **The repeats make it work.** With one comeback a stock, random lists only matched QQQ bought on the same days (16.8%
  against 16.6%). The second and later beatdowns of a stock are where most of the edge comes from.
- **A better picker gains more:** 25.2% against 22.5%, and the comeback adds 7.5 points over the same better list bought
  at the start.
- **It is weakest in a long rise with few falls:** in 2015–18 it trails the random lists bought at the start.

## Each period

Random lists, cap 4:

| Period | Trades | Put in | Comeback: IRR | List at the start: IRR | QQQ at the start: IRR | QQQ, same days: IRR | Comeback: profit | List at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 53.4 | 10,680 | 20.9% | 2.8% | 6.5% | 17.8% | 6,227 | 483 |
| 2011–14 | 19.4 | 3,880 | 31.8% | 16.3% | 18.3% | 22.3% | 4,581 | 3,321 |
| 2015–18 | 20.0 | 4,000 | 10.5% | 11.6% | 11.7% | 12.4% | 1,024 | 2,220 |
| 2019–22 | 43.4 | 8,680 | 18.9% | 15.4% | 15.2% | 10.3% | 3,971 | 3,103 |
| 2023–26 | 41.6 | 8,320 | 30.4% | 22.3% | 26.6% | 21.0% | 7,495 | 4,889 |

10% better lists, cap 4:

| Period | Trades | Put in | Comeback: IRR | List at the start: IRR | QQQ, same days: IRR | Comeback: profit | List at the start: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | 50.6 | 10,120 | 24.0% | 6.6% | 18.9% | 7,005 | 1,168 |
| 2011–14 | 17.4 | 3,480 | 31.6% | 21.5% | 22.1% | 4,181 | 4,703 |
| 2015–18 | 21.8 | 4,360 | 16.6% | 16.1% | 12.4% | 1,851 | 3,280 |
| 2019–22 | 40.4 | 8,080 | 18.1% | 18.3% | 10.4% | 3,614 | 3,834 |
| 2023–26 | 42.8 | 8,560 | 35.5% | 25.9% | 20.9% | 8,680 | 5,894 |

- **The money put in follows the falls:** 8,300 to 10,700 a period in 2007–10, 2019–22 and 2023–26, about 4,000 in
  2011–14 and 2015–18. The list bought at the start always puts in 4,000.
- **Profit:** the comeback makes more than the list bought at the start in 4 of 5 periods on random lists and 2 of 5 on
  better ones. It makes less in 2015–18, with few falls, and on the better lists in 2011–14 and 2019–22, which rose from
  the start.

## One comeback a stock, repeats and caps

| Lists | Trades a period | Comeback: IRR | QQQ, same days: IRR | Ahead of QQQ, same days |
|---|---|---|---|---|
| Random, one comeback a stock | 15.6 | 16.8% | 16.6% | 14 of 25 |
| Random, at most 3 | 32.0 | 20.7% | 16.7% | 15 of 25 |
| **Random, at most 4 (the spec)** | **35.6** | **22.5%** | **16.8%** | **19 of 25** |
| Random, no cap | 38.9 | 23.8% | 16.7% | 20 of 25 |
| 10% better, one comeback a stock | 15.5 | 21.5% | 16.7% | 20 of 25 |
| 10% better, at most 3 | 31.0 | 24.4% | 16.9% | 22 of 25 |
| **10% better, at most 4 (the spec)** | **34.6** | **25.2%** | **16.9%** | **24 of 25** |
| 10% better, no cap | 38.4 | 25.1% | 16.7% | 24 of 25 |

- **One comeback a stock buys 16 of the 20 stocks** in a period, and its edge over buying the list at the start is the
  timing (after a fall). QQQ bought on the same days gets almost all of it.
- **Repeats buy the second and later falls,** mostly in 2008–09, 2020, 2022 and 2025, near the lows.
- **No cap** buys up to 7 times a stock in 4 years (LUMN and NWL in 2023–26, EBAY and SLM in 2007–10), each time 30%
  lower.
- **A cap of 3** cuts the 4th buy, which still caught most of the 2008–09 lows: −3.1 points on random lists.
- **A cap of 4** costs 1.3 points on random lists and nothing on better ones, and a falling stock takes 800 at most.

## Out of sample: S&P 500 members not on the Nasdaq

The same test on stocks the Nasdaq results never saw: 5 random lists of 20 a period from the drawable S&P 500 members
not listed on the Nasdaq (228 to 328 a period, mostly the NYSE), against the same stocks bought at the period's start
(`python research/nasdaq_draws.py --market other [--repeat --cap 4]`, `out/comeback-sp500x-draws*.md`). SPY stands in
for QQQ.

| Period | Comeback, one a stock: IRR | Repeats, at most 4: IRR | The list at the start: IRR | SPY, same days (repeats) | SPY at the start |
|---|---|---|---|---|---|
| 2007–10 | 8.8% | 21.9% | 0.5% | 12.4% | −0.9% |
| 2011–14 | 20.3% | 19.7% | 16.4% | 19.7% | 15.1% |
| 2015–18 | 2.3% | −0.9% | 4.3% | 8.2% | 7.1% |
| 2019–22 | 16.6% | 20.9% | 13.3% | 13.8% | 13.0% |
| 2023–26 | 14.2% | 13.8% | 13.1% | 17.8% | 19.3% |
| **All** | **12.5%** | **15.1%** | **9.6%** | **14.4%** | **10.7%** |

Against the Nasdaq lists:

| Lists | Comeback, one a stock | Repeats, at most 4 | The list at the start | Comeback ahead of the list (repeats) |
|---|---|---|---|---|
| Nasdaq | 16.8% | 22.5% | 13.7% | 20 of 25 |
| S&P 500, not Nasdaq | 12.5% | 15.1% | 9.6% | 20 of 25 |

- **The edge over the same stocks bought at the start holds:** +2.9 points with one comeback a stock (+3.1 on the
  Nasdaq) and +5.5 with repeats (+8.8 on the Nasdaq), ahead in 19 and 20 of 25 lists.
- **Repeats still add, but less:** +2.6 points over one comeback a stock, against +5.7 on the Nasdaq, with fewer trades
  (31 a period against 36).
- **It is not a better index fund here:** SPY bought on the same days earns 14.4%, close to the repeats' 15.1%, and
  beats one comeback a stock (13.5% against 12.5%). On the Nasdaq the repeats beat QQQ on the same days by 5.7 points.
- **The weak periods are the same:** 2015–18 (−0.9% with repeats, against 4.3% for the list held) and 2023–26, steady
  rises with few deep falls.
- **So the rules are not fitted to the Nasdaq:** buying after a 30% fall and a turn beats holding the same stocks in both
  universes. Its size depends on how hard the stocks fall and come back, which favours the Nasdaq.

## Limits of the tests

- **Hindsight in the better picker:** the 10% filter uses the period's own results. It stands for a picker who is right
  about the winners, not a rule the app can apply.
- **Large caps only:** S&P 500 members listed on the Nasdaq, not the whole Nasdaq. The exchange is Yahoo's today, and
  delisted members without Yahoo prices are left out, which flatters the lists a little.
- **IRR on the money put in:** the money waiting for a signal isn't counted, and the strategy has no budget. The money a
  period needs varies 3 times (3,500 to 10,700 for 20 stocks), all of it in the falls.
- **Few lists and periods:** 5 lists of 20 in 5 periods, which overlap in stocks. Much of the edge comes from 2008–09 and
  2011.
- **No tax, and nothing is sold:** every value is held at the period's end.

## Ideas to test next

1. **A budget:** the same lists with a fixed amount, so the falls compete for money and the waiting money counts.
2. **The leaders list** instead of random draws, with repeats and the cap of 4.
3. **Selling:** a take profit or a stop after a repeat, against holding to the period's end.
