"""Download the prices and sectors the STL2 combined test needs: every S&P 500 member from 2006 on (point in time, the
backend's membership), SPY, QQQ, the DAX and EUR/USD. Cached under research/data/yahoo, like the other studies.

    python research/stl2/fetch.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stl_data as sd  # noqa: E402

FUNDS = ['SPY', 'QQQ', '^GDAXI', 'EURUSD=X']
FROM = sd.D(2006, 1, 1)


def members():
    """{yahoo symbol: [(ticker, start, end)]} for every member at any time from FROM (end None = still in)."""
    m = sd.Membership()
    out = {}
    for t, s, e in m.intervals:
        if e is not None and e <= FROM:
            continue
        y, _ = m.resolve(t, max(s, FROM))
        if y:
            out.setdefault(y, []).append((t, s, e))
    return out


def main():
    mem = members()
    syms = FUNDS + sorted(mem)
    missing = []
    for n, s in enumerate(syms, 1):
        bars, _ = sd.chart(s)
        if not bars:
            missing.append(s)
        elif s not in FUNDS:
            sd.search(s)
        if n % 50 == 0:
            print(f'{n}/{len(syms)}, {len(missing)} without prices', flush=True)
    print(f'Done: {len(syms)} symbols, {len(missing)} without prices on Yahoo (delisted): {" ".join(missing)}')


if __name__ == '__main__':
    main()
