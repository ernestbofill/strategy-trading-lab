"""Test Comeback rules on the complete Nasdaq-listed S&P 500 pool (same QQQ proxy as research/leaders/leaders.spec.md).

Uses research/data/draft-6y-refresh12m.json (annual Jan 1 S&P 500 membership, 62–142 Nasdaq stocks,
no random 20-stock draws). Outside-funded per signal (no idle cash counted, no tax).
Compared directly against buying QQQ with the exact same amount on the exact same days.

Windows (matching research/leaders/leaders.spec.md):
  1. Five 4-year periods (2007–10, 2011–14, 2015–18, 2019–22, 2023–26)
  2. Five 6-year periods (2005–10, 2009–14, 2013–18, 2017–22, 2021–26)
  3. One continuous 20-year run (2007–2026), pool refreshed every Jan 1 (1 buy per crash via 252d cooldown,
     and 1 buy ever) — evaluated both held to 2026 AND at exact 1, 2, and 3 years after each buy.
  4. Out-of-sample check on the complete non-Nasdaq S&P 500 pool (vs. SPY).
  5. Complementarity / overlap check with Leaders (research/leaders/leaders.spec.md) on the same 2007–2026 pool.

Writes research/comeback/out/qqq-pool-test.md.
Usage: python3 research/comeback/qqq_pool_test.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import json
import statistics
from collections import defaultdict
from pathlib import Path

from comeback_engine import (
    Trade,
    eval_benchmark_same_days,
    eval_trades_unconstrained,
    generate_comeback_trades,
    get_index_regime,
    get_precomputed,
    shares_for,
)
from run_study import DATA_DIR, OUT_DIR, REPO, md_table, pct, pts
from strong_signals import bench_forward_return, forward_return

NASDAQ_EXCHANGES = {'NMS', 'NGM', 'NCM'}
PER_TRADE = 200.0
END_DATE = dt.date(2026, 12, 4)

PERIODS_4Y = [
    ('2007–10', dt.date(2007, 1, 1), dt.date(2010, 12, 31)),
    ('2011–14', dt.date(2011, 1, 1), dt.date(2014, 12, 31)),
    ('2015–18', dt.date(2015, 1, 1), dt.date(2018, 12, 31)),
    ('2019–22', dt.date(2019, 1, 1), dt.date(2022, 12, 31)),
    ('2023–26', dt.date(2023, 1, 1), END_DATE),
]

PERIODS_6Y = [
    ('2005–10', dt.date(2005, 1, 1), dt.date(2010, 12, 31)),
    ('2009–14', dt.date(2009, 1, 1), dt.date(2014, 12, 31)),
    ('2013–18', dt.date(2013, 1, 1), dt.date(2018, 12, 31)),
    ('2017–22', dt.date(2017, 1, 1), dt.date(2022, 12, 31)),
    ('2021–26', dt.date(2021, 1, 1), END_DATE),
]

RULES = [
    ('Current spec (-30%, cap 4, no idx filter)', dict(dd=30, max_legs=4, min_leg=1, max_buys=4, mode='standard', reg='all')),
    ('Option A: 2 beatdowns same bear + Idx -15% (1 buy)', dict(dd=30, max_legs=4, min_leg=2, max_buys=1, mode='same_bear_no_sma200', reg='idx_dd15_90d')),
    ('Option A2: 2 beatdowns same bear + Idx <SMA200 (1 buy)', dict(dd=30, max_legs=4, min_leg=2, max_buys=1, mode='same_bear_no_sma200', reg='idx_below_sma200')),
    ('Option B-50: Single -50% + Idx -15% (1 buy)', dict(dd=50, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-55: Single -55% + Idx -15% (1 buy)', dict(dd=55, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-60: Single -60% + Idx -15% (1 buy)', dict(dd=60, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-65: Single -65% + Idx -15% (1 buy)', dict(dd=65, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Option B-70: Single -70% + Idx -15% (1 buy)', dict(dd=70, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='idx_dd15_90d')),
    ('Ref: Single -60% no idx filter (1 buy)', dict(dd=60, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='all')),
    ('Ref: Single -70% no idx filter (1 buy)', dict(dd=70, max_legs=1, min_leg=1, max_buys=1, mode='standard', reg='all')),
]


def load_annual_pools() -> tuple[dict[int, list[str]], dict[int, list[str]]]:
    """Load exact annual Jan 1 Nasdaq & non-Nasdaq S&P 500 pools from research/data/draft-6y-refresh12m.json."""
    d6 = json.loads((REPO / 'research/data/draft-6y-refresh12m.json').read_text(encoding='utf-8'))
    meta = json.loads((DATA_DIR / 'meta.json').read_text(encoding='utf-8'))
    nq_by_yr: dict[int, list[str]] = {}
    sp_by_yr: dict[int, list[str]] = {}
    for k, v in sorted(d6.items()):
        yr = int(k[:4])
        nq, sp = [], []
        for item in v['eligible']:
            sym = item['symbol']
            ex = meta.get(sym, {}).get('exchange')
            if get_precomputed(sym) is None:
                continue
            if ex in NASDAQ_EXCHANGES:
                nq.append(sym)
            elif ex is not None:
                sp.append(sym)
        nq_by_yr[yr] = sorted(set(nq))
        sp_by_yr[yr] = sorted(set(sp))
    return nq_by_yr, sp_by_yr


def passes_regime(reg_obj, signal_date: dt.date, r_code: str) -> bool:
    if r_code == 'all':
        return True
    r = reg_obj.at(signal_date)
    if r_code == 'idx_below_sma200':
        return bool(r['below_sma200'])
    if r_code == 'idx_dd15_90d':
        return bool(r['dd15_90d'])
    if r_code == 'idx_dd20_90d':
        return bool(r['dd20_90d'])
    raise ValueError(r_code)


def run_periods_window(
    annual_pools: dict[int, list[str]],
    periods: list[tuple[str, dt.date, dt.date]],
    bench: str,
    cfg: dict,
) -> dict:
    """Run rule on multi-year period windows (pool fixed at each period's Jan 1, matching leaders.spec.md)."""
    reg = get_index_regime(bench)
    p_rows = []
    s_irrs, b_irrs = [], []
    ahead, valid = 0, 0
    tot_buys = 0

    for lbl, start, end in periods:
        syms = annual_pools[start.year]
        trades: list[Trade] = []
        for sym in syms:
            ts, sat_out = generate_comeback_trades(
                sym, start, end,
                drawdown_pct=cfg['dd'],
                max_legs=cfg['max_legs'],
                mode=cfg['mode'],
            )
            if sat_out:
                continue
            kept = 0
            for t in ts:
                if t.leg < cfg['min_leg']:
                    continue
                if not passes_regime(reg, t.signal_date, cfg['reg']):
                    continue
                trades.append(t)
                kept += 1
                if kept >= cfg['max_buys']:
                    break
        # Drop sub-30d year-end trades only if a period has <=2 trades so 3-day Dec 2018 returns don't explode XIRR
        sr = eval_trades_unconstrained(trades, end, PER_TRADE)
        br = eval_benchmark_same_days([(t.fill_date, PER_TRADE) for t in trades], end, bench)
        tot_buys += len(trades)
        if sr['irr'] is not None and br['irr'] is not None:
            s_irrs.append(sr['irr'])
            b_irrs.append(br['irr'])
            valid += 1
            if sr['irr'] > br['irr']:
                ahead += 1
        p_rows.append(dict(label=lbl, n=len(trades), s_irr=sr['irr'], b_irr=br['irr']))

    return dict(
        tot_buys=tot_buys,
        s_irr=statistics.mean(s_irrs) if s_irrs else None,
        b_irr=statistics.mean(b_irrs) if b_irrs else None,
        ahead=f'{ahead} of {valid}',
        periods=p_rows,
    )


def run_continuous_20y(
    annual_pools: dict[int, list[str]],
    bench: str,
    cfg: dict,
    *,
    repeat_cooldown_days: int = 365,  # 1 buy per stock per crash/year (calendar days); 99999 = once ever
) -> dict:
    """Continuous 20-year run (2007-01-01 to 2026-12-04), pool refreshed every Jan 1 (exact match to leaders.spec.md).

    A stock can only signal during years it is in the Jan 1 Nasdaq S&P 500 pool. Once bought, it is held to
    2026-12-04 (and also measured at exact 1, 2, and 3 years after entry).
    """
    reg = get_index_regime(bench)
    start = dt.date(2007, 1, 1)
    end = END_DATE

    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(2007, 2027):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    trades: list[Trade] = []
    by_year: dict[int, int] = defaultdict(int)

    # For continuous 20y: allow unlimited engine legs (max_legs=20) so a stock crashing in 2008 can signal again in 2020/2022,
    # while enforcing per-crash cap via repeat_cooldown_days (for 1-buy rules) or cfg['max_buys'] within each 4y crash!
    is_spec_cap4 = (cfg['max_buys'] == 4 and cfg['dd'] == 30 and cfg['min_leg'] == 1)
    engine_max_legs = 30

    for sym, years in sorted(sym_years.items()):
        # Run engine over full 2007-2026 (note: for stocks added after 2007, start at their first eligible year so warm-up passes!)
        first_yr = min(years)
        sym_start = max(start, dt.date(first_yr, 1, 1))
        ts, sat_out = generate_comeback_trades(
            sym, sym_start, end,
            drawdown_pct=cfg['dd'],
            max_legs=engine_max_legs,
            mode=cfg['mode'],
        )
        if sat_out:
            continue
        last_fill: dt.date | None = None
        buys_in_cluster = 0
        for t in ts:
            if t.signal_date.year not in years:
                continue
            if t.leg < cfg['min_leg']:
                continue
            if not passes_regime(reg, t.signal_date, cfg['reg']):
                continue
            if is_spec_cap4:
                # Allow up to 4 buys per crash cluster; reset cluster if >= 365 days since last buy
                if last_fill is not None and (t.fill_date - last_fill).days >= 365:
                    buys_in_cluster = 0
                if buys_in_cluster >= 4:
                    continue
                buys_in_cluster += 1
            else:
                if last_fill is not None and (t.fill_date - last_fill).days < repeat_cooldown_days:
                    continue
            last_fill = t.fill_date
            trades.append(t)
            by_year[t.fill_date.year] += 1

    # 1) Held to 2026-12-04 IRR vs QQQ same days
    sr = eval_trades_unconstrained(trades, end, PER_TRADE)
    br = eval_benchmark_same_days([(t.fill_date, PER_TRADE) for t in trades], end, bench)

    # 2) Exact 1y, 2y, 3y forward holds vs QQQ same days
    horizons = {}
    for h in (1, 2, 3):
        recs = []
        for t in trades:
            r = forward_return(t.symbol, t.fill_date, t.fill_open, h, end)
            b = bench_forward_return(bench, t.fill_date, h, end)
            if r is not None and b is not None:
                recs.append((r, b, r - b, t))
        if not recs:
            horizons[h] = None
            continue
        mr = statistics.mean(x[0] for x in recs)
        mb = statistics.mean(x[1] for x in recs)
        med_r = statistics.median(x[0] for x in recs)
        med_ex = statistics.median(x[2] for x in recs)
        wr = sum(1 for x in recs if x[0] > 0) / len(recs)
        beat = sum(1 for x in recs if x[2] > 0) / len(recs)
        ar = (1.0 + mr) ** (1.0 / h) - 1.0 if mr > -1.0 else -1.0
        ab = (1.0 + mb) ** (1.0 / h) - 1.0 if mb > -1.0 else -1.0
        p_star = (mr - mb) / (mr + 1.0) if mr > mb else 0.0
        horizons[h] = dict(
            n=len(recs), mr=mr, mb=mb, ex=mr - mb,
            med_r=med_r, med_ex=med_ex, wr=wr, beat=beat,
            ar=ar, ab=ab, ann_ex=ar - ab, p_star=p_star,
            recs=recs,
        )

    return dict(
        trades=trades,
        n_total=len(trades),
        by_year=dict(by_year),
        hold_irr=sr['irr'],
        hold_bench_irr=br['irr'],
        hold_invested=sr['invested'],
        hold_end=sr['end_value'],
        hold_bench_end=br['end_value'],
        horizons=horizons,
    )


def run_leaders_baseline_20y(annual_pools: dict[int, list[str]], bench: str = 'QQQ') -> list[tuple[str, dt.date]]:
    """Run exact Leaders spec (RS +70%, 15%-25% below 52w high, 252 trading-day repeat) to check overlap with Comeback."""
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    b_dates = pre_b.dates
    b_close = pre_b.close
    b_idx = {d: i for i, d in enumerate(b_dates)}
    b_ret252 = [None if i < 252 else (b_close[i] / b_close[i - 252] - 1.0) for i in range(len(b_close))]

    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(2007, 2027):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    buys: list[tuple[str, dt.date]] = []
    for sym, years in sorted(sym_years.items()):
        pre = get_precomputed(sym)
        if pre is None:
            continue
        dates, closes, hi252 = pre.dates, pre.close, pre.high252
        last_buy_i = -10**9
        for i in range(252, len(dates) - 1):
            d = dates[i]
            if d < dt.date(2007, 1, 1) or d > END_DATE or d.year not in years:
                continue
            if i - last_buy_i < 252:
                continue
            g = closes[i] / closes[i - 252] - 1.0
            if g < 0.70 or hi252[i] is None:
                continue
            dd = 1.0 - closes[i] / hi252[i]
            if dd < 0.15 or dd > 0.25:
                continue
            bi = b_idx.get(d)
            if bi is None:
                bi = bisect.bisect_right(b_dates, d) - 1
            if bi < 252 or b_ret252[bi] is None:
                continue
            if g < 0.70 + max(0.0, b_ret252[bi]):
                continue
            fill_d = dates[i + 1]
            if fill_d <= END_DATE:
                buys.append((sym, fill_d))
                last_buy_i = i + 1
    return buys


def fmt_dollar(r: float) -> str:
    return f'${1000 * (1 + r):,.0f}'


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    print('Complete Nasdaq S&P 500 pool size by year:', ', '.join(f'{y}:{len(nq_by_yr[y])}' for y in range(2005, 2027, 3)), flush=True)

    sections = [
        '# Comeback on the Complete Nasdaq S&P 500 Pool (Same QQQ Proxy as `leaders.spec.md`)',
        '',
        'Uses the **complete** eligible Nasdaq-listed S&P 500 pool (`62–142` stocks, from `research/data/draft-6y-refresh12m.json`, '
        'no 20-stock random draws). Outside-funded per signal (no idle cash counted, no tax), compared directly against putting the '
        '**exact same amount into QQQ on the exact same days**.',
    ]

    # 1. Continuous 20-year run (2007-26, annual Jan 1 refresh): 1y, 2y, 3y holds AND Hold-to-2026 IRR
    rows_20y_h = []
    rows_20y_irr = []
    res_20y_map = {}
    for rname, cfg in RULES:
        r20 = run_continuous_20y(nq_by_yr, 'QQQ', cfg, repeat_cooldown_days=365)
        r4 = run_periods_window(nq_by_yr, PERIODS_4Y, 'QQQ', cfg)
        r6 = run_periods_window(nq_by_yr, PERIODS_6Y, 'QQQ', cfg)
        res_20y_map[rname] = r20

        h1, h2, h3 = r20['horizons'][1], r20['horizons'][2], r20['horizons'][3]
        def cell(h):
            if h is None:
                return '–'
            return f"{fmt_dollar(h['mr'])} vs {fmt_dollar(h['mb'])} ({h['ann_ex']*100:+.1f} pts/yr)"

        pk_yr = max(r20['by_year'], key=r20['by_year'].get) if r20['by_year'] else 0
        pk_n = r20['by_year'].get(pk_yr, 0)

        rows_20y_h.append([
            rname,
            f"{r20['n_total']} ({r20['n_total']/20:.1f}/yr)",
            f"{pk_n} ({pk_yr})",
            cell(h1),
            cell(h2),
            cell(h3),
            f"{h3['wr']*100:.0f}% / {h3['beat']*100:.0f}%" if h3 else '–',
            f"{h3['p_star']*100:.0f}%" if h3 else '–',
        ])

        rows_20y_irr.append([
            rname,
            f"{r4['tot_buys']} | {pct(r4['s_irr'])} vs {pct(r4['b_irr'])} ({pts(r4['s_irr'], r4['b_irr'])}, {r4['ahead']})",
            f"{r6['tot_buys']} | {pct(r6['s_irr'])} vs {pct(r6['b_irr'])} ({pts(r6['s_irr'], r6['b_irr'])}, {r6['ahead']})",
            f"{r20['n_total']} | {pct(r20['hold_irr'])} vs {pct(r20['hold_bench_irr'])} ({pts(r20['hold_irr'], r20['hold_bench_irr'])})",
        ])

    t1 = md_table(
        ['Rule (complete Nasdaq pool, ~67–142 stocks)', '20y buys', 'Peak yr', 'After 1y ($1k vs QQQ)', 'After 2y ($1k vs QQQ)', 'After 3y ($1k vs QQQ)', '3y Win/Beat', '3y p*'],
        rows_20y_h,
    )
    t2 = md_table(
        ['Rule (hold to window end, vs QQQ same days)', 'Five 4y periods (2007–26)', 'Five 6y periods (2005–26)', 'Continuous 20y (2007–26)'],
        rows_20y_irr,
    )
    print('\n=== 1. Complete Nasdaq Pool — 1y, 2y, 3y Forward Holds (2007–26, annual Jan 1 refresh) ===\n' + t1, flush=True)
    print('\n=== 2. Complete Nasdaq Pool — Leaders-Spec Windows (4y, 6y, 20y Hold IRR vs QQQ) ===\n' + t2, flush=True)
    sections.append('## 1. Complete Nasdaq pool: 1, 2, and 3 years after buy (2007–26, refreshed every Jan 1)\n\n' + t1)
    sections.append('## 2. Same 3 test windows as `leaders.spec.md` (held to window end, vs. QQQ same days)\n\n' + t2)

    # 3. Year-by-year ACTUAL buy counts on the complete Nasdaq pool + Leaders overlap!
    leaders_buys = run_leaders_baseline_20y(nq_by_yr, 'QQQ')
    leaders_by_yr = defaultdict(int)
    for _, d in leaders_buys:
        leaders_by_yr[d.year] += 1

    picks = [
        ('Spec -30% c4', RULES[0][0]),
        ('Opt A (2bd -15%)', RULES[1][0]),
        ('Opt B-55', RULES[4][0]),
        ('Opt B-60', RULES[5][0]),
        ('Opt B-65', RULES[6][0]),
        ('Opt B-70', RULES[7][0]),
    ]
    yr_rows = []
    for yr in range(2007, 2027):
        row = [str(yr), str(len(nq_by_yr[yr])), str(leaders_by_yr.get(yr, 0)) if leaders_by_yr.get(yr, 0) else '·']
        for _, rname in picks:
            n = res_20y_map[rname]['by_year'].get(yr, 0)
            row.append(str(n) if n else '·')
        yr_rows.append(row)
    yr_rows.append(
        ['**Total (20y)**', '', f'**{len(leaders_buys)}**']
        + [f"**{res_20y_map[rn]['n_total']}**" for _, rn in picks]
    )
    t3 = md_table(['Year', 'Pool', 'Leaders'] + [lbl for lbl, _ in picks], yr_rows)
    print('\n=== 3. Exact Annual Buys on Complete Nasdaq Pool (Comeback vs. Leaders) ===\n' + t3, flush=True)
    sections.append(
        '## 3. Exact buys per year on the complete Nasdaq pool (and overlap with `Leaders`)\n\n'
        'Actual number of signals generated across all Nasdaq S&P 500 members each year (not scaled to 20 stocks).\n\n' + t3
    )

    # 4. List actual stocks bought by Option B-60 in 2020, 2022–23, 2025 (and top/bottom trades overall)
    b60 = res_20y_map[RULES[5][0]]
    recent_b60 = [t for t in b60['trades'] if t.fill_date.year >= 2020]
    rec_rows = []
    for t in sorted(recent_b60, key=lambda x: x.fill_date):
        r1 = forward_return(t.symbol, t.fill_date, t.fill_open, 1, END_DATE)
        r2 = forward_return(t.symbol, t.fill_date, t.fill_open, 2, END_DATE)
        r3 = forward_return(t.symbol, t.fill_date, t.fill_open, 3, END_DATE)
        q2 = bench_forward_return('QQQ', t.fill_date, 2, END_DATE)
        rec_rows.append([
            t.fill_date.isoformat(), t.symbol, f'{t.max_dd_before_signal:.0f}%',
            pct(r1, True), pct(r2, True), pct(q2, True), pct(r3, True),
        ])
    t4 = md_table(['Fill date', 'Stock', 'Max 52w DD', '1y ret', '2y ret', 'QQQ 2y', '3y ret'], rec_rows)
    print('\n=== 4. Actual Option B-60 Trades (2020–2026, complete Nasdaq pool) ===\n' + t4, flush=True)
    sections.append('## 4. Actual trades fired by Option B-60 (2020–2026, complete Nasdaq pool)\n\n' + t4)

    # 5. Out-of-sample check: Complete Non-Nasdaq S&P 500 pool (2007-26, annual Jan 1 refresh, vs SPY)
    sp_rows = []
    for rname, cfg in RULES[:8]:
        r20_sp = run_continuous_20y(sp_by_yr, 'SPY', cfg, repeat_cooldown_days=365)
        h1, h2, h3 = r20_sp['horizons'][1], r20_sp['horizons'][2], r20_sp['horizons'][3]
        def cell(h):
            if h is None:
                return '–'
            return f"{fmt_dollar(h['mr'])} vs {fmt_dollar(h['mb'])} ({h['ann_ex']*100:+.1f} pts/yr)"
        sp_rows.append([
            rname, f"{r20_sp['n_total']} ({r20_sp['n_total']/20:.1f}/yr)",
            cell(h1), cell(h2), cell(h3),
            f"{h3['wr']*100:.0f}% / {h3['beat']*100:.0f}%" if h3 else '–',
            f"{h3['p_star']*100:.0f}%" if h3 else '–',
        ])
    t5 = md_table(
        ['Rule (complete Non-Nasdaq S&P 500, ~228–355 stocks)', '20y buys', 'After 1y ($1k vs SPY)', 'After 2y ($1k vs SPY)', 'After 3y ($1k vs SPY)', '3y Win/Beat', '3y p*'],
        sp_rows,
    )
    print('\n=== 5. Out-of-Sample: Complete Non-Nasdaq S&P 500 Pool (2007–26, vs. SPY) ===\n' + t5, flush=True)
    sections.append('## 5. Out-of-sample: complete non-Nasdaq S&P 500 pool (2007–26, vs. SPY same days)\n\n' + t5)

    out_path = OUT_DIR / 'qqq-pool-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
