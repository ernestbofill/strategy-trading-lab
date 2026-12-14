"""Does a cheap trailing P/E pick better stocks from the leaders list? A rough test: 10 stocks make the whole list.

Usage: python research/combined/pe_list.py [--size 10]

At each January draw (data/draft-6y-refresh12m.json, 2011 on), each of the 45 leaders gets a trailing P/E: the split-adjusted
close on the draw day over the diluted EPS of the last 12 months, from the XBRL facts the company had filed with the SEC by
that day (data.sec.gov companyfacts, cached under research/data/sec; no look-ahead). The last 12 months are the last
annual report, or the latest year-to-date plus the year before less the same months a year earlier, or the last 4
quarters. A stock with a loss,
no EPS or no SEC match gets no P/E.

Lists, each the whole list for its run: the `size` cheapest (highest earnings yield), the `size` dearest, and all 45. The
chosen setting runs on each as one account from 2011 to the last price (research/combined/list_sell.py: 3,000 + 500 a month, 500
more on each Nasdaq bear buy, trades of at least 200 in turn at $1 + 0.05%, a stock off two draws in a row sold), against
the same deposits in SPY.

Writes research/out/pe-list.md.
"""
import argparse, bisect, csv, datetime as dt, functools, json, re, statistics, sys, time, urllib.parse, urllib.request
from pathlib import Path
from types import SimpleNamespace

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
from combined import OUT, RESEARCH, prices, read_trades, spy_only
from combined_years import by_year, drawdown, reference, returns
from list_sell import run
from stl_data import NOISE, Membership, periods, xirr

SEC = RESEARCH / 'data' / 'sec'
UA = {'User-Agent': 'strategy-trading-lab research script'}
EPS = ('EarningsPerShareDiluted', 'EarningsPerShareBasicAndDiluted', 'EarningsPerShareBasic')


def get(url):
    for k in range(4):
        try:
            time.sleep(0.15)  # SEC asks for at most 10 requests a second.
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (k + 1))
    raise SystemExit(f'SEC kept failing at {url}')


@functools.cache
def facts(cik):
    """The EPS facts of a company: list of (start, end, value, filed, rank), rank 0 for diluted EPS, then basic-and-diluted,
    then basic (companies switch concepts between years)."""
    path = SEC / 'facts' / f'{cik}.json'
    if not path.exists():
        j = get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json') or {}
        gaap = j.get('facts', {}).get('us-gaap', {})
        keep = {c: gaap[c]['units'].get('USD/shares', []) for c in EPS if c in gaap}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(keep), encoding='utf-8')
    keep = json.loads(path.read_text(encoding='utf-8'))
    return [(dt.date.fromisoformat(f['start']), dt.date.fromisoformat(f['end']), f['val'], dt.date.fromisoformat(f['filed']), rank)
            for rank, c in enumerate(EPS) for f in keep.get(c, []) if 'start' in f]


def candidates(query):
    j = get('https://efts.sec.gov/LATEST/search-index?keysTyped=' + urllib.parse.quote(query)) or {}
    return [(h['_id'], h['_source'].get('tickers') or '', h['_source'].get('entity', '')) for h in j.get('hits', {}).get('hits', [])]


def words(name):
    """A company name's words, without the ticker list and the legal noise (Inc, Corp, Holdings…)."""
    name = re.sub(r'\(.*?\)|/[A-Z]+/?', ' ', name).replace('&', ' and ').replace('.', '').replace(',', ' ').lower()
    return [w for w in re.sub(r'[^a-z0-9 ]', ' ', name).split() if w not in NOISE]


def same_name(a, b):
    """True when one name's words start the other's, whole words only (so Intuit is not Intuitive Surgical)."""
    x, y = words(a), words(b)
    n = min(len(x), len(y))
    return n > 0 and x[:n] == y[:n]


# Earlier filers of a stock under another CIK (a new holding company or a merger kept the ticker).
EARLIER = {'GOOGL': ['1288776'],  # Google Inc. before Alphabet (2015)
           'XOM': ['34088'],  # Exxon Mobil Corp before ExxonMobil Holdings (2026)
           'AVGO': ['1441634', '1649338'],  # Avago Technologies, Broadcom Ltd before Broadcom Inc. (2018)
           'DIS': ['1001039'],  # The Walt Disney Company before the 2019 holding company
           'ETN': ['31277']}  # Eaton Corp before Eaton plc (2012)


def ciks_for(symbol, name, cache):
    """The SEC filers of a stock: the one listing its ticker today plus its earlier filers (EARLIER); a stock no filer lists
    any more (delisted) by its name at the time, whole words only (so Intuit is not Intuitive Surgical)."""
    if symbol not in cache:
        ticker = symbol.replace('-', '.')
        hits = [h[0] for h in candidates(ticker) if ticker in h[1].replace('-', '.').replace(' ', '').split(',')]
        if not hits and name:
            hits = [h[0] for h in candidates(name) if same_name(h[2], name)]
        cache[symbol] = hits + EARLIER.get(symbol, [])
        (SEC / 'cik.json').write_text(json.dumps(cache, indent=1), encoding='utf-8')
    return cache[symbol]


@functools.cache
def splits(symbol):
    j = json.loads((RESEARCH / 'data' / 'yahoo' / 'chart' / f'{symbol}.json').read_text(encoding='utf-8'))
    ev = j['chart']['result'][0].get('events', {}).get('splits', {})
    return [(dt.date.fromtimestamp(x['date']), x['numerator'] / x['denominator']) for x in ev.values()]


def splits_after(symbol, day):
    """The product of the splits after `day` (prices are split-adjusted to today; EPS is as filed)."""
    f = 1.0
    for d, r in splits(symbol):
        if d > day:
            f *= r
    return f


@functools.cache
def closes(symbol):
    rows = list(csv.DictReader(open(RESEARCH / 'data' / 'prices' / f'{symbol}.csv', encoding='utf-8')))
    return [r['date'] for r in rows], [float(r['close']) for r in rows]


def close_before(symbol, day):
    """The split-adjusted (not dividend-adjusted) close of the last trading day before `day`."""
    d, c = closes(symbol)
    i = bisect.bisect_left(d, day.isoformat()) - 1
    return c[i] if i >= 0 else None


def ttm_eps(fx, symbol, day):
    """Diluted EPS of the last 12 months known on `day`, split-adjusted to today; None when it can't be built."""
    known = {}
    for start, end, val, filed, _ in sorted(fx, key=lambda x: (x[3], -x[4])):  # Diluted wins within a filing.
        if filed <= day and end <= day:
            known[(start, end)] = val / splits_after(symbol, filed)  # The latest filing of a period wins.
    if not known:
        return None

    def length(k):
        return (k[1] - k[0]).days

    def find(end, days):
        hits = [v for k, v in known.items() if abs((k[1] - end).days) <= 10 and abs(length(k) - days) <= 20]
        return hits[0] if hits else None
    last = max(k[1] for k in known if length(k) >= 80)
    if (day - last).days > 200:  # Stale: nothing filed for over 6 months.
        return None
    ytd = sorted((k for k in known if abs((k[1] - last).days) <= 10 and length(k) >= 80), key=length, reverse=True)
    k = ytd[0]
    if length(k) >= 340:
        return known[k]
    year = find(k[0] - dt.timedelta(days=1), 365)
    before = find(k[1] - dt.timedelta(days=365), length(k))
    if year is not None and before is not None:
        return known[k] + year - before
    quarters, end = [], last  # Or the last 4 quarters, when each is reported on its own.
    for _ in range(4):
        q = [(kk, v) for kk, v in known.items() if abs((kk[1] - end).days) <= 10 and 80 <= length(kk) <= 100]
        if not q:
            return None
        quarters.append(q[0][1])
        end = q[0][0][0] - dt.timedelta(days=1)
    return sum(quarters)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', type=int, default=10)
    a = ap.parse_args()
    draft = json.loads((RESEARCH / 'data' / 'draft-6y-refresh12m.json').read_text(encoding='utf-8'))
    m = Membership()
    cache_path = SEC / 'cik.json'
    cache = json.loads(cache_path.read_text(encoding='utf-8')) if cache_path.exists() else {}
    sd = prices('SPY')[0]
    draws, table = {}, []
    for key in sorted(k for k in draft if k[:2] == '20' and k >= '2011'):
        day = dt.date.fromisoformat(key)
        ranked, missing = [], []
        for x in draft[key]['leaders']:
            s = x['symbol']
            ciks = ciks_for(s, m.wikipedia_name(s.replace('-', '.'), day), cache)
            eps = ttm_eps([f for c in ciks for f in facts(c)], s, day) if ciks else None
            close = close_before(s, day)
            if eps is None or close is None:
                missing.append(s)
            elif eps > 0:
                ranked.append((eps / close, s, close / eps, x['group']))
            else:
                ranked.append((eps / close, s, None, x['group']))
        ranked.sort(reverse=True)
        positive = [r for r in ranked if r[2]]
        trade_day = sd[bisect.bisect_left(sd, day)]
        draws[trade_day] = dict(all={x['symbol'] for x in draft[key]['leaders']},
                                cheap={r[1] for r in positive[:a.size]}, dear={r[1] for r in positive[-a.size:]})
        table.append((key, len(ranked), len(positive), missing, positive[:a.size], positive[-a.size:],
                      statistics.median(r[2] for r in positive)))
        print(key, 'P/E for', len(positive), 'of 45; missing', missing)
    p = periods(length=dt.date.today().year - 2011 + 1, step=1, count=1)[0]
    nasdaq = sorted({t['day'] for ts in read_trades('bear').values() for t in ts if t['symbol'] == '^IXIC'})
    extra = {d: 500.0 for d in nasdaq if p['start'] <= d <= p['end']}
    cfg = SimpleNamespace(initial=3000, monthly=500, extra=500, min_trade=200, fee=1, spread=0.05)
    res = {}
    for name in ('cheap', 'dear', 'all'):
        lists = {d: v[name] for d, v in draws.items()}
        res[name] = run(p, lists, dict(extra), cfg, after=12)
    r0 = res['all']
    days = [d for d, _, _ in r0['monthly']]
    spy = reference(days, ['SPY'])
    sy = by_year(spy)
    flows = sorted((k, -v) for k, v in r0['deposits'].items())
    spy_end = spy_only(r0['deposits'], p['end'])
    years = sorted(y for y in sy if sy[y][1] == 12)
    n_years = (p['end'] - p['start']).days / 365.25
    label = {'cheap': f'{a.size} cheapest P/E', 'dear': f'{a.size} dearest P/E', 'all': 'All 45 (chosen setting)'}
    md = ['# A trailing P/E list: the cheapest of the leaders', '',
          f'From `research/combined/pe_list.py`: one account from {p["start"]} to {p["end"]} ({n_years:.1f} years), 3,000 + 500 a month '
          'and 500 on each Nasdaq bear buy, trades of at least 200 in turn at $1 + 0.05%, a stock off two draws in a row sold. '
          f'At each January draw the {a.size} leaders with the lowest trailing P/E (positive EPS) make the whole list; the '
          f'{a.size} highest and all 45 for comparison. Trailing P/E: the close the day before the draw over the diluted EPS of '
          'the last 12 months filed with the SEC by then (XBRL), split-adjusted.', '',
          '| List | Account | Profit | IRR | Time-weighted a year | Years ahead of SPY | Worst year | Largest fall | Trades |',
          '|---|---|---|---|---|---|---|---|---|']
    for name in ('cheap', 'dear', 'all'):
        r = res[name]
        rets = returns(r['monthly'])
        ly = by_year(rets)
        g = 1.0
        for _, x in rets:
            g *= 1 + x
        ahead = sum(ly[y][0] > sy[y][0] for y in years if y in ly)
        md.append(f'| {label[name]} | {r["account"]:,.0f} | {r["account"] - r["put_in"]:,.0f} | '
                  f'{xirr(flows + [(p["end"], r["account"])]):.2%} | {g ** (1 / n_years) - 1:.2%} | {ahead} of {len(years)} | '
                  f'{min(ly[y][0] for y in years):+.1%} | {drawdown(rets)[0]:+.1%} | {r["trades"]:,} |')
    g = 1.0
    for _, x in spy:
        g *= 1 + x
    md.append(f'| SPY, same deposits | {spy_end:,.0f} | {spy_end - r0["put_in"]:,.0f} | {xirr(flows + [(p["end"], spy_end)]):.2%} | '
              f'{g ** (1 / n_years) - 1:.2%} | | {min(sy[y][0] for y in years):+.1%} | {drawdown(spy)[0]:+.1%} | |')
    md += ['', '## Each year', '', '| Year | ' + ' | '.join(label[n] for n in ('cheap', 'dear', 'all')) + ' | SPY |',
           '|---|---|---|---|---|']
    yearly = {n: by_year(returns(res[n]['monthly'])) for n in res}
    for y in years:
        md.append(f'| {y} | ' + ' | '.join(f'{yearly[n][y][0]:+.1%}' for n in ('cheap', 'dear', 'all')) + f' | {sy[y][0]:+.1%} |')
    md += ['', '## The draws', '', '| Draw | P/E known | Median P/E | Cheapest | Dearest | No P/E (no SEC match or EPS) |',
           '|---|---|---|---|---|---|']
    for key, n, pos, missing, cheap, dear, med in table:
        md.append(f'| {key[:4]} | {pos} of 45 ({n - pos} losses) | {med:.1f} | '
                  + ', '.join(f'{r[1]} {r[2]:.0f}' for r in cheap) + ' | '
                  + ', '.join(f'{r[1]} {r[2]:.0f}' for r in dear) + f' | {", ".join(missing) or "none"} |')
    (OUT / 'pe-list.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('Wrote research/out/pe-list.md')


if __name__ == '__main__':
    main()
