"""A template on world indexes: each index its own test, against the same index bought monthly (baseline 3).

Usage: python research/index_tests.py research/settings/bear-indexes.json   (or trend-indexes.json)

The settings' "variants" are the strategy lines, each a label and the settings it changes ("set", as research/backtest's
--set), e.g. Bear at -25% and -20%. Fetches each index's daily prices from Yahoo (cached in research/data), runs
research/backtest once per index and variant with "pool": [symbol], and writes one report, research/out/<settings>.md, with
its data in <settings>.csv. Each run's own CSVs (periods, trades) stay in research/out/<settings>-runs/.
Each index is in its own currency, with no exchange rate: a return is in that currency, as an investor there would see it.
SPY and the DAX include dividends; the other indexes are price only.
"""
import csv, datetime as dt, json, subprocess, sys
from pathlib import Path

from stl_data import ROOT, chart, periods as period_list, write_prices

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
STRATEGY, BASELINE = 'Strategy', '3 · The pool, monthly'
# Periods left out of the results, with the reason (Ernest, 2026-12-05).
EXCLUDED = {
    ('^KS11', '2023–26'): "Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31)",
    ('^KS11', '2021–26'): "Yahoo's KOSPI prices for 2026 look wrong (4,300 to 8,800 and back to 5,300, a +18% day on 2026-07-31)",
}
SHORT_DAYS = 182  # Money in for less than this before the period's end: its IRR annualizes a few weeks' move.


def slug(symbol):
    return symbol.lstrip('^').lower()


def main():
    if len(sys.argv) < 2:
        sys.exit('Usage: python research/index_tests.py <settings.json>')
    settings = Path(sys.argv[1]).resolve()
    conf = json.loads(settings.read_text(encoding='utf-8'))
    variants = conf.get('variants') or [dict(label=conf['template'], set={})]
    repo = ROOT.parent
    runs = ROOT / 'out' / f'{settings.stem}-runs'
    runs.mkdir(parents=True, exist_ok=True)
    rows, firsts = [], {}
    for name, symbol, currency in INDEXES:
        bars, _ = chart(symbol)
        if not bars:
            sys.exit(f'No prices from Yahoo for {symbol}.')
        write_prices(symbol, bars)
        firsts[symbol] = bars[0]['date']
        print(f'{name} ({symbol}): {len(bars)} days from {bars[0]["date"]}')
        for n, variant in enumerate(variants):
            out = f'{slug(symbol)}-{n + 1}'
            sets = [a for k, v in variant['set'].items() for a in ('--set', f'{k}={json.dumps(v)}')]
            subprocess.run(['dotnet', 'run', '--project', str(repo / 'research' / 'backtest'), '--', str(settings),
                            '--set', f'pool=["{symbol}"]', *sets, '--name', f'{runs.name}/{out}'],
                           check=True, cwd=repo, stdout=subprocess.DEVNULL)
            (runs / f'{out}.md').unlink()  # One report for every index.
            with open(runs / f'{out}-trades.csv', newline='', encoding='utf-8') as f:
                first_buy = {}
                for t in csv.DictReader(f):
                    first_buy.setdefault(t['period'], t['date'])
            with open(runs / f'{out}-periods.csv', newline='', encoding='utf-8') as f:
                for r in csv.DictReader(f):
                    if (symbol, r['period']) in EXCLUDED:
                        continue
                    # The baseline doesn't depend on the variant: once, from the first run.
                    if r['line'] == STRATEGY:
                        rows.append(dict(index=name, symbol=symbol, currency=currency, line=variant['label'],
                                         **{k: v for k, v in r.items() if k != 'line'}, first_buy=first_buy.get(r['period'], '')))
                    elif r['line'] == BASELINE and n == 0:
                        rows.append(dict(index=name, symbol=symbol, currency=currency, line='Monthly',
                                         **{k: v for k, v in r.items() if k != 'line'}, first_buy=''))
    write(settings, conf, variants, rows, firsts, chart('SPY')[0][-1]['date'])


def num(x):
    return None if x in (None, '') else float(x)


def pct(x, signed=True):
    if x is None:
        return '–'
    return f'{x * 100:+.1f}%' if signed else f'{x * 100:.0f}%'


def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def write(settings, conf, variants, rows, firsts, last):
    with open(ROOT / 'out' / f'{settings.stem}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    periods = list(dict.fromkeys(r['period'] for r in rows))
    lines = [v['label'] for v in variants] + ['Monthly']
    title = conf.get('title', conf['template'])
    get = {(r['symbol'], r['line'], r['period']): r for r in rows}
    budget = float(conf['budget'])
    ends = {p['label']: p['end'] for p in period_list(last, conf.get('years', 20), conf['yearsAPeriod'], conf.get('periodStep'),
                                                      conf.get('periodCount'), conf.get('periodStepMonths'))}

    def short(c):  # The strategy's money went in under SHORT_DAYS before the period's end.
        if not c['first_buy']:
            return False
        end = min(ends.get(c['period'], dt.date(2000 + int(c['period'][-2:]), 12, 31)), last)
        return (end - dt.date.fromisoformat(c['first_buy'])).days < SHORT_DAYS

    def rate(c):  # Left out of every average and gap when short.
        return None if short(c) else num(c['rate'])

    def shown(c):
        return f"({pct(num(c['rate']))})" if short(c) else pct(rate(c))

    def gap(symbol, line, p):
        s, b = get.get((symbol, line, p)), get.get((symbol, 'Monthly', p))
        return (rate(s) - rate(b)) * 100 if s and b and rate(s) is not None and rate(b) is not None else None

    def all_gap(symbol, line):  # Over the periods where the strategy bought.
        return avg([gap(symbol, line, p) for p in periods])

    def used(cs):  # The budget used, over the periods: amount and share.
        spent = sum(float(c['invested']) for c in cs)
        return f'{spent:,.0f} ({spent / (budget * len(cs)) * 100:.0f}%)' if cs else '–'

    def at_work(cs):
        return pct(avg(num(c['budget_at_work']) for c in cs), False)

    def worst_all(cs):
        worst = min(((num(c['worst_return']), c['worst_year']) for c in cs if c['worst_year']), default=None)
        return f'{pct(worst[0])} ({worst[1]})' if worst else '–'

    def pts(g):
        return '–' if g is None else f'{g:+.1f}'

    md = [f'# {title} on world indexes', '',
          f"From `research/index_tests.py`: the app's *{title}* rules (`research/backtest`) on each index alone, settings "
          f'`research/settings/{settings.name}`. Lines: ' + '; '.join(f"*{v['label']}*" + (f": {v['note']}" if v.get('note') else '')
                                                                  for v in variants) + '. '
          'Baseline: the same index, an equal share of the budget every month of the period (*Monthly*).', '',
          '- **Currency:** each index in its own, with no exchange rate (300 is 300 of that currency).',
          '- **Dividends:** included for SPY and the DAX (a total-return index); the other indexes are price only, so their '
          'strategy and monthly lines both leave dividends out.',
          '- **Money-weighted (IRR)** on the money invested: idle cash is left out. *Budget at work* and *Budget used* show how much of it was invested.']
    md += [f'- **Left out:** {dict((s, n) for n, s, _ in INDEXES)[sym]} {period}: {why}.' for (sym, period), why in EXCLUDED.items()]
    md += [f'- **Prices start late on Yahoo:** {n} from {firsts[s]}, so it sits out the periods before.'
           for n, s, _ in INDEXES if str(firsts[s]) > '2006-01-01']
    md += ['', '```json', json.dumps(conf, indent=2), '```', '']

    # ---------- summary ----------
    md += ['## Summary, all periods', '',
           'IRR: a year, the average of the periods where the line bought (not those bought under 6 months before the end). Gap: the strategy minus monthly, the average over the periods '
           "where it bought. Budget at work: the share invested, on average over the days. Budget used: what was spent, of the periods' budgets.", '',
           '| Index | ' + ' | '.join(f'IRR {l}' for l in lines) + ' | ' + ' | '.join(f'Gap {l}' for l in lines[:-1])
           + ' | ' + ' | '.join(f'At work {l}' for l in lines) + ' | ' + ' | '.join(f'Used {l}' for l in lines) + ' | ' + ' | '.join(f'Periods bought {l}' for l in lines[:-1]) + ' |',
           '|---|' + '---|' * (4 * len(lines) - 1 + len(lines) - 1)]
    for name, symbol, _ in INDEXES:
        cs = {l: [get[(symbol, l, p)] for p in periods if (symbol, l, p) in get] for l in lines}
        md.append(f'| {name} | ' + ' | '.join(pct(avg(rate(c) for c in cs[l])) for l in lines)
                  + ' | ' + ' | '.join(pts(all_gap(symbol, l)) for l in lines[:-1])
                  + ' | ' + ' | '.join(at_work(cs[l]) for l in lines) + ' | ' + ' | '.join(used(cs[l]) for l in lines)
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
          note='– in a strategy line: nothing bought in that period. In brackets: bought less than 6 months '
               "before the period's end,"
               ' so the rate annualizes a few weeks; left out of the averages and the gaps.')

    md.extend(['## The strategy minus monthly: money-weighted (IRR), points a year', '', 'All: the average over the periods where it bought.', '',
               '| Index | Line | ' + ' | '.join(periods) + ' | All |', '|---|---|' + '---|' * (len(periods) + 1)])
    for name, symbol, _ in INDEXES:
        for line in lines[:-1]:
            md.append(f'| {name} | {line} | ' + ' | '.join('(short)' if (c := get.get((symbol, line, p))) and short(c) else pts(gap(symbol, line, p))
                                                       for p in periods) + f' | {pts(all_gap(symbol, line))} |')
    md.append('')

    table('Worst calendar year', lambda c: f"{pct(num(c['worst_return']))} ({c['worst_year']})" if c['worst_year'] else '–',
          worst_all)
    table('Budget at work', lambda c: pct(num(c['budget_at_work']), False), at_work,
          note='The share of the budget invested, on average over the period\'s days.')
    table(f'Budget used (of {budget:,.0f} a period)', lambda c: used([c]), used)
    table('Value at the end', lambda c: f"{float(c['end_value']):,.0f}", lambda cs: f"{sum(float(c['end_value']) for c in cs):,.0f}")
    table('Trades', lambda c: c['trades'], lambda cs: str(sum(int(c['trades']) for c in cs)), only=lines[:-1])

    (ROOT / 'out' / f'{settings.stem}.md').write_text('\n'.join(md), encoding='utf-8')
    print(f'Wrote research/out/{settings.stem}.md and .csv')


if __name__ == '__main__':
    main()
