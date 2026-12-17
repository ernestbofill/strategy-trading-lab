"""STL2's money model in 4-year periods started every 2 years (Ernest, 2026-12-17): over 20 years the account grows
with its deposits, so the early crash trades weigh little against later ones; fresh periods weigh each start alike.

    python research/stl2/periods.py   # writes research/stl2/periods.md and periods.csv

Each period is a fresh account (combined.py's defaults: 5,000 on the first day, 600 a month, a 1,000 reserve, cash at
3%) from 1 January, run 4 years (the last to the last price), with Trend on SPY 45% / the DAX 30% / QQQ 25%. At the end
the account is valued as held: open Comeback lots at that close. Comeback has no cap and fills every signal that passes
the sector cap: 3% of invested amounts + cash a trade (--pct to change), at least 300 and at most 1,000, with an extra deposit for what
the cash can't cover (Ernest's ask), and as STL2's decided test (2026-12-16) with Trend sold first. Before tax, plus the
main run after Spanish tax sold at the end (taxes.py). Yahoo prices from the committed dataset (research/yahoo-dataset):
no prices for members delisted since, so 2008-09 is flattered (README, *Limits*).
"""
import argparse, statistics
import combined as cb
import stl_data as sd
import taxes

LENGTH, STEP, COUNT, PCT = 4, 2, 9, 3.0


def variants(start, trade_pct=PCT):
    p_str = f'{trade_pct:g}%'
    A = lambda **k: argparse.Namespace(**{**dict(start=start, initial=5000.0, monthly=600.0, reserve=1000.0, rate=3.0,
                                                trade=300.0, flat=(trade_pct, float('inf'), 1000.0), cap=100.0, short='add',
                                                trend=True, comeback=True, tax=False), **k})
    return [(f'{p_str} (300-1,000), extra deposit when short', A()),
            (f'{p_str} (300-1,000), Trend sold first, then an extra deposit', A(short='sell+add')),
            ('Trend alone', A(comeback=False)),
            (f'{p_str} (300-1,000), extra deposit, after tax sold', A(tax=True))]


def build_periods(last, length, step, count=None, start_year=None):
    """Build `length`-year periods starting every `step` years: from `start_year` up to `last` (including a trailing
    partial period of at least `length - 1` years), or `count` periods ending at `last` via `stl_data.periods`."""
    if start_year is None:
        return sd.periods(today=last, length=length, step=step, count=count)
    out, y = [], start_year
    while True:
        start = sd.D(y, 1, 1)
        end = sd.D(y + length - 1, 12, 31)
        if start > last or (end > last and (last - start).days < (length - 1) * 365 - 30):
            break
        out.append(dict(label=f'{y}–{end.year % 100:02d}', start=start, end=min(end, last), partial=end > last))
        y += step
        if count and len(out) >= count:
            break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--length', type=int, default=LENGTH)
    ap.add_argument('--step', type=int, default=STEP)
    ap.add_argument('--count', type=int, default=None)
    ap.add_argument('--start-year', type=int, default=None)
    ap.add_argument('--pct', type=float, default=PCT)
    ap.add_argument('--out', default='periods')
    a = ap.parse_args()
    spy_bars, _ = sd.chart('SPY')
    last = spy_bars[-1]['date']
    ps = build_periods(last, a.length, a.step, a.count or (COUNT if a.start_year is None else None), a.start_year)
    mk = cb.Market(ps[0]['start'])
    print(f'{len(mk.stocks)} stocks with prices, {sum(len(v) for v in mk.signals.values())} signals, prices to {last}', flush=True)
    results, flat = [], []
    for p in ps:
        rows = []
        for name, args in variants(p['start'], a.pct):
            acc = cb.Account(mk, args).run(end=p['end'])
            r = taxes.row(name, acc, mk)
            r['by_year'] = {y: (int(acc.st.get(f'buys {y}', 0)), acc.extra.get(y, 0.0)) for y in range(p['start'].year, p['end'].year + 1)}
            rows.append(r)
            flat.append({'period': p['label'], 'start': p['start'], 'end': acc.end, **{k: v for k, v in r.items() if k not in ('years', 'by_year')}})
            r_irr = r['irr_sold'] if args.tax else r['irr']
            s_irr = r['spy_sold'] if args.tax else r['spy_irr']
            print(f"{p['label']} {name}: {r_irr:.1%} (SPY {s_irr:.1%}), extra {r.get('extra deposits $', 0):,.0f}", flush=True)
        results.append((p, rows))
    (cb.HERE / f'{a.out}.md').write_text(report(results, last, a.length, a.step, a.pct), encoding='utf-8')
    keys = list(dict.fromkeys(k for r in flat for k in r))
    sd.write_csv(cb.HERE / f'{a.out}.csv', flat, keys)


def report(results, last, length=LENGTH, step=STEP, trade_pct=PCT):
    pct, money = cb.pct, cb.money
    names = [n for n, _ in variants(results[0][0]['start'], trade_pct)]
    main_, sell, trend, taxed = range(4)
    lines = [f'# STL2 in {length}-year periods every {step} years', '',
             f'Made by `research/stl2/periods.py` (Yahoo prices to {last}, the committed dataset). Each period is a fresh '
             'account from 1 January: 5,000, then 600 a month. The rules are in the script\'s docstring. In USD, before tax '
             'unless noted. *SPY* is every deposit of that run (extra ones too) bought into SPY that day.', '',
             '## Each period', '',
             sd.md_table(['Period', 'Run 1: IRR (SPY)', 'Run 1: extra deposits', 'Run 1: largest fall (SPY)', 'Run 2: IRR (SPY)',
                          'Run 2: sold from Trend / extra', 'Trend alone: IRR (SPY)', 'Run 1 after tax, sold (SPY sold)'],
                         [[p['label'] + (f' (to {last})' if p['partial'] else ''),
                           f"{pct(rows[main_]['irr'])} ({pct(rows[main_]['spy_irr'])})", money(rows[main_].get('extra deposits $', 0)),
                           f"{pct(rows[main_]['max_dd'])} ({pct(rows[main_]['spy_dd'])})",
                           f"{pct(rows[sell]['irr'])} ({pct(rows[sell]['spy_irr'])})",
                           f"{money(rows[sell].get('sold for cash $', 0))} / {money(rows[sell].get('extra deposits $', 0))}",
                           f"{pct(rows[trend]['irr'])} ({pct(rows[trend]['spy_irr'])})",
                           f"{pct(rows[taxed]['irr_sold'])} ({pct(rows[taxed]['spy_sold'])})"] for p, rows in results]), '',
             'Runs: 1 = ' + names[main_] + '; 2 = ' + names[sell] + '.', '']
    summ = []
    for k, rk, sk in ((main_, 'irr', 'spy_irr'), (sell, 'irr', 'spy_irr'), (trend, 'irr', 'spy_irr'), (taxed, 'irr_sold', 'spy_sold')):
        irrs = [rows[k][rk] for _, rows in results]
        ex = [rows[k][rk] - rows[k][sk] for _, rows in results]
        summ.append([names[k], pct(statistics.mean(irrs)), pct(statistics.median(irrs)),
                     f"{'+' if statistics.mean(ex) >= 0 else ''}{statistics.mean(ex) * 100:.1f} pts",
                     f"{sum(e > 0 for e in ex)} of {len(ex)}", pct(min(irrs)),
                     pct(min(rows[k]['max_dd'] for _, rows in results))])
    lines += ['## Over the periods', '', 'Each period weighs the same.', '',
              sd.md_table(['Run', 'Mean IRR', 'Median IRR', 'Mean vs SPY (same deposits)', 'Periods ahead of SPY', 'Worst period',
                           'Worst fall'], summ), '']
    lines += ['## Comeback in run 1', '', 'Buys and extra deposits by year of the period (buys / extra).', '',
              sd.md_table(['Period', 'Put in (extra)', 'Value', 'Buys', 'Signals', 'Peak lots', 'Peak in Comeback', 'Peak share (cost)',
                           'Comeback IRR (SPY same days)', 'Comeback profit', 'By year'],
                          [[p['label'], f"{money(r['deposited'])} ({money(r.get('extra deposits $', 0))})", money(r['value']),
                            int(r.get('comeback buys', 0)), int(r.get('signals', 0)), int(r.get('max open lots', 0)),
                            money(r.get('max comeback invested $', 0)), f"{r.get('max comeback share %', 0):.0f}%",
                            f"{pct(r['cb_irr'])} ({pct(r['cb_spy_irr'])})" if 'cb_irr' in r else '',
                            money(r['cb_profit']) if 'cb_profit' in r else '',
                            ', '.join(f"{y % 100:02d}: {b} / {money(e)}" for y, (b, e) in r['by_year'].items() if b or e)]
                           for p, rows in results for r in [rows[main_]]]), '']
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    main()
