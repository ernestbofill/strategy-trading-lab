# The comeback on random Nasdaq lists, 10% better than average, repeat comebacks

From `research/nasdaq_draws.py` (seed 20261208). Per 4-year period, 5 random lists of 20 stocks from the drawable S&P 500 members listed on the Nasdaq (Yahoo's exchange today). The comeback rules of `settings/comeback-leaders-8y-refresh27m.json`, every signal paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. 2023–26 ends on the last price.

**A better-than-random picker:** a list is kept only if, bought at the start and held, it ends at least 10% above the average Nasdaq member of the period (equal money in each); otherwise it is drawn again. Lists drawn for 5 kept: 2007–10 28, 2011–14 46, 2015–18 20, 2019–22 30, 2023–26 15.

**Repeat comebacks:** a comeback ends with its trade, and the stock stays watched: a new beatdown (a close 30% below its highest close since the buy, and below the SMA 200), then a new turn, buys again, 200 each time. *Buys* counts every trade.

## Each period, the average of the draws

| Period | Nasdaq members | Buys | Put in | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | Bought at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 67 | 56.2 | 11,240 | 25.1% | 6.6% | 5 of 5 | 7,703 | 1,168 |
| 2011–14 | 85 | 18.0 | 3,600 | 31.8% | 21.5% | 5 of 5 | 4,262 | 4,703 |
| 2015–18 | 93 | 23.6 | 4,720 | 16.7% | 16.1% | 3 of 5 | 1,909 | 3,280 |
| 2019–22 | 122 | 46.4 | 9,280 | 17.5% | 18.3% | 2 of 5 | 3,636 | 3,834 |
| 2023–26 | 142 | 48.0 | 9,600 | 34.2% | 25.9% | 5 of 5 | 8,459 | 5,894 |
| All |  | 38.4 |  | 25.1% | 17.7% | 20 of 25 |  |  |

## Against the Nasdaq (QQQ)

*QQQ at the start*: 4,000 (a list's worth) bought at the period's first close and held. *QQQ, same days*: each comeback buy's money put in QQQ that day instead. Averages of the draws.

| Period | QQQ at the start: IRR | Profit | Comeback: IRR | QQQ, same days: IRR | Comeback ahead | Comeback: profit | QQQ, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | 6.5% | 1,136 | 25.1% | 19.6% | 5 of 5 | 7,703 | 5,587 |
| 2011–14 | 18.3% | 3,823 | 31.8% | 22.2% | 5 of 5 | 4,262 | 2,770 |
| 2015–18 | 11.7% | 2,218 | 16.7% | 12.1% | 4 of 5 | 1,909 | 1,370 |
| 2019–22 | 15.2% | 3,044 | 17.5% | 9.3% | 5 of 5 | 3,636 | 1,780 |
| 2023–26 | 26.6% | 6,090 | 34.2% | 20.5% | 5 of 5 | 8,459 | 4,412 |

## Each draw

| Period | Draw | Stocks | Buys | Put in | Profit | Comeback: IRR | At the start: profit | At the start: IRR | Points |
|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 1 | AAPL, ADI, AMD, AMGN, BIIB, CME, COST, CSX, CTAS, EBAY, FISV, GILD, HAS, HON, INTU, MAT, QCOM, SLM, VRSN, VTRS | 50 | 10,000 | 4,753 | 18.1% | 1,220 | 6.9% | +11.2 |
| 2011–14 | 1 | AAPL, ADBE, BIIB, EXPE, FFIV, FISV, GEN, HBAN, HST, KDP, KLAC, MCHP, NDAQ, NTAP, ORLY, SBUX, SLM, TMUS, VTRS, WMT | 22 | 4,400 | 4,067 | 25.6% | 4,619 | 21.2% | +4.5 |
| 2015–18 | 1 | AAPL, AEP, CHRW, CMCSA, CME, CTAS, DLTR, EXC, EXPE, HAS, KMB, META, MU, NTAP, NTRS, NVDA, PCAR, STX, TROW, TSCO | 22 | 4,400 | 1,744 | 17.7% | 2,683 | 13.7% | +4.0 |
| 2019–22 | 1 | ADBE, AKAM, AMZN, AVGO, COST, EXC, GT, INCY, KLAC, LIN, MAT, NDAQ, NKTR, NVDA, NWSA, PCAR, SNPS, TXN, ULTA, XEL | 48 | 9,600 | 3,223 | 14.6% | 4,079 | 19.2% | -4.7 |
| 2023–26 | 1 | AMAT, AMD, CINF, COST, DPZ, FISV, FSLR, FTNT, HBAN, INTC, INTU, ISRG, MCHP, MPWR, MU, ORLY, PCAR, REGN, SNPS, TRMB | 53 | 10,600 | 12,281 | 42.8% | 6,832 | 28.9% | +13.9 |
| 2007–10 | 2 | AAPL, ADSK, AEP, AMAT, AMZN, BKR, COST, CSCO, CTSH, KLAC, MU, NTAP, PAYX, PCAR, SBUX, SLM, SSP, VIAV, VRSN, WMT | 62 | 12,400 | 11,890 | 32.9% | 1,381 | 7.7% | +25.2 |
| 2011–14 | 2 | AAPL, BIIB, BKNG, CTSH, EXPE, FAST, FSLR, GILD, HBAN, HST, INTC, LIN, NTRS, NVDA, NWL, ORLY, QCOM, SLM, TMUS, VRSN | 24 | 4,800 | 4,587 | 26.6% | 4,587 | 21.1% | +5.6 |
| 2015–18 | 2 | AAPL, ADSK, AMGN, AVGO, CHRW, CME, CSCO, FFIV, FSLR, HAS, HON, INTU, KLAC, NDAQ, NFLX, PEP, QCOM, VRSN, WMT, ZION | 17 | 3,400 | 2,408 | 22.1% | 3,411 | 16.7% | +5.4 |
| 2019–22 | 2 | ADI, ADP, AMGN, BIIB, BKNG, CDNS, COST, CSCO, FTNT, HON, HSIC, HST, ISRG, KLAC, NFLX, NVDA, ORLY, STX, SWKS, WDC | 49 | 9,800 | 4,016 | 17.8% | 4,112 | 19.4% | -1.6 |
| 2023–26 | 2 | ADSK, AEP, AMZN, FAST, FOXA, FSLR, HLT, HSIC, HST, IDXX, INTC, JKHY, NWSA, ORLY, REG, REGN, STX, TRMB, VRTX, WMT | 36 | 7,200 | 5,963 | 30.1% | 5,204 | 23.7% | +6.4 |
| 2007–10 | 3 | AAPL, ADI, AEP, BKR, CINF, CMCSA, EBAY, GT, HAS, HON, INTC, INTU, LIN, MAT, MU, PCAR, PEP, PFG, TER, WMT | 57 | 11,400 | 6,692 | 22.9% | 1,005 | 5.8% | +17.1 |
| 2011–14 | 3 | AAPL, ADBE, AMGN, APA, BIIB, CME, CTAS, FISV, GILD, LIN, MAR, MSFT, NFLX, TER, TXN, URBN, VRSN, WYNN, XEL, ZION | 16 | 3,200 | 3,842 | 31.6% | 4,732 | 21.6% | +10.0 |
| 2015–18 | 3 | ADBE, AMAT, CMCSA, CPB, CSX, CTAS, FAST, GILD, GM, HBAN, HON, HST, KDP, NFLX, NTAP, NVDA, QCOM, TSCO, TXN, WYNN | 21 | 4,200 | 1,968 | 19.4% | 3,660 | 17.6% | +1.8 |
| 2019–22 | 3 | CDNS, COO, CSCO, DLTR, EBAY, EXC, FFIV, FTNT, HLT, HON, HST, LKQ, META, PFG, SBAC, SNPS, TTWO, TXN, VRSK, XEL | 34 | 6,800 | 2,650 | 16.4% | 3,430 | 16.8% | -0.4 |
| 2023–26 | 3 | AMD, AMZN, BKR, CDW, CZR, ENPH, EXC, FAST, INTC, LRCX, MAR, MNST, MU, NXPI, ORLY, PCAR, SWKS, TMUS, TRMB, XEL | 52 | 10,400 | 9,884 | 36.6% | 6,824 | 28.9% | +7.7 |
| 2007–10 | 4 | AAPL, AEP, AMZN, CINF, CTAS, CTSH, GEN, GILD, HBAN, HON, KLAC, KMB, LUMN, PCAR, PTC, SANM, TER, TXN, WEN, XRX | 62 | 12,400 | 9,613 | 28.7% | 1,232 | 7.0% | +21.7 |
| 2011–14 | 4 | AAPL, ADI, AMAT, APA, BIIB, CTAS, EBAY, EXC, HON, INTU, KDP, KMB, NWL, PEP, PFG, QCOM, SLM, VRSN, WDC, ZION | 14 | 2,800 | 3,092 | 30.4% | 4,417 | 20.5% | +9.9 |
| 2015–18 | 4 | ADSK, CINF, EXC, EXPE, FFIV, FSLR, GEN, MAR, MCHP, META, NDAQ, NVDA, PAYX, PCAR, ROST, STX, TXN, VRSN, WYNN, XRX | 28 | 5,600 | 1,332 | 10.1% | 2,899 | 14.6% | -4.5 |
| 2019–22 | 4 | ADBE, ALGN, AMD, APA, CDNS, CPB, GEN, HLT, HSIC, INTC, IPGP, KLAC, LUMN, MDLZ, MSFT, NTRS, TROW, TSCO, TTWO, WYNN | 57 | 11,400 | 4,659 | 19.1% | 3,329 | 16.4% | +2.7 |
| 2023–26 | 4 | AMAT, CPB, CSCO, DPZ, DXCM, ENPH, FFIV, FSLR, HSIC, LKQ, MAR, MCHP, MU, NTAP, REGN, ROP, SNPS, STLD, TSLA, XEL | 61 | 12,200 | 7,625 | 28.4% | 5,343 | 24.2% | +4.2 |
| 2007–10 | 5 | AAPL, ADBE, ADI, ADP, AEP, CMCSA, CPB, CSX, EBAY, GILD, GOOGL, HON, LUMN, PFG, QCOM, SBUX, TXN, VRSN, WMT, ZION | 50 | 10,000 | 5,567 | 22.8% | 1,004 | 5.8% | +17.0 |
| 2011–14 | 5 | ADP, AMAT, AMGN, BIIB, CME, EBAY, EXC, GEN, GILD, INTU, KLAC, MDLZ, MU, PCAR, PEP, PFG, SLM, TER, TROW, XRAY | 14 | 2,800 | 5,723 | 44.7% | 5,162 | 23.1% | +21.6 |
| 2015–18 | 5 | ADSK, AMAT, BKR, CHRW, CME, EBAY, EXC, FSLR, GEN, KDP, LIN, MSFT, NFLX, NTAP, NVDA, NWSA, PAYX, ROST, TRIP, ZION | 30 | 6,000 | 2,094 | 14.3% | 3,745 | 18.0% | -3.7 |
| 2019–22 | 5 | AAL, ADBE, ADP, AMAT, AMD, CDNS, CMCSA, EXC, FTNT, GILD, GM, JKHY, NDAQ, NTRS, NVDA, PCAR, PEP, STX, VRSK, VRTX | 44 | 8,800 | 3,631 | 19.8% | 4,222 | 19.8% | +0.0 |
| 2023–26 | 5 | AMGN, AMZN, CPB, EVRG, EXC, EXPE, FOXA, GILD, HAS, HSIC, JBHT, KMB, LNT, LRCX, NXPI, ON, STX, TRMB, WTW, ZBRA | 38 | 7,600 | 6,540 | 33.4% | 5,267 | 23.9% | +9.5 |
