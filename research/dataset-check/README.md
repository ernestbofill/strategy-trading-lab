# Dataset check: market-data against QuantConnect and Yahoo

Do the saved QuantConnect results come out the same on [`market-data`](https://github.com/ernestbofill/market-data) (EODHD prices, delisted stocks included), and what did [`yahoo-dataset`](../yahoo-dataset/README.md) get wrong? December 2026.

```bash
python -m pip install duckdb
python research/dataset-check/compare.py        # tables.md: Comeback and Leaders, 2010–2026 (1 minute)
python research/dataset-check/stl2_account.py   # stl2.md: STL2's account from 2007, 2010, 2015 and 2020
```

`market-data` is private: clone it next to this repo, or set `MARKET_DATA` to its path. The other studies don't need it or DuckDB.

## What it says

1. **`market-data` reproduces QuantConnect.** Same rules, prices to 2026-09-15:

   | Run | QuantConnect | market-data | yahoo-dataset |
   |---|---|---|---|
   | Comeback, S&P 500, 18 months: buys (delisted) | 108 (7) | 108 (7) | 86 (0) |
   | Average / median trade | +106.9% / +89.3% | +106.5% / +87.9% | +123.4% / +95.2% |
   | IRR, against SPY on the same days | 41.5% vs 29.7% | 37.8% vs 29.3% | 56.6% vs 31.2% |
   | Comeback, Nasdaq-100 ∩ S&P 500: buys, IRR | 17, 24.5% | 17, 24.6% | |
   | Leaders, S&P 500: buys, IRR | 243, 14.0% | 242, 13.9% | 199, 13.9% |
   | Leaders, Nasdaq-100: buys, IRR | 89, 22.1% | 94, 22.0% | |

   The 7 delisted lots are the same 7 stocks.
2. **Yahoo overstates Comeback.** It misses 22 of the 108 buys, among them all 7 that were delisted, and doubles the edge over SPY (+25 points against +12 on QuantConnect and +9 here). It has no buy that `market-data` lacks. Leaders hardly changes.
3. **STL2's account from 2007 is weaker than on Yahoo** ([stl2.md](stl2.md)). The flat 2% (300–5,000) makes 15.0% a year instead of 15.9%, with a largest fall of −58.5% instead of −51.5% (QuantConnect, on its top 500 by volume, to September: 16.0% and −60.0%). It still beats SPY from every start tested, by 1.4 to 3.7 points.
4. **The plan with the 70% cap (250 a trade) no longer beats SPY from 2007:** 12.5% against 12.6% (Yahoo: 13.1%), with a −57.6% fall. Trend alone makes 12.3% with a −25.2% fall. The plan's 2008 lots average +9%, not +51%.

## Differences explained

- **IRR of Comeback on the S&P 500 (37.8% against 41.5%):** 2011, whose 7 lots average +1.5% here and QuantConnect's 6 +17.6%. With 6 lots at QuantConnect's average the IRR is 41.5% here too: an early loss weighs a lot over 16 years. Without 2011 it is 57.0%.
- **Cablevision (2011-12-23) is a false signal.** EODHD's adjusted price leaves out the AMC Networks spin-off of 2011-07-01, so the stock seems to fall 28% that day. At least one more 2011 trade differs, not traced.
- **Aimco's special dividends of 2007–08 are missing from its adjusted price** (four, 3.11, 3.72, 2.23 and 2.58 a share), so its 10 signals from November 2008 to October 2009 rest on falls that are too large. It is one lot in the flat 2% account. Among dividends over 5% of the price, no other missing one comes within a year before a signal. Spin-offs that EODHD doesn't list at all, like Cablevision's, can't be searched for that way.
- **Close calls:** QuantConnect has 2 more buys in 2020 and probably lacks Zions in 2023. Three stocks miss a check by a hair in 2020: AIG (a volume ratio of 1.198, the rule 1.2), Flowserve and Invesco. Zions passes at 1.200.
- **Leaders on the Nasdaq-100:** the same number of buys each year from 2010 to 2020, then 1 more in 2021 and in 2025 and 3 more in 2026, not traced.
- **A changed ticker can look like a delisting,** because `market-data` gives the company two ids: ViacomCBS (2022) in the 36-month table and Joy Global (2011) in Leaders. Their lots close at the change. Viacom's then counts +135% instead of +62%, which raises the 36-month average by about 0.7 points.

## Limits

- **A failed bank's last price is too high in both sources.** SVB and Signature count at their last price before trading was halted (−55% and about −48%); holders got close to nothing.
- **2007–09 has no like-for-like QuantConnect run:** its ETF holdings start in 2009, so its runs from 2007 use the 500 most traded stocks, not the S&P 500.
- **Missing here:** 7 of 500 S&P 500 members in January 2010, none from 2019 (Yahoo: 162 and 61).
- **The account holds a delisted lot** at its last price until its 24 months are up, as `combined.py` does; QuantConnect sells it at once.
- **Both accounts end on 2026-12-16.** `yahoo-dataset`'s last day, 2026-12-17, was downloaded mid-session, so its prices aren't closes.
- **Sectors** for the 30% cap are Yahoo's, and `sectors.csv` for the 84 delisted stocks that signal, filled in by hand.
