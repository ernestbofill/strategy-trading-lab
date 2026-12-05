using System.Text.Json;
using StrategyTradingLab.Api.Data.Entities;
using StrategyTradingLab.Api.Engine;
using StrategyTradingLab.Api.Evaluation;

namespace StrategyTradingLab.Api.Backtest;

/// <summary>One stock or fund in a test: its Yahoo symbol, currency and daily prices (adjusted), oldest first, from the warm-up on.</summary>
public record TestAsset(string Symbol, string Currency, IReadOnlyList<PriceBar> Bars);

/// <summary>
/// The rules a test runs: new engine rules for a stock's history (they keep state, so one per run), the most trades a stock may take
/// (<c>StepPlan.MaxSteps</c>) and the amount per trade, or null for all in (<i>Index trend</i>).
/// </summary>
public record TestRules(Func<IReadOnlyList<PriceBar>, IBuyRules> Create, int MaxSteps, decimal? StepAmount)
{
    /// <summary>A template's rules with a strategy's (or the template's) params, as the daily check builds them.</summary>
    public static TestRules For(string templateKey, JsonDocument parameters, Budget budget) =>
        new(bars => TemplateRules.Create(templateKey, bars, parameters), budget.MaxSteps ?? 1, budget.Step);
}

/// <summary>A period's pool: the stocks the test uses in it (the period's draft, the strategy's list, one stock or the index fund).</summary>
public record PeriodPool(BacktestPeriod Period, IReadOnlyList<TestAsset> Stocks);

/// <summary>
/// One period's results: the strategy and the baselines (docs/backtest.md, *Baselines*): 1 the index fund, monthly; 2 the same days and
/// money spread over the pool (null for a pool of one, where it would be the strategy itself); 3 the pool, monthly. <c>Unpaid</c> counts
/// the buy signals the money couldn't pay (not counted by the rules, so a window still open signals again); <c>SatOut</c> the stocks without
/// enough history at the start.
/// </summary>
public record BacktestPeriodResult(BacktestPeriod Period, int Stocks, LineResult Strategy, LineResult Index, LineResult? SameDays,
    LineResult SameStocks, IReadOnlyList<BacktestTrade> Trades, int Unpaid, IReadOnlyList<string> SatOut);

/// <summary>
/// <i>All</i>, the periods combined (Ernest, 2026-11-23): per line the average of the periods' yearly rates, the worst year of any
/// period, the average budget at work and the trades added up. Not one continuous test.
/// </summary>
public record AllLine(double? Rate, YearReturn? Worst, double BudgetAtWork, int Trades)
{
    public static AllLine? Of(IReadOnlyList<LineResult?> periods)
    {
        if (periods.Count == 0 || periods.Any(p => p is null)) return null;
        var lines = periods.Select(p => p!).ToList();
        var rates = lines.Where(l => l.Rate is not null).Select(l => l.Rate!.Value).ToList();
        return new(rates.Count == 0 ? null : rates.Average(), lines.Select(l => l.Worst).OfType<YearReturn>().MinBy(w => w.Return),
            lines.Average(l => l.BudgetAtWork), lines.Sum(l => l.Trades));
    }
}

public record BacktestResult(IReadOnlyList<BacktestPeriodResult> Periods, AllLine Strategy, AllLine Index, AllLine? SameDays, AllLine SameStocks);

/// <summary>
/// STL's own backtest (docs/backtest.md): the app's engine run over each period's pool, with the test's money. Each period is a fresh
/// test: the rules read the warm-up, nothing is bought before the start, each signal at the close is traded at the stock's next open,
/// and holdings are valued at the period's last close, nothing sold. The strategy and every baseline get the same money (the budget,
/// at most the monthly limit of new money in a calendar month with unspent limit carried over in full), the same fee and spread and
/// the same formulas. Pure: prices in, results out.
/// </summary>
public static class BacktestSimulator
{
    /// <param name="index">The index fund (SPY): baseline 1, and its days are the period's trading days and months.</param>
    /// <param name="fx">Units of a stock's currency for one unit of the test's, each day.</param>
    /// <param name="seed">Orders the signals of a day when money is short (<see cref="DraftDraw.DefaultSeed"/>).</param>
    public static BacktestResult Run(TestRules rules, TestMoney money, IReadOnlyList<PeriodPool> periods, TestAsset index, FxRate fx,
        ulong seed = DraftDraw.DefaultSeed)
    {
        var results = periods.Select(p => RunPeriod(rules, money, p, index, fx, seed)).ToList();
        return new(results, AllLine.Of([.. results.Select(r => r.Strategy)])!, AllLine.Of([.. results.Select(r => r.Index)])!,
            AllLine.Of([.. results.Select(r => r.SameDays)]), AllLine.Of([.. results.Select(r => r.SameStocks)])!);
    }

    /// <summary>A signal and the day it trades: the next bar after its day, within the period; its stock's rules, to refuse it.</summary>
    sealed record Signal(TestAsset Stock, DateOnly Day, TradeSide Side, int? StepNo, PriceBar Fill, RulesRunner.Stepper Rules);

    static BacktestPeriodResult RunPeriod(TestRules rules, TestMoney money, PeriodPool pool, TestAsset index, FxRate fx, ulong seed)
    {
        var period = pool.Period;
        var days = index.Bars.Where(b => b.Date >= period.Start && b.Date <= period.End).Select(b => b.Date).ToList();
        var tradingDays = days.ToHashSet();

        // Each stock's rules over its own history, as a simulation started on the period's first day, stepped a day at a time with
        // the others: a buy signal the money can't pay is refused, so the rules don't count it and a window still open signals again
        // (docs/backtest.md, *A signal with no money*).
        var stocks = new List<TestAsset>();
        var satOut = new List<string>();
        var runs = new List<(TestAsset Stock, RulesRunner.Stepper Rules)>();
        foreach (var stock in pool.Stocks)
        {
            var bars = stock.Bars.Where(b => b.Date <= period.End).ToList();
            if (bars.Count == 0 || bars[0].Date > period.WarmUpStart.AddDays(BacktestPeriods.WarmUpSlackDays) || bars[^1].Date < period.Start)
            {
                satOut.Add(stock.Symbol);
                continue;
            }
            var cut = stock with { Bars = bars };
            stocks.Add(cut);
            runs.Add((cut, RulesRunner.Steps(rules.Create(bars), bars, new StepPlan(rules.MaxSteps), RulesRunner.StartIndex(bars, period.Start))));
        }

        var strategy = new BacktestLine(money, fx);
        var unpaid = 0;
        // The new money the limit allows by the end of a day's month: m × the limit by the end of month m, at most the budget.
        decimal Allowed(DateOnly day) => Signals.MonthlyLimit.Room(money.Budget, money.MonthlyLimit, period.Start, day);
        const decimal Cent = 0.01m;

        // Buys decided on their signal's day, made at the next open; sales the same. Proceeds wait until a buy takes them.
        var pending = new List<(Signal Signal, decimal Amount, decimal FromIdle)>();
        // New money decided but not traded yet (bought at the next open).
        decimal Reserved() => pending.Sum(p => p.Amount - p.FromIdle);
        var timeline = runs.SelectMany(r => r.Stock.Bars.Where(b => b.Date >= period.Start).Select(b => b.Date)).Concat(days).Distinct().Order().ToList();
        var topUpMonth = new Dictionary<string, (int Year, int Month)>();
        foreach (var today in timeline)
        {
            // 1) The trades of today's open: sales first, so their proceeds are known before today's close decides any buy.
            foreach (var (signal, amount, fromIdle) in pending.Where(p => p.Signal.Fill.Date == today).OrderBy(p => p.Signal.Side == TradeSide.Buy).ToList())
            {
                if (signal.Side == TradeSide.Sell) strategy.SellAll(signal.Stock.Symbol, signal.Fill, signal.Day);
                else strategy.Buy(signal.Stock, signal.Fill, amount, signal.StepNo, rules.StepAmount is null ? null : rules.MaxSteps, signal.Day, fromIdle);
            }
            pending.RemoveAll(p => p.Signal.Fill.Date == today);

            // 2) All in under a monthly limit (Index trend): a held fund takes each new month's limit at its first open of the month, so a
            // limit below the budget still puts the budget to work. Not while a sale is pending. A fund that doesn't trade on the
            // month's first day (another exchange's holiday) tops up at its next open in the month, as baselines 1 and 3 buy.
            if (rules.StepAmount is null && tradingDays.Contains(today))
                foreach (var stock in stocks.Where(s => strategy.Holds(s.Symbol) && !pending.Any(p => p.Signal.Stock.Symbol == s.Symbol && p.Signal.Side == TradeSide.Sell)))
                {
                    if (topUpMonth.GetValueOrDefault(stock.Symbol) == (today.Year, today.Month) || Bars.On(stock.Bars, today) is not { } bar) continue;
                    topUpMonth[stock.Symbol] = (today.Year, today.Month);
                    var room = Allowed(today) - strategy.NewMoney - Reserved();
                    if (room >= Cent) strategy.Buy(stock, bar, room);
                }

            // 3) Today's close: each stock's rules decide the day. A signal on a stock's last day in the period trades after it, so nothing
            // is bought (the rules still count it).
            var todays = new List<Signal>();
            foreach (var (stock, run) in runs)
            {
                if (run.Next >= stock.Bars.Count || stock.Bars[run.Next].Date != today) continue;
                var day = run.Step();
                if (run.Next >= stock.Bars.Count) continue;
                var fill = stock.Bars[run.Next];
                if (day.NewBuy) todays.Add(new(stock, today, TradeSide.Buy, day.StepNo, fill, run));
                if (day.NewSell) todays.Add(new(stock, today, TradeSide.Sell, null, fill, run));
            }

            // 4) Today's signals, paid in a seeded order (the same seed, the same result, no alphabetical bias).
            if (todays.Count == 0) continue;
            foreach (var signal in DraftDraw.Shuffle([.. todays.OrderBy(s => s.Stock.Symbol, StringComparer.Ordinal).ThenBy(s => s.Side)],
                seed, $"pay {today:yyyy-MM-dd}"))
            {
                if (signal.Side == TradeSide.Sell)
                {
                    pending.Add((signal, 0, 0));
                    continue;
                }
                var room = Allowed(today) - strategy.NewMoney - Reserved();
                if (rules.StepAmount is { } step)
                {
                    // A trade that doesn't fit is not made, and no part of it: the app makes no signal (DATA-MODEL: strategies).
                    // The rules don't count it either, so it is bought once the money is there while its window is open.
                    if (step > room + Cent / 2) { unpaid++; signal.Rules.Refuse(); continue; }
                    pending.Add((signal, step, 0));
                }
                else
                {
                    // All in: the room the limit leaves, plus any sale proceeds (reinvested outside the limit).
                    var idle = Math.Max(0, strategy.Idle - pending.Sum(p => p.FromIdle));
                    var amount = Math.Max(0, room) + idle;
                    if (amount < Cent) { unpaid++; signal.Rules.Refuse(); continue; }
                    pending.Add((signal, amount, idle));
                }
            }
        }

        var trades = strategy.Trades;
        var indexLine = Monthly(money, fx, period, days, [index with { Bars = [.. index.Bars.Where(b => b.Date <= period.End)] }]);
        var sameStocks = Monthly(money, fx, period, days, stocks);
        BacktestLine? sameDays = null;
        if (stocks.Count > 1)
        {
            // Baseline 2: each of the strategy's buys, the same amount on the same day, split over the pool's stocks that trade that day.
            sameDays = new BacktestLine(money, fx);
            foreach (var buy in trades.Where(t => t.Side == TradeSide.Buy))
            {
                var priced = stocks.Select(s => (Stock: s, Bar: Bars.On(s.Bars, buy.Date))).Where(x => x.Bar is not null).ToList();
                foreach (var (stock, bar) in priced) sameDays.Buy(stock, bar!, buy.Amount / priced.Count);
            }
        }
        return new(period, stocks.Count, strategy.Result(period, days), indexLine.Result(period, days), sameDays?.Result(period, days),
            sameStocks.Result(period, days), trades, unpaid, satOut);
    }

    /// <summary>
    /// Baselines 1 and 3: on the first trading day of each month, the month's limit split over the stocks until the budget is used
    /// (<see cref="SameStocksMonthly.Plan"/>); a stock that doesn't trade that day buys at its next open in the month.
    /// </summary>
    static BacktestLine Monthly(TestMoney money, FxRate fx, BacktestPeriod period, IReadOnlyList<DateOnly> days, IReadOnlyList<TestAsset> stocks)
    {
        var line = new BacktestLine(money, fx);
        var buyDays = SameStocksMonthly.BuyDays(days, period, money);
        var prices = stocks.Select(s => PeriodPrices.From(s.Bars, buyDays, period.End, sameMonth: true)).ToList();
        foreach (var (day, i, amount) in SameStocksMonthly.Plan(prices, buyDays, money).OrderBy(p => p.Day))
        {
            var bars = stocks[i].Bars;
            line.Buy(stocks[i], bars[Bars.FirstOnOrAfter(bars, day)], amount);
        }
        return line;
    }
}
