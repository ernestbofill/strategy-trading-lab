"""Shared data for the research scripts: the S&P 500 membership the backend uses, Yahoo prices and industries (cached), periods.

Mirrors the backend's rules (backend/src/StrategyTradingLab.Api/Backtest): Sp500Membership.cs for symbols and names,
BacktestData.cs for eligibility and traded value, BacktestPeriods.cs for the periods. A study, not the engine.
"""
import csv, datetime as dt, gzip, json, os, re, sys, time, unicodedata, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = REPO / 'backend/src/StrategyTradingLab.Api/Backtest/Data'
CACHE = ROOT / 'data'
OUT = ROOT / 'out'
D = dt.date


def rows(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def day(s):
    return D.fromisoformat(s) if s else None


# ---------- periods (BacktestPeriods.cs) ----------

def periods(today=None, years=20, length=4, step=None, count=None, step_months=None):
    """Periods of `length` years back from today: back to back over `years`, or `count` of them starting `step` years (or
    `step_months` months) apart (overlapping when shorter than the length), the last one ending this year."""
    today = today or D.today()
    last = D(today.year - length + 1, 1, 1)
    if step or step_months:
        months = step_months or step * 12
        starts = [add_months(last, -months * (count - 1 - n)) for n in range(count)]
    else:
        starts = [D(today.year - years + 1 + n * length, 1, 1) for n in range(years // length)]
    out = []
    for start in starts:
        end = add_months(start, length * 12) - dt.timedelta(days=1)
        out.append(dict(label=f'{start.year}–{end.year % 100:02d}', start=start, end=min(end, today), warm=add_months(start, -15),
                        partial=end > today))
    return out


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return D(d.year + y, mo + 1, 1)


# ---------- membership (Sp500Membership.cs) ----------

class Membership:
    def __init__(self):
        self.intervals = [(r['ticker'], day(r['start']), day(r['end'])) for r in rows('sp500-membership.csv')]
        self.current = {r['ticker']: r['name'] for r in rows('wikipedia-current.csv')}
        self.changes = [(day(r['date']), r['added'] or None, r['added_name'] or None, r['removed'] or None, r['removed_name'] or None)
                        for r in rows('wikipedia-changes.csv')]
        self.map = [(r['ticker'], day(r['until']), r['yahoo'] or None, r['note']) for r in rows('symbol-map.csv')]
        self.sectors = {r['symbol']: r['sector'] for r in rows('sectors.csv')}
        with open(ROOT / 'industries.csv', newline='', encoding='utf-8') as f:
            self.industries = {r['symbol']: r['industry'] for r in csv.DictReader(f)}

    def on(self, date):
        return sorted({t for t, s, e in self.intervals if s <= date and (e is None or date < e)})

    def wikipedia_name(self, ticker, date):
        removed = sorted((c for c in self.changes if c[3] == ticker and c[0] > date), key=lambda c: c[0])
        if removed:
            return removed[0][4]
        if ticker in self.current:
            return self.current[ticker]
        added = sorted((c for c in self.changes if c[1] == ticker and c[0] <= date), key=lambda c: c[0], reverse=True)
        return added[0][2] if added else None

    def company(self, ticker, date):
        name = self.wikipedia_name(ticker, date)
        return re.sub(r'\s*\(Class [A-Z]\)', '', name, flags=re.I).strip().lower() if name else ticker

    def resolve(self, ticker, date):
        """(yahoo symbol or None, note or None)."""
        hits = sorted((m for m in self.map if m[0] == ticker and (m[1] is None or date < m[1])), key=lambda m: m[1] or D.max)
        return (ticker.replace('.', '-'), None) if not hits else (hits[0][2], hits[0][3])


NOISE = {'inc', 'incorporated', 'corp', 'corporation', 'co', 'company', 'the', 'plc', 'ltd', 'limited', 'group', 'holdings', 'holding',
         'class', 'sa', 'nv', 'and', 'com', 'trust'}


def names_match(a, b):
    def words(name):
        out = []
        for c in unicodedata.normalize('NFD', name).lower():
            if c.isalnum():
                out.append(c)
            elif unicodedata.category(c) != 'Mn':
                out.append(' and ' if c == '&' else '' if c == '.' else ' ')
        return [w for w in ''.join(out).split() if w not in NOISE]
    x, y = words(a), words(b)
    if not x or not y:
        return True
    jx, jy = ''.join(x), ''.join(y)
    key = lambda ws, j: ws[0] if len(ws[0]) >= 3 else j[:3]
    return jx.startswith(key(y, jy)) or jy.startswith(key(x, jx))


# ---------- Yahoo (cached under research/data/yahoo) ----------

UA = {'User-Agent': 'Mozilla/5.0'}
PAUSE = 0.25


def _get(url, path, stale=lambda body: False):
    """The JSON at url, cached in path (fetched again when stale(cached) says so). A 4xx other than 401/403/408/429 is Yahoo's
    answer about the symbol and is cached too."""
    if path.exists():
        body = json.loads(path.read_text(encoding='utf-8'))
        if not stale(body):
            return body
    for attempt, wait in enumerate([0, 5, 30, 120]):
        time.sleep(wait or PAUSE)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                body = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 408, 429) or e.code >= 500:
                print(f'  Yahoo {e.code} for {url}, retry {attempt + 1}', file=sys.stderr)
                continue
            body = {'error': e.code}
            break
        except (urllib.error.URLError, TimeoutError) as e:
            print(f'  {e} for {url}, retry {attempt + 1}', file=sys.stderr)
    else:
        sys.exit(f'Yahoo kept failing at {url}; stopped. Run again later: the cache keeps what was fetched.')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(body), encoding='utf-8')
    return body


SINCE = D(2003, 1, 1)  # The 6-year periods' first warm-up (2005–10) starts 2003-10.


def _starts_late(p1):
    """A cached chart fetched from a later date than p1 while Yahoo has earlier prices (caches made before 2007–10 was added).
    Ignores recently delisted symbols where Yahoo kept only a handful of trailing bars."""
    def late(body):
        try:
            r = body['chart']['result'][0]
            ts = r['timestamp']
            first, listed = ts[0], r['meta'].get('firstTradeDate')
        except (KeyError, TypeError, IndexError):
            return False
        return len(ts) > 5 and first > p1 + 10 * 86400 and listed is not None and listed < first - 10 * 86400
    return late


# ---------- the committed Yahoo dataset (research/yahoo-dataset) ----------
# The chart() answers of every S&P 500 member since 2006 and the STL2 funds, from SINCE, committed so a session needs no
# download (Ernest, 2026-12-17). chart() and search() read it first; USE_DATASET = False (fetch.py --refresh) skips it.

DATASET = ROOT / 'yahoo-dataset'
DATASET_FIELDS = ['date', 'open', 'close', 'adj', 'volume']
USE_DATASET = True
_index = None


def dataset_index():
    """{symbol: row of symbols.csv} (symbol, name, first, last, bars, sector, industry, status); bars 0 = excluded or missing."""
    global _index
    if _index is None:
        p = DATASET / 'symbols.csv'
        _index = {}
        if p.exists():
            with open(p, newline='', encoding='utf-8') as f:
                _index = {r['symbol']: r for r in csv.DictReader(f)}
    return _index


def _dataset_chart(symbol, since):
    row = dataset_index().get(symbol) if USE_DATASET and since >= SINCE else None
    if row is None:
        return None
    if not int(row['bars']):
        return [], None
    with gzip.open(DATASET / 'prices' / f'{symbol}.csv.gz', 'rt', newline='', encoding='utf-8') as f:
        bars = []
        for r in csv.DictReader(f):
            o, c, a = float(r['open']), float(r['close']), float(r['adj'])
            bars.append(dict(date=D.fromisoformat(r['date']), open=o,
                             high=float(r['high']) if 'high' in r else max(o, a),
                             low=float(r['low']) if 'low' in r else min(o, a),
                             close=c, adj=a, volume=int(r['volume'])))
    return [b for b in bars if b['date'] >= since], row['name'] or None


def write_dataset(symbols, searched, exclude=None, add=False):
    """Writes research/yahoo-dataset from the download cache: prices/SYMBOL.csv.gz (DATASET_FIELDS, 6 significant digits,
    gzip without a timestamp so an unchanged file stays unchanged) and symbols.csv; `searched` are the symbols whose
    sector and industry come from Yahoo's search; `exclude` maps symbol -> reason for symbols left out of prices/.
    `add` keeps every symbol that has prices as it is, and cuts the others at SPY's last day in it."""
    global USE_DATASET, _index
    exclude = exclude or {}
    old_index = dataset_index() if add else {}
    until = day(old_index['SPY']['last']) if old_index else D.max
    use, USE_DATASET = USE_DATASET, False
    try:
        prices_dir = DATASET / 'prices'
        prices_dir.mkdir(parents=True, exist_ok=True)
        kept = {s for s, r in old_index.items() if int(r['bars'])}
        new = set(symbols) - kept
        index = [r for s, r in old_index.items() if s not in new]
        for s in sorted(new):
            reason = exclude.get(s)
            bars, name = ([], None) if reason else chart(s)
            bars = [b for b in bars if b['date'] <= until]
            sector, industry = search(s) if (not reason and bars and s in searched) else (None, None)
            status = reason or ('ok' if bars else 'no_prices')
            index.append(dict(symbol=s, name=name or '', first=bars[0]['date'] if bars else '', last=bars[-1]['date'] if bars else '',
                              bars=len(bars), sector=sector or '', industry=industry or '', status=status))
            if not bars:
                continue
            kept.add(s)
            lines = [','.join(DATASET_FIELDS)] + [','.join([b['date'].isoformat()] + [f'{b[k]:.6g}' for k in DATASET_FIELDS[1:4]]
                                                           + [str(int(b['volume']))]) for b in bars]
            data = gzip.compress(('\n'.join(lines) + '\n').encode(), 9, mtime=0)
            p = prices_dir / f'{s}.csv.gz'
            if not p.exists() or p.read_bytes() != data:
                p.write_bytes(data)
        for old in prices_dir.glob('*.csv.gz'):
            if old.name[:-7] not in kept:
                old.unlink()
        index.sort(key=lambda r: r['symbol'])
        write_csv(DATASET / 'symbols.csv', index, ['symbol', 'name', 'first', 'last', 'bars', 'sector', 'industry', 'status'])
        return index
    finally:
        USE_DATASET, _index = use, None


# Spin-offs Yahoo records twice, as a split and as a dividend: `adj` takes the value off twice and jumps on the day while the
# close doesn't (Danaher +61%, close +4%). Corrected only while the answer has both events. The same list as the backend's YahooClient.CountedTwice.
COUNTED_TWICE = {'ABT': D(2004, 5, 3), 'DHR': D(2016, 7, 5), 'XRX': D(2017, 1, 3)}  # Hospira, Fortive, Conduent


def fix_spin_off(symbol, bars, result):
    """Scales the bars before a spin-off counted twice, so `adj` moves with the close on its day; `result` is Yahoo's chart answer."""
    day, off = COUNTED_TWICE.get(symbol), result['meta'].get('gmtoffset', 0)
    events = (result.get('events', {}).get(kind, {}).values() for kind in ('splits', 'dividends'))
    if not all(any(dt.datetime.fromtimestamp(e['date'] + off, dt.timezone.utc).date() == day for e in es) for es in events):
        return
    n = next((i for i, b in enumerate(bars) if b['date'] >= day), 0)
    if n:
        step = bars[n]['adj'] / bars[n]['close'] / (bars[n - 1]['adj'] / bars[n - 1]['close'])
        for b in bars[:n]:
            for k in ('open', 'high', 'low', 'adj'):
                b[k] *= step


def chart(symbol, since=SINCE):
    """Daily bars: list of dicts date, open, high, low, close (split-adjusted), adj (split- and dividend-adjusted close), volume; and the name.
    From the committed dataset when it holds the symbol (where intraday high/low are approximated as max/min of open and adj), else from Yahoo (cached)."""
    hit = _dataset_chart(symbol, since)
    if hit is not None:
        return hit
    p1 = int(dt.datetime(since.year, since.month, since.day, tzinfo=dt.timezone.utc).timestamp())
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={p1}&period2=9999999999&interval=1d&events=div%2Csplits'
    j = _get(url, CACHE / 'yahoo/chart' / f'{symbol}.json', _starts_late(p1))
    try:
        r = j['chart']['result'][0]
        ts, q, adj = r['timestamp'], r['indicators']['quote'][0], r['indicators']['adjclose'][0]['adjclose']
    except (KeyError, TypeError, IndexError):
        return [], None
    off = r['meta'].get('gmtoffset', 0)
    name = r['meta'].get('longName') or r['meta'].get('shortName')
    bars = []
    for i, t in enumerate(ts):
        c, a = q['close'][i], adj[i]
        if not c or not a:
            continue
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date()
        if d < since:
            continue
        f = a / c
        bars.append(dict(date=d, open=(q['open'][i] or c) * f,
                         high=(q['high'][i] or c) * f, low=(q['low'][i] or c) * f, close=c, adj=a,
                         volume=q['volume'][i] or 0))
    fix_spin_off(symbol, bars, r)
    return bars, name


def search(symbol):
    """(sector, industry) from Yahoo's search, for the exact symbol; (None, None) without one. From the dataset when it
    holds the symbol."""
    row = dataset_index().get(symbol) if USE_DATASET else None
    if row is not None:
        return row['sector'] or None, row['industry'] or None
    url = f'https://query1.finance.yahoo.com/v1/finance/search?q={symbol}&quotesCount=10&newsCount=0&listsCount=0'
    j = _get(url, CACHE / 'yahoo/search' / f'{symbol}.json')
    for q in j.get('quotes', []):
        if q.get('symbol', '').upper() == symbol.upper():
            return q.get('sector'), q.get('industry')
    return None, None


def write_prices(symbol, bars):
    """The dataset: one CSV per symbol under research/data/prices (date,open,high,low,close,adj,volume; open, high and low are adjusted like adj)."""
    p = CACHE / 'prices' / f'{symbol}.csv'
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['date', 'open', 'high', 'low', 'close', 'adj', 'volume'])
        for b in bars:
            w.writerow([b['date'], f"{b['open']:.6f}", f"{b['high']:.6f}", f"{b['low']:.6f}", f"{b['close']:.6f}", f"{b['adj']:.6f}", b['volume']])


def read_prices(symbol):
    with open(CACHE / 'prices' / f'{symbol}.csv', newline='') as f:
        return [dict(date=D.fromisoformat(r['date']), open=float(r['open']), close=float(r['close']), adj=float(r['adj']),
                     volume=float(r['volume'])) for r in csv.DictReader(f)]


# ---------- output ----------

def write_csv(path, rows_, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows_)


def md_table(head, body):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(map(str, r)) + ' |' for r in body])


# ---------- money ----------

def xirr(flows):
    """IRR a year of dated flows (negative = paid in), by bisection."""
    t0 = min(d for d, _ in flows)

    def npv(r):
        return sum(v / (1 + r) ** ((d - t0).days / 365.25) for d, v in flows)

    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def spain_tax(base):
    """Spain's savings-income tax (state + region, common territory, 2025–2026): 19% to 6,000, 21% to 50,000, 23% to
    200,000, 27% to 300,000, 30% above. Euros and dollars taken as equal."""
    tax, low = 0.0, 0.0
    for top, rate in ((6000, .19), (50000, .21), (200000, .23), (300000, .27), (float('inf'), .30)):
        if base > low:
            tax += (min(base, top) - low) * rate
        low = top
    return tax
