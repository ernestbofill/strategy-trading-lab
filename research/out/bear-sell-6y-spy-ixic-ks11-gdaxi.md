# Bear markets: selling once the bear is over

From `research/bear_sell.py` on the runs of `research/settings/bear-indexes-6y.json` (6-year periods, 4 years apart; 5 buys of 375 a period at most). A period's buys become a sell candidate at the first close at or above the drop's peak (the highest close of the 126 trading days, about 6 months, before the index closed 25% below it). Two exits, at the next open, costs 0.2%:

- **High:** sold at once.
- **SMA 200 +3%:** sold at the first close below the SMA 200 plus 3%.

Money-weighted: each line's IRR is of the buys and the sale, or the value at the period's end when held, so the money counts only while invested. A position that never got back to its peak is held whatever the exit.

| Index | Period | Bought (5) | Peak back | Held: end value | Held IRR | High: sold | High IRR | SMA 200 +3%: sold | SMA 200 +3% IRR |
|---|---|---|---|---|---|---|---|---|---|
| S&P 500 (SPY) | 2005–10 | 2008-10-14–2008-12-10 | no | 2,700 | +18.6% | — | — | — | — |
| S&P 500 (SPY) | 2009–14 | 2009-01-06–2009-03-05 | 2010-12-10 | 5,360 | +19.5% | 2010-12-13 at 2,983 | **+28.5%** | 2011-06-13 at 3,080 | **+23.5%** |
| S&P 500 (SPY) | 2017–22 | 2020-03-16–2020-05-12 | 2020-08-10 | 2,758 | +15.3% | 2020-08-11 at 2,335 | **+95.3%** | 2022-01-20 at 3,214 | **+35.6%** |
| Nasdaq Composite | 2005–10 | 2008-10-14–2008-12-10 | 2010-11-04 | 3,094 | +26.4% | 2010-11-05 at 3,000 | **+26.8%** | not sold | +26.4% |
| Nasdaq Composite | 2009–14 | 2009-01-06–2009-03-05 | 2010-04-09 | 5,985 | +21.7% | 2010-04-12 at 3,097 | **+52.8%** | 2010-05-10 at 2,984 | **+44.6%** |
| Nasdaq Composite | 2017–22 | 2020-03-16–2020-05-12 | 2020-06-08 | 2,384 | +9.3% | 2020-06-09 at 2,243 | **+214.8%** | 2021-10-05 at 3,253 | **+45.2%** |
| Nasdaq Composite | 2021–26 | 2022-05-18–2022-07-18 | 2024-02-29 | 3,968 | +18.3% | 2024-03-01 at 2,638 | **+22.1%** | 2024-08-06 at 2,663 | +17.8% |
| DAX 40 (Germany) | 2005–10 | 2008-10-14–2008-12-09 | no | 2,749 | +19.6% | — | — | — | — |
| DAX 40 (Germany) | 2009–14 | 2009-01-29–2009-03-26 | 2010-10-21 | 4,385 | +15.7% | 2010-10-22 at 2,943 | **+31.4%** | 2011-03-16 at 2,989 | **+25.6%** |
| DAX 40 (Germany) | 2017–22 | 2020-03-23–2020-05-21 | 2020-12-28 | 2,600 | +12.9% | 2020-12-29 at 2,585 | **+59.4%** | 2021-09-21 at 2,844 | **+34.2%** |
| KOSPI (Korea) | 2005–10 | 2008-09-09–2008-11-06 | 2010-10-06 | 3,018 | +23.8% | 2010-10-07 at 2,792 | +22.1% | not sold | +23.8% |
| KOSPI (Korea) | 2009–14 | 2009-01-06–2009-03-05 | 2009-09-10 | 3,158 | +9.2% | 2009-09-11 at 2,705 | **+84.2%** | 2010-02-03 at 2,655 | **+41.8%** |
| KOSPI (Korea) | 2017–22 | 2020-03-23–2020-05-22 | 2020-08-04 | 2,339 | +8.6% | 2020-08-05 at 2,390 | **+131.2%** | 2021-08-20 at 3,248 | **+51.2%** |

**Pooled over the 11 positions that got back to their peak** (all their buys and sales in one IRR):

| | IRR | Better than held | End money (sale kept as cash) |
|---|---|---|---|
| Held to the end | +18.0% | | 39,050 |
| High | +33.9% | 10 of 11 | 29,711 (-9,339) |
| SMA 200 +3% | +28.9% | 8 of 11 | 33,042 (-6,008) |
