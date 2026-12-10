# The comeback on random S&P 500 (not Nasdaq) lists

From `research/nasdaq_draws.py` (seed 20261208). Per 4-year period, 5 random lists of 20 stocks from the drawable S&P 500 members not listed on the Nasdaq (Yahoo's exchange today). The comeback rules of `settings/comeback-leaders-8y-refresh27m.json`, every signal paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. 2023–26 ends on the last price.

## Each period, the average of the draws

| Period | Members | Buys | Put in | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | Bought at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 228 | 19.8 | 3,960 | 8.8% | 0.5% | 5 of 5 | 953 | 92 |
| 2011–14 | 259 | 8.6 | 1,720 | 20.3% | 16.4% | 4 of 5 | 1,387 | 3,369 |
| 2015–18 | 285 | 10.0 | 2,000 | 2.3% | 4.3% | 2 of 5 | 152 | 750 |
| 2019–22 | 317 | 18.8 | 3,760 | 16.6% | 13.3% | 5 of 5 | 2,413 | 2,605 |
| 2023–26 | 328 | 15.6 | 3,120 | 14.2% | 13.1% | 3 of 5 | 1,572 | 2,504 |
| All |  | 14.6 |  | 12.5% | 9.6% | 19 of 25 |  |  |

## Against the index fund (SPY)

*SPY at the start*: 4,000 (a list's worth) bought at the period's first close and held. *SPY, same days*: each comeback buy's money put in SPY that day instead. Averages of the draws.

| Period | SPY at the start: IRR | Profit | Comeback: IRR | SPY, same days: IRR | Comeback ahead | Comeback: profit | SPY, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | -0.9% | -136 | 8.8% | 7.4% | 3 of 5 | 953 | 787 |
| 2011–14 | 15.1% | 3,010 | 20.3% | 19.5% | 3 of 5 | 1,387 | 1,305 |
| 2015–18 | 7.1% | 1,260 | 2.3% | 8.2% | 0 of 5 | 152 | 468 |
| 2019–22 | 13.0% | 2,522 | 16.6% | 14.2% | 3 of 5 | 2,413 | 1,987 |
| 2023–26 | 19.3% | 4,002 | 14.2% | 18.2% | 1 of 5 | 1,572 | 2,101 |

## Each draw

| Period | Draw | Stocks | Buys | Put in | Profit | Comeback: IRR | At the start: profit | At the start: IRR | Points |
|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 1 | AEE, ALL, CB, COF, COP, D, ELV, FNMA, GD, GPC, HD, LMT, LUV, MAS, MUR, NSC, RHI, SRE, TJX, VNO | 20 | 4,000 | 702 | 6.8% | -240 | -1.5% | +8.4 |
| 2011–14 | 1 | ANF, AON, BALL, DXC, EQT, FIS, FTI, GL, HD, J, LEN, MDT, MTB, NKE, OXY, PG, RSG, TNL, WELL, WMB | 8 | 1,600 | 1,086 | 18.2% | 3,519 | 17.1% | +1.1 |
| 2015–18 | 1 | ATI, CAH, CAT, CF, COR, CPRI, JEF, KEY, KIM, KSS, LNC, MSI, PPL, RRC, RVTY, TJX, TPR, UNM, VFC, WEC | 15 | 3,000 | 169 | 2.0% | 169 | 1.0% | +1.0 |
| 2019–22 | 1 | AIG, ANET, BALL, CAG, CAT, CMS, DHI, DINO, DLR, DVA, EL, KSS, MAS, MRK, PG, RMD, RSG, WELL, WM, WMB | 17 | 3,400 | 2,043 | 15.7% | 2,720 | 13.9% | +1.8 |
| 2023–26 | 1 | ABBV, BEN, DAL, FDX, HAL, ICE, IP, J, KIM, L, LMT, LOW, MAA, MSCI, OMC, OTIS, PRU, TJX, USB, WY | 17 | 3,400 | 1,296 | 11.1% | 2,103 | 11.4% | -0.3 |
| 2007–10 | 2 | AIV, BALL, BDX, BEN, CAG, DDS, DHR, DRI, EL, ITW, JPM, MTB, MUR, NI, PEG, PHM, RHI, UIS, VZ, ZBH | 20 | 4,000 | 1,278 | 11.2% | 313 | 1.9% | +9.3 |
| 2011–14 | 2 | BDX, COP, D, ECL, FE, FMC, HOG, IBM, ITT, LDOS, MTB, OXY, PGR, PSA, ROK, SPGI, SRE, SYY, TDC, WHR | 9 | 1,800 | 1,163 | 19.2% | 3,024 | 15.1% | +4.0 |
| 2015–18 | 2 | BBY, BLK, CAT, CL, DOC, ETN, FITB, IBM, ICE, LOW, MDT, MHK, NOV, PPL, PVH, RVTY, TNL, URI, USB, WY | 12 | 2,400 | 510 | 7.6% | 522 | 3.1% | +4.5 |
| 2019–22 | 2 | ALL, BSX, CFG, CL, CMG, CPRI, DD, DINO, DRI, ELV, JEF, MOS, MS, PNR, RF, RVTY, T, TJX, TPR, WAT | 19 | 3,800 | 3,056 | 19.8% | 2,750 | 14.0% | +5.8 |
| 2023–26 | 2 | BIO, CNC, COR, CVX, DOV, EFX, INVH, KMI, LW, LYV, MLM, NI, RMD, STT, TPR, UNP, URI, USB, YUM, ZTS | 16 | 3,200 | 1,921 | 16.0% | 2,764 | 14.3% | +1.6 |
| 2007–10 | 3 | ABT, AIV, AZO, C, CAG, DE, DXC, EL, FITB, KIM, LOW, LUV, M, PBI, PGR, PLD, SNA, STZ, TPR, UPS | 19 | 3,800 | 884 | 8.1% | 36 | 0.2% | +7.8 |
| 2011–14 | 3 | A, AEE, BDX, BMY, BRK-B, COP, DUK, EIX, EOG, HIG, IP, MDT, NBR, PNW, PWR, R, ROK, SCHW, SJM, STT | 9 | 1,800 | 1,794 | 24.0% | 3,130 | 15.6% | +8.4 |
| 2015–18 | 3 | APH, CVS, DRI, L, LH, LHX, LMT, LNC, MHK, NKE, NUE, PHM, PPG, RIG, SLB, STZ, SWK, VMC, VNO, WAT | 8 | 1,600 | 24 | 0.7% | 989 | 5.7% | -5.0 |
| 2019–22 | 3 | APD, CAG, ES, F, FBIN, HIG, IFF, IP, ITW, MCO, MMM, MO, NI, NSC, PHM, PNR, RL, SRE, T, WEC | 20 | 4,000 | 1,929 | 12.9% | 2,090 | 11.1% | +1.8 |
| 2023–26 | 3 | AFL, ANET, APD, BSX, COP, EOG, FIS, IQV, JNJ, L, LDOS, LMT, MDT, MHK, MRK, NKE, PCG, ROK, STE, TPR | 15 | 3,000 | 2,151 | 21.5% | 2,718 | 14.1% | +7.4 |
| 2007–10 | 4 | BEN, BMY, C, CAT, DDS, DIS, EOG, GD, IBM, JPM, NBR, NEE, NI, ORCL, PNW, SRE, SYY, TAP, UNH, WM | 20 | 4,000 | 1,227 | 11.6% | 470 | 2.8% | +8.8 |
| 2011–14 | 4 | ALL, APD, BF-B, CAT, DD, DOV, ES, HAL, HP, IFF, ITW, JNJ, KSS, MET, PPL, RSG, TAP, TFC, UNM, WY | 9 | 1,800 | 1,544 | 20.7% | 2,593 | 13.3% | +7.4 |
| 2015–18 | 4 | ACN, AEE, AFL, AIZ, BALL, BLK, CMS, CVS, DTE, ED, IBM, MAC, MCO, MS, NBR, PBI, PGR, PVH, TXT, USB | 7 | 1,400 | 20 | 0.5% | 824 | 4.8% | -4.3 |
| 2019–22 | 4 | AMG, AVY, AZO, COTY, DINO, FMC, FTV, GL, HPE, HUM, IT, JPM, KEYS, MCO, MTD, PM, PRU, RJF, SLG, UHS | 20 | 4,000 | 3,141 | 20.5% | 3,256 | 16.1% | +4.5 |
| 2023–26 | 4 | AMP, AMT, ANET, APH, CBRE, CMI, DVN, EMN, FCX, FITB, HRL, IFF, JNJ, KEYS, LEN, OXY, PEG, SCHW, SHW, WMB | 15 | 3,000 | 1,956 | 16.4% | 3,124 | 15.9% | +0.5 |
| 2007–10 | 5 | BAX, BC, CAT, COF, DHI, DRI, ECL, EFX, ELV, EMN, FHN, GNW, ITT, KR, MKC, NSC, PFE, PGR, PLD, RVTY | 20 | 4,000 | 676 | 6.5% | -118 | -0.7% | +7.2 |
| 2011–14 | 5 | BAX, BMY, CI, CNX, GE, HD, HSY, IFF, ITT, KSS, LHX, MS, NOC, PRU, SPG, SRE, TJX, TMO, TNL, YUM | 8 | 1,600 | 1,346 | 19.7% | 4,581 | 21.1% | -1.4 |
| 2015–18 | 5 | BBY, CI, CL, EFX, EMN, HAL, JCI, JPM, LMT, LYB, NOV, ORCL, PEG, PFE, PNW, RL, TGT, UNH, V, VZ | 8 | 1,600 | 36 | 0.8% | 1,246 | 7.0% | -6.2 |
| 2019–22 | 5 | BFH, C, CCI, DHR, EXPD, FTI, GPC, IRM, KIM, MSCI, PEG, PPG, PPL, RJF, SCHW, SLG, TEL, TXT, VFC, YUM | 18 | 3,600 | 1,899 | 14.2% | 2,209 | 11.6% | +2.6 |
| 2023–26 | 5 | APD, BIO, COR, CVX, DLR, FMC, HRL, IRM, KEYS, MET, MO, MOH, NI, PNR, PRU, PSA, SWK, TDG, WHR, WRB | 15 | 3,000 | 538 | 5.8% | 1,813 | 10.0% | -4.2 |
