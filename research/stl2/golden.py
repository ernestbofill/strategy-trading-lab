"""STL2's golden figures for Trend: a Trend-only run with the app's rules and settings, written as fixtures for STL2's engine tests.

    python research/stl2/golden.py   # writes research/stl2/golden/ (prices, trades, summary)

`combined.py`'s Trend (its Account, trend_close and Market), with the app's settings in place of the study's (STL2 spec, draft 14):
  - the reserve is 6% of the book value (Trend's invested amounts at cost + cash), not a fixed 1,000;
  - a buy under $100 waits (the fund's minimum trade), not $10;
  - a partial downtrend sale is sized at cost (to the always-in part of the target), not on value;
  - no trading costs and no TER: the app records eToro's fills, so its engine sizes trades on prices alone;
  - 5,000 on the first trading day, 600 on the first trading day of each later month; cash earns 3% a year by calendar day, posted on
    the first trading day of each month; no tax; trades at the close; the DAX fund in USD (^GDAXI × EUR/USD).
From 2018-01-02 to 2024-12-31 on the committed Yahoo dataset (`research/yahoo-dataset/`): 2018's and 2022's downtrends, 2020's crash.
The fixtures hold each series' closes from 2016-11-01 (for the SMA 200), every trade, and the end figures.
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import combined as cb  # noqa: E402

D = cb.D
START, END, PRICES_FROM = D(2018, 1, 2), D(2024, 12, 31), D(2016, 11, 1)
RESERVE_PCT, MIN_TRADE = 6.0, 100.0
OUT = HERE / 'golden'

# The app's funds: no trading costs, no TER.
cb.SLEEVES = [(n, s, w, p, 0.0, 0.0) for n, s, w, p, _, _ in cb.SLEEVES]
cb.MIN_TREND = MIN_TRADE


class AppAccount(cb.Account):
    """combined.py's account with the app's reserve: a % of the book value (Trend's invested amounts + cash)."""

    def __init__(self, mk, a):
        super().__init__(mk, a)
        self.trades = []

    def reserve(self):
        return RESERVE_PCT / 100 * (self.trend_inv() + self.cash)

    def capital(self):
        return self.trend_inv() + self.cash - self.reserve()

    def buy_fund(self, n, amount, d, field='close'):
        px = self.mk.fund_px(n, d, field)
        self.trades.append((d, n, 'buy', amount, amount / px, px))
        super().buy_fund(n, amount, d, field)

    def sell_fund(self, n, share, d, field='close', why='trend'):
        if self.units[n] > 0 and share > 0:
            px = self.mk.fund_px(n, d, field)
            self.trades.append((d, n, 'sell', self.units[n] * share * px, self.units[n] * share, px))
        return super().sell_fund(n, share, d, field, why)

    def trend_close(self, d):
        # combined.py's, with the reserve as a % of the book value.
        cap = self.capital()
        for n in self.units:
            z = self.mk.zone(n, d)
            if z != 'down':
                self.down_sold[n] = False
            elif not self.down_sold[n]:
                self.down_sold[n] = True
                # Sold down to the always-in part at cost, as the weights are (D23); combined.py sizes it on value. The two
                # agree at trend shares of 0% and 100%, the only ones tested.
                floor = (1 - self.pct(n)) * self.weight(n) * max(cap, 0)
                inv = self.inv[n]
                if inv > floor and self.pct(n) > 0:
                    self.sell_fund(n, 1.0 if self.pct(n) >= 1 else (inv - floor) / inv, d)
        cap = self.capital()
        avail = self.cash - self.reserve()
        if avail <= 0:
            return
        wants = {}
        for n in self.units:
            target = self.weight(n) * cap
            z = self.mk.zone(n, d)
            goal = target if z == 'up' else (1 - self.pct(n)) * target
            if goal - self.inv[n] > 0:
                wants[n] = goal - self.inv[n]
        need = sum(wants.values())
        if not need:
            return
        f = min(1.0, avail / need)
        for n, w in wants.items():
            if w * f >= cb.MIN_TREND:
                self.buy_fund(n, w * f, d)


def main():
    mk = cb.Market(START, with_stocks=False)
    args = cb.argparse.Namespace(start=START, initial=5000.0, monthly=600.0, reserve=None, rate=3.0, trade=0.0, cap=100.0,
                                 short='skip', trend=True, comeback=False)
    acc = AppAccount(mk, args).run(END)
    end = acc.end
    OUT.mkdir(exist_ok=True)
    series = {'SPY': mk.funds['SPY'], '^GDAXI': mk.funds['DAX'], 'QQQ': mk.funds['QQQ'], 'EURUSD=X': mk.fx}
    with open(OUT / 'prices.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['symbol', 'day', 'close'])
        for sym, s in series.items():
            for day, close in zip(s.dates, s.close):
                if PRICES_FROM <= day <= END:
                    w.writerow([sym, day.isoformat(), f'{close:.6f}'])
    with open(OUT / 'trades.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['day', 'fund', 'side', 'amount', 'units', 'price'])
        for d, n, side, amount, units, px in acc.trades:
            w.writerow([d.isoformat(), n, side, f'{amount:.2f}', f'{units:.6f}', f'{px:.6f}'])
    value = acc.value(end)
    summary = dict(start=START.isoformat(), end=end.isoformat(), reserve_pct=RESERVE_PCT, min_trade=MIN_TRADE, rate_pct=3.0,
                   initial=5000.0, monthly=600.0, deposited=round(acc.st['deposited $'], 2), interest=round(acc.st['interest $'], 2),
                   cash=round(acc.cash, 2), value=round(value, 2), irr=round(cb.irr(acc.flows, value, end), 6),
                   trades=len(acc.trades), units={n: round(u, 6) for n, u in acc.units.items()},
                   invested={n: round(v, 2) for n, v in acc.inv.items()})
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
