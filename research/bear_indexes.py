"""Bear markets on world indexes: each index its own test, against the same index bought monthly (baseline 3).

Usage: python research/bear_indexes.py [settings.json]   (default research/settings/bear-indexes.json)

Fetches each index's daily prices from Yahoo (cached in research/data), runs research/backtest once per index with
"pool": [symbol], and writes research/out/bear-indexes.md and .csv, plus each index's own report (bear-<name>.md).
Prices are the index points in its own currency, with no exchange rate: a return is in that currency, as an investor
there would see it. The rates are price returns (dividends left out), except the DAX, a total-return index.
"""
import csv, json, subprocess, sys
from pathlib import Path

from stl_data import ROOT, chart, write_prices

INDEXES = [  # (name, Yahoo symbol, currency)
    ('S&P 500', '^GSPC', 'USD'),
    ('Nasdaq Composite', '^IXIC', 'USD'),
    ('Bovespa (Brazil)', '^BVSP', 'BRL'),
    ('KOSPI (Korea)', '^KS11', 'KRW'),
    ('NIFTY 50 (India)', '^NSEI', 'INR'),
    ('Nikkei 225 (Japan)', '^N225', 'JPY'),
    ('DAX 40 (Germany)', '^GDAXI', 'EUR'),
    ('IBEX 35 (Spain)', '^IBEX', 'EUR'),
]
STRATEGY, BASELINE = 'Strategy', '3 · The pool, monthly'
# Periods left out of the results, with the reason (Ernest, 2026-12-05).
EXCLUDED = {
    ('^KS11', '2023–26'): "Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31)",
}


def slug(symbol):
    return symbol.lstrip('^').lower()


def main():
    settings = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'settings' / 'bear-indexes.json').resolve()
    repo = ROOT.parent
    rows, firsts = [], {}
    for name, symbol, currency in INDEXES:
        bars, _ = chart(symbol)
        if not bars:
            sys.exit(f'No prices from Yahoo for {symbol}.')
        write_prices(symbol, bars)
        firsts[symbol] = bars[0]['date']
        out = f'bear-{slug(symbol)}'
        print(f'{name} ({symbol}): {len(bars)} days from {bars[0]["date"]}')
        subprocess.run(['dotnet', 'run', '--project', str(repo / 'research' / 'backtest'), '--', str(settings),
                        '--set', f'pool=["{symbol}"]', '--name', out], check=True, cwd=repo, stdout=subprocess.DEVNULL)
        with open(ROOT / 'out' / f'{out}-periods.csv', newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                if r['line'] in (STRATEGY, BASELINE) and (symbol, r['period']) not in EXCLUDED:
                    rows.append(dict(index=name, symbol=symbol, currency=currency, **r))
    write(settings, rows, firsts)


def pct(x, signed=True):
    if x in (None, ''):
        return '–'
    v = float(x) * 100
    return f'{v:+.1f}%' if signed else f'{v:.0f}%'


def write(settings, rows, firsts):
    with open(ROOT / 'out' / 'bear-indexes.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    periods = list(dict.fromkeys(r['period'] for r in rows))
    get = {(r['symbol'], r['line'], r['period']): r for r in rows}
    conf = json.loads(settings.read_text(encoding='utf-8'))
    md = ['# Bear markets on world indexes', '',
          f'From `research/bear_indexes.py`: the app\'s *Bear markets* rules (`research/backtest`) on each index alone, settings '
          f'`research/settings/{settings.name}`. Baseline: the same index, an equal share of the budget every month of the period. '
          'Each index in its own currency (no exchange rate), price returns without dividends (the DAX includes them). '
          'Money-weighted (IRR) on the money invested: idle cash is left out; *All* is the average of the periods.', '']
    md.extend(f'Left out: {dict((s, n) for n, s, _ in INDEXES)[sym]} {period}: {why}.' for (sym, period), why in EXCLUDED.items())
    md.extend(['',
          '```json', json.dumps(conf, indent=2), '```', ''])

    def avg(xs):
        xs = [float(x) for x in xs if x not in (None, '')]
        return sum(xs) / len(xs) if xs else None

    def table(title, cell, all_cell, lines=(STRATEGY, BASELINE)):
        md.extend([f'## {title}', '', '| Index | Line | ' + ' | '.join(periods) + ' | All |',
                   '|---|---|' + '---|' * (len(periods) + 1)])
        for name, symbol, _ in INDEXES:
            for line in lines:
                cells = [get.get((symbol, line, p)) for p in periods]
                md.append(f'| {name} | {"Bear" if line == STRATEGY else "Monthly"} | '
                          + ' | '.join(cell(c) if c else '–' for c in cells) + f' | {all_cell([c for c in cells if c])} |')
        md.append('')

    table('Money-weighted return (IRR), a year', lambda c: pct(c['rate']), lambda cs: pct(avg(c['rate'] for c in cs)))

    md.extend(['## Bear minus monthly: money-weighted (IRR), points a year', '', 'All: the average over the periods where bear bought.', '', '| Index | ' + ' | '.join(periods) + ' | All |',
               '|---|' + '---|' * (len(periods) + 1)])
    gaps_all = []
    for name, symbol, _ in INDEXES:
        gaps = []
        for p in periods:
            s, b = get.get((symbol, STRATEGY, p)), get.get((symbol, BASELINE, p))
            gaps.append((float(s['rate']) - float(b['rate'])) * 100 if s and b and s['rate'] and b['rate'] else None)
        # Only the periods where both have a rate: bear buys nothing in a period with no bear market.
        both = [g for g in gaps if g is not None]
        all_gap = sum(both) / len(both) if both else None
        gaps_all.append(all_gap)
        md.append(f'| {name} | ' + ' | '.join('–' if g is None else f'{g:+.1f}' for g in gaps)
                  + f' | {"–" if all_gap is None else f"{all_gap:+.1f}"} |')
    md.append('')

    table('Worst calendar year', lambda c: f"{pct(c['worst_return'])} ({c['worst_year']})" if c['worst_year'] else '–',
          lambda cs: min((f"{pct(c['worst_return'])} ({c['worst_year']})" for c in cs if c['worst_return']),
                         key=lambda s: float(s.split('%')[0]), default='–'))
    table('Budget at work', lambda c: pct(c['budget_at_work'], False), lambda cs: pct(avg(c['budget_at_work'] for c in cs), False))
    budget = float(conf['budget'])
    table(f'Spent (of {budget:,.0f} a period)', lambda c: f"{float(c['invested']):,.0f} ({float(c['invested']) / budget * 100:.0f}%)",
          lambda cs: f"{sum(float(c['invested']) for c in cs):,.0f}")
    table('Value at the end', lambda c: f"{float(c['end_value']):,.0f}", lambda cs: f"{sum(float(c['end_value']) for c in cs):,.0f}")
    md.extend(['## The whole budget, idle cash included', '',
               'Value at the end plus the money never spent (held as cash at 0%), against the budget: the total gain over the period, '
               'not a year. Bear waits in cash through a period with no bear market; monthly spends it all.', ''])
    table('Gain on the whole budget', lambda c: pct((float(c['end_value']) + budget - float(c['invested'])) / budget - 1),
          lambda cs: pct(sum(float(c['end_value']) + budget - float(c['invested']) for c in cs) / (budget * len(cs)) - 1))
    table('Trades', lambda c: c['trades'], lambda cs: str(sum(int(c['trades']) for c in cs)), lines=(STRATEGY,))

    late = [f'{n} from {firsts[s]}' for n, s, _ in INDEXES if str(firsts[s]) > '2006-01-01']
    if late:
        md.extend(['Prices start late on Yahoo: ' + '; '.join(late) + '.', ''])
    (ROOT / 'out' / 'bear-indexes.md').write_text('\n'.join(md), encoding='utf-8')
    print('Wrote research/out/bear-indexes.md and .csv')


if __name__ == '__main__':
    main()
