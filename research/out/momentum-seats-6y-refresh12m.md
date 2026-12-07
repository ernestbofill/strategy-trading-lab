# The momentum seats against SPY and random picks (6y-refresh12m)

From `research/momentum_seats.py`: each draw of `data/draft-6y-refresh12m.json` held in equal parts for 12 months (or to the last price), bought at the first close and not rebalanced. *Random*: the average of 2000 draws of 10 stocks from the members the momentum seats choose from (drawable, not in a group seat, with a 12-1 momentum), at most 3 per sector. *Rank*: the share of random draws the momentum seats beat. *All*: every drawable member in equal parts. Returns a year, compounded, adjusted closes. Draws overlap: the 8-year periods overlap by half.

| Draw | Years | Momentum seats | Momentum | Random | Groups (35) | All | SPY | Rank | Momentum − SPY | Momentum − random |
|---|---|---|---|---|---|---|---|---|---|---|
| 2005-01-01 | 1.0 | VLO, NUE, SBUX, R, GT, DDS, WMB, RIG, ATI, LPX | +38.4 | +9.9 | +17.3 | +11.9 | +5.3 | 100% | +33.1 | +28.5 |
| 2006-01-01 | 1.0 | VLO, EOG, NOV, ATI, HUM, MCK, AON, FCX, A, EIX | +13.0 | +15.1 | +9.6 | +14.3 | +13.9 | 34% | -0.8 | -2.1 |
| 2007-01-01 | 1.0 | ATI, TEX, NUE, CBRE, CTSH, BXP, AIV, CMCSA, T, CME | -4.7 | +2.8 | +23.4 | +4.7 | +5.3 | 23% | -10.0 | -7.4 |
| 2008-01-01 | 1.0 | NOV, GME, CNX, DE, FCX, JEF, WAT, EXPE, ICE, TXT | -63.9 | -34.6 | -38.9 | -36.1 | -36.2 | 0% | -27.8 | -29.3 |
| 2009-01-01 | 1.0 | WMT, GIS, HAS, KR, HRB, PHM, NSC, TFC, SHW, AON | +0.3 | +38.6 | +34.7 | +36.9 | +22.7 | 0% | -22.4 | -38.2 |
| 2010-01-01 | 1.0 | GNW, THC, FCX, EXPE, BKNG, CBRE, TNL, CTSH, FTI, AXP | +36.8 | +19.8 | +19.8 | +20.2 | +13.1 | 99% | +23.7 | +17.0 |
| 2011-01-01 | 1.0 | BBWI, BKNG, WYNN, HBAN, EL, EXPD, AIV, ZION, CAT, TMUS | -2.3 | +1.3 | -6.2 | +0.5 | +0.9 | 30% | -3.2 | -3.7 |
| 2012-01-01 | 1.0 | BIIB, MA, VFC, HUM, ISRG, RRC, OKE, ROST, BBWI, DLTR | +11.5 | +17.5 | +15.7 | +17.1 | +14.1 | 21% | -2.7 | -6.0 |
| 2013-01-01 | 1.0 | PHM, WHR, EXPE, MPC, STZ, SHW, LYB, DXC, MAS, RVTY | +36.4 | +33.6 | +40.6 | +34.6 | +29.0 | 65% | +7.4 | +2.8 |
| 2014-01-01 | 1.0 | BBY, DAL, PBI, TRIP, BSX, BIIB, GNW, LNC, GME, AIZ | +5.7 | +16.0 | +16.6 | +15.8 | +14.6 | 5% | -8.9 | -10.3 |
| 2015-01-01 | 1.0 | LUV, EW, RCL, MNST, DAL, VRTX, MAR, UAA, KDP, GD | +13.6 | -0.5 | -5.2 | -0.8 | +1.3 | 96% | +12.3 | +14.1 |
| 2016-01-01 | 1.0 | VRSN, VMC, SBUX, HRL, STZ, VLO, EXPE, MLM, MNST, NKE | +6.1 | +15.8 | +23.0 | +16.3 | +13.6 | 7% | -7.5 | -9.7 |
| 2017-01-01 | 1.0 | OKE, FCX, NEM, DHR, PWR, MLM, JCI, HAL, NAVI, BBY | +10.2 | +20.0 | +27.6 | +20.5 | +20.8 | 11% | -10.6 | -9.8 |
| 2018-01-01 | 1.0 | ALGN, NRG, VRTX, PYPL, ISRG, DHI, PHM, WYNN, BA, CDNS | +0.4 | -7.9 | -3.0 | -7.6 | -5.3 | 89% | +5.6 | +8.3 |
| 2019-01-01 | 1.0 | TRIP, AAP, CMG, HCA, ILMN, BSX, MSI, MKC, KEYS, MOS | +23.2 | +29.2 | +33.4 | +29.5 | +31.1 | 20% | -7.9 | -6.1 |
| 2020-01-01 | 1.0 | XRX, TGT, MKTX, CPRT, CMG, KLAC, MSCI, LDOS, GPN, COTY | +26.0 | +8.3 | +21.9 | +9.6 | +17.2 | 98% | +8.8 | +17.7 |
| 2021-01-01 | 1.0 | ETSY, BBWI, PYPL, FDX, ALB, FCX, WST, ALGN, IDXX, TMUS | +35.2 | +30.7 | +42.5 | +31.6 | +30.5 | 72% | +4.6 | +4.4 |
| 2022-01-01 | 1.0 | MRNA, BBWI, FANG, NUE, IT, EXR, SPG, ODFL, RHI, APA | -4.1 | -10.4 | -12.9 | -10.5 | -18.7 | 80% | +14.6 | +6.3 |
| 2023-01-01 | 1.0 | EQT, MPC, VLO, STLD, CAH, MCK, CF, VRTX, CTVA, LMT | +17.8 | +15.2 | +25.7 | +16.1 | +26.7 | 64% | -8.9 | +2.7 |
| 2024-01-01 | 1.0 | RCL, BLDR, PHM, GE, CCL, FICO, CDNS, SNPS, CPRT, TTWO | +32.2 | +11.8 | +31.2 | +13.3 | +25.5 | 99% | +6.6 | +20.4 |
| 2025-01-01 | 1.0 | TPL, AXON, UAL, TRGP, HWM, FICO, RCL, NRG, KKR, GDDY | +10.5 | +9.6 | +36.1 | +11.6 | +18.0 | 58% | -7.5 | +0.9 |
| 2026-01-01 | 0.9 | NEM, APH, APP, CVS, CVNA, NRG, GLW, HWM, IDXX, CAH | +3.0 | +15.7 | +19.0 | +15.4 | +8.1 | 13% | -5.1 | -12.8 |

## Summary

|  | Momentum | Random | Groups (35) | All | SPY |
|---|---|---|---|---|---|
| A year, average | +11.1 | +11.7 | +16.9 | +12.0 | +11.4 |
| Beat SPY | 9 of 22 | 13 of 22 | 17 of 22 | 12 of 22 | – |

- Momentum seats beat the random average in 11 of 22 draws; average rank 49% (50% = no better than chance).
- Momentum − SPY: -0.3 points a year on average; momentum − random: -0.6.
