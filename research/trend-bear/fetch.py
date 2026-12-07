"""Download the price files the studies read: Yahoo's daily chart JSON, one file per symbol.

Usage: python3 fetch.py DIR. Writes DIR/<name>.json for each symbol below, all history to today. KODEX200, EWY, NIKKEI_ETF,
EWJ and KWEB are only cross-checks (README); EUR* are the exchange rates for `periods.py --eur`.
The data folder is gitignored: Yahoo's prices are not ours to commit.
"""
import sys, time, urllib.request

SYMBOLS = {'QQQ': 'QQQ', 'NDX': '%5ENDX', 'IXIC': '%5EIXIC', 'SPY': 'SPY', 'GDAXI': '%5EGDAXI', 'TECDAX': '%5ETECDAX', 'KS11': '%5EKS11',
           'N225': '%5EN225', 'EXV3': 'EXV3.DE', 'CQQQ': 'CQQQ', 'KODEX200': '069500.KS', 'EWY': 'EWY', 'NIKKEI_ETF': '1321.T',
           'EWJ': 'EWJ', 'KWEB': 'KWEB', 'EURUSD': 'EURUSD%3DX', 'EURJPY': 'EURJPY%3DX', 'EURKRW': 'EURKRW%3DX',
           'EURDKK': 'EURDKK%3DX'}
# Denmark's OMX Copenhagen 20 isn't on Yahoo before 2016: Nasdaq's index site exports it (an Excel file) from 2008-11-17.
OMXC20 = ('https://indexes.nasdaqomx.com/Index/ExportHistory/OMXC20?startDate=2008-01-01T00:00:00.000'
          '&endDate={}T00:00:00.000&timeOfDay=EOD')
URL = 'https://query2.finance.yahoo.com/v8/finance/chart/{}?period1=0&period2={}&interval=1d&events=div%2Csplit'

out = sys.argv[1]
for name, symbol in SYMBOLS.items():
    req = urllib.request.Request(URL.format(symbol, int(time.time())), headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as r, open(f'{out}/{name}.json', 'wb') as f:
        f.write(r.read())
    print(name, 'ok')
    time.sleep(1)
req = urllib.request.Request(OMXC20.format(time.strftime('%Y-%m-%d')), headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as r, open(f'{out}/OMXC20.xlsx', 'wb') as f:
    f.write(r.read())
print('OMXC20 ok')
