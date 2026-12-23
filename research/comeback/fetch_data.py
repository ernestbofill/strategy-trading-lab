"""Download and cache Yahoo Finance daily prices and exchange metadata for research/comeback.

Caches raw Yahoo chart responses under research/comeback/data/yahoo/ and compact CSVs under
research/comeback/data/prices/. Re-runs are instant for cached symbols.

Usage: python3 research/comeback/fetch_data.py [--workers 6]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime as dt
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import stl_data as sd  # noqa: E402

REPO = HERE.parents[1]
DATA_DIR = HERE / 'data'
YAHOO_DIR = DATA_DIR / 'yahoo'
PRICE_DIR = DATA_DIR / 'prices'
SP500_DATA = REPO / 'backend/src/StrategyTradingLab.Api/Backtest/Data'

UA = {'User-Agent': 'Mozilla/5.0'}
SINCE = dt.date(1998, 1, 1)  # Full 252d warm-up before 2000-01-01.

BENCHMARKS = ['QQQ', 'SPY', '^NDX', '^GSPC', '^GDAXI', '^STOXX50E']

# Eurozone large-cap blue chips (EUR-denominated, long Yahoo histories) for out-of-sample European test.
# Benchmarked against ^STOXX50E / ^GDAXI (both EUR, so zero FX mismatch).
EURO_LARGE_CAPS = [
    # Germany (XETRA .DE)
    'SAP.DE', 'SIE.DE', 'ALV.DE', 'DTE.DE', 'MUV2.DE', 'BAS.DE', 'BAYN.DE', 'BMW.DE',
    'MBG.DE', 'VOW3.DE', 'IFX.DE', 'ADS.DE', 'DB1.DE', 'DBK.DE', 'CBK.DE', 'EOAN.DE',
    'RWE.DE', 'HEI.DE', 'HEN3.DE', 'MRK.DE', 'FRE.DE', 'FME.DE', 'BEI.DE', 'MTX.DE',
    'CON.DE', 'PAH3.DE', 'DPW.DE', 'DHL.DE', 'LHA.DE', 'TKA.DE',
    # France (Euronext Paris .PA)
    'MC.PA', 'OR.PA', 'SAN.PA', 'TTE.PA', 'AIR.PA', 'SU.PA', 'AI.PA', 'BNP.PA',
    'CS.PA', 'DG.PA', 'SAF.PA', 'EL.PA', 'KER.PA', 'RI.PA', 'BN.PA', 'SGO.PA',
    'ACA.PA', 'GLE.PA', 'ORA.PA', 'ENGI.PA', 'VIE.PA', 'CAP.PA', 'ML.PA', 'PUB.PA',
    'CA.PA', 'RNO.PA', 'VIV.PA', 'STMPA.PA',
    # Netherlands / Spain / Italy / Finland / Belgium (EUR)
    'ASML.AS', 'INGA.AS', 'PHIA.AS', 'AD.AS', 'HEIA.AS', 'KPN.AS', 'WKL.AS', 'AKZA.AS',
    'SAN.MC', 'BBVA.MC', 'IBE.MC', 'ITX.MC', 'TEF.MC', 'REP.MC', 'AMS.MC',
    'ENI.MI', 'ENEL.MI', 'ISP.MI', 'UCG.MI', 'G.MI', 'STLAM.MI',
    'NOKIA.HE', 'KNEBV.HE', 'SAMPO.HE', 'ABI.BR', 'KBC.BR',
]


def load_sp500_symbols() -> tuple[set[str], dict[str, list[tuple[str, str | None, str | None]]]]:
    """Return all Yahoo symbols needed across S&P 500 period starts (2000–2023) and per-start raw mapping."""
    with open(SP500_DATA / 'sp500-membership.csv', newline='', encoding='utf-8') as f:
        intervals = [
            (r['ticker'], dt.date.fromisoformat(r['start']), dt.date.fromisoformat(r['end']) if r['end'] else None)
            for r in csv.DictReader(f)
        ]
    with open(SP500_DATA / 'symbol-map.csv', newline='', encoding='utf-8') as f:
        smap = [
            (r['ticker'], dt.date.fromisoformat(r['until']) if r['until'] else None, r['yahoo'] or None, r['note'])
            for r in csv.DictReader(f)
        ]

    def resolve(ticker: str, d: dt.date) -> tuple[str | None, str | None]:
        hits = sorted(
            (m for m in smap if m[0] == ticker and (m[1] is None or d < m[1])),
            key=lambda m: m[1] or dt.date.max,
        )
        return (ticker.replace('.', '-'), None) if not hits else (hits[0][2], hits[0][3])

    starts = [
        dt.date(2000, 1, 1), dt.date(2003, 1, 1),
        dt.date(2007, 1, 1), dt.date(2011, 1, 1), dt.date(2015, 1, 1),
        dt.date(2019, 1, 1), dt.date(2023, 1, 1),
    ]
    all_yahoo: set[str] = set()
    by_start: dict[str, list[tuple[str, str | None, str | None]]] = {}
    for d in starts:
        members = sorted({t for t, s, e in intervals if s <= d and (e is None or d < e)})
        resolved = []
        for t in members:
            y, note = resolve(t, d)
            resolved.append((t, y, note))
            if y:
                all_yahoo.add(y)
        by_start[d.isoformat()] = resolved
    return all_yahoo, by_start


def load_published_draw_symbols() -> set[str]:
    """Parse all symbols used in the published Nasdaq and non-Nasdaq draws."""
    syms: set[str] = set()
    for name in ('comeback-nasdaq-draws-repeat-cap4.md', 'comeback-sp500x-draws-repeat-cap4.md'):
        p = REPO / 'research' / 'out' / name
        if not p.exists():
            continue
        for line in p.read_text(encoding='utf-8').splitlines():
            m = re.match(r'\|\s*(\d{4}–\d{2})\s*\|\s*(\d+)\s*\|\s*([A-Z0-9,\s.-]+)\s*\|', line)
            if m:
                for s in m.group(3).split(','):
                    syms.add(s.strip())
    return syms


def safe_fname(symbol: str) -> str:
    return symbol.replace('^', '_IDX_').replace('/', '_')


def fetch_one(symbol: str, since: dt.date = SINCE) -> tuple[str, str, int]:
    """Fetch a symbol's Yahoo chart JSON, write compact CSV + metadata, return (symbol, status, n_bars)."""
    fn = safe_fname(symbol)
    raw_path = YAHOO_DIR / f'{fn}.json'
    csv_path = PRICE_DIR / f'{fn}.csv'

    if raw_path.exists():
        body = json.loads(raw_path.read_text(encoding='utf-8'))
        status = 'cached'
    else:
        p1 = int(dt.datetime(since.year, since.month, since.day, tzinfo=dt.timezone.utc).timestamp())
        url = (
            f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(symbol)}'
            f'?period1={p1}&period2=9999999999&interval=1d&events=div%2Csplits'
        )
        body = None
        for attempt, wait in enumerate([0.05, 2.0, 8.0, 25.0]):
            time.sleep(wait)
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=25) as r:
                    body = json.loads(r.read())
                status = 'fetched'
                break
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 408, 429) or e.code >= 500:
                    continue
                body = {'error': e.code}
                status = f'err-{e.code}'
                break
            except (urllib.error.URLError, TimeoutError):
                continue
        if body is None:
            return symbol, 'failed', 0
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        raw_path.write_text(json.dumps(body), encoding='utf-8')

    try:
        r = body['chart']['result'][0]
        meta = r['meta']
        ts = r['timestamp']
        q = r['indicators']['quote'][0]
        adj = r['indicators']['adjclose'][0]['adjclose']
    except (KeyError, TypeError, IndexError):
        return symbol, 'no-data', 0

    off = meta.get('gmtoffset', 0)
    bars = []
    seen_dates: set[dt.date] = set()
    for i, t in enumerate(ts):
        c = q['close'][i]
        a = adj[i]
        if not c or not a or c <= 0 or a <= 0:
            continue
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date()
        if d in seen_dates:
            continue
        seen_dates.add(d)
        f = a / c
        bars.append(dict(date=d, open=(q['open'][i] or c) * f, high=(q['high'][i] or c) * f, low=(q['low'][i] or c) * f,
                         close=c, adj=a, volume=q['volume'][i] or 0))
    sd.fix_spin_off(symbol, bars, r)
    prices = ('open', 'high', 'low', 'close', 'adj')
    rows = [(b['date'].isoformat(), *(f'{b[k]:.6f}' for k in prices), str(int(b['volume']))) for b in bars]

    # The corrected stocks are written again: a file from before the correction has the wrong prices.
    if rows and (symbol in sd.COUNTED_TWICE or not csv_path.exists()):
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['date', 'open', 'high', 'low', 'close', 'adj', 'volume'])
            w.writerows(rows)

    return symbol, status, len(rows)


def build_metadata(symbols: list[str]) -> dict[str, dict]:
    """Extract compact metadata (exchange, currency, name, first/last date, bars) from cached Yahoo JSONs."""
    meta_out: dict[str, dict] = {}
    for sym in symbols:
        p = YAHOO_DIR / f'{safe_fname(sym)}.json'
        if not p.exists():
            continue
        body = json.loads(p.read_text(encoding='utf-8'))
        try:
            r = body['chart']['result'][0]
            m = r['meta']
            ts = r['timestamp']
            off = m.get('gmtoffset', 0)
            first = dt.datetime.fromtimestamp(ts[0] + off, dt.timezone.utc).date().isoformat()
            last = dt.datetime.fromtimestamp(ts[-1] + off, dt.timezone.utc).date().isoformat()
            meta_out[sym] = {
                'exchange': m.get('exchangeName'),
                'fullExchange': m.get('fullExchangeName'),
                'currency': m.get('currency'),
                'name': m.get('longName') or m.get('shortName'),
                'first': first,
                'last': last,
                'bars': len(ts),
            }
        except (KeyError, TypeError, IndexError):
            meta_out[sym] = {'error': body.get('error', 'no-data')}
    return meta_out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=6)
    args = ap.parse_args()

    sp500_syms, _ = load_sp500_symbols()
    draw_syms = load_published_draw_symbols()
    all_syms = sorted(set(BENCHMARKS) | sp500_syms | draw_syms | set(EURO_LARGE_CAPS))
    print(f'Total symbols to ensure cached: {len(all_syms)} (SP500={len(sp500_syms)}, Draws={len(draw_syms)}, Euro={len(EURO_LARGE_CAPS)})')

    t0 = time.time()
    counts = {'cached': 0, 'fetched': 0, 'no-data': 0, 'failed': 0, 'other': 0}
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(fetch_one, s): s for s in all_syms}
        for fut in concurrent.futures.as_completed(futs):
            sym, status, n = fut.result()
            done += 1
            if status in counts:
                counts[status] += 1
            elif status.startswith('err-'):
                counts['no-data'] += 1
            else:
                counts['other'] += 1
            if done % 100 == 0 or done == len(all_syms):
                print(f'  [{done}/{len(all_syms)}] elapsed={time.time()-t0:.1f}s {counts}', flush=True)

    meta = build_metadata(all_syms)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / 'meta.json').write_text(json.dumps(meta, indent=1, sort_keys=True), encoding='utf-8')
    with_bars = sum(1 for v in meta.values() if v.get('bars', 0) > 0)
    print(f'Done in {time.time()-t0:.1f}s. Symbols with price bars: {with_bars}/{len(all_syms)}')


if __name__ == '__main__':
    main()
