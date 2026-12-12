"""Exit-condition study for Comeback v2 (-60% drop + QQQ -15% 90d + >=+10% off 90d low + vol >= 1.2x, 1 buy/yr).

Tests Ernest's exit rules on the complete annual-refreshed Nasdaq S&P 500 pool (57 buys, 2007–26, vs. QQQ)
and out of sample on the complete non-Nasdaq S&P 500 pool (172 buys, 2007–26, vs. SPY):
  - Hold forever (no sell)
  - Fixed time exits: 6 months, 1 year, 18 months, 2 years, 3 years
  - >= 6 months and close below high since buy (0% strict + trailing stops -10%, -15%, -20%, -25%, -30%)
  - Close <= SMA 90 and Close <= SMA 120 (both: >= 6m grace period, and armed after reclaiming SMA; with & without 2y cap)

Execution: exit signal read on close, sold at next trading day's open (0.1% fee + 0.1% spread = 0.2% on buy and on sell).
No idle cash counted, no tax (plus a reference note on 20% realized-gain tax).
Compared directly against QQQ (or SPY) bought and sold on the exact same days (matched IRR), AND rotating
sale proceeds into QQQ (or SPY) to end of 2026 vs. Hold forever and QQQ bought on entry days.

Writes research-comeback/out/exits-test.md.
Usage: python3 research-comeback/exits_test.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import statistics
from collections import defaultdict

from comeback_engine import (
    get_index_regime,
    get_precomputed,
    pct_from,
    shares_for,
    sma,
    xirr,
)
from qqq_pool_test import END_DATE, PER_TRADE, load_annual_pools, passes_regime
from run_study import OUT_DIR, md_table

COSTS = 0.002  # 0.1% fee + 0.1% spread
SELL_FACTOR = (1.0 - 0.001) * (1.0 - 0.001)


def get_v2_entries(annual_pools: dict[int, list[str]], bench: str) -> list[tuple[str, int, dt.date, dt.date, float]]:
    """Return exact Comeback v2 entries: [(symbol, fill_idx, signal_date, fill_date, fill_open)]."""
    reg = get_index_regime(bench)
    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(2007, 2027):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    entries = []
    for sym, yrs in sorted(sym_years.items()):
        pre = get_precomputed(sym)
        if pre is None:
            continue
        end_idx = bisect.bisect_right(pre.dates, END_DATE)
        if end_idx == 0:
            continue
        start = max(dt.date(2007, 1, 1), dt.date(min(yrs), 1, 1))
        y, mo = divmod(start.month - 1 - 15, 12)
        warm = dt.date(start.year + y, mo + 1, 1)
        if pre.dates[0] > warm + dt.timedelta(days=7) or pre.dates[end_idx - 1] < start:
            continue
        start_idx = bisect.bisect_left(pre.dates, start, 0, end_idx)
        last_fill: dt.date | None = None
        prev_sig = False

        for i in range(start_idx, end_idx - 1):
            today = pre.dates[i]
            if i + 1 < 252 or today.year not in yrs:
                prev_sig = False
                continue
            h, lo, v5, v50 = pre.high252[i], pre.low90[i], pre.vol5[i], pre.vol50[i]
            c = pre.close[i]
            if h is None or lo is None or v5 is None or v50 is None or v50 <= 0:
                prev_sig = False
                continue
            sig = (pct_from(c, h) <= -60.0) and (c >= lo * 1.10) and ((v5 / v50) >= 1.2)
            new_buy = sig and not prev_sig
            prev_sig = sig
            if not new_buy or not passes_regime(reg, today, 'idx_dd15_90d'):
                continue
            fb = pre.bars[i + 1]
            if last_fill is not None and (fb.date - last_fill).days < 365:
                continue
            last_fill = fb.date
            entries.append((sym, i + 1, today, fb.date, fb.open))
    return sorted(entries, key=lambda x: (x[3], x[0]))


_EXTRA_SMA: dict[tuple[str, int], list[float | None]] = {}


def get_sma(symbol: str, n: int) -> list[float | None]:
    k = (symbol, n)
    if k not in _EXTRA_SMA:
        pre = get_precomputed(symbol)
        assert pre is not None
        _EXTRA_SMA[k] = sma(pre.close, n)
    return _EXTRA_SMA[k]


def simulate_exit(
    sym: str,
    fill_i: int,
    fill_date: dt.date,
    fill_open: float,
    rule_kind: str,
    param=None,
) -> tuple[dt.date, float, bool]:
    """Return (exit_date, exit_value_per_200, was_sold) for one entry."""
    pre = get_precomputed(sym)
    assert pre is not None
    end_idx = bisect.bisect_right(pre.dates, END_DATE) - 1
    shares = shares_for(PER_TRADE, fill_open)

    if rule_kind == 'hold':
        return pre.dates[end_idx], shares * pre.close[end_idx], False

    sma90 = get_sma(sym, 90) if 'sma90' in rule_kind else None
    sma120 = get_sma(sym, 120) if 'sma120' in rule_kind else None
    sma200 = pre.sma200 if 'sma200' in rule_kind else None

    high_since = pre.close[fill_i]
    reclaimed = False

    # Check on close of each trading day j >= fill_i; sell at open of j+1 (if j+1 <= end_idx).
    for j in range(fill_i, end_idx):
        d = pre.dates[j]
        c = pre.close[j]
        held_cal_days = (d - fill_date).days
        held_tr_days = j - fill_i
        if c > high_since:
            high_since = c

        trigger = False
        if rule_kind == 'time_days':
            # param = calendar days (182 = 6m, 365 = 1y, 548 = 18m, 730 = 2y, 1095 = 3y)
            if held_cal_days >= param:
                trigger = True
        elif rule_kind == 'after6m_below_high':
            # param = drop % below high since comeback (0.0 = strict close < high_since; 0.15 = -15% trailing stop)
            if held_cal_days >= 182 and c < high_since * (1.0 - param):
                trigger = True
        elif rule_kind == 'after6m_below_high_cap2y':
            if held_cal_days >= 730 or (held_cal_days >= 182 and c < high_since * (1.0 - param)):
                trigger = True
        elif rule_kind == 'sma90_after6m':
            s = sma90[j]
            if held_cal_days >= 182 and s is not None and c <= s:
                trigger = True
        elif rule_kind == 'sma120_after6m':
            s = sma120[j]
            if held_cal_days >= 182 and s is not None and c <= s:
                trigger = True
        elif rule_kind == 'sma90_reclaim':
            s = sma90[j]
            if s is not None:
                if c > s:
                    reclaimed = True
                elif reclaimed and c <= s:
                    trigger = True
        elif rule_kind == 'sma120_reclaim':
            s = sma120[j]
            if s is not None:
                if c > s:
                    reclaimed = True
                elif reclaimed and c <= s:
                    trigger = True
        elif rule_kind == 'sma90_reclaim_cap2y':
            s = sma90[j]
            if held_cal_days >= 730:
                trigger = True
            elif s is not None:
                if c > s:
                    reclaimed = True
                elif reclaimed and c <= s:
                    trigger = True
        elif rule_kind == 'sma120_reclaim_cap2y':
            s = sma120[j]
            if held_cal_days >= 730:
                trigger = True
            elif s is not None:
                if c > s:
                    reclaimed = True
                elif reclaimed and c <= s:
                    trigger = True
        elif rule_kind == 'sma90_immediate':
            s = sma90[j]
            if held_tr_days >= 1 and s is not None and c <= s:
                trigger = True
        elif rule_kind == 'sma120_immediate':
            s = sma120[j]
            if held_tr_days >= 1 and s is not None and c <= s:
                trigger = True
        elif rule_kind == 'sma200_after6m':
            s = sma200[j]
            if held_cal_days >= 182 and s is not None and c <= s:
                trigger = True

        if trigger:
            sell_bar = pre.bars[j + 1]
            proceeds = shares * sell_bar.open * SELL_FACTOR
            return sell_bar.date, proceeds, True

    return pre.dates[end_idx], shares * pre.close[end_idx], False


EXIT_RULES = [
    ('Hold forever (no sell)', 'hold', None),
    ('6 months', 'time_days', 182),
    ('1 year', 'time_days', 365),
    ('18 months', 'time_days', 548),
    ('2 years', 'time_days', 730),
    ('3 years', 'time_days', 1095),
    ('≥ 6m & close < high since buy (0% strict)', 'after6m_below_high', 0.0),
    ('≥ 6m & −10% below high since buy', 'after6m_below_high', 0.10),
    ('≥ 6m & −15% below high since buy', 'after6m_below_high', 0.15),
    ('≥ 6m & −20% below high since buy', 'after6m_below_high', 0.20),
    ('≥ 6m & −25% below high since buy', 'after6m_below_high', 0.25),
    ('≥ 6m & −20% below high, max 2y', 'after6m_below_high_cap2y', 0.20),
    ('Close ≤ SMA 90 (raw, from day 1)', 'sma90_immediate', None),
    ('Close ≤ SMA 90 (after ≥ 6m)', 'sma90_after6m', None),
    ('Close ≤ SMA 90 (after reclaiming SMA 90)', 'sma90_reclaim', None),
    ('Close ≤ SMA 90 (reclaim, max 2y)', 'sma90_reclaim_cap2y', None),
    ('Close ≤ SMA 120 (raw, from day 1)', 'sma120_immediate', None),
    ('Close ≤ SMA 120 (after ≥ 6m)', 'sma120_after6m', None),
    ('Close ≤ SMA 120 (after reclaiming SMA 120)', 'sma120_reclaim', None),
    ('Close ≤ SMA 120 (reclaim, max 2y)', 'sma120_reclaim_cap2y', None),
    ('Close ≤ SMA 200 (after ≥ 6m)', 'sma200_after6m', None),
]


def bench_price_on(bench: str, d: dt.date) -> tuple[dt.date, float]:
    pre = get_precomputed(bench)
    assert pre is not None
    i = bisect.bisect_left(pre.dates, d)
    i = min(i, len(pre.dates) - 1)
    return pre.dates[i], pre.close[i]


def eval_exit_rule(entries, bench: str, kind: str, param) -> dict:
    pre_b = get_precomputed(bench)
    assert pre_b is not None
    b_end_i = bisect.bisect_right(pre_b.dates, END_DATE) - 1
    b_end_date, b_end_px = pre_b.dates[b_end_i], pre_b.close[b_end_i]

    strat_flows = []
    bench_matched_flows = []
    rot_flows = []  # proceeds rotated into bench until END_DATE (pre-tax)
    rot_tax_flows = []  # same, after 20% tax on realized gains at sale

    hold_months = []
    rets = []
    b_rets = []
    sold_n = 0
    tot_profit = 0.0
    tot_b_profit = 0.0
    rot_end_val = 0.0
    rot_tax_end_val = 0.0
    b_hold_end_val = 0.0

    for sym, fill_i, _, fill_date, fill_open in entries:
        exit_date, exit_val, was_sold = simulate_exit(sym, fill_i, fill_date, fill_open, kind, param)
        if was_sold:
            sold_n += 1
        hold_months.append((exit_date - fill_date).days / 30.4375)

        strat_flows.append((fill_date, -PER_TRADE))
        strat_flows.append((exit_date, exit_val))
        tot_profit += exit_val - PER_TRADE
        rets.append(exit_val / PER_TRADE - 1.0)

        # Matched benchmark: buy bench on fill_date, sell on exit_date (0.2% cost on buy; 0.2% on sell if sold)
        bd0, bp0 = bench_price_on(bench, fill_date)
        bd1, bp1 = bench_price_on(bench, exit_date)
        b_sh = PER_TRADE * (1.0 - COSTS) / bp0
        b_val = b_sh * bp1 * (SELL_FACTOR if was_sold else 1.0)
        bench_matched_flows.append((bd0, -PER_TRADE))
        bench_matched_flows.append((bd1, b_val))
        tot_b_profit += b_val - PER_TRADE
        b_rets.append(b_val / PER_TRADE - 1.0)

        # Benchmark bought on fill_date and held to END_DATE
        b_hold_end_val += b_sh * b_end_px

        # Rotate proceeds into bench until END_DATE
        rot_flows.append((fill_date, -PER_TRADE))
        rot_tax_flows.append((fill_date, -PER_TRADE))
        if was_sold:
            # Buy bench on exit_date with exit_val (0.2% buy cost)
            rot_sh = exit_val * (1.0 - COSTS) / bp1
            rot_end_val += rot_sh * b_end_px
            gain = max(0.0, exit_val - PER_TRADE)
            net_after_tax = exit_val - 0.20 * gain
            rot_tax_end_val += (net_after_tax * (1.0 - COSTS) / bp1) * b_end_px
        else:
            rot_end_val += exit_val
            rot_tax_end_val += exit_val

    rot_flows.append((b_end_date, rot_end_val))
    rot_tax_flows.append((b_end_date, rot_tax_end_val))

    # Pure bench-held-to-end IRR
    b_hold_flows = [(bench_price_on(bench, fd)[0], -PER_TRADE) for _, _, _, fd, _ in entries] + [(b_end_date, b_hold_end_val)]

    return dict(
        n=len(entries),
        sold=sold_n,
        avg_mo=statistics.mean(hold_months),
        med_mo=statistics.median(hold_months),
        mean_ret=statistics.mean(rets),
        med_ret=statistics.median(rets),
        win=sum(1 for r in rets if r > 0) / len(rets),
        beat=sum(1 for r, b in zip(rets, b_rets) if r > b) / len(rets),
        irr=xirr(strat_flows),
        b_irr=xirr(bench_matched_flows),
        profit=tot_profit,
        b_profit=tot_b_profit,
        rot_irr=xirr(rot_flows),
        rot_tax_irr=xirr(rot_tax_flows),
        rot_end=rot_end_val,
        b_hold_irr=xirr(b_hold_flows),
        b_hold_end=b_hold_end_val,
    )


def pct(x: float | None, signed: bool = False) -> str:
    if x is None:
        return '–'
    return f'{x * 100:+.1f}%' if signed else f'{x * 100:.1f}%'


def pts(a: float | None, b: float | None) -> str:
    if a is None or b is None:
        return '–'
    return f'{(a - b) * 100:+.1f}'


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    sections = [
        '# Comeback v2 Exit Conditions Study',
        '',
        'Buy rule: `comeback.spec.md` (`QQQ −15% 90d` + `stock −60% today` + `≥ +10% off 90d low` + `vol5/vol50 ≥ 1.2`, 1 buy/stock/year, $200/trade). '
        '0.2% cost on buy and on sell, no idle cash counted, no tax (20% Spanish tax shown separately in the rotate-to-index column).',
    ]

    for uname, pools, bench in [
        ('Nasdaq S&P 500 (57 buys, 2007–26, vs. QQQ)', nq_by_yr, 'QQQ'),
        ('Non-Nasdaq S&P 500 — Out of Sample (172 buys, 2007–26, vs. SPY)', sp_by_yr, 'SPY'),
    ]:
        entries = get_v2_entries(pools, bench)
        rows = []
        for label, kind, param in EXIT_RULES:
            r = eval_exit_rule(entries, bench, kind, param)
            rows.append([
                label,
                f"{r['avg_mo']:.1f}m ({r['med_mo']:.0f}m)",
                f"{pct(r['mean_ret'], True)} / {pct(r['med_ret'], True)}",
                f"{r['win']*100:.0f}% / {r['beat']*100:.0f}%",
                f"{pct(r['irr'])} vs {pct(r['b_irr'])} ({pts(r['irr'], r['b_irr'])})",
                f"${r['profit']:,.0f}",
                f"{pct(r['rot_irr'])} ({pts(r['rot_irr'], r['b_hold_irr'])})",
                f"${r['rot_end']:,.0f}",
                pct(r['rot_tax_irr']),
            ])
        tbl = md_table(
            [
                'Exit rule', 'Hold avg (med)', 'Trade ret mean/med', 'Win / Beat idx',
                f'Held IRR vs {bench} (edge)', 'Trade profit ($200/buy)',
                f'20y IRR if rotate→{bench}', f'20y end val (idx=${r["b_hold_end"]:,.0f})', 'After 20% tax',
            ],
            rows,
        )
        print(f'\n=== {uname} (invested=${len(entries)*PER_TRADE:,.0f}, {bench} held=${r["b_hold_end"]:,.0f} / {pct(r["b_hold_irr"])}) ===\n' + tbl, flush=True)
        sections.append(f'## {uname}\n\nInvested: **${len(entries)*PER_TRADE:,.0f}** ({len(entries)} × $200). Same buys into {bench} held to end: **${r["b_hold_end"]:,.0f}** (**{pct(r["b_hold_irr"])}**).\n\n' + tbl)

    out_path = OUT_DIR / 'exits-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
