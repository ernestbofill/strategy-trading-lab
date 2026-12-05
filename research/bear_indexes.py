"""Bear markets on world indexes: each index its own test, against the same index bought monthly (baseline 3), with the
settings' drop and a relaxed one.

Usage: python research/bear_indexes.py [settings.json]   (default research/settings/bear-indexes.json)

Fetches each index's daily prices from Yahoo (cached in research/data), runs research/backtest once per index and drop
rule with "pool": [symbol], and writes one report, research/out/bear-indexes.md, with its data in bear-indexes.csv. Each
run's own CSVs (periods, trades) stay in research/out/bear-runs/.
Each index is in its own currency, with no exchange rate: a return is in that currency, as an investor there would see it.
SPY and the DAX include dividends; the other indexes are price only.
"""
import csv, datetime as dt, json, subprocess, sys
from pathlib import Path

from stl_data import ROOT, chart, write_prices

INDEXES = [  # (name, Yahoo symbol, currency)
    ('S&P 500 (SPY)', 'SPY', 'USD'),
    ('Nasdaq Composite', '^IXIC', 'USD'),
    ('FTSE 100 (UK)', '^FTSE', 'GBP'),
    ('DAX 40 (Germany)', '^GDAXI', 'EUR'),
    ('IBEX 35 (Spain)', '^IBEX', 'EUR'),
    ('Nikkei 225 (Japan)', '^N225', 'JPY'),
    ('KOSPI (Korea)', '^KS11', 'KRW'),
    ('NIFTY 50 (India)', '^NSEI', 'INR'),
    ('Bovespa (Brazil)', '^BVSP', 'BRL'),
]
WITH_DIVIDENDS = {'SPY', '^GDAXI'}
RELAXED_DROP = 20  # The relaxed rule's drop, % below the recent high (Ernest, 2026-12-05).
STRATEGY, BASELINE = 'Strategy', '3 · The pool, monthly'
# Periods left out of the results, with the reason (Ernest, 2026-12-05).
EXCLUDED = {
    ('^KS11', '2023–26'): "Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31)",
}
RUNS = ROOT / 'out' / 'bear-runs'
SHORT_DAYS = 182  # Money in for less than this before the period's end: its IRR annualizes a few weeks' move.


def slug(symbol):
    return symbol.lstrip('^').lower()


def main():
    settings = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'settings' / 'bear-indexes.json').resolve()
    conf = json.loads(settings.read_text(encoding='utf-8'))
    drops = [conf['rules']['drawdownPct'], RELAXED_DROP]
    repo = ROOT.parent
    RUNS.mkdir(parents=True, exist_ok=True)
    rows, firsts = [], {}
    for name, symbol, currency in INDEXES:
        bars, _ = chart(symbol)
        if not bars:
            sys.exit(f'No prices from Yahoo for {symbol}.')
        write_prices(symbol, bars)
        firsts[symbol] = bars[0]['date']
        print(f'{name} ({symbol}): {len(bars)} days from {bars[0]["date"]}')
        for drop in drops:
            out = f'{slug(symbol)}-{drop}'
            subprocess.run(['dotnet', 'run', '--project', str(repo / 'research' / 'backtest'), '--', str(settings),
                            '--set', f'pool=["{symbol}"]', '--set', f'rules.drawdownPct={drop}', '--name', f'bear-runs/{out}'],
                           check=True, cwd=repo, stdout=subprocess.DEVNULL)
            (RUNS / f'{out}.md').unlink()  # One report: bear-indexes.md.
            with open(RUNS / f'{out}-trades.csv', newline='', encoding='utf-8') as f:
                first_buy = {}
                for t in csv.DictReader(f):
                    first_buy.setdefault(t['period'], t['date'])
            with open(RUNS / f'{out}-periods.csv', newline='', encoding='utf-8') as f:
                for r in csv.DictReader(f):
                    if (symbol, r['period']) in EXCLUDED:
                        continue
                    # The baseline doesn't depend on the drop: once, from the first run.
                    if r['line'] == STRATEGY:
                        rows.append(dict(index=name, symbol=symbol, currency=currency, line=f'Bear −{drop:g}%',
                                         **{k: v for k, v in r.items() if k != 'line'}, first_buy=first_buy.get(r['period'], '')))
                    elif r['line'] == BASELINE and drop == drops[0]:
                        rows.append(dict(index=name, symbol=symbol, currency=currency, line='Monthly',
                                         **{k: v for k, v in r.items() if k != 'line'}, first_buy=''))
    write(settings, conf, drops, rows, firsts, chart('SPY')[0][-1]['date'])


def num(x):
    return None if x in (None, '') else float(x)


def pct(x, signed=True):
    if x is None:
        return '–'
    return f'{x * 100:+.1f}%' if signed else f'{x * 100:.0f}%'


def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def write(settings, conf, drops, rows, firsts, last):
    with open(ROOT / 'out' / 'bear-indexes.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    periods = list(dict.fromkeys(r['period'] for r in rows))
    lines = [f'Bear −{d:g}%' for d in drops] + ['Monthly']
    get = {(r['symbol'], r['line'], r['period']): r for r in rows}
    budget = float(conf['budget'])

    def short(c):  # Bear's money went in under SHORT_DAYS before the period's end.
        if not c['first_buy']:
            return False
        end = min(dt.date(2000 + int(c['period'][-2:]), 12, 31), last)
        return (end - dt.date.fromisoformat(c['first_buy'])).days < SHORT_DAYS

    def rate(c):  # Left out of every average and gap when short.
        return None if short(c) else num(c['rate'])

    def shown(c):
        return f"({pct(num(c['rate']))})" if short(c) else pct(rate(c))

    def whole(c):  # The gain on the whole budget: value at the end plus the money never spent.
        return (float(c['end_value']) + budget - float(c['invested'])) / budget - 1

    def gap(symbol, line, p):
        s, b = get.get((symbol, line, p)), get.get((symbol, 'Monthly', p))
        return (rate(s) - rate(b)) * 100 if s and b and rate(s) is not None and rate(b) is not None else None

    def all_gap(symbol, line):  # Over the periods where bear bought.
        return avg([gap(symbol, line, p) for p in periods])

    def whole_all(cs):
        return sum(float(c['end_value']) + budget - float(c['invested']) for c in cs) / (budget * len(cs)) - 1

    def worst_all(cs):
        worst = min(((num(c['worst_return']), c['worst_year']) for c in cs if c['worst_year']), default=None)
        return f'{pct(worst[0])} ({worst[1]})' if worst else '–'

    def pts(g):
        return '–' if g is None else f'{g:+.1f}'

    md = ['# Bear markets on world indexes', '',
          f'From `research/bear_indexes.py`: the app\'s *Bear markets* rules (`research/backtest`) on each index alone, settings '
          f'`research/settings/{settings.name}`, with the drop at {drops[0]:g}% and, relaxed, at {drops[1]:g}% below the recent high. '
          'Baseline: the same index, an equal share of the budget every month of the period (*Monthly*).', '',
          '- **Currency:** each index in its own, with no exchange rate (300 is 300 of that currency).',
          '- **Dividends:** included for SPY and the DAX (a total-return index); the other indexes are price only, so their '
          'bear and monthly lines both leave dividends out.',
          '- **Money-weighted (IRR)** on the money invested: idle cash is left out. *The whole budget* counts it, as cash at 0%.']
    md += [f'- **Left out:** {dict((s, n) for n, s, _ in INDEXES)[sym]} {period}: {why}.' for (sym, period), why in EXCLUDED.items()]
    md += [f'- **Prices start late on Yahoo:** {n} from {firsts[s]}, so it sits out the periods before.'
           for n, s, _ in INDEXES if str(firsts[s]) > '2006-01-01']
    md += ['', '```json', json.dumps(conf, indent=2), '```', '']

    # ---------- summary ----------
    md += ['## Summary, all periods', '',
           'IRR: a year, the average of the periods where the line bought (not those bought under 6 months before the end). Gap: bear minus monthly, the average over the periods '
           'where bear bought. Whole budget: the total gain on the budget of all the periods, idle cash included.', '',
           '| Index | ' + ' | '.join(f'IRR {l}' for l in lines) + ' | ' + ' | '.join(f'Gap {l}' for l in lines[:-1])
           + ' | ' + ' | '.join(f'Whole budget {l}' for l in lines) + ' | ' + ' | '.join(f'Periods bought {l}' for l in lines[:-1]) + ' |',
           '|---|' + '---|' * (3 * len(lines) - 1 + len(lines) - 1)]
    for name, symbol, _ in INDEXES:
        cs = {l: [get[(symbol, l, p)] for p in periods if (symbol, l, p) in get] for l in lines}
        md.append(f'| {name} | ' + ' | '.join(pct(avg(rate(c) for c in cs[l])) for l in lines)
                  + ' | ' + ' | '.join(pts(all_gap(symbol, l)) for l in lines[:-1])
                  + ' | ' + ' | '.join(pct(whole_all(cs[l])) for l in lines)
                  + ' | ' + ' | '.join(f'{sum(1 for c in cs[l] if float(c["invested"]) > 0)} of {len(cs[l])}' for l in lines[:-1]) + ' |')
    md.append('')

    def table(title, cell, all_cell, only=None, note=None):
        md.extend([f'## {title}', ''] + ([note, ''] if note else [])
                  + ['| Index | Line | ' + ' | '.join(periods) + ' | All |', '|---|---|' + '---|' * (len(periods) + 1)])
        for name, symbol, _ in INDEXES:
            for line in only or lines:
                cells = [get.get((symbol, line, p)) for p in periods]
                md.append(f'| {name} | {line} | ' + ' | '.join(cell(c) if c else '–' for c in cells)
                          + f' | {all_cell([c for c in cells if c])} |')
        md.append('')

    table('Money-weighted return (IRR), a year', shown, lambda cs: pct(avg(rate(c) for c in cs)),
          note='– in a bear line: no fall big enough in that period, so nothing bought. In brackets: bought less than 6 months '
               "before the period's end,"
               ' so the rate annualizes a few weeks; left out of the averages and the gaps.')

    md.extend(['## Bear minus monthly: money-weighted (IRR), points a year', '', 'All: the average over the periods where bear bought.', '',
               '| Index | Line | ' + ' | '.join(periods) + ' | All |', '|---|---|' + '---|' * (len(periods) + 1)])
    for name, symbol, _ in INDEXES:
        for line in lines[:-1]:
            md.append(f'| {name} | {line} | ' + ' | '.join('(short)' if (c := get.get((symbol, line, p))) and short(c) else pts(gap(symbol, line, p))
                                                       for p in periods) + f' | {pts(all_gap(symbol, line))} |')
    md.append('')

    table('Gain on the whole budget, idle cash included', lambda c: pct(whole(c)), lambda cs: pct(whole_all(cs)),
          note='Value at the end plus the money never spent (cash at 0%), against the budget: the total gain over the period, not a year.')
    table('Worst calendar year', lambda c: f"{pct(num(c['worst_return']))} ({c['worst_year']})" if c['worst_year'] else '–',
          worst_all)
    table('Budget at work', lambda c: pct(num(c['budget_at_work']), False), lambda cs: pct(avg(num(c['budget_at_work']) for c in cs), False),
          note='The share of the budget invested, on average over the period\'s days.')
    table(f'Spent (of {budget:,.0f} a period)', lambda c: f"{float(c['invested']):,.0f} ({float(c['invested']) / budget * 100:.0f}%)",
          lambda cs: f"{sum(float(c['invested']) for c in cs):,.0f}")
    table('Value at the end', lambda c: f"{float(c['end_value']):,.0f}", lambda cs: f"{sum(float(c['end_value']) for c in cs):,.0f}")
    table('Trades', lambda c: c['trades'], lambda cs: str(sum(int(c['trades']) for c in cs)), only=lines[:-1])

    (ROOT / 'out' / 'bear-indexes.md').write_text('\n'.join(md), encoding='utf-8')
    print('Wrote research/out/bear-indexes.md and .csv')


if __name__ == '__main__':
    main()
