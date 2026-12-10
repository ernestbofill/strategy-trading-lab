# The comeback on random S&P 500 (not Nasdaq) lists, repeat comebacks

From `research/nasdaq_draws.py` (seed 20261208). Per 4-year period, 5 random lists of 20 stocks from the drawable S&P 500 members not listed on the Nasdaq (Yahoo's exchange today). The comeback rules of `settings/comeback-leaders-8y-refresh27m.json`, every signal paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. 2023–26 ends on the last price.

**Repeat comebacks:** a comeback ends with its trade, and the stock stays watched: a new beatdown (a close 30% below its highest close since the buy, and below the SMA 200), then a new turn, buys again, 200 each time, at most 4 a stock. *Buys* counts every trade.

## Each period, the average of the draws

| Period | Members | Buys | Put in | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | Bought at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 228 | 51.6 | 10,320 | 21.9% | 0.5% | 5 of 5 | 6,098 | 92 |
| 2011–14 | 259 | 13.8 | 2,760 | 19.7% | 16.4% | 4 of 5 | 1,829 | 3,369 |
| 2015–18 | 285 | 18.8 | 3,760 | -0.9% | 4.3% | 2 of 5 | 119 | 750 |
| 2019–22 | 317 | 42.2 | 8,440 | 20.9% | 13.3% | 5 of 5 | 5,177 | 2,605 |
| 2023–26 | 328 | 30.2 | 6,040 | 13.8% | 13.1% | 4 of 5 | 2,131 | 2,504 |
| All |  | 31.3 |  | 15.1% | 9.6% | 20 of 25 |  |  |

## Against the index fund (SPY)

*SPY at the start*: 4,000 (a list's worth) bought at the period's first close and held. *SPY, same days*: each comeback buy's money put in SPY that day instead. Averages of the draws.

| Period | SPY at the start: IRR | Profit | Comeback: IRR | SPY, same days: IRR | Comeback ahead | Comeback: profit | SPY, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | -0.9% | -136 | 21.9% | 12.4% | 4 of 5 | 6,098 | 3,171 |
| 2011–14 | 15.1% | 3,010 | 19.7% | 19.7% | 2 of 5 | 1,829 | 1,817 |
| 2015–18 | 7.1% | 1,260 | -0.9% | 8.2% | 0 of 5 | 119 | 763 |
| 2019–22 | 13.0% | 2,522 | 20.9% | 13.8% | 4 of 5 | 5,177 | 3,095 |
| 2023–26 | 19.3% | 4,002 | 13.8% | 17.8% | 1 of 5 | 2,131 | 2,825 |

## Each draw

| Period | Draw | Stocks | Buys | Put in | Profit | Comeback: IRR | At the start: profit | At the start: IRR | Points |
|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 1 | AEE, ALL, CB, COF, COP, D, ELV, FNMA, GD, GPC, HD, LMT, LUV, MAS, MUR, NSC, RHI, SRE, TJX, VNO | 49 | 9,800 | 2,963 | 12.7% | -240 | -1.5% | +14.2 |
| 2011–14 | 1 | ANF, AON, BALL, DXC, EQT, FIS, FTI, GL, HD, J, LEN, MDT, MTB, NKE, OXY, PG, RSG, TNL, WELL, WMB | 12 | 2,400 | 1,328 | 17.9% | 3,519 | 17.1% | +0.8 |
| 2015–18 | 1 | ATI, CAH, CAT, CF, COR, CPRI, JEF, KEY, KIM, KSS, LNC, MSI, PPL, RRC, RVTY, TJX, TPR, UNM, VFC, WEC | 33 | 6,600 | 864 | 5.4% | 169 | 1.0% | +4.3 |
| 2019–22 | 1 | AIG, ANET, BALL, CAG, CAT, CMS, DHI, DINO, DLR, DVA, EL, KSS, MAS, MRK, PG, RMD, RSG, WELL, WM, WMB | 44 | 8,800 | 5,320 | 22.2% | 2,720 | 13.9% | +8.3 |
| 2023–26 | 1 | ABBV, BEN, DAL, FDX, HAL, ICE, IP, J, KIM, L, LMT, LOW, MAA, MSCI, OMC, OTIS, PRU, TJX, USB, WY | 30 | 6,000 | 2,038 | 12.8% | 2,103 | 11.4% | +1.4 |
| 2007–10 | 2 | AIV, BALL, BDX, BEN, CAG, DDS, DHR, DRI, EL, ITW, JPM, MTB, MUR, NI, PEG, PHM, RHI, UIS, VZ, ZBH | 50 | 10,000 | 6,590 | 23.4% | 313 | 1.9% | +21.4 |
| 2011–14 | 2 | BDX, COP, D, ECL, FE, FMC, HOG, IBM, ITT, LDOS, MTB, OXY, PGR, PSA, ROK, SPGI, SRE, SYY, TDC, WHR | 14 | 2,800 | 1,808 | 21.8% | 3,024 | 15.1% | +6.7 |
| 2015–18 | 2 | BBY, BLK, CAT, CL, DOC, ETN, FITB, IBM, ICE, LOW, MDT, MHK, NOV, PPL, PVH, RVTY, TNL, URI, USB, WY | 20 | 4,000 | 582 | 6.3% | 522 | 3.1% | +3.1 |
| 2019–22 | 2 | ALL, BSX, CFG, CL, CMG, CPRI, DD, DINO, DRI, ELV, JEF, MOS, MS, PNR, RF, RVTY, T, TJX, TPR, WAT | 44 | 8,800 | 8,152 | 28.8% | 2,750 | 14.0% | +14.9 |
| 2023–26 | 2 | BIO, CNC, COR, CVX, DOV, EFX, INVH, KMI, LW, LYV, MLM, NI, RMD, STT, TPR, UNP, URI, USB, YUM, ZTS | 30 | 6,000 | 2,425 | 15.4% | 2,764 | 14.3% | +1.1 |
| 2007–10 | 3 | ABT, AIV, AZO, C, CAG, DE, DXC, EL, FITB, KIM, LOW, LUV, M, PBI, PGR, PLD, SNA, STZ, TPR, UPS | 58 | 11,600 | 6,568 | 21.0% | 36 | 0.2% | +20.8 |
| 2011–14 | 3 | A, AEE, BDX, BMY, BRK-B, COP, DUK, EIX, EOG, HIG, IP, MDT, NBR, PNW, PWR, R, ROK, SCHW, SJM, STT | 12 | 2,400 | 1,703 | 19.9% | 3,130 | 15.6% | +4.3 |
| 2015–18 | 3 | APH, CVS, DRI, L, LH, LHX, LMT, LNC, MHK, NKE, NUE, PHM, PPG, RIG, SLB, STZ, SWK, VMC, VNO, WAT | 14 | 2,800 | -283 | -5.1% | 989 | 5.7% | -10.8 |
| 2019–22 | 3 | APD, CAG, ES, F, FBIN, HIG, IFF, IP, ITW, MCO, MMM, MO, NI, NSC, PHM, PNR, RL, SRE, T, WEC | 39 | 7,800 | 2,842 | 13.6% | 2,090 | 11.1% | +2.5 |
| 2023–26 | 3 | AFL, ANET, APD, BSX, COP, EOG, FIS, IQV, JNJ, L, LDOS, LMT, MDT, MHK, MRK, NKE, PCG, ROK, STE, TPR | 29 | 5,800 | 2,690 | 19.5% | 2,718 | 14.1% | +5.4 |
| 2007–10 | 4 | BEN, BMY, C, CAT, DDS, DIS, EOG, GD, IBM, JPM, NBR, NEE, NI, ORCL, PNW, SRE, SYY, TAP, UNH, WM | 48 | 9,600 | 5,784 | 23.2% | 470 | 2.8% | +20.4 |
| 2011–14 | 4 | ALL, APD, BF-B, CAT, DD, DOV, ES, HAL, HP, IFF, ITW, JNJ, KSS, MET, PPL, RSG, TAP, TFC, UNM, WY | 15 | 3,000 | 1,848 | 18.3% | 2,593 | 13.3% | +5.0 |
| 2015–18 | 4 | ACN, AEE, AFL, AIZ, BALL, BLK, CMS, CVS, DTE, ED, IBM, MAC, MCO, MS, NBR, PBI, PGR, PVH, TXT, USB | 12 | 2,400 | -539 | -10.9% | 824 | 4.8% | -15.7 |
| 2019–22 | 4 | AMG, AVY, AZO, COTY, DINO, FMC, FTV, GL, HPE, HUM, IT, JPM, KEYS, MCO, MTD, PM, PRU, RJF, SLG, UHS | 43 | 8,600 | 5,769 | 22.9% | 3,256 | 16.1% | +6.8 |
| 2023–26 | 4 | AMP, AMT, ANET, APH, CBRE, CMI, DVN, EMN, FCX, FITB, HRL, IFF, JNJ, KEYS, LEN, OXY, PEG, SCHW, SHW, WMB | 30 | 6,000 | 3,072 | 18.1% | 3,124 | 15.9% | +2.2 |
| 2007–10 | 5 | BAX, BC, CAT, COF, DHI, DRI, ECL, EFX, ELV, EMN, FHN, GNW, ITT, KR, MKC, NSC, PFE, PGR, PLD, RVTY | 53 | 10,600 | 8,582 | 29.1% | -118 | -0.7% | +29.9 |
| 2011–14 | 5 | BAX, BMY, CI, CNX, GE, HD, HSY, IFF, ITT, KSS, LHX, MS, NOC, PRU, SPG, SRE, TJX, TMO, TNL, YUM | 16 | 3,200 | 2,458 | 20.6% | 4,581 | 21.1% | -0.4 |
| 2015–18 | 5 | BBY, CI, CL, EFX, EMN, HAL, JCI, JPM, LMT, LYB, NOV, ORCL, PEG, PFE, PNW, RL, TGT, UNH, V, VZ | 15 | 3,000 | -27 | -0.3% | 1,246 | 7.0% | -7.4 |
| 2019–22 | 5 | BFH, C, CCI, DHR, EXPD, FTI, GPC, IRM, KIM, MSCI, PEG, PPG, PPL, RJF, SCHW, SLG, TEL, TXT, VFC, YUM | 41 | 8,200 | 3,801 | 17.2% | 2,209 | 11.6% | +5.5 |
| 2023–26 | 5 | APD, BIO, COR, CVX, DLR, FMC, HRL, IRM, KEYS, MET, MO, MOH, NI, PNR, PRU, PSA, SWK, TDG, WHR, WRB | 32 | 6,400 | 428 | 3.1% | 1,813 | 10.0% | -6.9 |
