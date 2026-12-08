# The comeback on random Nasdaq lists, repeat comebacks

From `research/nasdaq_draws.py` (seed 20261208). Per 4-year period, 5 random lists of 20 stocks from the drawable S&P 500 members listed on the Nasdaq (Yahoo's exchange today). The comeback rules of `settings/comeback-leaders-8y-refresh27m.json`, every signal paid, 200 a buy, one buy a stock. Against: 200 of each stock on the list bought at the period's first close and held. Fee and spread 0.1% each on both. IRR: money-weighted on the money put in, a year. 2023–26 ends on the last price.

**Repeat comebacks:** a comeback ends with its trade, and the stock stays watched: a new beatdown (a close 30% below its highest close since the buy, and below the SMA 200), then a new turn, buys again, 200 each time. *Buys* counts every trade.

## Each period, the average of the draws

| Period | Nasdaq members | Buys | Put in | Comeback: IRR | Bought at the start: IRR | Comeback ahead | Comeback: profit | Bought at the start: profit |
|---|---|---|---|---|---|---|---|---|
| 2007–10 | 67 | 61.2 | 12,240 | 21.9% | 2.8% | 5 of 5 | 6,948 | 483 |
| 2011–14 | 85 | 19.4 | 3,880 | 31.8% | 16.3% | 5 of 5 | 4,581 | 3,321 |
| 2015–18 | 93 | 21.0 | 4,200 | 10.8% | 11.6% | 2 of 5 | 1,073 | 2,220 |
| 2019–22 | 122 | 48.0 | 9,600 | 20.3% | 15.4% | 4 of 5 | 4,545 | 3,103 |
| 2023–26 | 142 | 44.8 | 8,960 | 33.9% | 22.3% | 5 of 5 | 8,891 | 4,889 |
| All |  | 38.9 |  | 23.8% | 13.7% | 21 of 25 |  |  |

## Against the Nasdaq (QQQ)

*QQQ at the start*: 4,000 (a list's worth) bought at the period's first close and held. *QQQ, same days*: each comeback buy's money put in QQQ that day instead. Averages of the draws.

| Period | QQQ at the start: IRR | Profit | Comeback: IRR | QQQ, same days: IRR | Comeback ahead | Comeback: profit | QQQ, same days: profit |
|---|---|---|---|---|---|---|---|
| 2007–10 | 6.5% | 1,136 | 21.9% | 18.6% | 5 of 5 | 6,948 | 5,764 |
| 2011–14 | 18.3% | 3,823 | 31.8% | 22.3% | 5 of 5 | 4,581 | 2,938 |
| 2015–18 | 11.7% | 2,218 | 10.8% | 12.2% | 2 of 5 | 1,073 | 1,259 |
| 2019–22 | 15.2% | 3,044 | 20.3% | 9.4% | 5 of 5 | 4,545 | 1,899 |
| 2023–26 | 26.6% | 6,090 | 33.9% | 20.8% | 3 of 5 | 8,891 | 4,485 |

## Each draw

| Period | Draw | Stocks | Buys | Put in | Profit | Comeback: IRR | At the start: profit | At the start: IRR | Points |
|---|---|---|---|---|---|---|---|---|---|
| 2007–10 | 1 | AAPL, ADI, AMD, AMGN, BIIB, CME, COST, CSX, CTAS, EBAY, FISV, GILD, HAS, HON, INTU, MAT, QCOM, SLM, VRSN, VTRS | 50 | 10,000 | 4,753 | 18.1% | 1,220 | 6.9% | +11.2 |
| 2011–14 | 1 | AAPL, ADI, ADSK, AKAM, APA, CPB, CTSH, GILD, GT, HAS, INTC, KLAC, LUMN, MSFT, MU, ROP, TER, URBN, VTRS, XEL | 19 | 3,800 | 5,945 | 39.3% | 3,946 | 18.7% | +20.5 |
| 2015–18 | 1 | ADSK, AEP, AKAM, AMGN, BKNG, CHRW, CINF, CTAS, EXC, GEN, ISRG, LUMN, NTRS, NWL, ORLY, PAYX, PCAR, URBN, VRTX, XEL | 18 | 3,600 | 1,477 | 16.0% | 1,662 | 9.1% | +7.0 |
| 2019–22 | 1 | ADI, AMD, AVGO, BHF, COO, CPRT, HBAN, HON, HSIC, HST, ISRG, JKHY, LIN, LRCX, MNST, NTRS, ROST, VRSK, VRSN, ZION | 40 | 8,000 | 3,617 | 20.9% | 3,350 | 16.5% | +4.4 |
| 2023–26 | 1 | ADP, AMAT, CHTR, COST, CPB, FISV, GOOGL, ILMN, LUMN, MU, NTAP, NWL, NWSA, QCOM, STX, TER, TMUS, TROW, UAL, VRSN | 59 | 11,800 | 13,824 | 41.8% | 7,328 | 30.4% | +11.4 |
| 2007–10 | 2 | AAPL, ADP, ADSK, AMAT, COST, CTAS, CTSH, FISV, GT, HBAN, LIN, MAT, NWL, PEP, SANM, SBUX, TROW, VTRS, WMT, ZION | 61 | 12,200 | 8,362 | 26.3% | 662 | 3.9% | +22.4 |
| 2011–14 | 2 | ADP, AEP, CINF, FAST, GOOGL, HON, HST, MCHP, MU, NTAP, NTRS, NVDA, ORLY, PAYX, PCAR, PFG, URBN, VIAV, WMT, WYNN | 18 | 3,600 | 4,527 | 32.4% | 3,074 | 15.3% | +17.0 |
| 2015–18 | 2 | AAPL, AMAT, BKR, CHRW, CME, DLTR, FAST, GOOGL, HST, KLAC, MCHP, NTRS, NVDA, PCAR, REGN, ROP, TSCO, URBN, VTRS, XRAY | 26 | 5,200 | 285 | 2.7% | 2,179 | 11.5% | -8.8 |
| 2019–22 | 2 | AAPL, ADP, AMD, BKR, CME, CSX, FANG, GILD, HST, ILMN, KMB, LUMN, MAR, NFLX, NWL, ORLY, PYPL, SNPS, TROW, VRSN | 52 | 10,400 | 5,209 | 19.7% | 2,613 | 13.4% | +6.3 |
| 2023–26 | 2 | AAPL, ACGL, AVGO, BKNG, CMCSA, CTAS, EQIX, EXPE, FSLR, GILD, INTC, MDLZ, NDSN, PCAR, TMUS, ULTA, VRSN, WYNN, XRAY, ZION | 43 | 8,600 | 3,239 | 17.9% | 3,458 | 17.2% | +0.7 |
| 2007–10 | 3 | ADSK, AMZN, BIIB, CMCSA, CME, CPB, GOOGL, HBAN, INTC, KLAC, MAT, NWL, PCAR, PFG, QCOM, SLM, VRSN, WMT, XEL, ZION | 65 | 13,000 | 7,068 | 21.4% | 585 | 3.5% | +18.0 |
| 2011–14 | 3 | AAPL, AMAT, APA, BKR, CINF, CPB, EXC, EXPE, FISV, GEN, HON, MAR, MCHP, PCAR, PEP, ROST, SLM, TER, VIAV, WDC | 25 | 5,000 | 4,193 | 27.2% | 3,307 | 16.3% | +10.9 |
| 2015–18 | 3 | ADI, ADSK, AEP, APA, BKNG, CME, CPB, CTAS, FFIV, FSLR, GM, INTU, KDP, LIN, MNST, MU, NTRS, ROP, SBUX, WYNN | 26 | 5,200 | 1,256 | 9.4% | 1,980 | 10.6% | -1.2 |
| 2019–22 | 3 | AAPL, ADBE, AEP, BIIB, CHTR, FANG, FFIV, GILD, GT, HAS, INTU, ISRG, KLAC, MNST, NDAQ, REG, STX, TTWO, XRAY, XRX | 51 | 10,200 | 4,688 | 19.7% | 2,453 | 12.7% | +6.9 |
| 2023–26 | 3 | AKAM, AMZN, BKNG, CDNS, CPB, FANG, HAS, KMB, MRNA, NTRS, NVDA, PEP, PYPL, ROP, SBAC, TRMB, VRSK, VRSN, WDC, WTW | 46 | 9,200 | 11,490 | 44.4% | 5,743 | 25.5% | +18.9 |
| 2007–10 | 4 | ADBE, ADP, BKR, CMCSA, CPB, CSX, CTAS, CTSH, EXC, HAS, LIN, MAT, MSFT, NVDA, NWL, PAYX, SANM, SBUX, VIAV, VTRS | 61 | 12,200 | 8,246 | 25.7% | 309 | 1.9% | +23.8 |
| 2011–14 | 4 | AKAM, AMZN, CMCSA, EBAY, EXC, FAST, GILD, MAR, MSFT, NFLX, NTAP, NVDA, NWL, PFG, QCOM, TXN, URBN, VIAV, WYNN, XRAY | 19 | 3,800 | 4,319 | 30.1% | 3,207 | 15.9% | +14.2 |
| 2015–18 | 4 | AKAM, AMAT, AMGN, AMZN, CINF, CMCSA, GOOGL, INTC, KDP, KLAC, META, MSFT, NTAP, NWSA, ROP, ROST, SBUX, TRIP, URBN, XRX | 15 | 3,000 | 1,053 | 13.5% | 2,566 | 13.2% | +0.3 |
| 2019–22 | 4 | ALGN, AMD, APA, AVGO, BKNG, CINF, CSX, CTSH, EVRG, FTNT, GOOGL, HAS, HLT, KLAC, MCHP, ROST, SBAC, SNPS, TROW, TXN | 49 | 9,800 | 6,656 | 29.8% | 4,000 | 18.9% | +10.8 |
| 2023–26 | 4 | AAPL, ACGL, AEP, AMZN, FAST, GEN, GOOGL, HAS, INTU, KLAC, MKTX, MSFT, NTAP, NWSA, ON, PEP, REGN, ROP, SWKS, ZBRA | 42 | 8,400 | 3,910 | 18.4% | 3,457 | 17.2% | +1.2 |
| 2007–10 | 5 | ADI, AEP, AMD, CINF, CME, CSCO, CTAS, EBAY, GEN, GOOGL, INTU, LUMN, MSFT, MU, NVDA, QCOM, SANM, SBUX, WEN, XEL | 69 | 13,800 | 6,310 | 18.0% | -360 | -2.3% | +20.3 |
| 2011–14 | 5 | ADBE, ADP, AMZN, CHRW, CMCSA, COST, CSCO, FAST, FFIV, HAS, HON, LIN, NFLX, NTRS, NWL, PFG, SLM, TXN, URBN, WMT | 16 | 3,200 | 3,921 | 29.9% | 3,070 | 15.3% | +14.6 |
| 2015–18 | 5 | ADSK, AMGN, AMZN, BKNG, CMCSA, CME, CTAS, EXC, GOOGL, ISRG, KLAC, MAT, NTAP, NWL, ORLY, PCAR, PEP, ROP, TRIP, TSCO | 20 | 4,000 | 1,292 | 12.5% | 2,714 | 13.8% | -1.3 |
| 2019–22 | 5 | AAL, ADP, AMAT, BHF, BKNG, CDNS, COO, CPRT, CSCO, EBAY, FAST, INTC, JKHY, KLAC, LKQ, LNT, NWL, ROP, UAL, XEL | 48 | 9,600 | 2,552 | 11.6% | 3,101 | 15.5% | -3.9 |
| 2023–26 | 5 | AEP, AMD, AMGN, APA, CME, CPRT, FANG, FAST, FTNT, GILD, HST, INTU, KDP, MAR, MNST, MRNA, NTRS, REG, REGN, TTWO | 34 | 6,800 | 11,991 | 47.2% | 4,458 | 21.0% | +26.2 |
