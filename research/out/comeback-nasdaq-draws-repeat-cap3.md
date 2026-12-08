# The comeback on random Nasdaq lists, repeat comebacks

From `research/nasdaq_draws.py` (seed 20261208). Per 4-year period, 5 random lists of 20 stocks from the drawable S&P 500 members listed on the Nasdaq (Yahoo's exchange today). The comeback rules of `settings/comeback-leaders-8y-refresh27m.json`, every signal paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. 2023–26 ends on the last price.

**Repeat comebacks:** a comeback ends with its trade, and the stock stays watched: a new beatdown (a close 30% below its highest close since the buy, and below the SMA 200), then a new turn, buys again, 200 each time, at most 3 a stock. *Buys* counts every trade.

## Each period, the average of the draws

| Period | Nasdaq members | Buys | Put in | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | Bought at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 67 | 46.0 | 9,200 | 14.9% | 2.8% | 5 of 5 | 3,778 | 483 |
| 2011–14 | 85 | 18.6 | 3,720 | 31.7% | 16.3% | 5 of 5 | 4,533 | 3,321 |
| 2015–18 | 93 | 18.2 | 3,640 | 10.9% | 11.6% | 1 of 5 | 1,042 | 2,220 |
| 2019–22 | 122 | 40.2 | 8,040 | 17.5% | 15.4% | 4 of 5 | 3,486 | 3,103 |
| 2023–26 | 142 | 36.8 | 7,360 | 28.4% | 22.3% | 5 of 5 | 6,615 | 4,889 |
| All |  | 32.0 |  | 20.7% | 13.7% | 20 of 25 |  |  |

## Against the Nasdaq (QQQ)

*QQQ at the start*: 4,000 (a list's worth) bought at the period's first close and held. *QQQ, same days*: each comeback buy's money put in QQQ that day instead. Averages of the draws.

| Period | QQQ at the start: IRR | Profit | Comeback: IRR | QQQ, same days: IRR | Comeback ahead | Comeback: profit | QQQ, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | 6.5% | 1,136 | 14.9% | 16.3% | 1 of 5 | 3,778 | 4,177 |
| 2011–14 | 18.3% | 3,823 | 31.7% | 22.3% | 5 of 5 | 4,533 | 2,917 |
| 2015–18 | 11.7% | 2,218 | 10.9% | 12.7% | 1 of 5 | 1,042 | 1,247 |
| 2019–22 | 15.2% | 3,044 | 17.5% | 10.8% | 5 of 5 | 3,486 | 2,051 |
| 2023–26 | 26.6% | 6,090 | 28.4% | 21.3% | 3 of 5 | 6,615 | 4,323 |

## Each draw

| Period | Draw | Stocks | Buys | Put in | Profit | Comeback: IRR | At the start: profit | At the start: IRR | Points |
|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 1 | AAPL, ADI, AMD, AMGN, BIIB, CME, COST, CSX, CTAS, EBAY, FISV, GILD, HAS, HON, INTU, MAT, QCOM, SLM, VRSN, VTRS | 43 | 8,600 | 3,643 | 15.6% | 1,220 | 6.9% | +8.7 |
| 2011–14 | 1 | AAPL, ADI, ADSK, AKAM, APA, CPB, CTSH, GILD, GT, HAS, INTC, KLAC, LUMN, MSFT, MU, ROP, TER, URBN, VTRS, XEL | 19 | 3,800 | 5,945 | 39.3% | 3,946 | 18.7% | +20.5 |
| 2015–18 | 1 | ADSK, AEP, AKAM, AMGN, BKNG, CHRW, CINF, CTAS, EXC, GEN, ISRG, LUMN, NTRS, NWL, ORLY, PAYX, PCAR, URBN, VRTX, XEL | 18 | 3,600 | 1,477 | 16.0% | 1,662 | 9.1% | +7.0 |
| 2019–22 | 1 | ADI, AMD, AVGO, BHF, COO, CPRT, HBAN, HON, HSIC, HST, ISRG, JKHY, LIN, LRCX, MNST, NTRS, ROST, VRSK, VRSN, ZION | 37 | 7,400 | 3,654 | 21.2% | 3,350 | 16.5% | +4.8 |
| 2023–26 | 1 | ADP, AMAT, CHTR, COST, CPB, FISV, GOOGL, ILMN, LUMN, MU, NTAP, NWL, NWSA, QCOM, STX, TER, TMUS, TROW, UAL, VRSN | 45 | 9,000 | 12,646 | 41.3% | 7,328 | 30.4% | +10.9 |
| 2007–10 | 2 | AAPL, ADP, ADSK, AMAT, COST, CTAS, CTSH, FISV, GT, HBAN, LIN, MAT, NWL, PEP, SANM, SBUX, TROW, VTRS, WMT, ZION | 44 | 8,800 | 4,722 | 18.7% | 662 | 3.9% | +14.8 |
| 2011–14 | 2 | ADP, AEP, CINF, FAST, GOOGL, HON, HST, MCHP, MU, NTAP, NTRS, NVDA, ORLY, PAYX, PCAR, PFG, URBN, VIAV, WMT, WYNN | 17 | 3,400 | 4,493 | 32.3% | 3,074 | 15.3% | +16.9 |
| 2015–18 | 2 | AAPL, AMAT, BKR, CHRW, CME, DLTR, FAST, GOOGL, HST, KLAC, MCHP, NTRS, NVDA, PCAR, REGN, ROP, TSCO, URBN, VTRS, XRAY | 23 | 4,600 | 456 | 4.5% | 2,179 | 11.5% | -7.0 |
| 2019–22 | 2 | AAPL, ADP, AMD, BKR, CME, CSX, FANG, GILD, HST, ILMN, KMB, LUMN, MAR, NFLX, NWL, ORLY, PYPL, SNPS, TROW, VRSN | 42 | 8,400 | 3,681 | 15.5% | 2,613 | 13.4% | +2.1 |
| 2023–26 | 2 | AAPL, ACGL, AVGO, BKNG, CMCSA, CTAS, EQIX, EXPE, FSLR, GILD, INTC, MDLZ, NDSN, PCAR, TMUS, ULTA, VRSN, WYNN, XRAY, ZION | 35 | 7,000 | 2,947 | 17.4% | 3,458 | 17.2% | +0.2 |
| 2007–10 | 3 | ADSK, AMZN, BIIB, CMCSA, CME, CPB, GOOGL, HBAN, INTC, KLAC, MAT, NWL, PCAR, PFG, QCOM, SLM, VRSN, WMT, XEL, ZION | 48 | 9,600 | 4,371 | 16.6% | 585 | 3.5% | +13.2 |
| 2011–14 | 3 | AAPL, AMAT, APA, BKR, CINF, CPB, EXC, EXPE, FISV, GEN, HON, MAR, MCHP, PCAR, PEP, ROST, SLM, TER, VIAV, WDC | 24 | 4,800 | 4,160 | 27.1% | 3,307 | 16.3% | +10.8 |
| 2015–18 | 3 | ADI, ADSK, AEP, APA, BKNG, CME, CPB, CTAS, FFIV, FSLR, GM, INTU, KDP, LIN, MNST, MU, NTRS, ROP, SBUX, WYNN | 20 | 4,000 | 1,246 | 10.0% | 1,980 | 10.6% | -0.6 |
| 2019–22 | 3 | AAPL, ADBE, AEP, BIIB, CHTR, FANG, FFIV, GILD, GT, HAS, INTU, ISRG, KLAC, MNST, NDAQ, REG, STX, TTWO, XRAY, XRX | 44 | 8,800 | 3,161 | 14.9% | 2,453 | 12.7% | +2.1 |
| 2023–26 | 3 | AKAM, AMZN, BKNG, CDNS, CPB, FANG, HAS, KMB, MRNA, NTRS, NVDA, PEP, PYPL, ROP, SBAC, TRMB, VRSK, VRSN, WDC, WTW | 39 | 7,800 | 6,733 | 31.0% | 5,743 | 25.5% | +5.5 |
| 2007–10 | 4 | ADBE, ADP, BKR, CMCSA, CPB, CSX, CTAS, CTSH, EXC, HAS, LIN, MAT, MSFT, NVDA, NWL, PAYX, SANM, SBUX, VIAV, VTRS | 47 | 9,400 | 4,131 | 15.7% | 309 | 1.9% | +13.9 |
| 2011–14 | 4 | AKAM, AMZN, CMCSA, EBAY, EXC, FAST, GILD, MAR, MSFT, NFLX, NTAP, NVDA, NWL, PFG, QCOM, TXN, URBN, VIAV, WYNN, XRAY | 18 | 3,600 | 4,285 | 30.0% | 3,207 | 15.9% | +14.2 |
| 2015–18 | 4 | AKAM, AMAT, AMGN, AMZN, CINF, CMCSA, GOOGL, INTC, KDP, KLAC, META, MSFT, NTAP, NWSA, ROP, ROST, SBUX, TRIP, URBN, XRX | 13 | 2,600 | 866 | 12.0% | 2,566 | 13.2% | -1.2 |
| 2019–22 | 4 | ALGN, AMD, APA, AVGO, BKNG, CINF, CSX, CTSH, EVRG, FTNT, GOOGL, HAS, HLT, KLAC, MCHP, ROST, SBAC, SNPS, TROW, TXN | 40 | 8,000 | 4,298 | 22.5% | 4,000 | 18.9% | +3.5 |
| 2023–26 | 4 | AAPL, ACGL, AEP, AMZN, FAST, GEN, GOOGL, HAS, INTU, KLAC, MKTX, MSFT, NTAP, NWSA, ON, PEP, REGN, ROP, SWKS, ZBRA | 36 | 7,200 | 3,784 | 18.6% | 3,457 | 17.2% | +1.4 |
| 2007–10 | 5 | ADI, AEP, AMD, CINF, CME, CSCO, CTAS, EBAY, GEN, GOOGL, INTU, LUMN, MSFT, MU, NVDA, QCOM, SANM, SBUX, WEN, XEL | 48 | 9,600 | 2,022 | 7.8% | -360 | -2.3% | +10.1 |
| 2011–14 | 5 | ADBE, ADP, AMZN, CHRW, CMCSA, COST, CSCO, FAST, FFIV, HAS, HON, LIN, NFLX, NTRS, NWL, PFG, SLM, TXN, URBN, WMT | 15 | 3,000 | 3,785 | 29.7% | 3,070 | 15.3% | +14.4 |
| 2015–18 | 5 | ADSK, AMGN, AMZN, BKNG, CMCSA, CME, CTAS, EXC, GOOGL, ISRG, KLAC, MAT, NTAP, NWL, ORLY, PCAR, PEP, ROP, TRIP, TSCO | 17 | 3,400 | 1,163 | 12.1% | 2,714 | 13.8% | -1.8 |
| 2019–22 | 5 | AAL, ADP, AMAT, BHF, BKNG, CDNS, COO, CPRT, CSCO, EBAY, FAST, INTC, JKHY, KLAC, LKQ, LNT, NWL, ROP, UAL, XEL | 38 | 7,600 | 2,636 | 13.4% | 3,101 | 15.5% | -2.0 |
| 2023–26 | 5 | AEP, AMD, AMGN, APA, CME, CPRT, FANG, FAST, FTNT, GILD, HST, INTU, KDP, MAR, MNST, MRNA, NTRS, REG, REGN, TTWO | 29 | 5,800 | 6,965 | 33.5% | 4,458 | 21.0% | +12.4 |
