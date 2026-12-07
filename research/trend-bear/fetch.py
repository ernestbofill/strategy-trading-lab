"""Download the Nasdaq price files the study reads: Yahoo's daily chart JSON, one file per symbol.

Usage: python3 fetch.py DIR. Writes DIR/QQQ.json, DIR/NDX.json (^NDX) and DIR/IXIC.json (^IXIC), all history to today.
The data folder is gitignored: Yahoo's prices are not ours to commit.
"""
import sys, time, urllib.request

SYMBOLS = {'QQQ': 'QQQ', 'NDX': '%5ENDX', 'IXIC': '%5EIXIC'}
URL = 'https://query2.finance.yahoo.com/v8/finance/chart/{}?period1=0&period2={}&interval=1d&events=div%2Csplit'

out = sys.argv[1]
for name, symbol in SYMBOLS.items():
    req = urllib.request.Request(URL.format(symbol, int(time.time())), headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as r, open(f'{out}/{name}.json', 'wb') as f:
        f.write(r.read())
    print(name, 'ok')
    time.sleep(1)
