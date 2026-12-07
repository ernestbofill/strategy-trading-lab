# The momentum seats against SPY and random picks (8y-refresh27m)

From `research/momentum_seats.py`: each draw of `data/draft-8y-refresh27m.json` held in equal parts for 27 months (or to the last price), bought at the first close and not rebalanced. *Random*: the average of 2000 draws of 10 stocks from the members the momentum seats choose from (drawable, not in a group seat, with a 12-1 momentum), at most 3 per sector. *Rank*: the share of random draws the momentum seats beat. *All*: every drawable member in equal parts. Returns a year, compounded, adjusted closes. Draws overlap: the 8-year periods overlap by half.

| Draw | Years | Momentum seats | Momentum | Random | Groups (35) | All | SPY | Rank | Momentum − SPY | Momentum − random |
|---|---|---|---|---|---|---|---|---|---|---|
| 2007-01-01 | 2.2 | ATI, TEX, NUE, CBRE, CTSH, BXP, AIV, CMCSA, T, CME | -32.4 | -21.2 | -12.8 | -20.5 | -20.9 | 2% | -11.5 | -11.2 |
| 2009-04-01 | 2.2 | AZO, ORLY, DGX, DVA, VTRS, MCD, GIS, AON, WMT, HSY | +23.2 | +42.1 | +28.0 | +40.0 | +26.7 | 1% | -3.5 | -18.9 |
| 2011-01-01 | 2.2 | BBWI, BKNG, WYNN, HBAN, EL, EXPD, AIV, ZION, CAT, TMUS | +9.2 | +14.5 | +7.8 | +13.8 | +12.1 | 12% | -2.9 | -5.4 |
| 2011-07-01 | 2.3 | BKNG, ANF, CF, TMUS, NOV, WYNN, MCO, EMN, CBRE, HAL | +10.2 | +14.5 | +12.4 | +14.2 | +13.0 | 14% | -2.8 | -4.3 |
| 2013-04-01 | 2.2 | PHM, MPC, EXPE, STZ, THC, VLO, DXC, HRB, SHW, LYB | +20.8 | +16.4 | +18.7 | +16.7 | +15.4 | 84% | +5.4 | +4.4 |
| 2013-10-01 | 2.3 | GME, GNW, TRIP, DAL, BBY, BSX, TSN, LNC, CI, STZ | +16.1 | +10.3 | +8.1 | +10.3 | +10.8 | 89% | +5.3 | +5.8 |
| 2015-01-01 | 2.2 | LUV, EW, RCL, MNST, DAL, VRTX, MAR, UAA, KDP, GD | +7.7 | +8.1 | +10.2 | +8.4 | +8.5 | 50% | -0.8 | -0.4 |
| 2015-07-01 | 2.3 | MNST, REGN, HUM, COR, BBWI, LOW, KR, ORLY, DLTR, VMC | -0.1 | +10.8 | +22.1 | +11.5 | +11.1 | 1% | -11.3 | -10.9 |
| 2017-04-01 | 2.2 | URI, OKE, CSX, RF, DHR, ZION, INCY, IDXX, LNC, PWR | +10.8 | +10.8 | +14.5 | +11.1 | +12.4 | 50% | -1.6 | -0.0 |
| 2017-10-01 | 2.3 | ALGN, BA, VRTX, FMC, RCL, CSX, DXC, ELV, CBOE, MAR | +11.9 | +10.7 | +18.9 | +11.4 | +13.6 | 61% | -1.6 | +1.3 |
| 2019-01-01 | 2.2 | TRIP, AAP, CMG, HCA, ILMN, BSX, MSI, MKC, KEYS, MOS | +23.2 | +22.2 | +28.8 | +22.7 | +24.9 | 61% | -1.7 | +1.0 |
| 2019-07-01 | 2.3 | BALL, SBUX, CMG, CINF, MKTX, AMT, HSY, CHD, VRSN, GPN | +14.0 | +15.2 | +22.9 | +15.9 | +20.0 | 44% | -6.0 | -1.2 |
| 2021-04-01 | 2.2 | PENN, CZR, ETSY, FCX, APA, HAL, ALGN, MOS, IVZ, FANG | +0.7 | +4.5 | +9.5 | +4.7 | +6.2 | 21% | -5.5 | -3.8 |
| 2021-10-01 | 2.3 | MRNA, ALB, NUE, FANG, TPR, BBWI, IT, FCX, IVZ, ALGN | +1.6 | +4.3 | +9.5 | +4.6 | +5.7 | 30% | -4.2 | -2.7 |
| 2023-07-01 | 2.3 | RCL, GE, AXON, FICO, ON, PHM, WYNN, CAH, CPRT, HCA | +35.8 | +11.9 | +29.2 | +14.0 | +21.3 | 100% | +14.5 | +24.0 |
| 2025-10-01 | 1.2 | APP, TPR, RCL, AXON, IBKR, UAL, HWM, CCL, JBL, STX | +8.6 | +14.5 | +13.8 | +14.3 | +8.5 | 31% | +0.1 | -6.0 |

## Summary

|  | Momentum | Random | Groups (35) | All | SPY |
|---|---|---|---|---|---|
| A year, average | +10.1 | +11.8 | +15.1 | +12.1 | +11.8 |
| Beat SPY | 4 of 16 | 5 of 16 | 13 of 16 | 7 of 16 | – |

- Momentum seats beat the random average in 5 of 16 draws; average rank 41% (50% = no better than chance).
- Momentum − SPY: -1.8 points a year on average; momentum − random: -1.8.
