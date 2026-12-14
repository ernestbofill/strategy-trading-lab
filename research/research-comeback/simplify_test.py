"""Ablation / simplification study for Comeback v2 (-60% and -65%, complete Nasdaq & Non-Nasdaq S&P 500 pools).

Tests removing individual parameters and combinations:
  - Volume rule (vol5/vol50 >= 1.2 & pullback-from-above)
  - below_sma200
  - candidate_days = 90 ("active for 90 days" -> must be down >= DD% on signal day itself)
  - up_day and max_chase_pct
  - the turn itself (buy immediately on the -60% / -65% drop)
  - the QQQ -15% market-crash gate

Reports exact 1-year and 2-year annualized portfolio IRR vs. buying QQQ (or SPY out of sample)
with the exact same amount on the exact same days (no idle cash, no tax).

Writes research-comeback/out/simplify-test.md.
Usage: python3 research/research-comeback/simplify_test.py
"""
from __future__ import annotations

import bisect
import datetime as dt
import statistics
from collections import defaultdict

from comeback_engine import (
    Trade,
    _deepest_dd_in_window,
    _from_above,
    get_index_regime,
    get_precomputed,
    pct_from,
)
from qqq_pool_test import END_DATE, load_annual_pools, passes_regime
from run_study import OUT_DIR, md_table
from strong_signals import bench_forward_return, forward_return


def generate_ablation_trades(
    symbol: str,
    years: set[int],
    bench_reg,
    *,
    dd_pct: float = 60.0,
    use_sma200: bool = True,
    candidate_days: int = 90,  # 0 = must be beaten down on signal day itself
    use_turn: bool = True,     # False = buy immediately on beaten-down day (no +10% bounce)
    use_volume: bool = True,
    use_up_day: bool = True,
    use_chase_cap: bool = True,
    reg_code: str = 'idx_dd15_90d',
    repeat_cooldown_days: int = 365,
) -> list[Trade]:
    pre = get_precomputed(symbol)
    if pre is None:
        return []
    end_idx = bisect.bisect_right(pre.dates, END_DATE)
    if end_idx == 0:
        return []

    first_yr = min(years)
    start = max(dt.date(2007, 1, 1), dt.date(first_yr, 1, 1))
    y, mo = divmod(start.month - 1 - 15, 12)
    warm = dt.date(start.year + y, mo + 1, 1)
    if pre.dates[0] > warm + dt.timedelta(days=7) or pre.dates[end_idx - 1] < start:
        return []

    closes = pre.close
    dates = pre.dates
    bars = pre.bars
    sma200 = pre.sma200
    high252 = pre.high252
    low90 = pre.low90
    vol5 = pre.vol5
    vol50 = pre.vol50

    start_idx = bisect.bisect_left(dates, start, 0, end_idx)
    if start_idx >= end_idx:
        return []

    # Precompute candidate array
    cand = [False] * end_idx
    last_beaten = -10**9
    for i in range(end_idx):
        h = high252[i]
        s = sma200[i]
        beaten_today = (
            h is not None
            and pct_from(closes[i], h) <= -dd_pct
            and (not use_sma200 or (s is not None and closes[i] < s))
        )
        if beaten_today:
            last_beaten = i
        cand[i] = beaten_today if candidate_days == 0 else ((i - last_beaten) <= candidate_days)

    trades: list[Trade] = []
    last_fill: dt.date | None = None
    prev_buy_signal = False

    for i in range(start_idx, end_idx - 1):
        today = dates[i]
        if i + 1 < 252 or today.year not in years:
            prev_buy_signal = False
            continue

        is_cand = cand[i]
        if not is_cand:
            prev_buy_signal = False
            continue

        if not use_turn:
            buy_signal = True
        else:
            lowest = low90[i]
            if lowest is None:
                prev_buy_signal = False
                continue
            price = closes[i]
            buy_line = lowest * 1.10
            limit = lowest * 1.22
            in_range = (price >= buy_line) and (not use_chase_cap or price <= limit)
            up_ok = (not use_up_day) or (i >= 1 and closes[i - 1] > 0 and price > closes[i - 1])
            if not use_volume:
                vol_ok = True
            else:
                from_above = use_chase_cap and _from_above(closes, vol50, i, lowest, buy_line, limit, 90)
                v5, v50 = vol5[i], vol50[i]
                vol_ok = from_above or (v5 is not None and v50 is not None and v50 > 0 and (v5 / v50) >= 1.2)
            buy_signal = in_range and up_ok and vol_ok

        new_buy = buy_signal and not prev_buy_signal
        prev_buy_signal = buy_signal

        if not new_buy:
            continue
        if not passes_regime(bench_reg, today, reg_code):
            continue

        fill_bar = bars[i + 1]
        if last_fill is not None and (fill_bar.date - last_fill).days < repeat_cooldown_days:
            continue

        last_fill = fill_bar.date
        h252 = high252[i] or closes[i]
        trades.append(
            Trade(
                symbol=symbol,
                signal_date=today,
                fill_date=fill_bar.date,
                fill_open=fill_bar.open,
                signal_close=closes[i],
                leg=1,
                dd_at_signal=pct_from(closes[i], h252),
                max_dd_before_signal=_deepest_dd_in_window(closes, high252, i, 90),
                reclaimed_sma200_before_leg=False,
                reclaimed_high_before_leg=False,
            )
        )

    return trades


ABLATIONS = [
    ('Full spec v2 (baseline)', dict(use_sma200=True, candidate_days=90, use_turn=True, use_volume=True, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('− No volume rule', dict(use_sma200=True, candidate_days=90, use_turn=True, use_volume=False, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('− No below SMA 200', dict(use_sma200=False, candidate_days=90, use_turn=True, use_volume=True, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('− No 90d candidate window (down ≥DD% today)', dict(use_sma200=True, candidate_days=0, use_turn=True, use_volume=True, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('− No volume, no SMA 200', dict(use_sma200=False, candidate_days=90, use_turn=True, use_volume=False, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('− No volume, no SMA 200, no 90d cand', dict(use_sma200=False, candidate_days=0, use_turn=True, use_volume=False, use_up_day=True, use_chase_cap=True, reg_code='idx_dd15_90d')),
    ('− Same + no up-day & no chase cap (just ≥+10% off 90d low)', dict(use_sma200=False, candidate_days=0, use_turn=True, use_volume=False, use_up_day=False, use_chase_cap=False, reg_code='idx_dd15_90d')),
    ('− Same (with 90d cand), no vol/SMA/up/chase', dict(use_sma200=False, candidate_days=90, use_turn=True, use_volume=False, use_up_day=False, use_chase_cap=False, reg_code='idx_dd15_90d')),
    ('− No turn at all: buy immediately on −DD% drop', dict(use_sma200=False, candidate_days=0, use_turn=False, use_volume=False, use_up_day=False, use_chase_cap=False, reg_code='idx_dd15_90d')),
    ('− No turn & no index filter (bare −DD% drop)', dict(use_sma200=False, candidate_days=0, use_turn=False, use_volume=False, use_up_day=False, use_chase_cap=False, reg_code='all')),
]


def eval_ablation(annual_pools: dict[int, list[str]], bench: str, dd_pct: float, kw: dict) -> dict:
    reg = get_index_regime(bench)
    sym_years: dict[str, set[int]] = defaultdict(set)
    for yr in range(2007, 2027):
        for s in annual_pools.get(yr, ()):
            sym_years[s].add(yr)

    trades: list[Trade] = []
    for sym, yrs in sorted(sym_years.items()):
        trades.extend(generate_ablation_trades(sym, yrs, reg, dd_pct=dd_pct, **kw))

    out = {'n_total': len(trades)}
    for h in (1, 2):
        recs = []
        for t in trades:
            r = forward_return(t.symbol, t.fill_date, t.fill_open, h, END_DATE)
            b = bench_forward_return(bench, t.fill_date, h, END_DATE)
            if r is not None and b is not None:
                recs.append((r, b, r - b))
        if not recs:
            out[h] = None
            continue
        mr = statistics.mean(x[0] for x in recs)
        mb = statistics.mean(x[1] for x in recs)
        ar = (1.0 + mr) ** (1.0 / h) - 1.0
        ab = (1.0 + mb) ** (1.0 / h) - 1.0
        wr = sum(1 for x in recs if x[0] > 0) / len(recs)
        beat = sum(1 for x in recs if x[2] > 0) / len(recs)
        p_star = (mr - mb) / (mr + 1.0) if mr > mb else 0.0
        out[h] = dict(n=len(recs), ar=ar, ab=ab, edge=ar - ab, wr=wr, beat=beat, p_star=p_star)
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nq_by_yr, sp_by_yr = load_annual_pools()

    sections = [
        '# Comeback v2 Simplification / Parameter Ablation Study',
        '',
        'Complete annual-refreshed Nasdaq S&P 500 pool (`67–151` stocks, 2007–26, vs. `QQQ`) and out-of-sample complete non-Nasdaq S&P 500 pool (`228–355` stocks, vs. `SPY`). '
        'Outside-funded per signal, 1 buy per stock per crash (1y cooldown), no idle cash, no tax. '
        'Results are **annualized portfolio IRR** at **1 year** and **2 years** after entry vs. buying the index on the exact same days.',
    ]

    for uni_name, pools, bench in [
        ('Nasdaq S&P 500 (vs. QQQ)', nq_by_yr, 'QQQ'),
        ('Non-Nasdaq S&P 500 — Out of Sample (vs. SPY)', sp_by_yr, 'SPY'),
    ]:
        for dd_pct in (60.0, 65.0):
            rows = []
            for name, kw in ABLATIONS:
                res = eval_ablation(pools, bench, dd_pct, kw)
                h1, h2 = res[1], res[2]
                rows.append([
                    name,
                    f"{res['n_total']} ({res['n_total']/20:.1f}/yr)",
                    f"{h1['ar']*100:.1f}% vs {h1['ab']*100:.1f}% ({h1['edge']*100:+.1f})",
                    f"{h2['ar']*100:.1f}% vs {h2['ab']*100:.1f}% ({h2['edge']*100:+.1f})",
                    f"{h2['wr']*100:.0f}% / {h2['beat']*100:.0f}%",
                    f"{h2['p_star']*100:.0f}%",
                ])
            tbl = md_table(
                [f'Variant (−{int(dd_pct)}%)', '20y buys', '1y IRR vs idx (edge)', '2y IRR/yr vs idx (edge)', '2y Win/Beat', '2y p*'],
                rows,
            )
            title = f'{uni_name} — −{int(dd_pct)}% drop'
            print(f'\n=== {title} ===\n' + tbl, flush=True)
            sections.append(f'## {title}\n\n' + tbl)

    out_path = OUT_DIR / 'simplify-test.md'
    out_path.write_text('\n\n'.join(sections) + '\n', encoding='utf-8')
    print(f'\nWrote {out_path}')


if __name__ == '__main__':
    main()
