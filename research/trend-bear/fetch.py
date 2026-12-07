"""Download the price files the studies read: Yahoo's daily chart JSON, one file per symbol.

Usage: python3 fetch.py DIR. Writes DIR/<name>.json for each symbol below, all history to today. KODEX200 and EWY are only
the cross-check of KOSPI's 2026 prices (README, *KOSPI's data*).
The data folder is gitignored: Yahoo's prices are not ours to commit.
"""
import sys, time, urllib.request

SYMBOLS = {'QQQ': 'QQQ', 'NDX': '%5ENDX', 'IXIC': '%5EIXIC', 'SPY': 'SPY', 'GDAXI': '%5EGDAXI', 'KS11': '%5EKS11',
           'KODEX200': '069500.KS', 'EWY': 'EWY'}
URL = 'https://query2.finance.yahoo.com/v8/finance/chart/{}?period1=0&period2={}&interval=1d&events=div%2Csplit'

out = sys.argv[1]
for name, symbol in SYMBOLS.items():
    req = urllib.request.Request(URL.format(symbol, int(time.time())), headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as r, open(f'{out}/{name}.json', 'wb') as f:
        f.write(r.read())
    print(name, 'ok')
    time.sleep(1)
