"""Download the prices and sectors the STL2 combined test needs: every S&P 500 member from 2006 on (point in time, the
backend's membership), SPY, QQQ, the DAX and EUR/USD. Cached under research/data/yahoo, like the other studies, and
written to the committed dataset research/yahoo-dataset (README there), which the studies read first.

    python research/stl2/fetch.py --missing   # after the membership or the symbol map changed: only the symbols without prices
    python research/stl2/fetch.py --refresh   # only to download it all again
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stl_data as sd  # noqa: E402

FUNDS = ['SPY', 'QQQ', '^GDAXI', 'EURUSD=X']
FROM = sd.D(2006, 1, 1)
# Tickers whose Yahoo listing is valid despite Wikipedia's wording (BK->BNY is in symbol-map; AVB became VMRK in 2026).
VOUCHED = {'BNY', 'VMRK'}
# Symbols no other check catches. CCU: a reused ticker removed before Wikipedia's changes table (dotcom_2000_test.py).
EXCLUDED = {'CCU': 'reused_pre_wiki:Clear Channel vs Compania Cervecerias Unidas',
            'SITC': 'bad_adjusted:adj +236% on 2009-03-10, close +32%'}


def members(m=None):
    """{yahoo symbol: [(ticker, start, end)]} for every member at any time from FROM (end None = still in)."""
    m = m or sd.Membership()
    out = {}
    for t, s, e in m.intervals:
        if e is not None and e <= FROM:
            continue
        # A map row's `until` can fall inside the interval (UA is UAA until 2016-12-07): each part has its own symbol.
        cuts = sorted(u for name, u, _, _ in m.map if name == t and u and max(s, FROM) < u and (e is None or u < e))
        for start, end in zip([s, *cuts], [*cuts, e]):
            y, _ = m.resolve(t, max(start, FROM))
            if y:
                out.setdefault(y, []).append((t, start, end))
    return out


def check_symbol(m, sym, spans, bars, yname):
    """Returns None if `sym`'s Yahoo bars are a valid S&P 500 history over `spans`, else an exclusion reason string."""
    if not bars:
        return 'no_prices'
    if sym in EXCLUDED:
        return EXCLUDED[sym]
    first, last = bars[0]['date'], bars[-1]['date']
    overlaps = [sp for sp in spans if (sp[2] is None or first < sp[2]) and last >= max(sp[1], FROM)]
    if not overlaps:
        return 'no_overlap'
    if sym not in VOUCHED:
        for t, s, _ in overlaps:
            d = max(s, FROM)
            _, note = m.resolve(t, d)
            wn = m.wikipedia_name(t, d)
            if note is None and wn and yname and not sd.names_match(wn, yname):
                return f'name_differs:{wn} != {yname}'
    if len(bars) < 30:
        return 'too_short'
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--refresh', action='store_true', help='ask Yahoo (through research/data/yahoo) instead of the committed '
                    'dataset, then write the dataset again; delete research/data/yahoo first for prices to today')
    ap.add_argument('--missing', action='store_true', help='download the symbols the committed dataset lacks or holds without '
                    'prices, and leave the others as they are')
    a = ap.parse_args()
    if not a.refresh and not a.missing and sd.dataset_index():
        print(f'The committed dataset (research/yahoo-dataset) holds {len(sd.dataset_index())} symbols: nothing to download. '
              'Use --missing after a membership or symbol map change, or --refresh to download again.')
        return
    m = sd.Membership()
    mem = members(m)
    priced = {s for s, r in sd.dataset_index().items() if int(r['bars'])}
    syms = [s for s in FUNDS + sorted(mem) if a.refresh or s not in priced]
    sd.USE_DATASET = False
    if a.missing and not a.refresh:  # Yahoo's answer now, not an old one from another study; a run stopped today still resumes.
        for f in (sd.CACHE / 'yahoo' / kind / f'{s}.json' for s in syms for kind in ('chart', 'search')):
            if f.exists() and f.stat().st_mtime < time.time() - 86400:
                f.unlink()
    exclude, missing = {}, []
    for n, s in enumerate(syms, 1):
        bars, yname = sd.chart(s)
        if s in FUNDS:
            if not bars:
                exclude[s] = 'no_prices'
                missing.append(s)
        else:
            reason = check_symbol(m, s, mem[s], bars, yname)
            if reason:
                exclude[s] = reason
                if reason == 'no_prices':
                    missing.append(s)
            else:
                sd.search(s)
        if n % 100 == 0:
            print(f'{n}/{len(syms)}, {len(missing)} without prices, {len(exclude) - len(missing)} filtered', flush=True)
    kept = len(syms) - len(exclude)
    print(f'Done: {kept}/{len(syms)} kept, {len(missing)} without prices on Yahoo, {len(exclude) - len(missing)} filtered')
    sd.write_dataset(syms, set(syms) - set(FUNDS) - set(exclude), exclude=exclude, add=not a.refresh)
    print('Wrote research/yahoo-dataset.')


if __name__ == '__main__':
    main()
