"""Leaders review: risk, tax, robustness and pool checks raised in the December 2026 feedback.

Usage:
    python3 research/comeback/fetch_data.py   # once, to cache Yahoo prices (research/comeback/data/, not in git)
    python3 research/leaders/leaders_review.py

Reuses the settled Leaders engine and evaluation of research/leaders/compare_leaders_comeback.py (same pools, prices, costs,
same-day benchmark matching, 252 trading-day repeat cooldown), and adds:

  1. Risk: worst calendar year, max drawdown of the open book (time-weighted), daily beta and alpha against the
     benchmark, volatility, and how much of its peak gain a lot gives back before `RS 12m < -25%` sells it.
  2. Tax: 20% Spanish tax on realized gains. Proceeds rotated into the benchmark, against the benchmark bought on the
     same days and held. Shown with the benchmark's tax deferred (never sold) and with both sold and taxed at the end.
  3. Robustness: buy threshold +50% / +60% / +70% / +80% on every pool; on Nasdaq without NVDA, without overlapping
     rebuys, and with no rebuys.
  4. Pools: Nasdaq-listed S&P 500 (vs QQQ), non-Nasdaq S&P 500 (vs SPY) and the full S&P 500 (vs SPY and vs QQQ).

Writes research/out/leaders-review.md.
"""
from __future__ import annotations

import bisect
import datetime as dt
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.append(str(RESEARCH))  # research/: stl_data, after this folder
import compare_leaders_comeback as clc  # noqa: E402
from compare_leaders_comeback import (  # noqa: E402
    BUY_FACTOR, PER_TRADE, SELL_FACTOR, TAX_RATE, bench_index_on_or_after, bench_index_on_or_before,
    load_series, make_lot, md_table, pct, pts, xirr,
)

OUT_PATH = RESEARCH / 'out' / 'leaders-review.md'
START_20Y = dt.date(2007, 1, 1)
THRESHOLDS = (0.50, 0.60, 0.70, 0.80)


# ---------- engine: the settled Leaders rules, with the knobs this review varies ----------

def run_leaders(sym_years_map, bench, start_date, end_date, th=0.70, rebuy='cooldown', sell_rs=-0.25,
                dd_lo=0.15, dd_hi=0.25, repeat_tr_days=252):
    """Leaders as in research/leaders/leaders.spec.md.

    rebuy: 'cooldown' (spec: 252 trading days after the last buy, overlapping lots allowed),
           'after_sell' (252 trading days and no open lot), 'never' (one buy per stock).
    Returns lots plus, per lot, the peak close while held (for the giveback check).
    """
    lots, peaks = [], []
    for sym, yrs in sorted(sym_years_map.items()):
        sd = load_series(sym)
        if sd is None:
            continue
        end_idx = bisect.bisect_right(sd.dates, end_date) - 1
        if end_idx < 252 or sd.dates[end_idx] < start_date:
            continue
        start_idx = max(252, bisect.bisect_left(sd.dates, start_date, 0, end_idx + 1))
        open_lots: list[dict] = []
        last_buy_i = -10**9
        bought = False
        for i in range(start_idx, end_idx):
            d = sd.dates[i]
            g = sd.ret252[i]
            bi = bench_index_on_or_before(bench, d)
            bg = bench.ret252[bi] if bi >= 252 else None
            rs = (g - bg) if (g is not None and bg is not None) else None

            still_open = []
            for ol in open_lots:
                if i >= ol['buy_i']:
                    ol['peak'] = max(ol['peak'], sd.closes[i])
                if i >= ol['buy_i'] and rs is not None and rs < sell_rs:
                    sell_i = i + 1
                    lots.append(make_lot('Leaders', sym, ol['sig_date'], ol['buy_i'], ol['buy_date'], ol['buy_px'],
                                         True, sell_i, sd.dates[sell_i], sd.opens[sell_i], bench, ol['overlapping']))
                    peaks.append(ol['peak'])
                else:
                    still_open.append(ol)
            open_lots = still_open

            if d.year not in yrs or (i - last_buy_i) < repeat_tr_days:
                continue
            if rebuy == 'after_sell' and open_lots:
                continue
            if rebuy == 'never' and bought:
                continue
            dd = sd.dd252[i]
            if g is None or dd is None or rs is None:
                continue
            if g >= th and rs >= th and dd_lo <= dd <= dd_hi:
                buy_i = i + 1
                if sd.dates[buy_i] <= end_date and sd.opens[buy_i] > 0:
                    open_lots.append(dict(sig_date=d, buy_i=buy_i, buy_date=sd.dates[buy_i], buy_px=sd.opens[buy_i],
                                          overlapping=len(open_lots) > 0, peak=sd.opens[buy_i]))
                    last_buy_i = buy_i
                    bought = True
        for ol in open_lots:
            lots.append(make_lot('Leaders', sym, ol['sig_date'], ol['buy_i'], ol['buy_date'], ol['buy_px'],
                                 False, end_idx, sd.dates[end_idx], sd.closes[end_idx], bench, ol['overlapping']))
            peaks.append(max(ol['peak'], sd.closes[end_idx]))
    order = sorted(range(len(lots)), key=lambda k: (lots[k].buy_date, lots[k].symbol))
    return [lots[k] for k in order], [peaks[k] for k in order]


def sym_years(annual_pools, start, end, exclude=()):
    out: dict[str, set[int]] = defaultdict(set)
    for yr in range(start.year, end.year + 1):
        for s in annual_pools.get(yr, ()):
            if s not in exclude:
                out[s].add(yr)
    return out


# ---------- 1. risk ----------

def book_risk(lots, bench, start, end):
    """Daily time-weighted return of the open book and of the same lots in the benchmark; beta, alpha, drawdown."""
    b_i0 = bisect.bisect_left(bench.dates, start)
    b_i1 = bisect.bisect_right(bench.dates, end) - 1
    days = bench.dates[b_i0:b_i1 + 1]
    pnl = defaultdict(float)
    base = defaultdict(float)
    b_pnl = defaultdict(float)
    b_base = defaultdict(float)
    for l in lots:
        sd = load_series(l.symbol)
        idx = {d: k for k, d in enumerate(sd.dates)}
        b_sh = PER_TRADE * BUY_FACTOR / l.b_buy_px
        last_s, last_b = l.buy_px, l.b_buy_px
        k0 = bisect.bisect_left(days, l.buy_date)
        for k in range(k0, len(days)):
            d = days[k]
            if l.exited and d > l.exit_date:
                break
            bi = bench_index_on_or_before(bench, d)
            if l.exited and d == l.exit_date:
                px, bpx = l.exit_px, l.b_exit_px  # sold at this day's open
            else:
                si = idx.get(d)
                px = sd.closes[si] if si is not None else last_s
                bpx = bench.closes[bi]
            base[d] += l.shares * last_s
            pnl[d] += l.shares * (px - last_s)
            b_base[d] += b_sh * last_b
            b_pnl[d] += b_sh * (bpx - last_b)
            last_s, last_b = px, bpx
            if not l.exited and d >= l.exit_date:
                break
    rs, rb, rq = [], [], []
    for k, d in enumerate(days):
        if base.get(d, 0) <= 0 or k == 0:
            continue
        rs.append(pnl[d] / base[d])
        rb.append(b_pnl[d] / b_base[d])
        bi = bench_index_on_or_before(bench, d)
        rq.append(bench.closes[bi] / bench.closes[bi - 1] - 1.0)

    def mdd(rets):
        v = peak = 1.0
        worst = 0.0
        for r in rets:
            v *= 1.0 + r
            peak = max(peak, v)
            worst = min(worst, v / peak - 1.0)
        return worst

    n = len(rs)
    if n < 30:
        return None
    mq = statistics.mean(rq)
    var_q = statistics.pvariance(rq)
    cov = sum((a - statistics.mean(rs)) * (b - mq) for a, b in zip(rs, rq)) / n
    beta = cov / var_q
    alpha = (statistics.mean(rs) - beta * mq) * 252
    corr = cov / math.sqrt(statistics.pvariance(rs) * var_q)
    return dict(
        days=n, beta=beta, alpha=alpha, r2=corr * corr,
        vol=statistics.pstdev(rs) * math.sqrt(252), b_vol=statistics.pstdev(rb) * math.sqrt(252),
        twr=math.prod(1 + r for r in rs) ** (252 / n) - 1, b_twr=math.prod(1 + r for r in rb) ** (252 / n) - 1,
        mdd=mdd(rs), b_mdd=mdd(rb),
    )


def giveback(lots, peaks):
    """Per lot: peak gain while held, gain at exit, and the fall from peak to exit."""
    rows = []
    for l, pk in zip(lots, peaks):
        if not l.exited:
            continue
        rows.append(dict(sym=l.symbol, buy=l.buy_date, peak_gain=pk / l.buy_px - 1, exit_gain=l.exit_px / l.buy_px - 1,
                         from_peak=l.exit_px / pk - 1))
    return rows


# ---------- 2. tax ----------

def tax_paths(lots, bench, end):
    """20-year money-weighted return after 20% tax on realized gains.

    rotate: sale proceeds (after tax) go into the benchmark, kept to the end.
    Returns IRRs for: strategy pre-tax, strategy after tax (benchmark part unsold), benchmark held (no tax due),
    and both sold and taxed on the last day.
    """
    b_end_i = bench_index_on_or_before(bench, end)
    b_end_date, b_end_px = bench.dates[b_end_i], bench.closes[b_end_i]
    s_pre, s_tax, s_liq, b_hold, b_liq = [], [], [], [], []
    v_pre = v_tax = v_liq = v_b = v_bliq = 0.0
    for l in lots:
        for f in (s_pre, s_tax, s_liq, b_hold, b_liq):
            f.append((l.buy_date, -PER_TRADE))
        b_sh = PER_TRADE * BUY_FACTOR / l.b_buy_px
        b_val = b_sh * b_end_px
        v_b += b_val
        v_bliq += b_val * SELL_FACTOR - max(0.0, b_val * SELL_FACTOR - PER_TRADE) * TAX_RATE
        if l.exited:
            ex_open = bench.opens[bench_index_on_or_after(bench, l.exit_date)]
            v_pre += l.proceeds * BUY_FACTOR / ex_open * b_end_px
            net = l.proceeds - max(0.0, l.proceeds - PER_TRADE) * TAX_RATE
            rot = net * BUY_FACTOR / ex_open * b_end_px
            v_tax += rot
            v_liq += rot * SELL_FACTOR - max(0.0, rot * SELL_FACTOR - net) * TAX_RATE
        else:
            v_pre += l.proceeds
            v_tax += l.proceeds
            sold = l.proceeds * SELL_FACTOR
            v_liq += sold - max(0.0, sold - PER_TRADE) * TAX_RATE
    for f, v in ((s_pre, v_pre), (s_tax, v_tax), (s_liq, v_liq), (b_hold, v_b), (b_liq, v_bliq)):
        f.append((b_end_date, v))
    return dict(pre=xirr(s_pre), tax=xirr(s_tax), liq=xirr(s_liq), b_hold=xirr(b_hold), b_liq=xirr(b_liq),
                end_tax=v_tax, end_liq=v_liq, b_end=v_b, b_end_liq=v_bliq)


# ---------- 3–4. one row per variant ----------

def periods_edge(annual_pools, bench, periods, **kw):
    edges, ahead, buys = [], 0, 0
    for _, s, e in periods:
        lots, _ = run_leaders(sym_years(annual_pools, s, e, kw.get('exclude', ())), bench, s, e,
                              **{k: v for k, v in kw.items() if k != 'exclude'})
        buys += len(lots)
        if not lots:
            continue
        si = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.proceeds) for l in lots])
        bi = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.b_proceeds) for l in lots])
        if si is not None and bi is not None:
            edges.append(si - bi)
            ahead += si > bi
    return dict(buys=buys, edge=statistics.mean(edges) if edges else None, ahead=f'{ahead}/{len(edges)}')


def variant_row(label, annual_pools, bench, end, periods_6y, **kw):
    exclude = kw.get('exclude', ())
    run_kw = {k: v for k, v in kw.items() if k != 'exclude'}
    lots, _ = run_leaders(sym_years(annual_pools, START_20Y, end, exclude), bench, START_20Y, end, **run_kw)
    if not lots:
        return [label, '0'] + ['–'] * 7
    ev = clc.eval_lots(lots, bench, START_20Y, end, set(), {})
    tx = tax_paths(lots, bench, end)
    p6 = periods_edge(annual_pools, bench, periods_6y, **kw)
    ranked = sorted(lots, key=lambda l: l.proceeds - PER_TRADE, reverse=True)[3:]
    ex3 = xirr([(l.buy_date, -PER_TRADE) for l in ranked] + [(l.exit_date, l.proceeds) for l in ranked])
    ex3b = xirr([(l.buy_date, -PER_TRADE) for l in ranked] + [(l.exit_date, l.b_proceeds) for l in ranked])
    wy, wyr = ev['worst_yr']
    return [
        label, str(len(lots)),
        f"{pct(ev['xirr'])} vs {pct(ev['b_xirr'])} ({pts(ev['xirr'], ev['b_xirr'])})",
        f"{pts(p6['edge'], 0.0) if p6['edge'] is not None else '–'} ({p6['ahead']})",
        pts(ex3, ex3b),
        f"{pct(tx['tax'])} vs {pct(tx['b_hold'])} ({pts(tx['tax'], tx['b_hold'])})",
        f"{pct(tx['liq'])} vs {pct(tx['b_liq'])} ({pts(tx['liq'], tx['b_liq'])})",
        f"{pct(wy)} ({wyr})" if wy is not None else '–',
        f"{ev['open_avg']:.1f} / {ev['open_max']}",
    ]


VARIANT_HEAD = ['Variant', 'Buys', '20y held XIRR vs bench (edge)', '6y periods edge (ahead)', 'Ex-top-3 edge',
                'After tax, bench unsold (edge)', 'After tax, both sold at end (edge)', 'Worst year', 'Open lots avg / max']


def main() -> None:
    nq_by_yr, sp_by_yr, _ = clc.load_annual_pools()
    all_by_yr = {y: sorted(set(nq_by_yr.get(y, [])) | set(sp_by_yr.get(y, []))) for y in set(nq_by_yr) | set(sp_by_yr)}
    qqq, spy = load_series('QQQ'), load_series('SPY')
    end = min(qqq.dates[-1], spy.dates[-1])
    periods_6y = [
        ('2005–10', dt.date(2005, 1, 1), dt.date(2010, 12, 31)),
        ('2009–14', dt.date(2009, 1, 1), dt.date(2014, 12, 31)),
        ('2013–18', dt.date(2013, 1, 1), dt.date(2018, 12, 31)),
        ('2017–22', dt.date(2017, 1, 1), dt.date(2022, 12, 31)),
        ('2021–26', dt.date(2021, 1, 1), end),
    ]
    pools = [
        ('Nasdaq S&P 500', nq_by_yr, qqq, 'QQQ'),
        ('Non-Nasdaq S&P 500', sp_by_yr, spy, 'SPY'),
        ('Full S&P 500', all_by_yr, spy, 'SPY'),
        ('Full S&P 500', all_by_yr, qqq, 'QQQ'),
    ]
    out = [
        '# Leaders review: risk, tax, robustness and pools',
        '',
        f'Generated by `research/leaders/leaders_review.py`. Prices through **{end.isoformat()}** (Yahoo, adjusted). '
        'Same engine, pools, costs and same-day benchmark as `research/out/leaders-vs-comeback.md`: '
        '$200 a buy, 0.2% cost each way, Jan 1 point-in-time S&P 500 pool, 252 trading-day repeat cooldown, '
        'sell `RS 12m < −25%`, 2007–2026. Tax: 20% on realized gains.',
        '',
    ]

    # 1. Risk, default rules
    risk_rows, gb_text = [], []
    for name, pool, bench, bname in pools:
        lots, peaks = run_leaders(sym_years(pool, START_20Y, end), bench, START_20Y, end)
        r = book_risk(lots, bench, START_20Y, end)
        ev = clc.eval_lots(lots, bench, START_20Y, end, set(), {})
        cal = clc.calendar_year_mwr(lots, bench, range(2007, end.year + 1))
        worst = sorted(((v[0], y, v[1]) for y, v in cal.items() if v[0] is not None))[:3]
        risk_rows.append([
            f'{name} vs {bname}', str(len(lots)),
            f"{r['beta']:.2f} (R² {r['r2']:.2f})", f"{r['alpha'] * 100:+.1f}%",
            f"{r['vol'] * 100:.0f}% vs {r['b_vol'] * 100:.0f}%",
            f"{pct(r['twr'])} vs {pct(r['b_twr'])}",
            f"{pct(r['mdd'])} vs {pct(r['b_mdd'])}",
            '; '.join(f'{y}: {pct(s)} vs {pct(b)}' for s, y, b in worst),
        ])
        gb = giveback(lots, peaks)
        big = [g for g in gb if g['peak_gain'] >= 0.50]
        gb_text.append(
            f"- **{name} vs {bname}:** {len(gb)} sold lots; fall from peak to sale median **{pct(statistics.median(g['from_peak'] for g in gb))}** "
            f"(worst {pct(min(g['from_peak'] for g in gb))}). Of the {len(big)} lots that were up 50% or more at their peak: "
            f"median peak gain {pct(statistics.median(g['peak_gain'] for g in big)) if big else '–'}, median gain at sale "
            f"{pct(statistics.median(g['exit_gain'] for g in big)) if big else '–'}, "
            f"{sum(1 for g in big if g['exit_gain'] <= 0)} sold at a loss."
        )
        if name == 'Nasdaq S&P 500':
            nq_lots, nq_peaks = lots, peaks
    out += [
        '## 1. Risk (default rules, 2007–2026)',
        '',
        'Daily time-weighted return of the open book (each lot weighted by its value; idle cash left out) against the same lots '
        'bought in the benchmark. Beta and alpha are on the benchmark\'s own daily returns, on days the book holds stocks. '
        'Worst years are money-weighted calendar-year returns, as in `leaders-vs-comeback.md`.',
        '',
        md_table(['Pool', 'Buys', 'Beta', 'Alpha a year', 'Volatility vs bench', 'Book TWR vs bench', 'Max drawdown vs bench',
                  'Three worst years (vs bench)'], risk_rows),
        '',
        '**Giveback before the `RS 12m < −25%` sale**',
        '',
        *gb_text,
        '',
    ]
    gb_nq = sorted(giveback(nq_lots, nq_peaks), key=lambda g: g['from_peak'])[:8]
    out += [
        'Largest falls from peak to sale, Nasdaq pool:',
        '',
        md_table(['Stock', 'Bought', 'Peak gain', 'Gain at sale', 'Fall from peak'],
                 [[g['sym'], g['buy'].isoformat(), pct(g['peak_gain']), pct(g['exit_gain']), pct(g['from_peak'])] for g in gb_nq]),
        '',
    ]

    # 2. Tax
    tax_rows = []
    for name, pool, bench, bname in pools:
        lots, _ = run_leaders(sym_years(pool, START_20Y, end), bench, START_20Y, end)
        t = tax_paths(lots, bench, end)
        tax_rows.append([
            f'{name} vs {bname}', str(len(lots)),
            f"{pct(t['pre'])} vs {pct(t['b_hold'])} ({pts(t['pre'], t['b_hold'])})",
            f"{pct(t['tax'])} vs {pct(t['b_hold'])} ({pts(t['tax'], t['b_hold'])})",
            f"{pct(t['liq'])} vs {pct(t['b_liq'])} ({pts(t['liq'], t['b_liq'])})",
            f"${t['end_liq']:,.0f} vs ${t['b_end_liq']:,.0f}",
        ])
    out += [
        '## 2. Tax (20% on realized gains, 2007–2026)',
        '',
        'Each sale\'s proceeds, after tax, go into the benchmark until the end. The benchmark line buys the same $200 on the same '
        'days and holds: its tax is deferred until it is sold.',
        '',
        md_table(['Pool', 'Buys', 'Before tax (rotate)', 'After tax, bench unsold', 'After tax, both sold at end', 'End value after tax'],
                 tax_rows),
        '',
    ]

    # 3–4. Robustness and pools
    for name, pool, bench, bname in pools:
        rows = [variant_row(f'RS {th * 100:+.0f}%' + (' (spec)' if th == 0.70 else ''), pool, bench, end, periods_6y, th=th)
                for th in THRESHOLDS]
        if name == 'Nasdaq S&P 500':
            rows += [
                variant_row('RS +70%, without NVDA', pool, bench, end, periods_6y, exclude=('NVDA',)),
                variant_row('RS +70%, rebuy only after sale', pool, bench, end, periods_6y, rebuy='after_sell'),
                variant_row('RS +70%, no rebuys', pool, bench, end, periods_6y, rebuy='never'),
                variant_row('RS +60%, without NVDA', pool, bench, end, periods_6y, th=0.60, exclude=('NVDA',)),
            ]
        out += [f'## 3. Robustness: {name} vs {bname}', '', md_table(VARIANT_HEAD, rows), '']

    OUT_PATH.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'Wrote {OUT_PATH}')


if __name__ == '__main__':
    main()
