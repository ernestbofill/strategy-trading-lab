// Runs a template's rules through the app's own backtest (BacktestSimulator, TemplateRules) on the research dataset, with the
// settings in a JSON file, so a test needs no app or database. Usage (from the repo root):
//   dotnet run --project research/backtest -- research/settings/dip-leaders.json [--set key=value ...] [--name output-name]
// e.g. --set budget=60000 --set rules.zoneEndPct=20. Writes research/out/<name>.md, <name>-periods.csv and <name>-trades.csv.
using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using StrategyTradingLab.Api.Backtest;
using StrategyTradingLab.Api.Data.Entities;
using StrategyTradingLab.Api.Engine;
using StrategyTradingLab.Api.Evaluation;

var inv = CultureInfo.InvariantCulture;
if (args.Length == 0 || args[0].StartsWith("--"))
{
    Console.Error.WriteLine("Usage: dotnet run --project research/backtest -- <settings.json> [--set key=value ...] [--name output-name]");
    return 1;
}
var settingsPath = Path.GetFullPath(args[0]);
var research = Path.GetDirectoryName(Path.GetDirectoryName(settingsPath))!;
var settings = JsonNode.Parse(File.ReadAllText(settingsPath))!.AsObject();
var name = Path.GetFileNameWithoutExtension(settingsPath);
var overrides = new List<string>();
for (var a = 1; a < args.Length; a++)
{
    if (args[a] == "--name") name = args[++a];
    else if (args[a] == "--set")
    {
        var (path, raw) = (args[++a].Split('=', 2)[0], args[a].Split('=', 2)[1]);
        overrides.Add(args[a]);
        var keys = path.Split('.');
        var target = settings;
        foreach (var k in keys[..^1]) target = target[k]!.AsObject();
        // JSON when it reads as JSON (a number, true, false, null, a list); anything else is text.
        JsonNode? value;
        try { value = JsonNode.Parse(raw); } catch (JsonException) { value = JsonValue.Create(raw); }
        target[keys[^1]] = value;
    }
}

string template = (string)settings["template"]!;
var money = new TestMoney((decimal)settings["budget"]!, (decimal)settings["monthlyLimit"]!, (decimal)settings["feePct"]!, (decimal)settings["spreadPct"]!);
var perTrade = settings["perTrade"] is { } pt ? (decimal?)(decimal)pt : null; // null: all in (Index trend)
var maxSteps = settings["tradesAStock"] is { } ts ? (int)ts : 1;
var rulesJson = JsonDocument.Parse(settings["rules"]?.ToJsonString() ?? "{}");
var rules = TestRules.For(template, rulesJson, new Budget(money.Budget, perTrade, maxSteps, money.MonthlyLimit));
// "repeat": a comeback ends with its trade; a new beatdown from the highest close since then, and a new turn, buy again,
// one trade each, up to "tradesAStock" (research only; the app buys one comeback a stock and then its later steps).
if (settings["repeat"] is { } rp && (bool)rp && rules.Create is var once) rules = rules with { Create = bars => new Repeat(once(bars), bars, settings["rules"]?["drawdownPct"] is { } dd ? (decimal)dd : 30m) };
var seed = settings["seed"] is { } s ? (ulong)s : DraftDraw.DefaultSeed;

var cache = new Dictionary<string, TestAsset?>();
var symbolOf = new Dictionary<PriceBar, string>(ReferenceEqualityComparer.Instance);
TestAsset? Asset(string symbol)
{
    if (cache.TryGetValue(symbol, out var known)) return known;
    var file = Path.Combine(research, "data", "prices", $"{symbol}.csv");
    if (!File.Exists(file)) return cache[symbol] = null;
    var bars = File.ReadLines(file).Skip(1).Select(l => l.Split(',')).Select(f => new PriceBar(DateOnly.Parse(f[0], inv),
        decimal.Parse(f[1], inv), decimal.Parse(f[2], inv), decimal.Parse(f[3], inv), decimal.Parse(f[5], inv), (long)double.Parse(f[6], inv))).ToList();
    if (bars.Count > 0) symbolOf[bars[0]] = symbol;
    return cache[symbol] = new TestAsset(symbol, "USD", bars);
}

var spy = Asset("SPY") ?? throw new InvalidOperationException("No research/data/prices/SPY.csv: run research/leaders_draft.py first.");
var today = spy.Bars[^1].Date;
// Back-to-back periods over "years", as the app; or "periodCount" periods of "yearsAPeriod" years starting "periodStep" years
// (or "periodStepMonths" months) apart, overlapping when the step is shorter, the last one starting in January and ending today.
// Their leaders come from "draft" (data/draft.json).
var length = (int)settings["yearsAPeriod"]!;
var stepMonths = settings["periodStepMonths"] is { } m ? (int)m : settings["periodStep"] is { } y ? (int)y * 12 : 0;
IReadOnlyList<BacktestPeriod> periods = stepMonths > 0
    ? [.. Enumerable.Range(0, (int)settings["periodCount"]!).Select(n =>
    {
        var start = new DateOnly(today.Year - length + 1, 1, 1).AddMonths(-stepMonths * ((int)settings["periodCount"]! - 1 - n));
        var end = start.AddYears(length).AddDays(-1);
        return new BacktestPeriod(start.Year, end.Year, start, end < today ? end : today, start.AddMonths(-BacktestPeriods.WarmUpMonths), end > today);
    })]
    : BacktestPeriods.For(today, (int)settings["years"]!, length);
var draft = JsonNode.Parse(File.ReadAllText(Path.Combine(research, "data", (string?)settings["draft"] ?? "draft.json")))!.AsObject();

// The pool: "leaders" (45), "groups" (the 35 group leaders, without the momentum seats), "all" (every drawable member), or a list of symbols.
// "refreshMonths": the list is drawn again every N months of a period ("draft" keyed by the refresh day, leaders_draft.py
// --refresh-months). A stock is watched only while it is on the list: off it, its rules give no signal and what it holds stays to
// the period's end. The period's pool is every stock on any of its lists.
var refreshMonths = settings["refreshMonths"] is { } rm ? (int)rm : 0;
IReadOnlyList<(DateOnly From, IReadOnlyList<string> List)> ListsOf(BacktestPeriod period) =>
    [.. Enumerable.Range(0, 1000).Select(k => period.Start.AddMonths(refreshMonths * k)).TakeWhile(d => d <= period.End)
        .Select(d => (d, ListOn(draft[d.ToString("yyyy-MM-dd", inv)] ?? throw new InvalidOperationException($"The draft has no {d:yyyy-MM-dd}."))))];
IReadOnlyList<string> PoolOf(BacktestPeriod period)
{
    var pool = settings["pool"]!;
    if (pool is JsonArray list) return [.. list.Select(x => (string)x!)];
    if (refreshMonths > 0) return [.. ListsOf(period).SelectMany(l => l.List).Distinct()];
    return ListOn(draft[period.Label] ?? throw new InvalidOperationException($"draft.json has no {period.Label}: run research/leaders_draft.py again."));
}
IReadOnlyList<string> ListOn(JsonNode drawn)
{
    return (string)settings["pool"]! switch
    {
        "leaders" => [.. drawn["leaders"]!.AsArray().Select(x => (string)x!["symbol"]!)],
        "groups" => [.. drawn["leaders"]!.AsArray().Where(x => (string)x!["group"]! != "Momentum").Select(x => (string)x!["symbol"]!)],
        "all" => [.. drawn["eligible"]!.AsArray().Select(x => (string)x!["symbol"]!)],
        var other => throw new InvalidOperationException($"Unknown pool '{other}'."),
    };
}

var missing = new SortedSet<string>();
var pools = periods.Select(p => new PeriodPool(p, [.. PoolOf(p).Select(sym => Asset(sym) ?? (missing.Add(sym) ? null : null)).OfType<TestAsset>()])).ToList();
BacktestResult result;
if (refreshMonths == 0) result = BacktestSimulator.Run(rules, money, pools, spy, (_, _) => 1m, seed);
else
{
    // One period at a time, so the rules know which period's lists to watch by; baselines 2 and 3 buy the list of the day.
    var runs = new List<BacktestPeriodResult>();
    foreach (var pool in pools)
    {
        var lists = ListsOf(pool.Period);
        bool OnList(string symbol, DateOnly day) => day < pool.Period.Start || lists.Last(l => l.From <= day).List.Contains(symbol);
        var watched = rules with { Create = bars => new Watched(rules.Create(bars), bars, day => OnList(symbolOf[bars[0]], day)) };
        var r = BacktestSimulator.Run(watched, money, [pool], spy, (_, _) => 1m, seed).Periods[0];
        var period = r.Period;
        var stocks = pool.Stocks.Where(a => !r.SatOut.Contains(a.Symbol)).Select(a => a with { Bars = [.. a.Bars.Where(b => b.Date <= period.End)] }).ToList();
        List<(TestAsset Stock, PriceBar Bar)> Listed(DateOnly day, bool sameMonth) => [.. stocks.Where(a => OnList(a.Symbol, day)).Select(a =>
        {
            var i = Bars.FirstOnOrAfter(a.Bars, day);
            return (a, i < a.Bars.Count && (sameMonth ? a.Bars[i].Date.Month == day.Month && a.Bars[i].Date.Year == day.Year : a.Bars[i].Date == day) ? a.Bars[i] : null);
        }).Where(x => x.Item2 is not null).Select(x => (x.a, x.Item2!))];
        var days = spy.Bars.Where(b => b.Date >= period.Start && b.Date <= period.End).Select(b => b.Date).ToList();
        var sameDays = new BacktestLine(money, (_, _) => 1m);
        foreach (var buy in r.Trades.Where(t => t.Side == TradeSide.Buy))
        {
            var priced = Listed(buy.Date, false);
            foreach (var (stock, bar) in priced) sameDays.Buy(stock, bar, buy.Amount / priced.Count);
        }
        var monthly = new BacktestLine(money, (_, _) => 1m);
        var buyDays = SameStocksMonthly.BuyDays(days, period);
        var each = Math.Min(money.MonthlyLimit, money.Budget / buyDays.Count);
        foreach (var day in buyDays)
        {
            var priced = Listed(day, true);
            foreach (var (stock, bar) in priced.OrderBy(x => x.Item2.Date)) monthly.Buy(stock, bar, each / priced.Count);
        }
        runs.Add(r with { SameDays = sameDays.Result(period, days), SameStocks = monthly.Result(period, days) });
    }
    result = new BacktestResult(runs, AllLine.Of([.. runs.Select(r => r.Strategy)])!, AllLine.Of([.. runs.Select(r => r.Index)])!,
        AllLine.Of([.. runs.Select(r => r.SameDays)]), AllLine.Of([.. runs.Select(r => r.SameStocks)])!);
}

// ---------- output ----------
var outDir = Path.Combine(research, "out");
Directory.CreateDirectory(outDir);
static string Pct(double? x) => x is { } v ? Math.Round(v * 100, 1).ToString("+0.0;-0.0;0.0", CultureInfo.InvariantCulture) + "%" : "–";
string Worst(YearReturn? w) => w is null ? "–" : $"{Pct(w.Return)} ({w.Year})";
string Money(decimal x) => x.ToString("#,0", inv);

var lines = new (string Label, Func<BacktestPeriodResult, LineResult?> Of, AllLine? All)[]
{
    ("Strategy", r => r.Strategy, result.Strategy),
    ("1 · S&P 500 (SPY), monthly", r => r.Index, result.Index),
    ("2 · Same days, same money, the pool", r => r.SameDays, result.SameDays),
    ("3 · The pool, monthly", r => r.SameStocks, result.SameStocks),
};
var md = new StringBuilder();
md.AppendLine($"# {name}").AppendLine();
md.AppendLine($"From `research/backtest` (the app's `BacktestSimulator` and `TemplateRules`), settings `{Path.GetRelativePath(Path.GetDirectoryName(research)!, settingsPath).Replace('\\', '/')}`"
    + (overrides.Count > 0 ? $" with {string.Join(", ", overrides.Select(o => $"`{o}`"))}" : "") + $". Prices to {today:yyyy-MM-dd}, in dollars.").AppendLine();
md.AppendLine("```json").AppendLine(settings.ToJsonString(new JsonSerializerOptions { WriteIndented = true })).AppendLine("```").AppendLine();
md.AppendLine("Money-weighted (IRR) on the money invested: idle cash is left out. *All* is the average of the periods' rates, the worst year of any.").AppendLine();

void Table(string title, Func<LineResult, string> cell, Func<AllLine, string> all)
{
    md.AppendLine($"## {title}").AppendLine();
    md.AppendLine("| Line | " + string.Join(" | ", periods.Select(p => p.Label + (p.Partial ? " (partial)" : ""))) + " | All |");
    md.AppendLine("|---|" + string.Concat(Enumerable.Repeat("---|", periods.Count + 1)));
    foreach (var (label, of, allLine) in lines)
        md.AppendLine($"| {label} | " + string.Join(" | ", result.Periods.Select(r => of(r) is { } l ? cell(l) : "–")) + $" | {(allLine is null ? "–" : all(allLine))} |");
    md.AppendLine();
}
Table("A year, on average", l => Pct(l.Rate), a => Pct(a.Rate));
Table("Worst calendar year", l => Worst(l.Worst), a => Worst(a.Worst));
Table("Budget at work", l => $"{l.BudgetAtWork * 100:0}%", a => $"{a.BudgetAtWork * 100:0}%");
Table("Trades", l => l.Trades.ToString(inv), a => a.Trades.ToString(inv));

// Money spent and what it became: each period has its own budget, so All adds the periods up.
void MoneyTable(string title, Func<LineResult, string> cell, Func<IReadOnlyList<LineResult>, string> all)
{
    md.AppendLine($"## {title}").AppendLine();
    md.AppendLine("| Line | " + string.Join(" | ", periods.Select(p => p.Label + (p.Partial ? " (partial)" : ""))) + " | All |");
    md.AppendLine("|---|" + string.Concat(Enumerable.Repeat("---|", periods.Count + 1)));
    foreach (var (label, of, _) in lines)
    {
        var each = result.Periods.Select(of).ToList();
        md.AppendLine($"| {label} | " + string.Join(" | ", each.Select(l => l is null ? "–" : cell(l)))
            + $" | {(each.Any(l => l is null) ? "–" : all([.. each.Select(l => l!)]))} |");
    }
    md.AppendLine();
}
var budget = (decimal)settings["budget"]!;
MoneyTable($"Budget used (of {Money(budget)} a period)", l => $"{Money(l.Invested)} ({l.Invested / budget * 100:0}%)",
    ls => $"{Money(ls.Sum(l => l.Invested))} ({ls.Sum(l => l.Invested) / (budget * ls.Count) * 100:0}%)");
MoneyTable("Value at the end", l => Money(l.EndValue), ls => Money(ls.Sum(l => l.EndValue)));

md.AppendLine("## Strategy minus SPY, points a year").AppendLine();
md.AppendLine("| | " + string.Join(" | ", periods.Select(p => p.Label)) + " | All |");
md.AppendLine("|---|" + string.Concat(Enumerable.Repeat("---|", periods.Count + 1)));
foreach (var (label, of, allLine) in lines.Skip(1))
{
    double? Gap(LineResult? a, LineResult? b) => a?.Rate is { } x && b?.Rate is { } y ? (x - y) * 100 : null;
    string Fmt(double? g) => g is { } v ? Math.Round(v, 1).ToString("+0.0;-0.0;0.0", inv) : "–";
    var allGap = result.Strategy.Rate is { } sr && allLine?.Rate is { } lr ? (sr - lr) * 100 : (double?)null;
    md.AppendLine($"| Strategy vs {label} | " + string.Join(" | ", result.Periods.Select(r => Fmt(Gap(r.Strategy, of(r))))) + $" | {Fmt(allGap)} |");
}
md.AppendLine();

md.AppendLine("## Per period").AppendLine();
md.AppendLine("*Unpaid signals*: buy signals with no money that day, one a stock a day. Not counted, so a window still open signals again the next day and counts again.").AppendLine();
md.AppendLine("| Period | Stocks | Different stocks bought | Invested | End value | Unpaid signals | Sat out |");
md.AppendLine("|---|---|---|---|---|---|---|");
foreach (var r in result.Periods)
    md.AppendLine($"| {r.Period.Label} | {r.Stocks} | {r.Trades.Select(t => t.Symbol).Distinct().Count()} | {Money(r.Strategy.Invested)} | {Money(r.Strategy.EndValue)} | {r.Unpaid} | {(r.SatOut.Count == 0 ? "–" : string.Join(", ", r.SatOut))} |");
md.AppendLine();
if (missing.Count > 0) md.AppendLine($"No prices in the dataset (left out): {string.Join(", ", missing)}.").AppendLine();

md.AppendLine("## Per stock, the strategy's trades").AppendLine();
md.AppendLine("| Period | Stock | Trades | Invested | Value at the end | Return |");
md.AppendLine("|---|---|---|---|---|---|");
var perStock = new StringBuilder("period,symbol,trades,invested,end_value,return\n");
foreach (var r in result.Periods)
    foreach (var g in r.Trades.GroupBy(t => t.Symbol).OrderBy(g => g.Key, StringComparer.Ordinal))
    {
        var bars = pools.First(p => p.Period == r.Period).Stocks.First(a => a.Symbol == g.Key).Bars;
        var end = Bars.LastOnOrBefore(bars, r.Period.End)!.Close;
        // Buys put money in; a sale takes its shares out and its proceeds count as value (Index trend sells).
        var invested = g.Where(t => t.Side == TradeSide.Buy).Sum(t => t.Amount);
        var held = g.Sum(t => t.Side == TradeSide.Buy ? t.Shares : -t.Shares);
        var value = held * end + g.Where(t => t.Side == TradeSide.Sell).Sum(t => t.Amount);
        md.AppendLine($"| {r.Period.Label} | {g.Key} | {g.Count()} | {Money(invested)} | {Money(value)} | {Pct((double)(value / invested - 1))} |");
        perStock.AppendLine(string.Join(',', r.Period.Label, g.Key, g.Count(), invested.ToString("0.00", inv), value.ToString("0.00", inv), (value / invested - 1).ToString("0.0000", inv)));
    }

var periodsCsv = new StringBuilder("period,line,rate,worst_year,worst_return,budget_at_work,trades,invested,end_value\n");
foreach (var r in result.Periods)
    foreach (var (label, of, _) in lines)
        if (of(r) is { } l)
            periodsCsv.AppendLine(string.Join(',', r.Period.Label, $"\"{label}\"", l.Rate?.ToString("0.0000", inv), l.Worst?.Year, l.Worst?.Return.ToString("0.0000", inv),
                l.BudgetAtWork.ToString("0.0000", inv), l.Trades, l.Invested.ToString("0.00", inv), l.EndValue.ToString("0.00", inv)));
var tradesCsv = new StringBuilder("period,signal_date,date,symbol,side,trade_no,price,shares,amount,costs\n");
foreach (var r in result.Periods)
    foreach (var t in r.Trades)
        tradesCsv.AppendLine(string.Join(',', r.Period.Label, t.SignalDate?.ToString("yyyy-MM-dd"), t.Date.ToString("yyyy-MM-dd"), t.Symbol, t.Side, t.StepNo,
            t.Price.ToString("0.0000", inv), t.Shares.ToString("0.000000", inv), t.Amount.ToString("0.00", inv), t.Costs.ToString("0.00", inv)));

File.WriteAllText(Path.Combine(outDir, $"{name}.md"), md.ToString());
File.WriteAllText(Path.Combine(outDir, $"{name}-periods.csv"), periodsCsv.ToString());
File.WriteAllText(Path.Combine(outDir, $"{name}-stocks.csv"), perStock.ToString());
File.WriteAllText(Path.Combine(outDir, $"{name}-trades.csv"), tradesCsv.ToString());
Console.WriteLine(md.ToString());
return 0;

/// <summary>
/// The comeback again on a held stock. A comeback ends with its trade (Ernest, 2026-12-08); a new beatdown is a close at least
/// <c>drawdownPct</c> below the highest close since that trade, and below the SMA 200. After it, the rules are asked as if
/// nothing were held, and their next turn buys once more. No later steps: one trade a comeback.
/// </summary>
sealed class Repeat(IBuyRules inner, IReadOnlyList<PriceBar> bars, decimal drawdownPct) : IBuyRules
{
    readonly decimal?[] sma = Indicators.Sma([.. bars.Select(b => b.Close)], 200);
    DateOnly? boughtOn;
    bool beatenAgain;
    decimal peak;
    public int MinHistory => inner.MinHistory;
    public int CooldownDays => inner.CooldownDays;
    public int Length => inner.Length;

    public RuleDecision Decide(int i, DayContext context)
    {
        if (!context.HasPosition) return inner.Decide(i, context);
        if (context.Full) return inner.Decide(i, context); // "tradesAStock" comebacks bought: holding, no more.
        var close = bars[i].Close;
        if (boughtOn != context.LastBuyDay) (boughtOn, beatenAgain, peak) = (context.LastBuyDay, false, close);
        if (bars[i].Date > context.LastBuyDay)
        {
            peak = Math.Max(peak, close);
            if (sma[i] is { } down && close < down && close <= peak * (1 - drawdownPct / 100)) beatenAgain = true;
        }
        var decision = inner.Decide(i, context with { StepsBought = 0, Full = false });
        if (beatenAgain && decision.Status == RuleStatus.BuySignal) return decision;
        return decision with { Status = RuleStatus.Holding, WindowOpen = false };
    }
}

/// <summary>A stock's rules, silenced on the days it is off the list: no buy or sell signal, so it is neither bought nor sold.</summary>
sealed class Watched(IBuyRules inner, IReadOnlyList<PriceBar> bars, Func<DateOnly, bool> onList) : IBuyRules
{
    public int MinHistory => inner.MinHistory;
    public int CooldownDays => inner.CooldownDays;
    public int Length => inner.Length;

    public RuleDecision Decide(int i, DayContext context)
    {
        var decision = inner.Decide(i, context);
        if (onList(bars[i].Date) || decision.Status is not (RuleStatus.BuySignal or RuleStatus.SellSignal)) return decision;
        return decision with { Status = context.HasPosition ? RuleStatus.Holding : RuleStatus.Watching, WindowOpen = false };
    }
}
