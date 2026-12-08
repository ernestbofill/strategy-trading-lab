# The comeback on random Nasdaq lists

From `research/nasdaq_draws.py` (seed 20261208). Per 4-year period, 5 random lists of 20 stocks from the drawable S&P 500 members listed on the Nasdaq (Yahoo's exchange today). The comeback rules of `settings/comeback-leaders-8y-refresh27m.json`, every signal paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. 2023–26 ends on the last price.

## Each period, the average of the draws

| Period | Nasdaq members | Buys | Put in | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | Bought at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 67 | 19.2 | 3,840 | 6.4% | 2.8% | 5 of 5 | 736 | 483 |
| 2011–14 | 85 | 12.0 | 2,400 | 26.7% | 16.3% | 5 of 5 | 2,730 | 3,321 |
| 2015–18 | 93 | 11.2 | 2,240 | 10.8% | 11.6% | 2 of 5 | 701 | 2,220 |
| 2019–22 | 122 | 18.8 | 3,760 | 17.1% | 15.4% | 4 of 5 | 2,306 | 3,103 |
| 2023–26 | 142 | 17.0 | 3,400 | 23.0% | 22.3% | 4 of 5 | 3,321 | 4,889 |
| All |  | 15.6 |  | 16.8% | 13.7% | 20 of 25 |  |  |

## Against the Nasdaq (QQQ)

*QQQ at the start*: 4,000 (a list's worth) bought at the period's first close and held. *QQQ, same days*: each comeback buy's money put in QQQ that day instead. Averages of the draws.

| Period | QQQ at the start: IRR | Profit | Comeback: IRR | QQQ, same days: IRR | Comeback ahead | Comeback: profit | QQQ, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | 6.5% | 1,136 | 6.4% | 10.9% | 0 of 5 | 736 | 1,287 |
| 2011–14 | 18.3% | 3,823 | 26.7% | 22.2% | 5 of 5 | 2,730 | 2,135 |
| 2015–18 | 11.7% | 2,218 | 10.8% | 12.9% | 1 of 5 | 701 | 852 |
| 2019–22 | 15.2% | 3,044 | 17.1% | 14.0% | 5 of 5 | 2,306 | 1,819 |
| 2023–26 | 26.6% | 6,090 | 23.0% | 22.9% | 3 of 5 | 3,321 | 3,105 |

## Each draw

| Period | Draw | Stocks | Buys | Put in | Profit | Comeback: IRR | At the start: profit | At the start: IRR | Points |
|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 1 | AAPL, ADI, AMD, AMGN, BIIB, CME, COST, CSX, CTAS, EBAY, FISV, GILD, HAS, HON, INTU, MAT, QCOM, SLM, VRSN, VTRS | 20 | 4,000 | 1,287 | 10.7% | 1,220 | 6.9% | +3.8 |
| 2011–14 | 1 | AAPL, ADI, ADSK, AKAM, APA, CPB, CTSH, GILD, GT, HAS, INTC, KLAC, LUMN, MSFT, MU, ROP, TER, URBN, VTRS, XEL | 13 | 2,600 | 3,561 | 31.4% | 3,946 | 18.7% | +12.7 |
| 2015–18 | 1 | ADSK, AEP, AKAM, AMGN, BKNG, CHRW, CINF, CTAS, EXC, GEN, ISRG, LUMN, NTRS, NWL, ORLY, PAYX, PCAR, URBN, VRTX, XEL | 12 | 2,400 | 824 | 12.4% | 1,662 | 9.1% | +3.3 |
| 2019–22 | 1 | ADI, AMD, AVGO, BHF, COO, CPRT, HBAN, HON, HSIC, HST, ISRG, JKHY, LIN, LRCX, MNST, NTRS, ROST, VRSK, VRSN, ZION | 19 | 3,800 | 2,972 | 21.9% | 3,350 | 16.5% | +5.4 |
| 2023–26 | 1 | ADP, AMAT, CHTR, COST, CPB, FISV, GOOGL, ILMN, LUMN, MU, NTAP, NWL, NWSA, QCOM, STX, TER, TMUS, TROW, UAL, VRSN | 19 | 3,800 | 6,131 | 33.4% | 7,328 | 30.4% | +3.0 |
| 2007–10 | 2 | AAPL, ADP, ADSK, AMAT, COST, CTAS, CTSH, FISV, GT, HBAN, LIN, MAT, NWL, PEP, SANM, SBUX, TROW, VTRS, WMT, ZION | 19 | 3,800 | 766 | 7.0% | 662 | 3.9% | +3.1 |
| 2011–14 | 2 | ADP, AEP, CINF, FAST, GOOGL, HON, HST, MCHP, MU, NTAP, NTRS, NVDA, ORLY, PAYX, PCAR, PFG, URBN, VIAV, WMT, WYNN | 10 | 2,000 | 1,912 | 22.9% | 3,074 | 15.3% | +7.5 |
| 2015–18 | 2 | AAPL, AMAT, BKR, CHRW, CME, DLTR, FAST, GOOGL, HST, KLAC, MCHP, NTRS, NVDA, PCAR, REGN, ROP, TSCO, URBN, VTRS, XRAY | 14 | 2,800 | 529 | 7.3% | 2,179 | 11.5% | -4.2 |
| 2019–22 | 2 | AAPL, ADP, AMD, BKR, CME, CSX, FANG, GILD, HST, ILMN, KMB, LUMN, MAR, NFLX, NWL, ORLY, PYPL, SNPS, TROW, VRSN | 19 | 3,800 | 2,000 | 14.2% | 2,613 | 13.4% | +0.8 |
| 2023–26 | 2 | AAPL, ACGL, AVGO, BKNG, CMCSA, CTAS, EQIX, EXPE, FSLR, GILD, INTC, MDLZ, NDSN, PCAR, TMUS, ULTA, VRSN, WYNN, XRAY, ZION | 15 | 3,000 | 1,306 | 13.2% | 3,458 | 17.2% | -4.0 |
| 2007–10 | 3 | ADSK, AMZN, BIIB, CMCSA, CME, CPB, GOOGL, HBAN, INTC, KLAC, MAT, NWL, PCAR, PFG, QCOM, SLM, VRSN, WMT, XEL, ZION | 18 | 3,600 | 734 | 6.7% | 585 | 3.5% | +3.3 |
| 2011–14 | 3 | AAPL, AMAT, APA, BKR, CINF, CPB, EXC, EXPE, FISV, GEN, HON, MAR, MCHP, PCAR, PEP, ROST, SLM, TER, VIAV, WDC | 13 | 2,600 | 2,405 | 23.9% | 3,307 | 16.3% | +7.6 |
| 2015–18 | 3 | ADI, ADSK, AEP, APA, BKNG, CME, CPB, CTAS, FFIV, FSLR, GM, INTU, KDP, LIN, MNST, MU, NTRS, ROP, SBUX, WYNN | 11 | 2,200 | 450 | 7.4% | 1,980 | 10.6% | -3.2 |
| 2019–22 | 3 | AAPL, ADBE, AEP, BIIB, CHTR, FANG, FFIV, GILD, GT, HAS, INTU, ISRG, KLAC, MNST, NDAQ, REG, STX, TTWO, XRAY, XRX | 20 | 4,000 | 1,797 | 13.0% | 2,453 | 12.7% | +0.3 |
| 2023–26 | 3 | AKAM, AMZN, BKNG, CDNS, CPB, FANG, HAS, KMB, MRNA, NTRS, NVDA, PEP, PYPL, ROP, SBAC, TRMB, VRSK, VRSN, WDC, WTW | 19 | 3,800 | 3,287 | 25.6% | 5,743 | 25.5% | +0.1 |
| 2007–10 | 4 | ADBE, ADP, BKR, CMCSA, CPB, CSX, CTAS, CTSH, EXC, HAS, LIN, MAT, MSFT, NVDA, NWL, PAYX, SANM, SBUX, VIAV, VTRS | 20 | 4,000 | 788 | 6.8% | 309 | 1.9% | +5.0 |
| 2011–14 | 4 | AKAM, AMZN, CMCSA, EBAY, EXC, FAST, GILD, MAR, MSFT, NFLX, NTAP, NVDA, NWL, PFG, QCOM, TXN, URBN, VIAV, WYNN, XRAY | 12 | 2,400 | 3,004 | 28.7% | 3,207 | 15.9% | +12.8 |
| 2015–18 | 4 | AKAM, AMAT, AMGN, AMZN, CINF, CMCSA, GOOGL, INTC, KDP, KLAC, META, MSFT, NTAP, NWSA, ROP, ROST, SBUX, TRIP, URBN, XRX | 8 | 1,600 | 743 | 13.2% | 2,566 | 13.2% | -0.1 |
| 2019–22 | 4 | ALGN, AMD, APA, AVGO, BKNG, CINF, CSX, CTSH, EVRG, FTNT, GOOGL, HAS, HLT, KLAC, MCHP, ROST, SBAC, SNPS, TROW, TXN | 19 | 3,800 | 2,865 | 21.4% | 4,000 | 18.9% | +2.4 |
| 2023–26 | 4 | AAPL, ACGL, AEP, AMZN, FAST, GEN, GOOGL, HAS, INTU, KLAC, MKTX, MSFT, NTAP, NWSA, ON, PEP, REGN, ROP, SWKS, ZBRA | 17 | 3,400 | 2,534 | 18.0% | 3,457 | 17.2% | +0.8 |
| 2007–10 | 5 | ADI, AEP, AMD, CINF, CME, CSCO, CTAS, EBAY, GEN, GOOGL, INTU, LUMN, MSFT, MU, NVDA, QCOM, SANM, SBUX, WEN, XEL | 19 | 3,800 | 106 | 0.9% | -360 | -2.3% | +3.3 |
| 2011–14 | 5 | ADBE, ADP, AMZN, CHRW, CMCSA, COST, CSCO, FAST, FFIV, HAS, HON, LIN, NFLX, NTRS, NWL, PFG, SLM, TXN, URBN, WMT | 12 | 2,400 | 2,767 | 26.7% | 3,070 | 15.3% | +11.4 |
| 2015–18 | 5 | ADSK, AMGN, AMZN, BKNG, CMCSA, CME, CTAS, EXC, GOOGL, ISRG, KLAC, MAT, NTAP, NWL, ORLY, PCAR, PEP, ROP, TRIP, TSCO | 11 | 2,200 | 957 | 14.1% | 2,714 | 13.8% | +0.2 |
| 2019–22 | 5 | AAL, ADP, AMAT, BHF, BKNG, CDNS, COO, CPRT, CSCO, EBAY, FAST, INTC, JKHY, KLAC, LKQ, LNT, NWL, ROP, UAL, XEL | 17 | 3,400 | 1,895 | 15.2% | 3,101 | 15.5% | -0.3 |
| 2023–26 | 5 | AEP, AMD, AMGN, APA, CME, CPRT, FANG, FAST, FTNT, GILD, HST, INTU, KDP, MAR, MNST, MRNA, NTRS, REG, REGN, TTWO | 15 | 3,000 | 3,345 | 24.9% | 4,458 | 21.0% | +3.9 |
