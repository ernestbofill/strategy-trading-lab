"""Leaders v2 study: asymmetric tax-aware exits + market-regime throttle and position/sector caps.

Tests two structural changes (and their interaction) against the settled Leaders v1 spec
(`research/leaders/leaders.spec.md`, `research/out/qc-leaders.md`):

  1. Asymmetric tax-aware exit:
     - Hard entry loss cut (-15% / -20% / -25% raw, plus relative-to-QQQ -20% / -25% / -30%)
       to truncate losers and generate capital-loss tax offsets.
     - Slow winner exit (`RS 12m < -50%`, `Leaves S&P 500`, `2y min + Close < SMA 200`,
       `Leaves OR 2y + < SMA 200`, or `Hold winners`) so gains compound tax-deferred.
  2. Market-regime throttle & portfolio caps:
     - Pause new buys when `QQQ < SMA 200` (reference index below 200-day SMA).
     - Cap simultaneous open lots, per-sector lots, industry lots, or 1 lot per stock (`after_sell`),
       plus weakest-laggard replacement (`RS 12m < 0`) when capped.

Runs chronologically day-by-day on the committed offline Yahoo dataset (`research/yahoo-dataset/`)
with point-in-time Jan 1 S&P 500 pools (`research/data/draft-6y-refresh12m.json`) and
`research/leaders/exchanges.csv`, matching `leaders_review.py` and `qc_leaders.py` costs ($200/buy,
0.1% fee + 0.1% spread each way).

Tax models (all three reported):
  - No-offset 20%: identical to `leaders_review.py` / `qc_leaders.py` (20% on each winning sale,
    losses get $0 credit).
  - 4y loss CF 20% (Spanish IRPF ahorro): calendar-year net realized gain/loss with FIFO 4-year
    loss carryforward, tax settled from rotated index shares at calendar year-end.
  - Full-offset 20%: immediate 20% credit on realized losses (upper bound when Leaders sits inside
    a multi-strategy portfolio with realized gains elsewhere, e.g. Comeback/Trend).

Usage:
    python3 research/leaders/leaders_v2.py
Writes research/out/leaders-v2.md.
"""
from __future__ import annotations

import bisect
import csv
import datetime as dt
import gzip
import json
import math
import statistics
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
YDS = RESEARCH / 'yahoo-dataset'
EXCHANGES_CSV = Path(__file__).resolve().parent / 'exchanges.csv'
DRAFT_PATH = RESEARCH / 'data' / 'draft-6y-refresh12m.json'
OUT_PATH = RESEARCH / 'out' / 'leaders-v2.md'

PER_TRADE = 200.0
FEE = 0.001
SPREAD = 0.001
BUY_FACTOR = (1.0 - FEE) / (1.0 + SPREAD)   # ~0.998002 (matches compare_leaders_comeback.py)
SELL_FACTOR = (1.0 - FEE) * (1.0 - SPREAD)  # 0.998001
TAX_RATE = 0.20
LOSS_CARRY_YEARS = 4

START_20Y = dt.date(2007, 1, 1)
START_QC = dt.date(2010, 1, 1)


@dataclass
class Series:
    symbol: str
    sector: str
    industry: str
    dates: list[dt.date]
    opens: list[float]
    closes: list[float]
    volumes: list[float]
    date_idx: dict[dt.date, int]
    ret252: list[float | None]
    dd252: list[float | None]
    sma200: list[float | None]
    dv50: list[float | None]


@dataclass
class Lot:
    symbol: str
    sector: str
    industry: str
    sig_date: dt.date
    buy_date: dt.date
    buy_px: float
    shares: float
    b_buy_px: float
    b_shares: float
    buy_day_n: int
    exited: bool = False
    exit_date: dt.date | None = None
    exit_px: float = 0.0
    b_exit_px: float = 0.0
    reason: str = 'OPEN'
    peak: float = 0.0
    overlapping: bool = False
    last_px: float = 0.0
    pending_reason: str | None = None

    def proceeds(self) -> float:
        f = SELL_FACTOR if self.exited else 1.0
        return self.shares * self.exit_px * f

    def b_proceeds(self) -> float:
        f = SELL_FACTOR if self.exited else 1.0
        return self.b_shares * self.b_exit_px * f


@dataclass
class Config:
    name: str
    th: float = 0.70
    dd_lo: float = 0.15
    dd_hi: float = 0.25
    repeat_days: int = 252
    rebuy: str = 'cooldown'           # 'cooldown' | 'after_sell' | 'never'
    stop_pct: float | None = None     # raw stop: close <= buy_px * (1 - stop_pct)
    stop_rel: float | None = None     # relative stop: (stock_ret - bench_ret) since entry <= -stop_rel
    winner_exit: str = 'rs'           # 'rs' | 'leave' | 'sma200_after' | 'leave_or_sma200_after' | 'rs_after' | 'hold'
    sell_rs: float = -0.25
    min_hold_days: int = 504          # trading days (~2 years) for *_after exits
    sma_buf: float = 0.0
    qqq_sma200: bool = False          # pause new buys when bench close < bench sma200
    max_open: int | None = None       # max simultaneous open lots
    max_sector: int | None = None     # max simultaneous open lots in one sector
    max_industry: int | None = None   # max simultaneous open lots in one industry
    replace_rs: float | None = None   # when full, replace weakest active lot if its 12m RS < replace_rs
    rank_by: str = 'rs'               # 'rs' | 'dv50' | 'alpha'
    exclude: tuple[str, ...] = ()


# ---------- data loading ----------

_SERIES_CACHE: dict[str, Series | None] = {}
_META: dict[str, dict[str, str]] = {}
_EXCHANGES: dict[str, str] = {}


def load_meta():
    if _META:
        return
    with open(YDS / 'symbols.csv', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            _META[r['symbol']] = r
    with open(EXCHANGES_CSV, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            _EXCHANGES[r['symbol']] = r['exchange']


def load_series(sym: str) -> Series | None:
    if sym in _SERIES_CACHE:
        return _SERIES_CACHE[sym]
    load_meta()
    p = YDS / 'prices' / f'{sym}.csv.gz'
    if not p.exists():
        _SERIES_CACHE[sym] = None
        return None
    dates, opens, closes, vols = [], [], [], []
    with gzip.open(p, 'rt', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            dates.append(dt.date.fromisoformat(r['date']))
            opens.append(float(r['open']))
            closes.append(float(r['adj']))
            vols.append(float(r['volume']))
    n = len(dates)
    if n < 260:
        _SERIES_CACHE[sym] = None
        return None
    dq: deque[int] = deque()
    hi252: list[float | None] = [None] * n
    sma200: list[float | None] = [None] * n
    dv50: list[float | None] = [None] * n
    s200 = 0.0
    sdv = 0.0
    dvs = [closes[i] * vols[i] for i in range(n)]
    for i, c in enumerate(closes):
        s200 += c
        if i >= 200:
            s200 -= closes[i - 200]
        if i >= 199:
            sma200[i] = s200 / 200.0
        sdv += dvs[i]
        if i >= 50:
            sdv -= dvs[i - 50]
        if i >= 49:
            dv50[i] = sdv / 50.0
        while dq and closes[dq[-1]] <= c:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - 252:
            dq.popleft()
        if i >= 251:
            hi252[i] = closes[dq[0]]
    ret252 = [closes[i] / closes[i - 252] - 1.0 if i >= 252 and closes[i - 252] > 0 else None for i in range(n)]
    dd252 = [1.0 - closes[i] / hi252[i] if hi252[i] and hi252[i] > 0 else None for i in range(n)]
    m = _META.get(sym, {})
    ss = Series(
        symbol=sym,
        sector=m.get('sector') or 'Unknown',
        industry=m.get('industry') or 'Unknown',
        dates=dates,
        opens=opens,
        closes=closes,
        volumes=vols,
        date_idx={d: i for i, d in enumerate(dates)},
        ret252=ret252,
        dd252=dd252,
        sma200=sma200,
        dv50=dv50,
    )
    _SERIES_CACHE[sym] = ss
    return ss


def load_pools():
    load_meta()
    d6 = json.loads(DRAFT_PATH.read_text(encoding='utf-8'))
    nq, nq_ex_fin, non_nq, all_sp = {}, {}, {}, {}
    for k, v in sorted(d6.items()):
        yr = int(k[:4])
        s_nq, s_nq_xf, s_non, s_all = [], [], [], []
        for item in v['eligible']:
            sym = item['symbol']
            if _META.get(sym, {}).get('status') != 'ok':
                continue
            ex = _EXCHANGES.get(sym, '')
            sec = _META[sym].get('sector', '')
            s_all.append(sym)
            if ex == 'NASDAQ':
                s_nq.append(sym)
                if sec != 'Financial Services':
                    s_nq_xf.append(sym)
            else:
                s_non.append(sym)
        nq[yr] = sorted(set(s_nq))
        nq_ex_fin[yr] = sorted(set(s_nq_xf))
        non_nq[yr] = sorted(set(s_non))
        all_sp[yr] = sorted(set(s_all))
    return nq, nq_ex_fin, non_nq, all_sp


# ---------- math & formatting ----------

def xirr(flows: list[tuple[dt.date, float]]) -> float | None:
    if len(flows) < 2:
        return None
    flows = sorted(flows, key=lambda x: x[0])
    t0 = flows[0][0]
    if flows[-1][0] <= t0:
        return None
    if not (any(v < 0 for _, v in flows) and any(v > 0 for _, v in flows)):
        return None

    def npv(r: float) -> float:
        return sum(v / ((1.0 + r) ** ((d - t0).days / 365.0)) for d, v in flows)

    lo, hi = -0.999, 10.0
    if npv(lo) < 0:
        return -0.999
    while npv(hi) > 0 and hi < 10000:
        hi *= 2.0
    if npv(hi) > 0:
        return None
    for _ in range(120):
        mid = (lo + hi) / 2.0
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def pct(x: float | None) -> str:
    return f'{x * 100:+.1f}%' if x is not None else '–'


def pts(a: float | None, b: float | None) -> str:
    return f'{(a - b) * 100:+.1f}' if (a is not None and b is not None) else '–'


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join('---' for _ in headers) + ' |']
    for r in rows:
        lines.append('| ' + ' | '.join(r) + ' |')
    return '\n'.join(lines)


# ---------- chronological simulation engine ----------

_SIG_CACHE: dict[tuple[str, float, float], dict[int, list[tuple[str, float, float, float, str, str]]]] = {}
_SIG_BUILT_SYMS: dict[tuple[str, float, float], set[str]] = defaultdict(set)


def _get_day_signals(bench: Series, syms: set[str], dd_lo: float, dd_hi: float):
    """Pre-index all stock-days with g >= 0.40, rs >= 0.40, dd_lo <= dd <= dd_hi onto bench date indices."""
    key = (bench.symbol, dd_lo, dd_hi)
    by_bi = _SIG_CACHE.setdefault(key, defaultdict(list))
    built = _SIG_BUILT_SYMS[key]
    todo = syms - built
    if todo:
        b_idx = bench.date_idx
        b_ret = bench.ret252
        for sym in sorted(todo):
            sd = load_series(sym)
            built.add(sym)
            if sd is None:
                continue
            dates, ret252, dd252, dv50 = sd.dates, sd.ret252, sd.dd252, sd.dv50
            sec, ind = sd.sector, sd.industry
            for si in range(252, len(dates)):
                g = ret252[si]
                dd = dd252[si]
                if g is None or dd is None or g < 0.40 or not (dd_lo <= dd <= dd_hi):
                    continue
                bi = b_idx.get(dates[si])
                if bi is None:
                    continue
                br = b_ret[bi]
                if br is None:
                    continue
                rs = g - br
                if rs < 0.40:
                    continue
                by_bi[bi].append((sym, g, rs, dv50[si] or 0.0, sec, ind))
    return by_bi


def simulate(annual_pools: dict[int, list[str]], bench: Series, start: dt.date, end: dt.date, cfg: Config):
    """Day-by-day portfolio simulation matching qc_leaders.py order of operations."""
    ex_set = set(cfg.exclude)
    pool_sets: dict[int, set[str]] = {}
    all_syms: set[str] = set()
    for yr in range(start.year, end.year + 1):
        ps = {s for s in annual_pools.get(yr, ()) if s not in ex_set}
        pool_sets[yr] = ps
        all_syms |= ps

    series_map: dict[str, Series] = {}
    for sym in sorted(all_syms):
        sd = load_series(sym)
        if sd is not None:
            series_map[sym] = sd

    b_i0 = bisect.bisect_left(bench.dates, start)
    b_i1 = bisect.bisect_right(bench.dates, end) - 1
    if b_i0 < 252 or b_i1 <= b_i0:
        return [], [], dict(max_open=(0, None), open_avg=0.0, blocked_regime=0, blocked_cap=0, blocked_sector=0)

    day_sigs = _get_day_signals(bench, set(series_map.keys()), cfg.dd_lo, cfg.dd_hi)

    lots: list[Lot] = []
    open_by_sym: dict[str, list[Lot]] = defaultdict(list)
    last_buy_day: dict[str, int] = {}
    bought_ever: set[str] = set()
    pending_buys: list[tuple[str, dt.date]] = []

    daily: list[tuple[dt.date, float, float, float]] = []
    open_counts: list[int] = []
    max_open_rec = (0, None)
    blocked_regime = blocked_cap = blocked_sector = 0

    for day_n, bi in enumerate(range(b_i0, b_i1 + 1)):
        today = bench.dates[bi]
        b_open, b_close, b_prev = bench.opens[bi], bench.closes[bi], bench.closes[bi - 1]
        b_day_ret = b_close / b_prev - 1.0
        idx_ret, idx_sma = bench.ret252[bi], bench.sma200[bi]

        # 1. Execute queued sells & buys at today's open
        for sym, sym_lots in list(open_by_sym.items()):
            sd = series_map[sym]
            si = sd.date_idx.get(today)
            if si is None or sd.opens[si] <= 0:
                continue
            for lot in sym_lots:
                if not lot.exited and lot.pending_reason is not None:
                    lot.exited = True
                    lot.exit_date = today
                    lot.exit_px = sd.opens[si]
                    lot.b_exit_px = b_open
                    lot.reason = lot.pending_reason
                    lot.pending_reason = None

        for sym, sig_date in pending_buys:
            sd = series_map[sym]
            si = sd.date_idx.get(today)
            if si is None or sd.opens[si] <= 0:
                continue
            ov = any(not l.exited for l in open_by_sym[sym])
            lot = Lot(
                symbol=sym,
                sector=sd.sector,
                industry=sd.industry,
                sig_date=sig_date,
                buy_date=today,
                buy_px=sd.opens[si],
                shares=PER_TRADE * BUY_FACTOR / sd.opens[si],
                b_buy_px=b_open,
                b_shares=PER_TRADE * BUY_FACTOR / b_open,
                buy_day_n=day_n,
                peak=sd.opens[si],
                overlapping=ov,
                last_px=sd.opens[si],
            )
            lots.append(lot)
            open_by_sym[sym].append(lot)
            last_buy_day[sym] = day_n
            bought_ever.add(sym)
        pending_buys = []

        # 2. Mark open lots, record daily book, evaluate sell signals on today's close
        pnl = base = b_pnl = b_base = 0.0
        n_open = 0
        cur_pool = pool_sets.get(today.year, set())
        is_last_day = (bi == b_i1)

        empty_syms = []
        for sym, sym_lots in open_by_sym.items():
            sd = series_map[sym]
            si = sd.date_idx.get(today)
            g = sd.ret252[si] if si is not None else None
            rs = (g - idx_ret) if (g is not None and idx_ret is not None) else None
            c_px = sd.closes[si] if si is not None else None
            sv200 = sd.sma200[si] if si is not None else None

            still_tracked = []
            for lot in sym_lots:
                exited_today = lot.exited and lot.exit_date == today
                if lot.exited and not exited_today:
                    continue
                b_mark_prev = lot.b_buy_px if lot.buy_date == today else b_prev
                if exited_today:
                    px, bpx = lot.exit_px, lot.b_exit_px
                elif c_px is not None and c_px > 0:
                    px, bpx = c_px, b_close
                else:
                    px, bpx = lot.last_px, b_close
                base += lot.shares * lot.last_px
                pnl += lot.shares * (px - lot.last_px)
                b_base += lot.b_shares * b_mark_prev
                b_pnl += lot.b_shares * (bpx - b_mark_prev)
                if exited_today:
                    continue

                still_tracked.append(lot)
                n_open += 1
                if c_px is not None and c_px > 0:
                    lot.last_px = c_px
                    lot.peak = max(lot.peak, c_px)

                if is_last_day or c_px is None:
                    continue

                held_days = day_n - lot.buy_day_n
                reason = None
                if cfg.stop_pct is not None and c_px <= lot.buy_px * (1.0 - cfg.stop_pct):
                    reason = 'STOP'
                if reason is None and cfg.stop_rel is not None:
                    if (c_px / lot.buy_px - 1.0) - (b_close / lot.b_buy_px - 1.0) <= -cfg.stop_rel:
                        reason = 'STOP'

                if reason is None and cfg.winner_exit != 'hold':
                    we = cfg.winner_exit
                    left_idx = (today.year > lot.buy_date.year and sym not in cur_pool)
                    below_sma = (sv200 is not None and c_px < sv200 * (1.0 - cfg.sma_buf))
                    rs_hit = (rs is not None and rs < cfg.sell_rs)
                    if we == 'rs':
                        if rs_hit:
                            reason = 'RS'
                    elif we == 'leave':
                        if left_idx:
                            reason = 'LEAVE'
                    elif we == 'sma200_after':
                        if held_days >= cfg.min_hold_days and below_sma:
                            reason = 'SMA200'
                    elif we == 'leave_or_sma200_after':
                        if left_idx:
                            reason = 'LEAVE'
                        elif held_days >= cfg.min_hold_days and below_sma:
                            reason = 'SMA200'
                    elif we == 'rs_after':
                        if held_days >= cfg.min_hold_days and rs_hit:
                            reason = 'RS'
                    else:
                        raise ValueError(f'Unknown winner_exit: {we}')

                if reason is not None:
                    lot.pending_reason = reason

            if still_tracked:
                open_by_sym[sym] = still_tracked
            else:
                empty_syms.append(sym)
        for sym in empty_syms:
            del open_by_sym[sym]

        if base > 0:
            daily.append((today, pnl / base, b_pnl / b_base if b_base > 0 else 0.0, b_day_ret))
        open_counts.append(n_open)
        if n_open > max_open_rec[0]:
            max_open_rec = (n_open, today)

        if is_last_day or idx_ret is None:
            continue

        # 3. Evaluate buy signals on today's close (using pre-indexed candidate signals)
        raw_today = day_sigs.get(bi)
        if not raw_today:
            continue
        regime_ok = (not cfg.qqq_sma200) or (idx_sma is not None and b_close >= idx_sma)

        candidates = []
        for sym, g, rs, dv, sec, ind in raw_today:
            if sym not in cur_pool or g < cfg.th or rs < cfg.th:
                continue
            last = last_buy_day.get(sym)
            if last is not None and (day_n - last) < cfg.repeat_days:
                continue
            if cfg.rebuy == 'after_sell' and any(not l.exited and l.pending_reason is None for l in open_by_sym.get(sym, ())):
                continue
            if cfg.rebuy == 'never' and sym in bought_ever:
                continue
            if not regime_ok:
                blocked_regime += 1
                continue
            candidates.append((sym, rs, dv, sec, ind))

        if not candidates:
            continue

        if cfg.rank_by == 'rs':
            candidates.sort(key=lambda x: (-x[1], x[0]))
        elif cfg.rank_by == 'dv50':
            candidates.sort(key=lambda x: (-x[2], x[0]))
        else:
            candidates.sort(key=lambda x: x[0])

        active_lots = [l for ls in open_by_sym.values() for l in ls if not l.exited and l.pending_reason is None]
        cur_open = len(active_lots)
        sec_cnt = Counter(l.sector for l in active_lots)
        ind_cnt = Counter(l.industry for l in active_lots)

        for sym, rs, dv, sec, ind in candidates:
            if cfg.max_sector is not None and sec_cnt[sec] >= cfg.max_sector:
                blocked_sector += 1
                continue
            if cfg.max_industry is not None and ind_cnt[ind] >= cfg.max_industry:
                blocked_sector += 1
                continue
            if cfg.max_open is not None and cur_open >= cfg.max_open:
                if cfg.replace_rs is not None:
                    scored = []
                    for l in active_lots:
                        lsd = series_map[l.symbol]
                        lsi = lsd.date_idx.get(today)
                        lg = lsd.ret252[lsi] if lsi is not None else None
                        lrs = (lg - idx_ret) if lg is not None else 0.0
                        scored.append((lrs, l))
                    scored.sort(key=lambda x: x[0])
                    if scored and scored[0][0] < cfg.replace_rs:
                        victim = scored[0][1]
                        victim.pending_reason = 'REPL'
                        active_lots.remove(victim)
                        cur_open -= 1
                        sec_cnt[victim.sector] -= 1
                        ind_cnt[victim.industry] -= 1
                    else:
                        blocked_cap += 1
                        continue
                else:
                    blocked_cap += 1
                    continue
            pending_buys.append((sym, today))
            cur_open += 1
            sec_cnt[sec] += 1
            ind_cnt[ind] += 1

    end_d, b_end_px = bench.dates[b_i1], bench.closes[b_i1]
    for lot in lots:
        if not lot.exited:
            lot.exit_date = end_d
            lot.exit_px = lot.last_px
            lot.b_exit_px = b_end_px
            lot.reason = 'OPEN'

    meta = dict(
        max_open=max_open_rec,
        open_avg=statistics.mean(open_counts) if open_counts else 0.0,
        blocked_regime=blocked_regime,
        blocked_cap=blocked_cap,
        blocked_sector=blocked_sector,
    )
    return lots, daily, meta


# ---------- evaluation ----------

def bench_open_on_or_after(bench: Series, d: dt.date) -> float:
    i = bench.date_idx.get(d)
    if i is None:
        i = min(bisect.bisect_left(bench.dates, d), len(bench.dates) - 1)
    return bench.opens[i]


def bench_close_on_or_before(bench: Series, d: dt.date) -> tuple[dt.date, float]:
    i = bench.date_idx.get(d)
    if i is None:
        i = max(0, bisect.bisect_right(bench.dates, d) - 1)
    return bench.dates[i], bench.closes[i]


def eval_taxes(lots: list[Lot], bench: Series, end: dt.date) -> dict:
    """All three 20% tax models: A (no-offset), B (4y Spanish loss CF), C (full cross-portfolio offset)."""
    b_end_date, b_end_px = bench_close_on_or_before(bench, end)
    buy_flows = [(l.buy_date, -PER_TRADE) for l in lots]

    v_b = v_bliq = 0.0
    for l in lots:
        bval = l.b_shares * b_end_px
        v_b += bval
        sold = bval * SELL_FACTOR
        v_bliq += sold - max(0.0, sold - PER_TRADE) * TAX_RATE

    v_pre = v_a_hold = v_a_liq = v_c_hold = v_c_liq = 0.0
    tax_a_paid = tax_c_net = 0.0
    for l in lots:
        p = l.proceeds()
        if l.exited:
            ex_open = bench_open_on_or_after(bench, l.exit_date)
            v_pre += (p * BUY_FACTOR / ex_open) * b_end_px
            ta = max(0.0, p - PER_TRADE) * TAX_RATE
            tax_a_paid += ta
            net_a = p - ta
            rot_a = (net_a * BUY_FACTOR / ex_open) * b_end_px
            v_a_hold += rot_a
            s_a = rot_a * SELL_FACTOR
            v_a_liq += s_a - max(0.0, s_a - net_a) * TAX_RATE

            tc = (p - PER_TRADE) * TAX_RATE
            tax_c_net += tc
            net_c = p - tc
            rot_c = (net_c * BUY_FACTOR / ex_open) * b_end_px
            v_c_hold += rot_c
            s_c = rot_c * SELL_FACTOR
            v_c_liq += s_c - (s_c - net_c) * TAX_RATE
        else:
            v_pre += p
            v_a_hold += p
            v_c_hold += p
            s_open = p * SELL_FACTOR
            v_a_liq += s_open - max(0.0, s_open - PER_TRADE) * TAX_RATE
            v_c_liq += s_open - (s_open - PER_TRADE) * TAX_RATE

    # Model B: calendar-year 20% with 4-year Spanish FIFO loss carryforward
    sold_by_yr: dict[int, list[Lot]] = defaultdict(list)
    for l in lots:
        if l.exited:
            sold_by_yr[l.exit_date.year].append(l)

    years = sorted(sold_by_yr.keys())
    rot_shares = rot_cost_basis = 0.0
    carry: list[list[float]] = []
    tax_b_paid = total_realized_losses = losses_used = losses_expired = 0.0
    extra_tax_flows: list[tuple[dt.date, float]] = []

    all_years = list(range(min(years), b_end_date.year + 1)) if years else []
    for yr in all_years:
        new_carry = []
        for ly, rem in carry:
            if yr - ly > LOSS_CARRY_YEARS:
                losses_expired += rem
            else:
                new_carry.append([ly, rem])
        carry = new_carry

        yr_net = yr_gross_gains = yr_gross_losses = 0.0
        for l in sold_by_yr.get(yr, ()):
            p = l.proceeds()
            ex_open = bench_open_on_or_after(bench, l.exit_date)
            rot_shares += p * BUY_FACTOR / ex_open
            rot_cost_basis += p
            g = p - PER_TRADE
            yr_net += g
            if g >= 0:
                yr_gross_gains += g
            else:
                yr_gross_losses += -g
                total_realized_losses += -g

        losses_used += min(yr_gross_gains, yr_gross_losses)
        if yr_net < 0:
            carry.append([yr, -yr_net])
        elif yr_net > 0:
            taxable = yr_net
            for item in carry:
                if taxable <= 0:
                    break
                use = min(item[1], taxable)
                item[1] -= use
                taxable -= use
                losses_used += use
            carry = [c for c in carry if c[1] > 1e-9]
            if taxable > 0:
                tax_due = taxable * TAX_RATE
                tax_b_paid += tax_due
                settle_target = min(dt.date(yr, 12, 31), b_end_date)
                settle_d, settle_px = bench_close_on_or_before(bench, settle_target)
                rot_val = rot_shares * settle_px
                if rot_val >= tax_due and rot_shares > 0:
                    frac = tax_due / rot_val
                    rot_shares *= (1.0 - frac)
                    rot_cost_basis *= (1.0 - frac)
                else:
                    extra_tax_flows.append((settle_d, -tax_due))

    open_val = sum(l.proceeds() for l in lots if not l.exited)
    open_sold = sum(l.proceeds() * SELL_FACTOR for l in lots if not l.exited)
    open_cost = sum(PER_TRADE for l in lots if not l.exited)
    rot_end_val = rot_shares * b_end_px
    rot_end_sold = rot_end_val * SELL_FACTOR

    v_b_hold = open_val + rot_end_val
    rem_carry = sum(rem for ly, rem in carry if b_end_date.year - ly <= LOSS_CARRY_YEARS)
    final_gain = (open_sold - open_cost) + (rot_end_sold - rot_cost_basis)
    final_tax = max(0.0, final_gain - rem_carry) * TAX_RATE
    v_b_liq = open_sold + rot_end_sold - final_tax

    def irr_of(end_v, extra=()):
        return xirr(buy_flows + list(extra) + [(b_end_date, end_v)])

    return dict(
        pre=irr_of(v_pre),
        b_hold=irr_of(v_b),
        b_liq=irr_of(v_bliq),
        a_hold=irr_of(v_a_hold),
        a_liq=irr_of(v_a_liq),
        b_cf_hold=irr_of(v_b_hold, extra_tax_flows),
        b_cf_liq=irr_of(v_b_liq, extra_tax_flows),
        c_hold=irr_of(v_c_hold),
        c_liq=irr_of(v_c_liq),
        end_b_liq=v_b_liq,
        end_bench_liq=v_bliq,
        tax_a_paid=tax_a_paid,
        tax_b_paid=tax_b_paid,
        realized_losses=total_realized_losses,
        losses_used=losses_used,
        losses_expired=losses_expired,
    )


def eval_risk(daily: list[tuple[dt.date, float, float, float]]) -> dict | None:
    if len(daily) < 60:
        return None
    rs = [x[1] for x in daily]
    rb = [x[2] for x in daily]
    rq = [x[3] for x in daily]
    n = len(rs)
    mq, ms = statistics.mean(rq), statistics.mean(rs)
    var_q = statistics.pvariance(rq)
    cov = sum((a - ms) * (q - mq) for a, q in zip(rs, rq)) / n
    beta = cov / var_q if var_q > 0 else float('nan')
    var_s = statistics.pvariance(rs)
    r2 = (cov * cov) / (var_s * var_q) if var_s > 0 and var_q > 0 else float('nan')

    def mdd(rets):
        v = pk = 1.0
        w = 0.0
        for r in rets:
            v *= 1.0 + r
            pk = max(pk, v)
            w = min(w, v / pk - 1.0)
        return w

    years = defaultdict(lambda: [1.0, 1.0])
    for d, a, b, _ in daily:
        years[d.year][0] *= 1.0 + a
        years[d.year][1] *= 1.0 + b
    yr_rets = {y: (v[0] - 1.0, v[1] - 1.0) for y, v in years.items()}
    worst = sorted((v[0], y, v[1]) for y, v in yr_rets.items())[:3]
    return dict(
        beta=beta,
        alpha=(ms - beta * mq) * 252,
        r2=r2,
        vol=statistics.pstdev(rs) * math.sqrt(252),
        b_vol=statistics.pstdev(rb) * math.sqrt(252),
        mdd=mdd(rs),
        b_mdd=mdd(rb),
        worst=worst,
        y2022=yr_rets.get(2022, (None, None)),
    )


def evaluate(annual_pools, bench, start, end, cfg: Config) -> dict:
    lots, daily, meta = simulate(annual_pools, bench, start, end, cfg)
    if not lots:
        return dict(cfg=cfg, n=0)
    s_xirr = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.proceeds()) for l in lots])
    b_xirr = xirr([(l.buy_date, -PER_TRADE) for l in lots] + [(l.exit_date, l.b_proceeds()) for l in lots])
    avg_hold = statistics.mean((l.exit_date - l.buy_date).days / 365.25 for l in lots)
    reasons = Counter(l.reason for l in lots)
    tx = eval_taxes(lots, bench, end)
    rk = eval_risk(daily)

    ex_nv = [l for l in lots if l.symbol != 'NVDA']
    nx = eval_taxes(ex_nv, bench, end) if ex_nv else None
    return dict(
        cfg=cfg, n=len(lots), lots=lots, reasons=reasons, avg_hold=avg_hold,
        s_xirr=s_xirr, b_xirr=b_xirr, tx=tx, rk=rk, meta=meta,
        ex_nv_liq=(nx['b_cf_liq'] - nx['b_liq']) if (nx and nx['b_cf_liq'] and nx['b_liq']) else None,
    )


SUMMARY_HEAD = [
    'Variant', 'Buys (Stop/Other)', 'Hold', 'Held XIRR (edge)',
    '4yCF unsold (edge)', '4yCF sold (edge)', 'ex-NVDA sold', 'End $ vs bench',
    'Beta / Alpha', 'Max DD', '2022', 'Open avg/max',
]


def summary_row(ev: dict) -> list[str]:
    if ev['n'] == 0:
        return [ev['cfg'].name, '0'] + ['–'] * 10
    tx, rk, m = ev['tx'], ev['rk'], ev['meta']
    stops = ev['reasons'].get('STOP', 0)
    other = ev['n'] - ev['reasons'].get('OPEN', 0) - stops
    y22 = rk['y2022'][0] if rk else None
    return [
        ev['cfg'].name,
        f"{ev['n']} ({stops}S/{other}W)",
        f"{ev['avg_hold']:.1f}y",
        f"{pct(ev['s_xirr'])} ({pts(ev['s_xirr'], ev['b_xirr'])})",
        f"{pct(tx['b_cf_hold'])} ({pts(tx['b_cf_hold'], tx['b_hold'])})",
        f"{pct(tx['b_cf_liq'])} ({pts(tx['b_cf_liq'], tx['b_liq'])})",
        f"{ev['ex_nv_liq'] * 100:+.1f}" if ev['ex_nv_liq'] is not None else '–',
        f"${tx['end_b_liq']:,.0f} vs ${tx['end_bench_liq']:,.0f}",
        f"{rk['beta']:.2f} / {rk['alpha'] * 100:+.1f}%" if rk else '–',
        pct(rk['mdd']) if rk else '–',
        pct(y22),
        f"{m['open_avg']:.1f} / {m['max_open'][0]}",
    ]


def main() -> None:
    nq, nq_xf, non_nq, all_sp = load_pools()
    qqq = load_series('QQQ')
    spy = load_series('SPY')
    assert qqq is not None and spy is not None
    end = min(qqq.dates[-1], spy.dates[-1])

    out: list[str] = [
        '# Leaders v2: asymmetric tax-aware exits and market-regime throttles',
        '',
        f'Generated by `research/leaders/leaders_v2.py` on the committed offline Yahoo dataset through **{end.isoformat()}** '
        '(point-in-time Jan 1 S&P 500 pools, `research/leaders/exchanges.csv`, $200/buy, 0.1% fee + 0.1% spread each way). '
        'Primary proxy: Nasdaq-listed S&P 500 vs `QQQ` (`2007–2026` and `2010–2026`), plus Nasdaq ex-Financials (closer to `QQQ ∩ SPY`) '
        'and out-of-sample non-Nasdaq S&P 500 vs `SPY`.',
        '',
        '## Verdict',
        '',
        '1. **Hard entry stops (−15% / −20%) fail.** Leaders enters volatile (~36% vol) momentum stocks already 15–25% off their 52-week high. '
        'A further −15% to −20% dip fires on **56–63% of all entries**, stopping out **10 of the top 15 eventual multi-baggers** '
        '(`MU`, `AMZN`, `AAPL`, `AMD`, `NFLX`, `STX`, `WDC`, `BKNG`). Spanish 4-year tax-loss carryforwards recover only **+0.1 to +0.2 pts/yr** '
        '(and most stop losses expire unused when winners are held long-term), while whipsaws destroy **−2.5 to −3.5 pts/yr** of compounding. '
        'Even relative-to-QQQ entry stops (−20% to −30%) trail holding without a stop on 2010–2026.',
        '2. **Market-regime pause (`QQQ >= SMA 200`) alone does not cut 2022 drawdown** (it worsens 2022 from −41.8% to −46.8% on v1, and −50.4% to −51.5% on `RS < −50%`). '
        'The 2021–22 blowup came from 12 entries made in 2021 *while `QQQ > SMA 200`*; pausing buys in 2022 blocked 3 Energy entries (`BKR`, `APA`, `FANG`) '
        'that buffered the tech crash. Hard open-lot caps without replacement create severe start-date path dependence.',
        '3. **`2y min + Close < SMA 200` cuts 2022 drawdown to −19.5% to −27.1% (beating `QQQ` −32.9%)**, but turns 20-year after-tax edge negative (−0.1 to −0.5 pts/yr) '
        'by ejecting winners on routine post-Year-2 corrections.',
        '4. **What genuinely fixes the tax drag is slow index-membership holding (no entry stop):** `Leaves S&P 500` lifts 2007–2026 after-tax edge from **+0.3 to +3.2 pts/yr** '
        '(**+$39k** over `QQQ`, **+2.5 ex-NVDA**; **+2.2 to +3.1 pts/yr** in 2010–2026; positive in all 9 start years 2007–2017 and across `+50%` to `+80%` thresholds) '
        'and lowers beta from **1.34 to 1.19**. The catch: open lots grow to avg 28 / peak 74 (19 / 43 at 1 lot/stock), and 2022 is still −40% to −43%.',
        '5. **Compact candidate for QuantConnect verification (`research/leaders/qc_leaders_v2.py`):** `Leaves index + QQQ >= SMA 200 + max 10 (or 12) lots with weakest-RS (< 0) replacement`. '
        'Here `QQQ >= SMA 200` plays a critical protective role: it stops bear-market signals (like `ENPH` at the Oct 2022 bottom) from evicting secular winners (`NVDA`). '
        'It delivers **+3.5 pts/yr** after tax on 2007–2026 (**+2.4 ex-NVDA**), **+1.9 to +2.5 pts/yr** on 2010–2026, positive in all 9 start years and all 4 thresholds, '
        'with **≤10 open lots** and 2022 trimmed to **−31% to −36%**. Because local Yahoo lacks delisted stocks and Nasdaq-100 removals, `qc_leaders_v2.py` must verify both `Leaves QQQ ∩ SPY` '
        'and the capped-replacement candidate on official `QQQ ∩ SPY` before changing Leaders\' research-only status.',
        '',
    ]

    # ---------- 1. Asymmetric exits (2007-26 and 2010-26) ----------
    exit_cfgs = [
        Config('v1 baseline: RS < -25%', winner_exit='rs', sell_rs=-0.25),
        Config('Slow only: RS < -50%', winner_exit='rs', sell_rs=-0.50),
        Config('Slow only: Leaves S&P 500', winner_exit='leave'),
        Config('Slow only: Leave + 1/stock', winner_exit='leave', rebuy='after_sell'),
        Config('Slow only: 2y + < SMA 200', winner_exit='sma200_after', min_hold_days=504),
        Config('Slow only: Hold forever', winner_exit='hold'),
        Config('Stop -15% + RS < -50%', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -20% + RS < -50%', stop_pct=0.20, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -25% + RS < -50%', stop_pct=0.25, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -15% + Leaves S&P 500', stop_pct=0.15, winner_exit='leave'),
        Config('Stop -20% + Leaves S&P 500', stop_pct=0.20, winner_exit='leave'),
        Config('Stop -20% + Leave OR 2y+<SMA200', stop_pct=0.20, winner_exit='leave_or_sma200_after', min_hold_days=504),
        Config('Stop -15% + Hold winners', stop_pct=0.15, winner_exit='hold'),
        Config('Stop -20% + Hold winners', stop_pct=0.20, winner_exit='hold'),
        Config('RelStop -25% + RS < -50%', stop_rel=0.25, winner_exit='rs', sell_rs=-0.50),
        Config('RelStop -25% + Leaves S&P 500', stop_rel=0.25, winner_exit='leave'),
    ]
    out += ['## 1. Asymmetric exits (no regime throttle or lot cap)', '']
    out += ['### Nasdaq S&P 500 vs QQQ (2007–2026)', '',
            md_table(SUMMARY_HEAD, [summary_row(evaluate(nq, qqq, START_20Y, end, c)) for c in exit_cfgs]), '']
    out += ['### Nasdaq S&P 500 vs QQQ (2010–2026, matching QuantConnect window)', '',
            md_table(SUMMARY_HEAD, [summary_row(evaluate(nq, qqq, START_QC, end, c)) for c in exit_cfgs]), '']

    # ---------- 2. Market-regime throttle, caps & replacement ----------
    cap_cfgs = [
        Config('v1 baseline (no throttle)', winner_exit='rs', sell_rs=-0.25),
        Config('v1 + QQQ >= SMA 200', winner_exit='rs', sell_rs=-0.25, qqq_sma200=True),
        Config('v1 + QQQ>=200 + max 8 + sec<=4', winner_exit='rs', sell_rs=-0.25, qqq_sma200=True, max_open=8, max_sector=4),
        Config('RS < -50% + QQQ >= SMA 200', winner_exit='rs', sell_rs=-0.50, qqq_sma200=True),
        Config('RS < -50% + QQQ>=200 + max 10 (block)', winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-15% + RS<-50% + QQQ>=200 + max 10', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-20% + RS<-50% + QQQ>=200 + max 10', stop_pct=0.20, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-20% + RS<-50% + QQQ>=200 + max 10 + sec<=4', stop_pct=0.20, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10, max_sector=4),
        Config('S-20% + Leave/2ySMA200 + QQQ>=200 + max 10', stop_pct=0.20, winner_exit='leave_or_sma200_after', min_hold_days=504, qqq_sma200=True, max_open=10),
        Config('S-15% + HoldWin + QQQ>=200 + max 12', stop_pct=0.15, winner_exit='hold', qqq_sma200=True, max_open=12),
        Config('Leave + QQQ>=200 + max 12 (block)', winner_exit='leave', qqq_sma200=True, max_open=12),
        Config('Leave + max 10 (repl<0, no QQQ gate)', winner_exit='leave', qqq_sma200=False, max_open=10, replace_rs=0.0),
        Config('Leave + QQQ>=200 + max 10 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=10, replace_rs=0.0),
        Config('Leave + QQQ>=200 + max 12 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=12, replace_rs=0.0),
        Config('RS<-50% + QQQ>=200 + max 10 (repl<0)', winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10, replace_rs=0.0),
    ]
    out += ['## 2. Market-regime throttle, caps and weakest-lot replacement', '']
    out += ['### Nasdaq S&P 500 vs QQQ (2007–2026)', '',
            md_table(SUMMARY_HEAD, [summary_row(evaluate(nq, qqq, START_20Y, end, c)) for c in cap_cfgs]), '']
    out += ['### Nasdaq S&P 500 vs QQQ (2010–2026)', '',
            md_table(SUMMARY_HEAD, [summary_row(evaluate(nq, qqq, START_QC, end, c)) for c in cap_cfgs]), '']
    out += ['### Nasdaq ex-Financials vs QQQ (2010–2026, closer local proxy to `QQQ ∩ SPY`)', '',
            md_table(SUMMARY_HEAD, [summary_row(evaluate(nq_xf, qqq, START_QC, end, c)) for c in cap_cfgs]), '']

    # ---------- 3. Tax decomposition ----------
    tax_cfgs = [
        Config('v1 baseline: RS < -25%', winner_exit='rs', sell_rs=-0.25),
        Config('Slow only: RS < -50%', winner_exit='rs', sell_rs=-0.50),
        Config('Stop -15% + RS < -50%', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -20% + RS < -50%', stop_pct=0.20, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -15% + Hold winners', stop_pct=0.15, winner_exit='hold'),
        Config('Slow only: Leaves S&P 500', winner_exit='leave'),
        Config('Leave + QQQ>=200 + max 10 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=10, replace_rs=0.0),
        Config('Slow only: Hold forever', winner_exit='hold'),
    ]
    tax_rows = []
    for c in tax_cfgs:
        ev = evaluate(nq, qqq, START_20Y, end, c)
        t = ev['tx']
        tax_rows.append([
            c.name,
            pts(ev['s_xirr'], ev['b_xirr']),
            pts(t['pre'], t['b_hold']),
            f"{pts(t['a_hold'], t['b_hold'])} / {pts(t['a_liq'], t['b_liq'])}",
            f"{pts(t['b_cf_hold'], t['b_hold'])} / {pts(t['b_cf_liq'], t['b_liq'])}",
            f"{pts(t['c_hold'], t['b_hold'])} / {pts(t['c_liq'], t['b_liq'])}",
            f"${t['realized_losses']:,.0f} (${t['losses_used']:,.0f} / ${t['losses_expired']:,.0f})",
            f"${t['tax_a_paid']:,.0f} -> ${t['tax_b_paid']:,.0f}",
        ])
    out += [
        '## 3. Tax decomposition: capital dilution vs deferral vs loss offsets (2007–2026)',
        '',
        'Shows how much edge disappears *before tax* when sale proceeds rotate into `QQQ` (`Pre-tax rotate`), '
        'then compares 20% flat with no loss offset (`A: No-off`), Spanish 4-year FIFO loss carryforward (`B: 4y CF`), '
        'and immediate 20% credit against gains elsewhere in the portfolio (`C: Full offset`). Format: `unsold / both sold`.',
        '',
        md_table(['Variant', 'Held edge', 'Pre-tax rotate', 'A: No-off (U/S)', 'B: 4y CF (U/S)', 'C: Full offset (U/S)',
                  'Losses (used / expired)', 'Interim tax (A -> B)'], tax_rows),
        '',
    ]

    # ---------- 4. Why raw entry stops fail (top 15 winners) ----------
    ev_h = evaluate(nq, qqq, START_20Y, end, Config('Hold', winner_exit='hold'))
    ev_s15 = evaluate(nq, qqq, START_20Y, end, Config('S15', stop_pct=0.15, winner_exit='hold'))
    ev_s20 = evaluate(nq, qqq, START_20Y, end, Config('S20', stop_pct=0.20, winner_exit='hold'))
    s15m = {(l.symbol, l.buy_date): l for l in ev_s15['lots']}
    s20m = {(l.symbol, l.buy_date): l for l in ev_s20['lots']}
    top15 = sorted(ev_h['lots'], key=lambda l: l.proceeds() - PER_TRADE, reverse=True)[:15]
    whip_rows = []
    for l in top15:
        k = (l.symbol, l.buy_date)
        def fmt(m):
            x = m.get(k)
            return f"STOP {x.exit_date} ({(x.proceeds() / PER_TRADE - 1) * 100:+.0f}%)" if x and x.exited else 'Kept'
        whip_rows.append([l.symbol, l.buy_date.isoformat(), f"${l.proceeds():,.0f}", fmt(s15m), fmt(s20m)])
    out += [
        '## 4. Why hard entry stops fail: fate of the top 15 Hold-forever winners',
        '',
        'Ten of the top 15 eventual multi-baggers dipped 15–20% below entry during normal volatility or market corrections and were stopped out at a loss.',
        '',
        md_table(['Stock', 'Bought', 'Hold value ($200 in)', 'With -15% stop', 'With -20% stop'], whip_rows),
        '',
    ]

    # ---------- 5. Robustness: start years, 6y periods, thresholds, OOS ----------
    rob_cfgs = [
        Config('v1: RS < -25%', winner_exit='rs', sell_rs=-0.25),
        Config('S-15% + RS<-50% + QQQ>=200 + max 10', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-20% + Leave/2ySMA200 + QQQ>=200 + max 10', stop_pct=0.20, winner_exit='leave_or_sma200_after', min_hold_days=504, qqq_sma200=True, max_open=10),
        Config('RS < -50% (no stop)', winner_exit='rs', sell_rs=-0.50),
        Config('Leave (no stop)', winner_exit='leave'),
        Config('Leave + 1/stock', winner_exit='leave', rebuy='after_sell'),
        Config('Leave + QQQ>=200 + max 10 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=10, replace_rs=0.0),
        Config('Leave + QQQ>=200 + max 12 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=12, replace_rs=0.0),
    ]
    starts = [2007, 2008, 2009, 2010, 2011, 2012, 2013, 2015, 2017]
    sy_rows = []
    for c in rob_cfgs:
        vals = []
        for y in starts:
            ev = evaluate(nq, qqq, dt.date(y, 1, 1), end, c)
            t = ev['tx']
            vals.append((t['b_cf_liq'] - t['b_liq']) * 100 if (t['b_cf_liq'] and t['b_liq']) else None)
        med = statistics.median(v for v in vals if v is not None)
        mn = min(v for v in vals if v is not None)
        sy_rows.append([c.name] + [f'{v:+.1f}' if v is not None else '–' for v in vals] + [f'{med:+.1f}', f'{mn:+.1f}'])

    periods_6y = [
        ('05–10', dt.date(2005, 1, 1), dt.date(2010, 12, 31)),
        ('09–14', dt.date(2009, 1, 1), dt.date(2014, 12, 31)),
        ('13–18', dt.date(2013, 1, 1), dt.date(2018, 12, 31)),
        ('17–22', dt.date(2017, 1, 1), dt.date(2022, 12, 31)),
        ('21–26', dt.date(2021, 1, 1), end),
    ]
    p6_rows = []
    for c in rob_cfgs:
        vals = []
        for _, s, e in periods_6y:
            ev = evaluate(nq, qqq, s, e, c)
            t = ev.get('tx')
            vals.append((t['b_cf_liq'] - t['b_liq']) * 100 if (t and t['b_cf_liq'] and t['b_liq']) else None)
        avg = statistics.mean(v for v in vals if v is not None)
        pos = sum(1 for v in vals if v is not None and v > 0)
        p6_rows.append([c.name] + [f'{v:+.1f}' if v is not None else '–' for v in vals] + [f'{avg:+.1f}', f'{pos}/{len(vals)}'])

    th_rows = []
    for c in rob_cfgs:
        row = [c.name]
        for th in (0.50, 0.60, 0.70, 0.80):
            c2 = Config(**{**c.__dict__, 'th': th})
            ev = evaluate(nq_xf, qqq, START_QC, end, c2)
            t, rk = ev['tx'], ev['rk']
            e = (t['b_cf_liq'] - t['b_liq']) * 100
            y22 = rk['y2022'][0] * 100 if rk and rk['y2022'][0] is not None else 0.0
            row.append(f'{e:+.1f} ({y22:+.0f}%)')
        th_rows.append(row)

    oos_rows = [summary_row(evaluate(non_nq, spy, START_20Y, end, c)) for c in rob_cfgs]

    out += [
        '## 5. Robustness and out-of-sample checks',
        '',
        '### Start-year stability: after-tax 4yCF sold edge (pts/yr vs QQQ, Nasdaq S&P 500)',
        '',
        md_table(['Variant'] + [str(y) for y in starts] + ['Med', 'Min'], sy_rows),
        '',
        '### Five 6-year overlapping periods: after-tax 4yCF sold edge (pts/yr vs QQQ)',
        '',
        md_table(['Variant'] + [p[0] for p in periods_6y] + ['Avg', 'Ahead'], p6_rows),
        '',
        '### Buy threshold sensitivity: 4yCF sold edge (2022 return), Nasdaq ex-Fin 2010–2026',
        '',
        md_table(['Variant', 'RS +50%', 'RS +60%', 'RS +70%', 'RS +80%'], th_rows),
        '',
        '### Out of sample: Non-Nasdaq S&P 500 vs SPY (2007–2026)',
        '',
        'Every variant trails `SPY` after tax with negative alpha outside Nasdaq, confirming Leaders is strictly a `QQQ ∩ SPY` strategy.',
        '',
        md_table(SUMMARY_HEAD, oos_rows),
        '',
    ]

    # ---------- 6. Full S&P 500 vs SPY (ignoring QQQ) ----------
    sp_cfgs = [
        Config('v1 baseline: RS < -25%', winner_exit='rs', sell_rs=-0.25),
        Config('Slow only: RS < -50%', winner_exit='rs', sell_rs=-0.50),
        Config('Slow only: Leaves S&P 500', winner_exit='leave'),
        Config('Slow only: Leave + 1/stock', winner_exit='leave', rebuy='after_sell'),
        Config('Slow only: 2y + < SMA 200', winner_exit='sma200_after', min_hold_days=504),
        Config('Slow only: Hold forever', winner_exit='hold'),
        Config('Stop -15% + RS < -50%', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -20% + RS < -50%', stop_pct=0.20, winner_exit='rs', sell_rs=-0.50),
        Config('Stop -15% + Leaves S&P 500', stop_pct=0.15, winner_exit='leave'),
        Config('Stop -20% + Leave OR 2y+<SMA200', stop_pct=0.20, winner_exit='leave_or_sma200_after', min_hold_days=504),
        Config('RelStop -25% + Leaves S&P 500', stop_rel=0.25, winner_exit='leave'),
        Config('v1 + SPY >= SMA 200', winner_exit='rs', sell_rs=-0.25, qqq_sma200=True),
        Config('S-15% + RS<-50% + SPY>=200 + max 10', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-20% + RS<-50% + SPY>=200 + max 10', stop_pct=0.20, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-20% + Leave/2ySMA200 + SPY>=200 + max 10', stop_pct=0.20, winner_exit='leave_or_sma200_after', min_hold_days=504, qqq_sma200=True, max_open=10),
        Config('Leave + SPY>=200 + max 12 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=12, replace_rs=0.0),
        Config('Leave + SPY>=200 + max 12 + sec<=4 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=12, max_sector=4, replace_rs=0.0),
        Config('Leave + SPY>=200 + max 15 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=15, replace_rs=0.0),
    ]
    sp_rob_cfgs = [
        Config('v1: RS < -25%', winner_exit='rs', sell_rs=-0.25),
        Config('RS < -50% (no stop)', winner_exit='rs', sell_rs=-0.50),
        Config('S-15% + RS<-50% + SPY>=200 + max 10', stop_pct=0.15, winner_exit='rs', sell_rs=-0.50, qqq_sma200=True, max_open=10),
        Config('S-20% + Leave/2ySMA200 + SPY>=200 + max 10', stop_pct=0.20, winner_exit='leave_or_sma200_after', min_hold_days=504, qqq_sma200=True, max_open=10),
        Config('Leave S&P 500 (no stop)', winner_exit='leave'),
        Config('Leave + 1/stock', winner_exit='leave', rebuy='after_sell'),
        Config('Leave + SPY>=200 + max 12 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=12, replace_rs=0.0),
        Config('Leave + SPY>=200 + max 12 + sec<=4 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=12, max_sector=4, replace_rs=0.0),
        Config('Leave + SPY>=200 + max 15 (repl<0)', winner_exit='leave', qqq_sma200=True, max_open=15, replace_rs=0.0),
    ]
    sp_sy_rows = []
    for c in sp_rob_cfgs:
        vals = []
        for y in starts:
            ev = evaluate(all_sp, spy, dt.date(y, 1, 1), end, c)
            t = ev['tx']
            vals.append((t['b_cf_liq'] - t['b_liq']) * 100 if (t['b_cf_liq'] and t['b_liq']) else None)
        med = statistics.median(v for v in vals if v is not None)
        mn = min(v for v in vals if v is not None)
        sp_sy_rows.append([c.name] + [f'{v:+.1f}' if v is not None else '–' for v in vals] + [f'{med:+.1f}', f'{mn:+.1f}'])

    sp_p6_rows = []
    for c in sp_rob_cfgs:
        vals = []
        for _, s, e in periods_6y:
            ev = evaluate(all_sp, spy, s, e, c)
            t = ev.get('tx')
            vals.append((t['b_cf_liq'] - t['b_liq']) * 100 if (t and t['b_cf_liq'] and t['b_liq']) else None)
        avg = statistics.mean(v for v in vals if v is not None)
        pos = sum(1 for v in vals if v is not None and v > 0)
        sp_p6_rows.append([c.name] + [f'{v:+.1f}' if v is not None else '–' for v in vals] + [f'{avg:+.1f}', f'{pos}/{len(vals)}'])

    sp_th_rows = []
    for c in sp_rob_cfgs:
        row = [c.name]
        for th in (0.50, 0.60, 0.70, 0.80):
            c2 = Config(**{**c.__dict__, 'th': th})
            ev = evaluate(all_sp, spy, START_QC, end, c2)
            t, rk = ev['tx'], ev['rk']
            e = (t['b_cf_liq'] - t['b_liq']) * 100
            y22 = rk['y2022'][0] * 100 if rk and rk['y2022'][0] is not None else 0.0
            row.append(f'{e:+.1f} ({y22:+.0f}%)')
        sp_th_rows.append(row)

    out += [
        '## 6. Full S&P 500 vs SPY (ignoring QQQ)',
        '',
        'Uses the entire downloaded point-in-time S&P 500 pool (`294–486` stocks/yr) benchmarked against `SPY`, '
        'with `SPY >= SMA 200` as the regime gate and sale proceeds rotating into `SPY`. '
        'Hard entry stops and `2y + < SMA 200` still fail (−0.1 to −1.1 pts/yr after tax). '
        '`Leaves S&P 500` (+4.5 pts/yr in 2007–2026, +2.0 in 2010–2026; 5/5 6y periods) and '
        '`Leave + SPY>=200 + max 12 + sec<=4 (repl<0)` (+2.8 / +2.9 pts/yr; 2022 −24.0%) beat `SPY` after tax — '
        'but almost entirely by tilting into the Nasdaq-100 winners inside the S&P 500 (`MU`, `NVDA`, `AMZN`, `AVGO`, `NFLX`): '
        'on 2010–2026 both still trail simply holding `QQQ` on the same buy dates (+14.2% to +14.8% vs +16.4% to +16.6% `QQQ`, −1.5 to −2.4 pts/yr), '
        'because non-Nasdaq S&P 500 entries dilute the winners. 2007–08 also carries Yahoo survivorship bias (33% of 2007–08 members missing).',
        '',
        '### Full S&P 500 vs SPY (2007–2026)',
        '',
        md_table(SUMMARY_HEAD, [summary_row(evaluate(all_sp, spy, START_20Y, end, c)) for c in sp_cfgs]),
        '',
        '### Full S&P 500 vs SPY (2010–2026)',
        '',
        md_table(SUMMARY_HEAD, [summary_row(evaluate(all_sp, spy, START_QC, end, c)) for c in sp_cfgs]),
        '',
        '### Start-year stability: Full S&P 500 vs SPY (4yCF sold edge, pts/yr)',
        '',
        md_table(['Variant'] + [str(y) for y in starts] + ['Med', 'Min'], sp_sy_rows),
        '',
        '### Five 6-year overlapping periods: Full S&P 500 vs SPY (4yCF sold edge, pts/yr)',
        '',
        md_table(['Variant'] + [p[0] for p in periods_6y] + ['Avg', 'Ahead'], sp_p6_rows),
        '',
        '### Buy threshold sensitivity: Full S&P 500 vs SPY 2010–2026 (4yCF sold edge & 2022)',
        '',
        md_table(['Variant', 'RS +50%', 'RS +60%', 'RS +70%', 'RS +80%'], sp_th_rows),
        '',
    ]

    OUT_PATH.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'Wrote {OUT_PATH} ({len(out)} lines)')


if __name__ == '__main__':
    main()
