"""Evaluate 'few, strong signals' Comeback rules for an outside-funded watchlist (separate from Trend + Bear).

Uses exact 1-year and 3-year forward returns from each signal's fill date vs. buying the index (QQQ / SPY / ^GDAXI)
on the exact same day and holding for the exact same horizon — eliminating calendar-boundary XIRR artifacts and
idle-cash distortion. Also reports 20-year cash-demand pacing (per 20-stock list), zombie/tail rates, and
realistic 20-year stock-level survivorship stress tests.

Writes research-comeback/out/strong-signals.md.
Usage: python3 research/research-comeback/strong_signals.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from comeback_engine import (
    Trade,
    generate_comeback_trades,
    get_index_regime,
    get_precomputed,
    shares_for,
)
from fetch_data import EURO_LARGE_CAPS
from run_study import (
    DATA_DIR,
    OUT_DIR,
    PERIODS_EARLY,
    PERIODS_MAIN,
    build_sp500_pools,
    md_table,
    pct,
)

# 16 candidate rules spanning baseline, 2-beatdown, deep single drawdown, and systemic index regime gates.
CANDIDATES = [
    ('1. Spec: DD 30%, cap 4 (baseline)', dict(dd=30, max_legs=4, min_leg=1, max_buys=4, mode='standard', reg='all')),
    ('2. Def A: skip leg 1 (30%, legs 2–4)', dict(dd=30, max_legs=4, min_leg=2, max_buys=3, mode='standard', reg='all')),
    ('3. Def B: same bear <SMA200 (30%, up to 3)', dict(dd=30, max_legs=4, min_leg=2, max_buys=3, mode='same_bear_no_sma200', reg='all')),
    ('4. Single DD 45%, cap 4', dict(dd=45, max_legs=4, min_leg=1, max_buys=4, mode='standard', reg='all')),
    ('5. Single DD 50%, cap 2', dict(dd=50, max_legs=4, min_leg=1, max_buys=2, mode='standard', reg='all')),
    ('6. Idx<SMA200 + DD 30% cap 4', dict(dd=30, max_legs=4, min_leg=1, max_buys=4, mode='standard', reg='idx_below_sma200')),
    ('7. Idx<SMA200 + Def A (legs 2–4)', dict(dd=30, max_legs=4, min_leg=2, max_buys=3, mode='standard', reg='idx_below_sma200')),
    ('8. Idx<SMA200 + Def A (cap 2: legs 2–3)', dict(dd=30, max_legs=4, min_leg=2, max_buys=2, mode='standard', reg='idx_below_sma200')),
    ('9. Idx<SMA200 + Def B (same bear, cap 2)', dict(dd=30, max_legs=4, min_leg=2, max_buys=2, mode='same_bear_no_sma200', reg='idx_below_sma200')),
    ('10. Idx DD>=15%(90d) + Def A (legs 2–4)', dict(dd=30, max_legs=4, min_leg=2, max_buys=3, mode='standard', reg='idx_dd15_90d')),
    ('11. Idx DD>=15%(90d) + Def B (same bear, cap 2)', dict(dd=30, max_legs=4, min_leg=2, max_buys=2, mode='same_bear_no_sma200', reg='idx_dd15_90d')),
    ('12. Idx DD>=15%(90d) + DD 45% cap 2', dict(dd=45, max_legs=4, min_leg=1, max_buys=2, mode='standard', reg='idx_dd15_90d')),
    ('13. Idx DD>=15%(90d) + DD 45% cap 4', dict(dd=45, max_legs=4, min_leg=1, max_buys=4, mode='standard', reg='idx_dd15_90d')),
    ('14. Idx DD>=15%(90d) + DD 50% cap 2', dict(dd=50, max_legs=4, min_leg=1, max_buys=2, mode='standard', reg='idx_dd15_90d')),
    ('15. Idx DD>=20%(90d) + DD 40% cap 2', dict(dd=40, max_legs=4, min_leg=1, max_buys=2, mode='standard', reg='idx_dd20_90d')),
    ('16. Idx DD>=20%(90d) + Def B (same bear, cap 2)', dict(dd=30, max_legs=4, min_leg=2, max_buys=2, mode='same_bear_no_sma200', reg='idx_dd20_90d')),
]


def forward_return(symbol: str, fill_date: dt.date, fill_open: float, horizon_years: int, max_end: dt.date) -> float | None:
    """Exact net return (with 0.1% fee + 0.1% spread on buy) from fill_date open to fill_date + horizon_years close.

    Returns None if the target date is beyond max_end (not enough forward history yet).
    """
    target = dt.date(fill_date.year + horizon_years, min(fill_date.month, 12), min(fill_date.day, 28))
    if target > max_end:
        return None
    pre = get_precomputed(symbol)
    if pre is None:
        return None
    idx = bisect.bisect_left(pre.dates, target)
    if idx >= len(pre.dates):
        idx = len(pre.dates) - 1
    if (pre.dates[idx] - fill_date).days < horizon_years * 350:
        return None
    sh = shares_for(1.0, fill_open)
    return sh * pre.close[idx] - 1.0


def bench_forward_return(bench: str, fill_date: dt.date, horizon_years: int, max_end: dt.date) -> float | None:
    """Exact net return (0.2% buy cost) of buying `bench` on fill_date and holding for `horizon_years`."""
    target = dt.date(fill_date.year + horizon_years, min(fill_date.month, 12), min(fill_date.day, 28))
    if target > max_end:
        return None
    pre = get_precomputed(bench)
    if pre is None:
        return None
    i0 = bisect.bisect_left(pre.dates, fill_date)
    i1 = bisect.bisect_left(pre.dates, target)
    if i0 >= len(pre.dates) or i1 >= len(pre.dates):
        return None
    return (1.0 - 0.002) * pre.close[i1] / pre.close[i0] - 1.0


def filter_trades_for_candidate(
    pools: dict[str, list[str]],
    periods: list[tuple[str, dt.date, dt.date]],
    bench: str,
    cfg: dict,
) -> tuple[list[tuple[str, Trade, float]], dict[int, float]]:
    """Collect trades across all periods in `pools`.

    Returns:
      - list of (period_label, Trade, weight_per_20) where weight_per_20 = 20 / pool_size
      - dict of year -> expected trades on a 20-stock watchlist in that year
    """
    reg = get_index_regime(bench)
    out: list[tuple[str, Trade, float]] = []
    by_year: dict[int, float] = defaultdict(float)

    for lbl, start, end in periods:
        syms = pools[lbl]
        if not syms:
            continue
        w20 = 20.0 / len(syms)
        for sym in syms:
            ts, sat_out = generate_comeback_trades(
                sym, start, end,
                drawdown_pct=cfg['dd'],
                max_legs=cfg['max_legs'],
                mode=cfg['mode'],
            )
            if sat_out:
                continue
            kept_for_sym = 0
            for t in ts:
                if t.leg < cfg['min_leg']:
                    continue
                if kept_for_sym >= cfg['max_buys']:
                    break
                r_code = cfg['reg']
                if r_code != 'all':
                    r = reg.at(t.signal_date)
                    if r_code == 'idx_below_sma200' and not r['below_sma200']:
                        continue
                    elif r_code == 'idx_dd15_90d' and not r['dd15_90d']:
                        continue
                    elif r_code == 'idx_dd20_90d' and not r['dd20_90d']:
                        continue
                kept_for_sym += 1
                out.append((lbl, t, w20))
                by_year[t.fill_date.year] += w20
    return out, by_year


def percentile(vals: list[float], p: float) -> float:
    s = sorted(vals)
    if not s:
        return 0.0
    k = (len(s) - 1) * p
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def summarize_candidate(
    trades_w: list[tuple[str, Trade, float]],
    by_year: dict[int, float],
    bench: str,
    max_end: dt.date,
    n_years: int,
    horizon: int = 3,
) -> dict:
    """Compute forward-return quality, pacing, tail risk, and survivorship-adjusted returns."""
    recs = []  # (period, symbol, ret_h, bench_h, excess_h, ret_1y, bench_1y)
    for lbl, t, _ in trades_w:
        r_h = forward_return(t.symbol, t.fill_date, t.fill_open, horizon, max_end)
        b_h = bench_forward_return(bench, t.fill_date, horizon, max_end)
        r_1 = forward_return(t.symbol, t.fill_date, t.fill_open, 1, max_end)
        b_1 = bench_forward_return(bench, t.fill_date, 1, max_end)
        if r_h is not None and b_h is not None:
            recs.append((lbl, t.symbol, r_h, b_h, r_h - b_h, r_1, b_1))

    buys_20_total = sum(w for _, _, w in trades_w)
    buys_20_yr = buys_20_total / n_years
    max_yr_buys = max(by_year.values()) if by_year else 0.0
    max_yr = max(by_year, key=by_year.get) if by_year else 0
    active_yrs = sum(1 for v in by_year.values() if v >= 0.5)

    if not recs:
        return dict(
            n=0, buys_20_total=buys_20_total, buys_20_yr=buys_20_yr,
            max_yr_buys=max_yr_buys, max_yr=max_yr, active_yrs=active_yrs,
            mean_r=None, med_r=None, mean_b=None, med_b=None,
            mean_ex=None, med_ex=None, win_rate=None, beat_rate=None,
            p10=None, zombie_rate=None, ex_at_p10_fail=None, breakeven_p=None,
            mean_1y_ex=None,
        )

    rets = [x[2] for x in recs]
    benches = [x[3] for x in recs]
    excess = [x[4] for x in recs]
    ex_1y = [x[5] - x[6] for x in recs if x[5] is not None and x[6] is not None]

    mean_r = statistics.mean(rets)
    med_r = statistics.median(rets)
    mean_b = statistics.mean(benches)
    med_b = statistics.median(benches)
    mean_ex = mean_r - mean_b
    med_ex = statistics.median(excess)
    win_rate = sum(1 for r in rets if r > 0) / len(rets)
    beat_rate = sum(1 for e in excess if e > 0) / len(excess)
    p10 = percentile(rets, 0.10)
    zombie_rate = sum(1 for r in rets if r <= -0.40) / len(rets)

    # Analytic exact expected 3y return if each bought stock independently goes to -100% with prob p:
    # E[R(p)] = (1 - p) * mean_r + p * (-1.0)
    # Break-even p* where E[R(p*)] = mean_b: p* = (mean_r - mean_b) / (mean_r + 1.0)
    ex_at_p10_fail = (0.90 * mean_r - 0.10) - mean_b
    ex_at_p15_fail = (0.85 * mean_r - 0.15) - mean_b
    if mean_r <= mean_b:
        breakeven_p = 0.0
    else:
        breakeven_p = (mean_r - mean_b) / (mean_r + 1.0)

    return dict(
        n=len(recs),
        buys_20_total=buys_20_total,
        buys_20_yr=buys_20_yr,
        max_yr_buys=max_yr_buys,
        max_yr=max_yr,
        active_yrs=active_yrs,
        mean_r=mean_r,
        med_r=med_r,
        mean_b=mean_b,
        med_b=med_b,
        mean_ex=mean_ex,
        med_ex=med_ex,
        win_rate=win_rate,
        beat_rate=beat_rate,
        p10=p10,
        zombie_rate=zombie_rate,
        ex_at_p10_fail=ex_at_p10_fail,
        ex_at_p15_fail=ex_at_p15_fail,
        breakeven_p=breakeven_p,
        mean_1y_ex=statistics.mean(ex_1y) if ex_1y else None,
        by_year=by_year,
    )


def fmt_ret(x: float | None, signed: bool = False) -> str:
    if x is None:
        return '–'
    return f'{x * 100:+.1f}%' if signed else f'{x * 100:.1f}%'


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads((DATA_DIR / 'meta.json').read_text(encoding='utf-8'))
    _, nq_pools, sp_pools = build_sp500_pools(meta)

    max_end = dt.date(2026, 12, 4)

    # Build Eurozone pools (2007-26)
    euro_pools = {}
    for plbl, pstart, pend in PERIODS_MAIN:
        y, mo = divmod(pstart.month - 1 - 15, 12)
        warm = dt.date(pstart.year + y, mo + 1, 1)
        euro_pools[plbl] = sorted(
            s for s in EURO_LARGE_CAPS
            if (pre := get_precomputed(s)) is not None and pre.dates[0] <= warm + dt.timedelta(days=7) and pre.dates[-1] >= pstart
        )

    sections: list[str] = [
        '# Comeback: Few, Strong Signals (Outside-Funded Watchlist)',
        '',
        'Designed for a standalone Comeback watchlist funded on demand from outside money (leaving `Trend + Bear` untouched). '
        'Every trade is judged by its **exact 3-year forward return** from fill date vs. putting that same outside dollar into '
        'the index (`QQQ`, `SPY`, or `^GDAXI`) on that exact same day and holding for 3 years. '
        'Signals after Dec 2023 do not yet have a full 3-year forward window and are excluded from the 3-year return stats (still counted in pacing).',
    ]

    all_summaries: dict[str, dict[str, dict]] = {}

    for uni_label, pools, periods, bench, n_yrs in [
        ('Nasdaq S&P 500 (2007–26, vs QQQ)', nq_pools, PERIODS_MAIN, 'QQQ', 20),
        ('Non-Nasdaq S&P 500 (2007–26, vs SPY)', sp_pools, PERIODS_MAIN, 'SPY', 20),
        ('Eurozone Blue Chips (2007–26, vs ^GDAXI TR)', euro_pools, PERIODS_MAIN, '^GDAXI', 20),
        ('Dot-Com Bust & Recovery: Nasdaq (2000–06, vs QQQ)', nq_pools, PERIODS_EARLY, 'QQQ', 7),
        ('Dot-Com Bust & Recovery: Non-Nasdaq (2000–06, vs SPY)', sp_pools, PERIODS_EARLY, 'SPY', 7),
    ]:
        rows = []
        all_summaries[uni_label] = {}
        for cname, cfg in CANDIDATES:
            tw, by_yr = filter_trades_for_candidate(pools, periods, bench, cfg)
            s = summarize_candidate(tw, by_yr, bench, max_end, n_yrs, horizon=3)
            all_summaries[uni_label][cname] = s
            rows.append([
                cname,
                f"{s['buys_20_total']:.0f} ({s['buys_20_yr']:.1f}/yr)",
                f"{s['max_yr_buys']:.1f} ({s['max_yr']})" if s['max_yr'] else '0',
                str(s['n']),
                f"{fmt_ret(s['mean_r'])} / {fmt_ret(s['med_r'])}",
                fmt_ret(s['mean_b']),
                f"{fmt_ret(s['mean_ex'], True)} / {fmt_ret(s['med_ex'], True)}",
                f"{fmt_ret(s['win_rate'])} / {fmt_ret(s['beat_rate'])}",
                f"{fmt_ret(s['p10'], True)} / {fmt_ret(s['zombie_rate'])}",
                f"{fmt_ret(s['ex_at_p10_fail'], True)} ({s['breakeven_p'] * 100:.1f}%)" if s['breakeven_p'] is not None else '–',
            ])
        tbl = md_table(
            [
                'Rule', '20-stock buys (pace)', 'Peak yr (year)', '3y n',
                '3y Mean / Med', 'Index 3y', '3y Excess Mean / Med',
                'Win / Beat idx', 'P10 / Zombie(≤-40%)', 'Excess @10% zeros (p*)',
            ],
            rows,
        )
        print(f'\n=== {uni_label} ===\n' + tbl, flush=True)
        sections.append(f'## {uni_label}\n\n' + tbl)

    # Year-by-year cash-demand pacing table (2007-2026) on a 20-stock Nasdaq list for top finalists
    finalists = [
        '1. Spec: DD 30%, cap 4 (baseline)',
        '7. Idx<SMA200 + Def A (legs 2–4)',
        '10. Idx DD>=15%(90d) + Def A (legs 2–4)',
        '11. Idx DD>=15%(90d) + Def B (same bear, cap 2)',
        '12. Idx DD>=15%(90d) + DD 45% cap 2',
        '14. Idx DD>=15%(90d) + DD 50% cap 2',
        '16. Idx DD>=20%(90d) + Def B (same bear, cap 2)',
    ]
    nq_s = all_summaries['Nasdaq S&P 500 (2007–26, vs QQQ)']
    yr_rows = []
    for yr in range(2007, 2027):
        row = [str(yr)]
        for fn in finalists:
            v = nq_s[fn]['by_year'].get(yr, 0.0)
            row.append(f'{v:.1f}' if v >= 0.05 else '·')
        yr_rows.append(row)
    yr_rows.append(['**Total (20y)**'] + [f"**{nq_s[fn]['buys_20_total']:.1f}**" for fn in finalists])
    yr_rows.append(['**Peak yr ($500/buy)**'] + [f"**${nq_s[fn]['max_yr_buys'] * 500:,.0f}**" for fn in finalists])

    short_heads = ['Year', 'Spec 30% c4', 'SMA200+DefA', 'DD15+DefA', 'DD15+DefB c2', 'DD15+DD45 c2', 'DD15+DD50 c2', 'DD20+DefB c2']
    yr_tbl = md_table(short_heads, yr_rows)
    print('\n=== Year-by-Year Signal Pace on a 20-Stock Nasdaq Watchlist ===\n' + yr_tbl)
    sections.append(
        '## Year-by-year signal pace on a 20-stock Nasdaq watchlist (2007–26)\n\n'
        'Expected number of buys per year on a 20-stock watchlist (scaled from full Nasdaq S&P 500 pool). '
        '`·` means < 0.05 buys (essentially zero signals that year).\n\n' + yr_tbl
    )

    # Cross-universe scorecard for the finalists (mean excess, median excess, beat-index rate, break-even p*)
    sc_rows = []
    unis = [
        'Nasdaq S&P 500 (2007–26, vs QQQ)',
        'Non-Nasdaq S&P 500 (2007–26, vs SPY)',
        'Eurozone Blue Chips (2007–26, vs ^GDAXI TR)',
        'Dot-Com Bust & Recovery: Nasdaq (2000–06, vs QQQ)',
        'Dot-Com Bust & Recovery: Non-Nasdaq (2000–06, vs SPY)',
    ]
    for cname, _ in CANDIDATES:
        vals = [all_summaries[u][cname] for u in unis]
        sc_rows.append([
            cname,
            f"{vals[0]['buys_20_yr']:.1f}/yr",
            f"{fmt_ret(vals[0]['mean_ex'], True)} ({fmt_ret(vals[0]['med_ex'], True)})",
            f"{fmt_ret(vals[1]['mean_ex'], True)} ({fmt_ret(vals[1]['med_ex'], True)})",
            f"{fmt_ret(vals[2]['mean_ex'], True)} ({fmt_ret(vals[2]['med_ex'], True)})",
            f"{fmt_ret(vals[3]['mean_ex'], True)} / {fmt_ret(vals[4]['mean_ex'], True)}",
            f"{vals[0]['breakeven_p']*100:.0f}% / {vals[1]['breakeven_p']*100:.0f}% / {vals[2]['breakeven_p']*100:.0f}%",
        ])
    sc_tbl = md_table(
        ['Rule', 'NQ pace', 'NQ 3y ex (med)', 'SPx 3y ex (med)', 'Euro 3y ex (med)', '2000–06 NQ / SPx ex', 'p* NQ/SPx/EU'],
        sc_rows,
    )
    print('\n=== Cross-Universe Scorecard ===\n' + sc_tbl)
    sections.insert(3, '## Cross-universe scorecard (3-year forward excess vs. index, same days)\n\n' + sc_tbl)

    out_path = OUT_DIR / 'strong-signals.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
