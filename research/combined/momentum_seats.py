"""Are the leaders draft's 10 momentum seats better than SPY, or than 10 stocks drawn at random?

Usage: python research/combined/momentum_seats.py [--base 8y-refresh27m] [--hold 27] [--draws 2000]

Each draw of data/draft-<base>.json is held in equal parts, bought at the draw day's first close and not rebalanced, for `--hold`
months (27 by default) or to the last price (adjusted closes, dividends in). Lines, per draw:
  - Momentum: the 10 momentum seats.
  - Random: 10 stocks drawn from the same members (drawable, not in a group seat, with a 12-1 momentum), at most 3 per
    sector, as the momentum seats are; `--draws` times with a fixed seed. Its average, and where the momentum seats rank.
  - Groups: the 35 group seats. All: every drawable member in equal parts (an equal-weight S&P 500). SPY.

Writes research/out/momentum-seats-<base>.md.
"""
import bisect, csv, datetime as dt, json, random, statistics as st, sys
from collections import defaultdict
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))  # research/: stl_data, after this folder
from stl_data import add_months, md_table

RESEARCH = Path(__file__).resolve().parents[1]
OUT = RESEARCH / 'out'
SEATS, PER_SECTOR = 10, 3
_px = {}


def prices(symbol):
    if symbol not in _px:
        f = RESEARCH / 'data' / 'prices' / f'{symbol}.csv'
        rows = list(csv.DictReader(open(f, encoding='utf-8'))) if f.exists() else []
        _px[symbol] = ([dt.date.fromisoformat(r['date']) for r in rows], [float(r['adj']) for r in rows])
    return _px[symbol]


def held(symbol, a, b):
    """Bought at the first close on or after a, valued at the last close before b (or the last one, if it left the market)."""
    d, p = prices(symbol)
    i, j = bisect.bisect_left(d, a), bisect.bisect_left(d, b) - 1
    return p[j] / p[i] - 1 if d and i < len(d) and j > i else None


def has_momentum(symbol, t12):
    d, _ = prices(symbol)
    return bool(d) and d[0] <= t12


def ew(rets):
    r = [x for x in rets if x is not None]
    return st.mean(r) if r else None


def a_year(r, years):
    return (1 + r) ** (1 / years) - 1


def pts(x):
    return '–' if x is None else f'{x * 100:+.1f}'


def main():
    args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    base, n = args.get('--base', '8y-refresh27m'), int(args.get('--draws', 2000))
    hold = int(args.get('--hold', 27))
    draft = json.loads((RESEARCH / 'data' / f'draft-{base}.json').read_text(encoding='utf-8'))
    cal = prices('SPY')[0]
    last = cal[-1]
    rng = random.Random(59)
    rows, summary = [], defaultdict(list)
    for label, v in sorted(draft.items()):
        a = dt.date.fromisoformat(v['start'])
        b = min(add_months(a, hold), last + dt.timedelta(days=1))
        years = (min(b, last) - a).days / 365.25
        if years < 0.5:
            continue
        before = cal[:bisect.bisect_left(cal, a)]
        t12 = before[-252]
        mom = [x['symbol'] for x in v['leaders'] if x['group'] == 'Momentum']
        groups = [x['symbol'] for x in v['leaders'] if x['group'] != 'Momentum']
        taken = set(mom) | set(groups)
        left = [e for e in v['eligible'] if e['symbol'] not in taken and has_momentum(e['symbol'], t12)]
        ret = {e['symbol']: held(e['symbol'], a, b) for e in v['eligible']}
        rand = []
        for _ in range(n):
            pick, count = [], defaultdict(int)
            for e in rng.sample(left, len(left)):
                if count[e['sector']] < PER_SECTOR:
                    count[e['sector']] += 1
                    pick.append(e['symbol'])
                if len(pick) == SEATS:
                    break
            rand.append(ew(ret[s] for s in pick))
        m, g, al, spy = ew(ret[s] for s in mom), ew(ret[s] for s in groups), ew(ret.values()), held('SPY', a, b)
        rm = st.mean(rand)
        rank = sum(r < m for r in rand) / len(rand)
        line = dict(momentum=a_year(m, years), random=a_year(rm, years), groups=a_year(g, years), all=a_year(al, years),
                    spy=a_year(spy, years))
        for k, x in line.items():
            summary[k].append(x)
        summary['rank'].append(rank)
        rows.append([label, f'{years:.1f}', ', '.join(mom)] + [pts(line[k]) for k in ('momentum', 'random', 'groups', 'all', 'spy')]
                    + [f'{rank * 100:.0f}%', pts(line['momentum'] - line['spy']), pts(line['momentum'] - line['random'])])

    k = len(rows)
    mean = lambda key: st.mean(summary[key])
    wins = lambda x, y: sum(p > q for p, q in zip(summary[x], summary[y]))
    out = [f'# The momentum seats against SPY and random picks ({base})', '',
           f'From `research/combined/momentum_seats.py`: each draw of `data/draft-{base}.json` held in equal parts for {hold} months '
           f'(or to the last price), bought at the first close and not rebalanced. *Random*: the average of {n} draws of {SEATS} '
           f'stocks from the members the momentum seats choose from (drawable, not in a group seat, with a 12-1 momentum), at most '
           f'{PER_SECTOR} per sector. *Rank*: the share of random draws the momentum seats beat. *All*: every drawable member in '
           'equal parts. Returns a year, compounded, adjusted closes. Draws overlap: the 8-year periods overlap by half.', '',
           md_table(['Draw', 'Years', 'Momentum seats', 'Momentum', 'Random', 'Groups (35)', 'All', 'SPY', 'Rank',
                     'Momentum − SPY', 'Momentum − random'], rows), '',
           '## Summary', '',
           md_table(['', 'Momentum', 'Random', 'Groups (35)', 'All', 'SPY'],
                    [['A year, average'] + [pts(mean(x)) for x in ('momentum', 'random', 'groups', 'all', 'spy')],
                     ['Beat SPY', f"{wins('momentum', 'spy')} of {k}", f"{wins('random', 'spy')} of {k}",
                      f"{wins('groups', 'spy')} of {k}", f"{wins('all', 'spy')} of {k}", '–']]), '',
           f"- Momentum seats beat the random average in {wins('momentum', 'random')} of {k} draws; average rank "
           f"{mean('rank') * 100:.0f}% (50% = no better than chance).",
           f"- Momentum − SPY: {pts(mean('momentum') - mean('spy'))} points a year on average; momentum − random: "
           f"{pts(mean('momentum') - mean('random'))}.", '']
    OUT.mkdir(exist_ok=True)
    path = OUT / f'momentum-seats-{base}.md'
    path.write_text('\n'.join(out), encoding='utf-8')
    print('\n'.join(out))
    print(f'Wrote {path}')


if __name__ == '__main__':
    main()
