"""Run the full 2-beatdown Comeback research study and save tables/data to research-comeback/out/.

Usage: python3 research/research-comeback/run_study.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import random
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from comeback_engine import (
    Trade,
    eval_benchmark_same_days,
    eval_fixed_budget,
    eval_list_held,
    eval_trades_unconstrained,
    generate_comeback_trades,
    get_index_regime,
    get_precomputed,
    last_close_on_or_before,
    run_trend_bear_with_comeback,
    shares_for,
)
from fetch_data import EURO_LARGE_CAPS, load_sp500_symbols

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA_DIR = HERE / 'data'
OUT_DIR = HERE / 'out'
SP500_DATA = REPO / 'backend/src/StrategyTradingLab.Api/Backtest/Data'

NASDAQ_EXCHANGES = {'NMS', 'NGM', 'NCM'}

PERIODS_MAIN = [
    ('2007–10', dt.date(2007, 1, 1), dt.date(2010, 12, 31)),
    ('2011–14', dt.date(2011, 1, 1), dt.date(2014, 12, 31)),
    ('2015–18', dt.date(2015, 1, 1), dt.date(2018, 12, 31)),
    ('2019–22', dt.date(2019, 1, 1), dt.date(2022, 12, 31)),
    ('2023–26', dt.date(2023, 1, 1), dt.date(2026, 12, 4)),  # Exact match to research/out/ for apples-to-apples
]

PERIODS_EARLY = [
    ('2000–03', dt.date(2000, 1, 1), dt.date(2003, 12, 31)),
    ('2003–06', dt.date(2003, 1, 1), dt.date(2006, 12, 31)),
]

NOISE = {
    'inc', 'incorporated', 'corp', 'corporation', 'co', 'company', 'the', 'plc', 'ltd', 'limited',
    'group', 'holdings', 'holding', 'class', 'sa', 'nv', 'and', 'com', 'trust',
}


def md_table(head: list[str], body: list[list[str]]) -> str:
    return '\n'.join(
        ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
        + ['| ' + ' | '.join(map(str, r)) + ' |' for r in body]
    )


def pct(x: float | None, signed: bool = False) -> str:
    if x is None:
        return '–'
    return f'{x * 100:+.1f}%' if signed else f'{x * 100:.1f}%'


def pts(a: float | None, b: float | None) -> str:
    if a is None or b is None:
        return '–'
    return f'{(a - b) * 100:+.1f}'


def names_match(a: str, b: str) -> bool:
    def words(name: str) -> list[str]:
        out = []
        for c in unicodedata.normalize('NFD', name).lower():
            if c.isalnum():
                out.append(c)
            elif unicodedata.category(c) != 'Mn':
                out.append(' and ' if c == '&' else '' if c == '.' else ' ')
        return [w for w in ''.join(out).split() if w not in NOISE]

    x, y = words(a), words(b)
    if not x or not y:
        return True
    jx, jy = ''.join(x), ''.join(y)
    key = lambda ws, j: ws[0] if len(ws[0]) >= 3 else j[:3]
    return jx.startswith(key(y, jy)) or jy.startswith(key(x, jx))


def load_published_draws(filename: str) -> dict[str, dict[int, list[str]]]:
    """Return {period_label: {draw_no: [symbols]}} from research/out/comeback-*-draws-repeat-cap4.md."""
    p = REPO / 'research' / 'out' / filename
    out: dict[str, dict[int, list[str]]] = defaultdict(dict)
    in_draws = False
    for line in p.read_text(encoding='utf-8').splitlines():
        if line.startswith('## Each draw'):
            in_draws = True
            continue
        if not in_draws:
            continue
        m = re.match(r'\|\s*(\d{4}–\d{2})\s*\|\s*(\d+)\s*\|\s*([A-Z0-9,\s.-]+)\s*\|', line)
        if m:
            label, draw_no, syms = m.group(1), int(m.group(2)), [s.strip() for s in m.group(3).split(',')]
            out[label][draw_no] = syms
    return out


def build_sp500_pools(meta: dict[str, dict]) -> tuple[dict[str, dict], dict[str, list[str]], dict[str, list[str]]]:
    """Build drawable Nasdaq and non-Nasdaq S&P 500 pools for each start date + survivorship audit counts."""
    _, by_start = load_sp500_symbols()
    with open(SP500_DATA / 'wikipedia-current.csv', newline='', encoding='utf-8') as f:
        wiki_cur = {r['ticker']: r['name'] for r in csv.DictReader(f)}
    with open(SP500_DATA / 'wikipedia-changes.csv', newline='', encoding='utf-8') as f:
        wiki_chg = [
            (dt.date.fromisoformat(r['date']), r['added'] or None, r['added_name'] or None, r['removed'] or None, r['removed_name'] or None)
            for r in csv.DictReader(f)
        ]

    def wiki_name(ticker: str, d: dt.date) -> str | None:
        rem = sorted((c for c in wiki_chg if c[3] == ticker and c[0] > d), key=lambda c: c[0])
        if rem:
            return rem[0][4]
        if ticker in wiki_cur:
            return wiki_cur[ticker]
        add = sorted((c for c in wiki_chg if c[1] == ticker and c[0] <= d), key=lambda c: c[0], reverse=True)
        return add[0][2] if add else None

    audit: dict[str, dict] = {}
    nq_pools: dict[str, list[str]] = {}
    sp_pools: dict[str, list[str]] = {}

    start_to_label = {
        '2000-01-01': '2000–03',
        '2003-01-01': '2003–06',
        '2007-01-01': '2007–10',
        '2011-01-01': '2011–14',
        '2015-01-01': '2015–18',
        '2019-01-01': '2019–22',
        '2023-01-01': '2023–26',
    }

    for start_iso, members in by_start.items():
        d = dt.date.fromisoformat(start_iso)
        label = start_to_label[start_iso]
        y, mo = divmod(d.month - 1 - 15, 12)
        warm = dt.date(d.year + y, mo + 1, 1)
        reasons = Counter()
        missing_tickers: list[str] = []
        nq, sp = set(), set()

        for ticker, ysym, note in members:
            if not ysym:
                reasons['no_yahoo_symbol'] += 1
                missing_tickers.append(ticker)
                continue
            m = meta.get(ysym, {})
            if not m or m.get('bars', 0) == 0:
                reasons['no_yahoo_prices'] += 1
                missing_tickers.append(ticker)
                continue
            wn = wiki_name(ticker, d)
            if note is None and wn and m.get('name') and not names_match(wn, m['name']):
                reasons['name_mismatch_reused_ticker'] += 1
                missing_tickers.append(ticker)
                continue
            first = dt.date.fromisoformat(m['first'])
            last = dt.date.fromisoformat(m['last'])
            if first > warm + dt.timedelta(days=7) or last < d:
                reasons['no_warmup_history'] += 1
                missing_tickers.append(ticker)
                continue
            ex = m.get('exchange')
            if ex in NASDAQ_EXCHANGES:
                nq.add(ysym)
            elif ex is not None:
                sp.add(ysym)
            else:
                reasons['no_exchange'] += 1

        nq_pools[label] = sorted(nq)
        sp_pools[label] = sorted(sp)
        drawable = len(nq) + len(sp)
        audit[label] = {
            'total_members': len(members),
            'drawable': drawable,
            'nasdaq_drawable': len(nq),
            'other_drawable': len(sp),
            'missing_total': len(members) - drawable,
            'missing_pct': (len(members) - drawable) / len(members),
            'reasons': dict(reasons),
            'missing_sample': sorted(missing_tickers),
        }

    return audit, nq_pools, sp_pools


# ---------- Strategy runner helper ----------

def run_variant_on_symbols(
    symbols: list[str],
    start: dt.date,
    end: dt.date,
    bench: str,
    *,
    drawdown_pct: float = 30.0,
    max_legs: int = 4,
    min_leg: int = 1,
    mode: str = 'standard',
    reset_on_sma200: bool = False,
    regime_filter: str = 'all',
    per_trade: float = 200.0,
) -> tuple[list[Trade], dict, dict]:
    """Run one variant on a list of symbols in [start, end], returning (filtered_trades, strat_res, bench_same_days_res)."""
    reg = get_index_regime(bench)
    all_trades: list[Trade] = []
    for sym in symbols:
        ts, sat_out = generate_comeback_trades(
            sym, start, end,
            drawdown_pct=drawdown_pct,
            max_legs=max_legs,
            mode=mode,
            reset_on_sma200=reset_on_sma200,
        )
        if sat_out:
            continue
        for t in ts:
            if t.leg < min_leg:
                continue
            if regime_filter != 'all':
                r = reg.at(t.signal_date)
                if regime_filter == 'idx_below_sma200' and not r['below_sma200']:
                    continue
                elif regime_filter == 'idx_below_sma200_90d' and not r['below_sma200_90d']:
                    continue
                elif regime_filter == 'idx_dd15_90d' and not r['dd15_90d']:
                    continue
                elif regime_filter == 'idx_dd20_90d' and not r['dd20_90d']:
                    continue
                elif regime_filter == 'idx_dd15_now' and not r['dd15_now']:
                    continue
                elif regime_filter == 'idiosyncratic_only' and (r['below_sma200'] or r['dd15_90d']):
                    continue
            all_trades.append(t)

    strat = eval_trades_unconstrained(all_trades, end, per_trade=per_trade)
    bench_sd = eval_benchmark_same_days([(t.fill_date, per_trade) for t in all_trades], end, bench)
    return all_trades, strat, bench_sd


def eval_variant_on_draws(
    draws: dict[str, dict[int, list[str]]],
    periods: list[tuple[str, dt.date, dt.date]],
    bench: str,
    **kwargs,
) -> dict:
    """Evaluate a variant across 5 draws x N periods (exact structure of nasdaq_draws.py)."""
    per_period: dict[str, list[dict]] = {}
    all_trades_flat: list[tuple[str, int, Trade, float]] = []
    for label, start, end in periods:
        per_period[label] = []
        for draw_no, syms in sorted(draws[label].items()):
            trades, strat, bsd = run_variant_on_symbols(syms, start, end, bench, **kwargs)
            held = eval_list_held(syms, start, end, per_trade=kwargs.get('per_trade', 200.0))
            per_period[label].append(dict(
                draw=draw_no, trades=trades, strat=strat, bench_sd=bsd, held=held,
            ))
            for t in trades:
                lc = last_close_on_or_before(t.symbol, end)
                ret = (shares_for(200.0, t.fill_open) * lc[1] / 200.0 - 1.0) if lc else 0.0
                all_trades_flat.append((label, draw_no, t, ret))

    # Aggregate across periods (matching comeback-conclusion.md: average of draws with non-None IRR, and overall average of all non-None draws)
    period_summaries = {}
    all_s_irrs, all_b_irrs, all_h_irrs = [], [], []
    ahead_bench, valid_bench = 0, 0
    ahead_held, valid_held = 0, 0
    empty_draws = 0
    total_draws = 0
    total_buys_list = []

    for label, start, end in periods:
        rs = per_period[label]
        total_draws += len(rs)
        buys_p = [r['strat']['trades'] for r in rs]
        total_buys_list.extend(buys_p)
        s_irrs = [r['strat']['irr'] for r in rs if r['strat']['irr'] is not None]
        b_irrs = [r['bench_sd']['irr'] for r in rs if r['bench_sd']['irr'] is not None]
        h_irrs = [r['held']['irr'] for r in rs if r['held']['irr'] is not None]
        empty_draws += sum(1 for r in rs if r['strat']['trades'] == 0)
        for r in rs:
            if r['strat']['irr'] is not None and r['bench_sd']['irr'] is not None:
                valid_bench += 1
                if r['strat']['irr'] > r['bench_sd']['irr']:
                    ahead_bench += 1
            if r['strat']['irr'] is not None and r['held']['irr'] is not None:
                valid_held += 1
                if r['strat']['irr'] > r['held']['irr']:
                    ahead_held += 1
        all_s_irrs.extend(s_irrs)
        all_b_irrs.extend(b_irrs)
        all_h_irrs.extend(h_irrs)
        period_summaries[label] = dict(
            buys=statistics.mean(buys_p),
            invested=statistics.mean(r['strat']['invested'] for r in rs),
            profit=statistics.mean(r['strat']['profit'] for r in rs),
            s_irr=statistics.mean(s_irrs) if s_irrs else None,
            b_irr=statistics.mean(b_irrs) if b_irrs else None,
            h_irr=statistics.mean(h_irrs) if h_irrs else None,
            valid=len(s_irrs),
            n_draws=len(rs),
        )

    return dict(
        periods=period_summaries,
        avg_buys=statistics.mean(total_buys_list),
        s_irr=statistics.mean(all_s_irrs) if all_s_irrs else None,
        b_irr=statistics.mean(all_b_irrs) if all_b_irrs else None,
        h_irr=statistics.mean(all_h_irrs) if all_h_irrs else None,
        ahead_bench=f'{ahead_bench} of {valid_bench}',
        ahead_held=f'{ahead_held} of {valid_held}',
        empty_draws=f'{empty_draws} of {total_draws}',
        per_period_raw=per_period,
        all_trades=all_trades_flat,
    )


def eval_variant_on_full_pool(
    pools: dict[str, list[str]],
    periods: list[tuple[str, dt.date, dt.date]],
    bench: str,
    **kwargs,
) -> dict:
    """Evaluate a variant on EVERY drawable stock in the pool (no random-draw sampling variance)."""
    period_summaries = {}
    s_irrs, b_irrs, h_irrs = [], [], []
    all_trades: list[tuple[str, Trade, float]] = []
    for label, start, end in periods:
        syms = pools[label]
        trades, strat, bsd = run_variant_on_symbols(syms, start, end, bench, **kwargs)
        held = eval_list_held(syms, start, end, per_trade=kwargs.get('per_trade', 200.0))
        period_summaries[label] = dict(
            pool_size=len(syms),
            buys=strat['trades'],
            buys_per_20=strat['trades'] * 20.0 / len(syms) if syms else 0.0,
            s_irr=strat['irr'],
            b_irr=bsd['irr'],
            h_irr=held['irr'],
            profit=strat['profit'],
        )
        if strat['irr'] is not None:
            s_irrs.append(strat['irr'])
        if bsd['irr'] is not None:
            b_irrs.append(bsd['irr'])
        if held['irr'] is not None:
            h_irrs.append(held['irr'])
        for t in trades:
            lc = last_close_on_or_before(t.symbol, end)
            ret = (shares_for(200.0, t.fill_open) * lc[1] / 200.0 - 1.0) if lc else 0.0
            all_trades.append((label, t, ret))

    return dict(
        periods=period_summaries,
        buys_per_20=statistics.mean(p['buys_per_20'] for p in period_summaries.values()),
        total_buys=sum(p['buys'] for p in period_summaries.values()),
        s_irr=statistics.mean(s_irrs) if s_irrs else None,
        b_irr=statistics.mean(b_irrs) if b_irrs else None,
        h_irr=statistics.mean(h_irrs) if h_irrs else None,
        all_trades=all_trades,
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads((DATA_DIR / 'meta.json').read_text(encoding='utf-8'))

    nq_draws = load_published_draws('comeback-nasdaq-draws-repeat-cap4.md')
    sp_draws = load_published_draws('comeback-sp500x-draws-repeat-cap4.md')
    audit, nq_pools, sp_pools = build_sp500_pools(meta)

    report_sections: list[str] = []

    # =========================================================================
    # EXP 0: ENGINE VALIDATION AGAINST research/out/comeback-*-draws*.md
    # =========================================================================
    print('=== EXP 0: Engine Validation ===', flush=True)
    val_nq_1 = eval_variant_on_draws(nq_draws, PERIODS_MAIN, 'QQQ', drawdown_pct=30, max_legs=1)
    val_nq_4 = eval_variant_on_draws(nq_draws, PERIODS_MAIN, 'QQQ', drawdown_pct=30, max_legs=4)
    val_sp_1 = eval_variant_on_draws(sp_draws, PERIODS_MAIN, 'SPY', drawdown_pct=30, max_legs=1)
    val_sp_4 = eval_variant_on_draws(sp_draws, PERIODS_MAIN, 'SPY', drawdown_pct=30, max_legs=4)

    val_rows = [
        ['Nasdaq, cap 1 (research/ ref: 15.6 / 16.8% / 16.6%)', f"{val_nq_1['avg_buys']:.1f}", pct(val_nq_1['s_irr']), pct(val_nq_1['b_irr']), pct(val_nq_1['h_irr']), val_nq_1['ahead_bench']],
        ['Nasdaq, cap 4 (research/ ref: 35.6 / 22.5% / 16.8%)', f"{val_nq_4['avg_buys']:.1f}", pct(val_nq_4['s_irr']), pct(val_nq_4['b_irr']), pct(val_nq_4['h_irr']), val_nq_4['ahead_bench']],
        ['SP500x, cap 1 (research/ ref: 14.9 / 12.5% / 13.5%)', f"{val_sp_1['avg_buys']:.1f}", pct(val_sp_1['s_irr']), pct(val_sp_1['b_irr']), pct(val_sp_1['h_irr']), val_sp_1['ahead_bench']],
        ['SP500x, cap 4 (research/ ref: 31.3 / 15.1% / 14.4%)', f"{val_sp_4['avg_buys']:.1f}", pct(val_sp_4['s_irr']), pct(val_sp_4['b_irr']), pct(val_sp_4['h_irr']), val_sp_4['ahead_bench']],
    ]
    print(md_table(['Check', 'Buys/period', 'Comeback IRR', 'Bench same days', 'List held', 'Ahead bench'], val_rows))
    report_sections.append('## 0. Engine validation against `research/backtest`\n\n' + md_table(['Check', 'Buys/period', 'Comeback IRR', 'Bench same days', 'List held', 'Ahead bench'], val_rows))

    # =========================================================================
    # EXP 1: LEG-BY-LEG ANATOMY & ZOMBIE STOCK AUDIT
    # =========================================================================
    print('\n=== EXP 1: Leg-by-Leg Anatomy ===', flush=True)
    leg_rows = []
    for uni_name, pools, bench in [('Nasdaq (full pool)', nq_pools, 'QQQ'), ('Non-Nasdaq S&P 500 (full pool)', sp_pools, 'SPY')]:
        full_res = eval_variant_on_full_pool(pools, PERIODS_MAIN, bench, drawdown_pct=30, max_legs=4)
        for leg_label, leg_pred in [
            ('Leg 1', lambda t: t.leg == 1),
            ('Leg 2', lambda t: t.leg == 2),
            ('Leg 3', lambda t: t.leg == 3),
            ('Leg 4', lambda t: t.leg == 4),
            ('Legs 2–4 combined', lambda t: t.leg >= 2),
            ('All legs (1–4)', lambda t: True),
        ]:
            p_s_irrs, p_b_irrs = [], []
            sub_trades = []
            for label, start, end in PERIODS_MAIN:
                ts_p = [t for lbl, t, _ in full_res['all_trades'] if lbl == label and leg_pred(t)]
                sub_trades.extend([(lbl, t, ret) for lbl, t, ret in full_res['all_trades'] if lbl == label and leg_pred(t)])
                if ts_p:
                    sr = eval_trades_unconstrained(ts_p, end, 200.0)
                    br = eval_benchmark_same_days([(t.fill_date, 200.0) for t in ts_p], end, bench)
                    if sr['irr'] is not None:
                        p_s_irrs.append(sr['irr'])
                    if br['irr'] is not None:
                        p_b_irrs.append(br['irr'])
            rets = [ret for _, _, ret in sub_trades]
            dds = [t.max_dd_before_signal for _, t, _ in sub_trades]
            win_rate = sum(1 for r in rets if r > 0) / len(rets) if rets else 0.0
            s_avg = statistics.mean(p_s_irrs) if p_s_irrs else None
            b_avg = statistics.mean(p_b_irrs) if p_b_irrs else None
            leg_rows.append([
                uni_name, leg_label, str(len(sub_trades)),
                pct(s_avg), pct(b_avg), pts(s_avg, b_avg),
                pct(win_rate), pct(statistics.median(rets)) if rets else '–',
                f'{statistics.median(dds):.1f}%' if dds else '–',
            ])
    tbl1 = md_table(['Universe', 'Leg', 'Total trades (5 periods)', 'Avg period IRR', 'Index same days', 'Edge (pts)', 'Win rate', 'Median trade ret', 'Median 52w DD'], leg_rows)
    print(tbl1)
    report_sections.append('## 1. Leg-by-leg anatomy (full S&P 500 pools, 2007–26)\n\n' + tbl1)

    # Year distribution & bull-market Leg 2+ "zombie stocks" audit
    full_nq = eval_variant_on_full_pool(nq_pools, PERIODS_MAIN, 'QQQ', drawdown_pct=30, max_legs=4)
    full_sp = eval_variant_on_full_pool(sp_pools, PERIODS_MAIN, 'SPY', drawdown_pct=30, max_legs=4)
    bull_leg2_nq = [(lbl, t, ret) for lbl, t, ret in full_nq['all_trades'] if t.leg >= 2 and lbl in ('2011–14', '2015–18')]
    crash_leg2_nq = [(lbl, t, ret) for lbl, t, ret in full_nq['all_trades'] if t.leg >= 2 and lbl in ('2007–10', '2019–22', '2023–26')]
    bull_leg2_sp = [(lbl, t, ret) for lbl, t, ret in full_sp['all_trades'] if t.leg >= 2 and lbl in ('2011–14', '2015–18')]
    crash_leg2_sp = [(lbl, t, ret) for lbl, t, ret in full_sp['all_trades'] if t.leg >= 2 and lbl in ('2007–10', '2019–22', '2023–26')]

    # Check how many Leg 2+ trades reclaimed SMA 200 or old 52w high before leg 2!
    leg2_nq_all = [(lbl, t, ret) for lbl, t, ret in full_nq['all_trades'] if t.leg == 2]
    recl_sma = [x for x in leg2_nq_all if x[1].reclaimed_sma200_before_leg]
    same_bear = [x for x in leg2_nq_all if not x[1].reclaimed_sma200_before_leg]
    print(f'\nLeg 2 split (full Nasdaq): {len(same_bear)} same-bear (never reclaimed SMA200, med ret {statistics.median(x[2] for x in same_bear):.1%}) vs {len(recl_sma)} separate-bear (reclaimed SMA200, med ret {statistics.median(x[2] for x in recl_sma):.1%})')

    worst_bull_nq = sorted(bull_leg2_nq, key=lambda x: x[2])[:12]
    worst_bull_rows = [
        [lbl, t.symbol, str(t.leg), t.fill_date.isoformat(), f'{t.max_dd_before_signal:.1f}%', 'Yes' if t.reclaimed_sma200_before_leg else 'No', pct(ret, signed=True)]
        for lbl, t, ret in worst_bull_nq
    ]
    report_sections.append(
        '### Worst Leg 2+ trades during calm bull periods (2011–14, 2015–18, full Nasdaq pool)\n\n'
        + md_table(['Period', 'Stock', 'Leg', 'Fill date', 'Max 52w DD', 'Reclaimed SMA200?', 'Return to period end'], worst_bull_rows)
    )

    # =========================================================================
    # EXP 2: DEFINITIONS OF "2ND BEATDOWN" (Check #4)
    # =========================================================================
    print('\n=== EXP 2: Definitions of 2nd Beatdown (Check #4) ===', flush=True)
    defs = [
        ('Baseline: 1 buy/stock (cap 1)', dict(drawdown_pct=30, max_legs=1, min_leg=1, mode='standard')),
        ('Baseline: repeats cap 4 (spec)', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Def A: skip leg 1, legs 2–4 (3 buys)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def A1: leg 2 only (1 buy)', dict(drawdown_pct=30, max_legs=2, min_leg=2, mode='standard')),
        ('Def B: same bear (<SMA200), up to 3 buys', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Def B1: same bear (<SMA200), 1 buy', dict(drawdown_pct=30, max_legs=2, min_leg=2, mode='same_bear_no_sma200')),
        ('Def C: same drawdown (<old 52w high), up to 3', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_high')),
        ('Def D: 2 drops (no turn1 vol), unconstrained', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='two_drops_no_turn1', reset_on_sma200=False)),
        ('Def D2: 2 drops (no turn1 vol), same bear <SMA200', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='two_drops_no_turn1', reset_on_sma200=True)),
    ]

    def_rows_nq, def_rows_sp, def_rows_full = [], [], []
    def_results_nq_draws = {}
    def_results_sp_draws = {}
    for name, kw in defs:
        rnq = eval_variant_on_draws(nq_draws, PERIODS_MAIN, 'QQQ', **kw)
        rsp = eval_variant_on_draws(sp_draws, PERIODS_MAIN, 'SPY', **kw)
        fnq = eval_variant_on_full_pool(nq_pools, PERIODS_MAIN, 'QQQ', **kw)
        fsp = eval_variant_on_full_pool(sp_pools, PERIODS_MAIN, 'SPY', **kw)
        def_results_nq_draws[name] = rnq
        def_results_sp_draws[name] = rsp

        def_rows_nq.append([
            name, f"{rnq['avg_buys']:.1f}", rnq['empty_draws'],
            pct(rnq['s_irr']), pct(rnq['b_irr']), pts(rnq['s_irr'], rnq['b_irr']),
            rnq['ahead_bench'],
            f"{rnq['periods']['2011–14']['buys']:.1f} / {rnq['periods']['2015–18']['buys']:.1f}",
        ])
        def_rows_sp.append([
            name, f"{rsp['avg_buys']:.1f}", rsp['empty_draws'],
            pct(rsp['s_irr']), pct(rsp['b_irr']), pts(rsp['s_irr'], rsp['b_irr']),
            rsp['ahead_bench'],
            f"{rsp['periods']['2011–14']['buys']:.1f} / {rsp['periods']['2015–18']['buys']:.1f}",
        ])
        def_rows_full.append([
            name,
            f"{fnq['buys_per_20']:.1f}", pct(fnq['s_irr']), pts(fnq['s_irr'], fnq['b_irr']),
            f"{fsp['buys_per_20']:.1f}", pct(fsp['s_irr']), pts(fsp['s_irr'], fsp['b_irr']),
        ])

    t2_nq = md_table(['Variant', 'Buys/period', 'Empty draws', 'IRR', 'QQQ same days', 'Edge (pts)', 'Ahead QQQ', 'Buys 11–14 / 15–18'], def_rows_nq)
    t2_sp = md_table(['Variant', 'Buys/period', 'Empty draws', 'IRR', 'SPY same days', 'Edge (pts)', 'Ahead SPY', 'Buys 11–14 / 15–18'], def_rows_sp)
    t2_full = md_table(['Variant', 'NQ buys/20', 'NQ IRR', 'NQ vs QQQ', 'SP500x buys/20', 'SP500x IRR', 'SP500x vs SPY'], def_rows_full)
    print('--- Nasdaq 25 draws ---\n' + t2_nq)
    print('--- Non-Nasdaq 25 draws ---\n' + t2_sp)
    print('--- Full S&P 500 pools ---\n' + t2_full)
    report_sections.append(
        '## 2. Comparing definitions of "2nd beatdown" (Check #4)\n\n'
        '### Nasdaq (25 random draws, 2007–26)\n\n' + t2_nq
        + '\n\n### Non-Nasdaq S&P 500 (25 random draws, 2007–26)\n\n' + t2_sp
        + '\n\n### Full S&P 500 pools (zero sampling variance, 2007–26)\n\n' + t2_full
    )

    # Period-by-period breakdown for key definitions (Nasdaq & Non-Nasdaq)
    key_defs_for_periods = [
        'Baseline: repeats cap 4 (spec)',
        'Def A: skip leg 1, legs 2–4 (3 buys)',
        'Def B: same bear (<SMA200), up to 3 buys',
        'Def C: same drawdown (<old 52w high), up to 3',
    ]
    p_rows = []
    for label, _, _ in PERIODS_MAIN:
        row = [label]
        for k in key_defs_for_periods:
            p = def_results_nq_draws[k]['periods'][label]
            row.append(f"{pct(p['s_irr'])} ({p['buys']:.1f})")
        p_rows.append(row)
    report_sections.append(
        '### Per-period IRR (avg buys/draw) on Nasdaq 25 draws\n\n'
        + md_table(['Period', 'Spec cap 4', 'Def A (skip leg 1)', 'Def B (same bear <SMA200)', 'Def C (same DD <52wH)'], p_rows)
    )

    # =========================================================================
    # EXP 3: SIMPLER ALTERNATIVE — SINGLE DEEPER DRAWDOWN (Check #1)
    # =========================================================================
    print('\n=== EXP 3: Deeper Single Drawdown Sweep (Check #1) ===', flush=True)
    dd_rows_draws = []
    dd_rows_full = []
    for cap in (1, 4):
        for dd in (30, 35, 40, 45, 50, 55, 60):
            tag = f'DD {dd}%, cap {cap}'
            rnq = eval_variant_on_draws(nq_draws, PERIODS_MAIN, 'QQQ', drawdown_pct=dd, max_legs=cap)
            rsp = eval_variant_on_draws(sp_draws, PERIODS_MAIN, 'SPY', drawdown_pct=dd, max_legs=cap)
            fnq = eval_variant_on_full_pool(nq_pools, PERIODS_MAIN, 'QQQ', drawdown_pct=dd, max_legs=cap)
            fsp = eval_variant_on_full_pool(sp_pools, PERIODS_MAIN, 'SPY', drawdown_pct=dd, max_legs=cap)
            dd_rows_draws.append([
                tag,
                f"{rnq['avg_buys']:.1f}", rnq['empty_draws'], pct(rnq['s_irr']), pts(rnq['s_irr'], rnq['b_irr']), rnq['ahead_bench'],
                f"{rsp['avg_buys']:.1f}", rsp['empty_draws'], pct(rsp['s_irr']), pts(rsp['s_irr'], rsp['b_irr']), rsp['ahead_bench'],
            ])
            dd_rows_full.append([
                tag,
                f"{fnq['buys_per_20']:.1f}", pct(fnq['s_irr']), pct(fnq['b_irr']), pts(fnq['s_irr'], fnq['b_irr']),
                f"{fsp['buys_per_20']:.1f}", pct(fsp['s_irr']), pct(fsp['b_irr']), pts(fsp['s_irr'], fsp['b_irr']),
            ])
    # Append Def A & Def B at bottom for direct comparison
    for label_cmp, kw in [
        ('>> Def A: 2 beatdowns (skip leg 1, cap 4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('>> Def B: 2 beatdowns same bear (<SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
    ]:
        rnq = eval_variant_on_draws(nq_draws, PERIODS_MAIN, 'QQQ', **kw)
        rsp = eval_variant_on_draws(sp_draws, PERIODS_MAIN, 'SPY', **kw)
        fnq = eval_variant_on_full_pool(nq_pools, PERIODS_MAIN, 'QQQ', **kw)
        fsp = eval_variant_on_full_pool(sp_pools, PERIODS_MAIN, 'SPY', **kw)
        dd_rows_draws.append([
            label_cmp,
            f"{rnq['avg_buys']:.1f}", rnq['empty_draws'], pct(rnq['s_irr']), pts(rnq['s_irr'], rnq['b_irr']), rnq['ahead_bench'],
            f"{rsp['avg_buys']:.1f}", rsp['empty_draws'], pct(rsp['s_irr']), pts(rsp['s_irr'], rsp['b_irr']), rsp['ahead_bench'],
        ])
        dd_rows_full.append([
            label_cmp,
            f"{fnq['buys_per_20']:.1f}", pct(fnq['s_irr']), pct(fnq['b_irr']), pts(fnq['s_irr'], fnq['b_irr']),
            f"{fsp['buys_per_20']:.1f}", pct(fsp['s_irr']), pct(fsp['b_irr']), pts(fsp['s_irr'], fsp['b_irr']),
        ])

    t3_draws = md_table(['Variant', 'NQ buys', 'NQ empty', 'NQ IRR', 'NQ vs QQQ', 'NQ ahead', 'SPx buys', 'SPx empty', 'SPx IRR', 'SPx vs SPY', 'SPx ahead'], dd_rows_draws)
    t3_full = md_table(['Variant', 'NQ buys/20', 'NQ IRR', 'QQQ SD', 'NQ edge', 'SPx buys/20', 'SPx IRR', 'SPY SD', 'SPx edge'], dd_rows_full)
    print(t3_full)
    report_sections.append(
        '## 3. Simpler alternative: single deeper drawdown vs. 2-beatdown state machine (Check #1)\n\n'
        '### Full S&P 500 pools (2007–26)\n\n' + t3_full
        + '\n\n### 25 random draws (2007–26)\n\n' + t3_draws
    )

    # =========================================================================
    # EXP 4: SYSTEMIC CRASH VS. IDIOSYNCRATIC COLLAPSE (Check #2)
    # =========================================================================
    print('\n=== EXP 4: Systemic vs. Idiosyncratic Regime Filter (Check #2) ===', flush=True)
    regimes = [
        ('Unconstrained', 'all'),
        ('Index < SMA 200 (signal day)', 'idx_below_sma200'),
        ('Index < SMA 200 (within 90d)', 'idx_below_sma200_90d'),
        ('Index down >= 15% (within 90d)', 'idx_dd15_90d'),
        ('Index down >= 20% (within 90d)', 'idx_dd20_90d'),
        ('Idiosyncratic ONLY (bull market)', 'idiosyncratic_only'),
    ]
    strat_set_reg = [
        ('Spec (DD 30%, legs 1–4)', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Def A (skip leg 1, legs 2–4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def B (same bear <SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Single DD 45% (cap 4)', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% (cap 1)', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard')),
    ]
    reg_rows = []
    for sname, skw in strat_set_reg:
        for rname, rcode in regimes:
            fnq = eval_variant_on_full_pool(nq_pools, PERIODS_MAIN, 'QQQ', regime_filter=rcode, **skw)
            fsp = eval_variant_on_full_pool(sp_pools, PERIODS_MAIN, 'SPY', regime_filter=rcode, **skw)
            reg_rows.append([
                sname, rname,
                str(fnq['total_buys']), f"{fnq['buys_per_20']:.1f}", pct(fnq['s_irr']), pct(fnq['b_irr']), pts(fnq['s_irr'], fnq['b_irr']),
                str(fsp['total_buys']), f"{fsp['buys_per_20']:.1f}", pct(fsp['s_irr']), pct(fsp['b_irr']), pts(fsp['s_irr'], fsp['b_irr']),
            ])
    t4 = md_table(['Strategy', 'Regime', 'NQ trades', 'NQ/20', 'NQ IRR', 'QQQ SD', 'NQ edge', 'SPx trades', 'SPx/20', 'SPx IRR', 'SPY SD', 'SPx edge'], reg_rows)
    print(t4)
    report_sections.append('## 4. Systemic crash vs. idiosyncratic collapse (Check #2, full S&P 500 pools 2007–26)\n\n' + t4)

    # =========================================================================
    # EXP 5A: FIXED BUDGET (IDLE CASH COUNTS!) ON 25 DRAWS
    # =========================================================================
    print('\n=== EXP 5A: Fixed Budget ($4,000/period, idle cash counted) ===', flush=True)
    fb_variants = [
        ('Spec: DD 30% cap 4', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Spec: DD 30% cap 1', dict(drawdown_pct=30, max_legs=1, min_leg=1, mode='standard')),
        ('Def A: skip leg 1 (legs 2–4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def B: same bear (<SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Single DD 45% cap 1', dict(drawdown_pct=45, max_legs=1, min_leg=1, mode='standard')),
        ('Single DD 45% cap 4', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% cap 1', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard')),
        ('Systemic Def A (idx DD>=15% 90d)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard', regime_filter='idx_dd15_90d')),
        ('Systemic DD 45% cap 4 (idx DD>=15% 90d)', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard', regime_filter='idx_dd15_90d')),
    ]

    fb_rows = []
    for uni_name, draws_set, bench in [('Nasdaq 25 draws', nq_draws, 'QQQ'), ('Non-Nasdaq 25 draws', sp_draws, 'SPY')]:
        # Benchmarks: List held & Index held (all $4,000 invested on day 1)
        bench_irrs, held_irrs = [], []
        for label, start, end in PERIODS_MAIN:
            b_start = eval_benchmark_same_days([(start, 4000.0)], end, bench)
            bench_irrs.append(b_start['irr'])
            for _, syms in sorted(draws_set[label].items()):
                h = eval_list_held(syms, start, end, 200.0)
                held_irrs.append(h['irr'])
        fb_rows.append([uni_name, f'{bench} bought at start ($4,000)', '100%', pct(statistics.mean(bench_irrs)), pct(statistics.mean(bench_irrs)), '–', '–'])
        fb_rows.append([uni_name, 'List bought at start ($4,000)', '100%', pct(statistics.mean(held_irrs)), pct(statistics.mean(held_irrs)), '–', '–'])

        for vname, kw in fb_variants:
            cash3_irrs, cash0_irrs, idx_irrs, baw_list, dd_list, paid_list, unpaid_list = [], [], [], [], [], [], []
            for label, start, end in PERIODS_MAIN:
                for _, syms in sorted(draws_set[label].items()):
                    trades, _, _ = run_variant_on_symbols(syms, start, end, bench, **kw)
                    r3 = eval_fixed_budget(trades, start, end, bench, budget=4000.0, per_trade=200.0, idle_mode='cash3')
                    r0 = eval_fixed_budget(trades, start, end, bench, budget=4000.0, per_trade=200.0, idle_mode='cash0')
                    ri = eval_fixed_budget(trades, start, end, bench, budget=4000.0, per_trade=200.0, idle_mode='index')
                    cash3_irrs.append(r3['total_irr'])
                    cash0_irrs.append(r0['total_irr'])
                    idx_irrs.append(ri['total_irr'])
                    baw_list.append(r3['budget_at_work'])
                    dd_list.append(r3['max_dd'])
                    paid_list.append(r3['trades'])
                    unpaid_list.append(r3['unpaid'])
            fb_rows.append([
                uni_name, vname,
                f'{statistics.mean(baw_list) * 100:.0f}%',
                pct(statistics.mean(cash3_irrs)),
                pct(statistics.mean(idx_irrs)),
                f'{statistics.mean(paid_list):.1f} / {statistics.mean(unpaid_list):.1f}',
                pct(statistics.mean(dd_list)),
            ])
    t5a = md_table(['Universe', 'Variant ($4,000 fixed budget)', 'Avg budget in stocks', 'Total IRR (3% cash)', 'Total IRR (idle in index)', 'Paid / unpaid', 'Avg max DD (3% cash)'], fb_rows)
    print(t5a)
    report_sections.append('## 5A. Fixed budget ($4,000/period, idle cash counted, 2007–26)\n\n' + t5a)

    # =========================================================================
    # EXP 5B: TREND + BEAR SHARED-CASH ARCHITECTURE (2007–26 & 2000–26)
    # =========================================================================
    print('\n=== EXP 5B: Trend + Bear + Comeback Sleeve (Shared Cash) ===', flush=True)
    # Build continuous stock trade streams over 2007-2026 and 2000-2026 using 4-year rolling random draws (avg of 5 draws)
    early_rng = random.Random(20261208)
    nq_draws_27y = dict(nq_draws)
    for plbl in ('2000–03', '2003–06'):
        pool = nq_pools[plbl]
        k = min(20, len(pool))
        nq_draws_27y[plbl] = {n: sorted(early_rng.sample(pool, k)) for n in range(1, 6)}

    tb_rows = []
    for win_label, w_periods, w_start, w_end, w_draws in [
        ('2007–26 (20y, QQQ)', PERIODS_MAIN, dt.date(2007, 1, 1), dt.date(2026, 12, 4), nq_draws),
        ('2000–26 (27y, QQQ)', PERIODS_EARLY + PERIODS_MAIN, dt.date(2000, 1, 1), dt.date(2026, 12, 4), nq_draws_27y),
    ]:
        # Always-in QQQ with same deposits ($3,000 + $500/mo)
        pre_q = get_precomputed('QQQ')
        assert pre_q is not None
        import bisect
        i0 = bisect.bisect_left(pre_q.dates, w_start)
        i1 = bisect.bisect_right(pre_q.dates, w_end) - 1
        dep_buys = []
        last_m = None
        for d in pre_q.dates[i0:i1 + 1]:
            ym = (d.year, d.month)
            if last_m is None:
                dep_buys.append((d, 3000.0))
                last_m = ym
            elif ym != last_m:
                dep_buys.append((d, 500.0))
                last_m = ym
        always_in = eval_benchmark_same_days(dep_buys, w_end, 'QQQ')
        pure_tb = run_trend_bear_with_comeback('QQQ', [], w_start, w_end, sleeve_enabled=False)

        tb_rows.append([win_label, 'Always-in QQQ (same deposits)', '–', f"{always_in['invested']:,.0f}", f"{always_in['end_value']:,.0f}", pct(always_in['irr']), '–'])
        tb_rows.append([win_label, 'Pure Trend + Bear (QQQ spec)', '0', f"{pure_tb['deposited']:,.0f}", f"{pure_tb['end_value']:,.0f}", pct(pure_tb['irr']), pct(pure_tb['max_dd'])])

        sleeve_configs = [
            ('T+B + Spec cap 4 (hold)', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard'), False),
            ('T+B + Def A skip leg 1 (hold)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard'), False),
            ('T+B + Def A skip leg 1 (sell on uptrend)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard'), True),
            ('T+B + Def B same bear <SMA200 (hold)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200'), False),
            ('T+B + Single DD 45% cap 4 (hold)', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard'), False),
            ('T+B + Single DD 50% cap 1 (hold)', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard'), False),
        ]
        for sname, skw, sell_up in sleeve_configs:
            end_vals, irrs, dds, sbuys = [], [], [], []
            for draw_no in range(1, 6):
                stream: list[Trade] = []
                for plbl, pstart, pend in w_periods:
                    ts, _, _ = run_variant_on_symbols(w_draws[plbl][draw_no], pstart, pend, 'QQQ', **skw)
                    stream.extend(ts)
                res = run_trend_bear_with_comeback(
                    'QQQ', stream, w_start, w_end,
                    sleeve_enabled=True, sleeve_per_trade=500.0,
                    sleeve_max_cash_frac=0.35, sleeve_only_in_cash_regime=True,
                    sleeve_sell_on_uptrend=sell_up,
                )
                end_vals.append(res['end_value'])
                irrs.append(res['irr'])
                dds.append(res['max_dd'])
                sbuys.append(res['sleeve_buys'])
            tb_rows.append([
                win_label, sname, f'{statistics.mean(sbuys):.1f}',
                f"{pure_tb['deposited']:,.0f}",
                f'{statistics.mean(end_vals):,.0f}',
                pct(statistics.mean(irrs)),
                pct(statistics.mean(dds)),
            ])

    t5b = md_table(['Window', 'Architecture ($3k + $500/mo)', 'Avg sleeve buys', 'Deposited', 'End value', 'Account IRR', 'Max DD'], tb_rows)
    print(t5b)
    report_sections.append('## 5B. Opportunistic Comeback sleeve inside `Trend + Bear` shared cash (Check #3A)\n\n' + t5b)

    # =========================================================================
    # EXP 6: OUT-OF-SAMPLE — 2000–03 DOT-COM BUST, 2003–06, AND EUROPEAN LARGE CAPS (Check #3B)
    # =========================================================================
    print('\n=== EXP 6: Out-of-Sample History (2000–03, 2003–06) & European Large Caps ===', flush=True)
    oos_variants = [
        ('Baseline: DD 30% cap 1', dict(drawdown_pct=30, max_legs=1, min_leg=1, mode='standard')),
        ('Baseline: DD 30% cap 4 (spec)', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Def A: skip leg 1 (legs 2–4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def B: same bear (<SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Def C: same DD (<52wH)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_high')),
        ('Single DD 45% cap 1', dict(drawdown_pct=45, max_legs=1, min_leg=1, mode='standard')),
        ('Single DD 45% cap 4', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% cap 1', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard')),
        ('Single DD 50% cap 4', dict(drawdown_pct=50, max_legs=4, min_leg=1, mode='standard')),
        ('Systemic Def A (idx DD>=15% 90d)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard', regime_filter='idx_dd15_90d')),
    ]

    # 6A: 2000-03 & 2003-06 S&P 500 (Nasdaq & Non-Nasdaq)
    dotcom_rows = []
    for uni_label, pools, bench in [('S&P 500 Nasdaq', nq_pools, 'QQQ'), ('S&P 500 Non-Nasdaq', sp_pools, 'SPY')]:
        for plbl, pstart, pend in PERIODS_EARLY:
            syms = pools[plbl]
            held = eval_list_held(syms, pstart, pend, 200.0)
            b0 = eval_benchmark_same_days([(pstart, 200.0 * len(syms))], pend, bench)
            dotcom_rows.append([uni_label, plbl, f'List held ({len(syms)} stocks) / {bench} start', '–', pct(held['irr']), pct(b0['irr']), pts(held['irr'], b0['irr'])])
            for vname, kw in oos_variants:
                ts, sr, bsd = run_variant_on_symbols(syms, pstart, pend, bench, **kw)
                dotcom_rows.append([
                    uni_label, plbl, vname,
                    f"{sr['trades']} ({sr['trades'] * 20 / len(syms):.1f}/20)",
                    pct(sr['irr']), pct(bsd['irr']), pts(sr['irr'], bsd['irr']),
                ])
    t6a = md_table(['Universe', 'Period', 'Variant', 'Trades (per 20)', 'Strategy IRR', 'Index same days', 'Edge (pts)'], dotcom_rows)
    print('--- 2000-03 & 2003-06 ---\n' + t6a)

    # 6B: European Large Caps (EUR) 2007-26 (5 periods) + 2000-03 / 2003-06
    euro_pools_main = {}
    euro_bench = '^STOXX50E' if get_precomputed('^STOXX50E') else '^GDAXI'
    for plbl, pstart, pend in PERIODS_MAIN:
        y, mo = divmod(pstart.month - 1 - 15, 12)
        warm = dt.date(pstart.year + y, mo + 1, 1)
        elig = []
        for s in EURO_LARGE_CAPS:
            pre = get_precomputed(s)
            if pre and pre.dates[0] <= warm + dt.timedelta(days=7) and pre.dates[-1] >= pstart:
                elig.append(s)
        euro_pools_main[plbl] = sorted(elig)
    print(f'European large caps drawable per period (bench={euro_bench}): ' + ', '.join(f'{k}:{len(v)}' for k, v in euro_pools_main.items()))

    euro_rows = []
    # Reference held & index
    euro_held_irrs, euro_bench_irrs = [], []
    for plbl, pstart, pend in PERIODS_MAIN:
        h = eval_list_held(euro_pools_main[plbl], pstart, pend, 200.0)
        b = eval_benchmark_same_days([(pstart, 4000.0)], pend, euro_bench)
        euro_held_irrs.append(h['irr'])
        euro_bench_irrs.append(b['irr'])
    euro_rows.append([f'Euro blue chips held ({len(euro_pools_main["2007–10"])}–{len(euro_pools_main["2023–26"])} stocks)', '–', pct(statistics.mean(euro_held_irrs)), pct(statistics.mean(euro_bench_irrs)), pts(statistics.mean(euro_held_irrs), statistics.mean(euro_bench_irrs)), '–'])

    for vname, kw in oos_variants:
        fe = eval_variant_on_full_pool(euro_pools_main, PERIODS_MAIN, euro_bench, **kw)
        # Also compute vs ^GDAXI (total return DAX)
        fe_dax = eval_variant_on_full_pool(euro_pools_main, PERIODS_MAIN, '^GDAXI', **kw)
        euro_rows.append([
            vname, f"{fe['buys_per_20']:.1f}",
            pct(fe['s_irr']), pct(fe['b_irr']), pts(fe['s_irr'], fe['b_irr']),
            f"{pct(fe_dax['b_irr'])} ({pts(fe_dax['s_irr'], fe_dax['b_irr'])})",
        ])
    t6b = md_table(['Variant (Eurozone blue chips, 2007–26)', 'Buys/20', 'Strategy IRR', f'{euro_bench} same days', f'vs {euro_bench}', 'vs ^GDAXI (TR)'], euro_rows)
    print(t6b)
    report_sections.append(
        '## 6. Out-of-sample tests: 2000–03 dot-com bust, 2003–06, and European large caps (Check #3B)\n\n'
        '### 2000–03 & 2003–06 on S&P 500 members (full drawable pools)\n\n' + t6a
        + '\n\n### Eurozone large caps (EUR, 2007–26, 5 periods)\n\n' + t6b
    )

    # =========================================================================
    # EXP 7: SURVIVORSHIP AUDIT & DELISTED-ZERO STRESS TEST (Check #3C)
    # =========================================================================
    print('\n=== EXP 7: Survivorship Audit & Delisted-Zero Stress Test ===', flush=True)
    aud_rows = []
    for plbl in ['2000–03', '2003–06', '2007–10', '2011–14', '2015–18', '2019–22', '2023–26']:
        a = audit[plbl]
        aud_rows.append([
            plbl, str(a['total_members']), str(a['drawable']),
            f"{a['nasdaq_drawable']} / {a['other_drawable']}",
            f"{a['missing_total']} ({a['missing_pct'] * 100:.1f}%)",
            str(a['reasons'].get('no_yahoo_prices', 0) + a['reasons'].get('no_yahoo_symbol', 0)),
            str(a['reasons'].get('name_mismatch_reused_ticker', 0)),
        ])
    t7a = md_table(['Period start', 'S&P 500 members', 'Drawable', 'Nasdaq / Other', 'Missing from dataset', 'Delisted/no Yahoo', 'Reused ticker'], aud_rows)
    print(t7a)

    # Known famous S&P 500 collapses present in sp500-membership.csv
    famous_zeros = ['ENE', 'ENRNQ', 'WCOM', 'LEH', 'LEHMQ', 'BSC', 'WM', 'WAMUQ', 'MTLQQ', 'CIT', 'KODK', 'RSH', 'SHLD', 'BBBY', 'SIVB', 'FRC', 'SBNY', 'CC', 'WMI', 'MIR']
    found_missing = {}
    for plbl in ['2000–03', '2007–10', '2011–14', '2015–18', '2019–22', '2023–26']:
        ms = set(audit[plbl]['missing_sample'])
        hits = sorted(ms & set(famous_zeros))
        if hits:
            found_missing[plbl] = hits

    # 7B: Fixed-count zero injection (1, 2, or 3 stocks that hit a buy go to $0 per 20-stock draw in 2007-26)
    # AND Parametric Monte Carlo: each traded stock independently goes to $0 with probability p
    rng = random.Random(20261210)
    stress_variants = [
        ('Spec: DD 30% cap 4', dict(drawdown_pct=30, max_legs=4, min_leg=1, mode='standard')),
        ('Def A: skip leg 1 (legs 2–4)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard')),
        ('Def B: same bear (<SMA200)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='same_bear_no_sma200')),
        ('Single DD 45% cap 4', dict(drawdown_pct=45, max_legs=4, min_leg=1, mode='standard')),
        ('Single DD 50% cap 1', dict(drawdown_pct=50, max_legs=1, min_leg=1, mode='standard')),
        ('Systemic Def A (idx DD>=15%)', dict(drawdown_pct=30, max_legs=4, min_leg=2, mode='standard', regime_filter='idx_dd15_90d')),
    ]

    # Collect per-draw trade lists once
    mc_rows = []
    zero_inj_rows = []
    for uni_name, draws_set, bench in [('Nasdaq 25 draws', nq_draws, 'QQQ'), ('Non-Nasdaq 25 draws', sp_draws, 'SPY')]:
        for vname, kw in stress_variants:
            draw_data = []
            for label, start, end in PERIODS_MAIN:
                for draw_no, syms in sorted(draws_set[label].items()):
                    ts, sr, bsd = run_variant_on_symbols(syms, start, end, bench, **kw)
                    if ts:
                        draw_data.append((label, end, ts, bsd['irr']))

            bench_avg = statistics.mean(x[3] for x in draw_data if x[3] is not None)

            # Part 1: Inject k=0,1,2,3 zeroed stocks among traded stocks in each draw (averaged over 50 random choices)
            inj_vals = []
            for k_zeros in (0, 1, 2, 3):
                trial_irrs = []
                for _, end, ts, _ in draw_data:
                    traded_syms = sorted({t.symbol for t in ts})
                    if k_zeros == 0:
                        r = eval_trades_unconstrained(ts, end, 200.0)
                        if r['irr'] is not None:
                            trial_irrs.append(r['irr'])
                    else:
                        sub = []
                        for _ in range(30):
                            k_eff = min(k_zeros, len(traded_syms))
                            z = set(rng.sample(traded_syms, k_eff))
                            r = eval_trades_unconstrained(ts, end, 200.0, zero_symbols=z)
                            if r['irr'] is not None:
                                sub.append(r['irr'])
                        if sub:
                            trial_irrs.append(statistics.mean(sub))
                inj_vals.append(statistics.mean(trial_irrs) if trial_irrs else None)

            zero_inj_rows.append([
                uni_name, vname, pct(bench_avg),
                pct(inj_vals[0]), pct(inj_vals[1]), pct(inj_vals[2]), pct(inj_vals[3]),
                pts(inj_vals[1], inj_vals[0]),
            ])

            # Part 2: Parametric Monte Carlo — each traded stock goes to $0 with prob p
            p_irrs = {}
            for p_fail in (0.0, 0.05, 0.10, 0.15, 0.20, 0.25):
                if p_fail == 0.0:
                    p_irrs[p_fail] = inj_vals[0]
                    continue
                mc_means = []
                for _ in range(100):
                    irrs_run = []
                    for _, end, ts, _ in draw_data:
                        traded_syms = sorted({t.symbol for t in ts})
                        z = {s for s in traded_syms if rng.random() < p_fail}
                        r = eval_trades_unconstrained(ts, end, 200.0, zero_symbols=z)
                        if r['irr'] is not None:
                            irrs_run.append(r['irr'])
                    if irrs_run:
                        mc_means.append(statistics.mean(irrs_run))
                p_irrs[p_fail] = statistics.mean(mc_means) if mc_means else None

            # Estimate break-even p* where strategy IRR crosses bench_avg
            breakeven = '>25%'
            ps = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25]
            if p_irrs[0.0] is None or p_irrs[0.0] <= bench_avg:
                breakeven = '0% (no edge)'
            else:
                for a, b in zip(ps, ps[1:]):
                    va, vb = p_irrs[a], p_irrs[b]
                    if va is not None and vb is not None and va >= bench_avg >= vb and va != vb:
                        p_star = a + (b - a) * (va - bench_avg) / (va - vb)
                        breakeven = f'~{p_star * 100:.1f}%'
                        break

            mc_rows.append([
                uni_name, vname, pct(bench_avg),
                pct(p_irrs[0.0]), pct(p_irrs[0.05]), pct(p_irrs[0.10]),
                pct(p_irrs[0.15]), pct(p_irrs[0.20]), pct(p_irrs[0.25]),
                breakeven,
            ])

    t7b = md_table(['Universe', 'Variant', 'Index SD', '0 zeros', '1 zero/draw', '2 zeros/draw', '3 zeros/draw', 'Cost of 1st zero (pts)'], zero_inj_rows)
    t7c = md_table(['Universe', 'Variant', 'Index SD', 'p=0%', 'p=5%', 'p=10%', 'p=15%', 'p=20%', 'p=25%', 'Break-even p*'], mc_rows)
    print('--- Zero Injection ---\n' + t7b)
    print('--- Monte Carlo Failure Rate ---\n' + t7c)
    report_sections.append(
        '## 7. Survivorship audit & delisted-zero stress test (Check #3C)\n\n'
        '### Missing S&P 500 members by period start\n\n' + t7a
        + '\n\nNotable bankrupt / distressed delisted tickers missing from Yahoo in `sp500-membership.csv`: '
        + ', '.join(f'{k}: {", ".join(v)}' for k, v in found_missing.items())
        + '\n\n### Zero-injection sensitivity (1, 2, or 3 traded stocks go to $0 per 20-stock draw)\n\n' + t7b
        + '\n\n### Parametric survivorship stress test (prob p that each traded stock goes to $0)\n\n' + t7c
    )

    # Save full raw report
    full_md = '# Comeback 2-Beatdown Research — Full Tables\n\n' + '\n\n'.join(report_sections) + '\n'
    (OUT_DIR / 'full-results.md').write_text(full_md, encoding='utf-8')
    print(f'\nWrote {OUT_DIR / "full-results.md"} ({len(full_md):,} chars)')


if __name__ == '__main__':
    main()
