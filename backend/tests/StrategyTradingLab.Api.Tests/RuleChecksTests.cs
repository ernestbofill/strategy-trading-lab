using System.Text.Json;
using StrategyTradingLab.Api.Engine;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Tests;

/// <summary>
/// The stock page's rule checks agree with the engine's verdict on every day of the golden price runs: a candidate's checks
/// are all met, a buy signal's checks are all met, and a stock that isn't a candidate fails one of the candidate checks.
/// </summary>
public class RuleChecksTests
{
    record Golden(string[] Dates, decimal[] Close, long[]? Volume);

    static IReadOnlyList<PriceBar> Bars(string name)
    {
        var g = JsonSerializer.Deserialize<Golden>(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "Golden", $"{name}.json")), JsonSerializerOptions.Web)!;
        return [.. g.Dates.Select((d, i) => new PriceBar(DateOnly.Parse(d), g.Close[i], g.Close[i], g.Close[i], g.Close[i], g.Volume?[i] ?? 0))];
    }

    static IEnumerable<RuleCheck> Group(DayEvaluation day, string group) => day.Checks.Where(c => c.Group == group && c.Preview != true);

    static bool AllMet(DayEvaluation day, string group) => Group(day, group).All(c => c.Met != false);

    static void Holds(bool condition, DayEvaluation day, string what) =>
        Assert.True(condition, $"{day.Date}: {day.Status}, {what}: {string.Join(", ", day.Checks.Select(c => $"{c.Key}={c.Met}"))}");

    [Theory]
    [InlineData("dip-ETN-a")]
    [InlineData("dip-MPWR")]
    [InlineData("dip-NOW")]
    [InlineData("dip-CRM")]
    public void Winners_at_a_discount(string name)
    {
        var bars = Bars(name);
        var days = RulesRunner.Run(new DipRules(bars, new DipParams()), bars, new StepPlan(5)).Where(d => d.Checks.Count > 0).ToList();

        Assert.NotEmpty(days);
        foreach (var day in days)
        {
            if (day.Status == RuleStatus.BuySignal) Holds(AllMet(day, CheckGroup.Candidate) && AllMet(day, CheckGroup.Buy), day, "a signal meets every check");
            if (day.Status == RuleStatus.NotCandidate) Holds(!AllMet(day, CheckGroup.Candidate), day, "not a candidate fails a candidate check");
            if (day.Status == RuleStatus.Watching) Holds(AllMet(day, CheckGroup.Candidate) && !AllMet(day, CheckGroup.Buy), day, "a candidate waits for a buy check");
        }
        Assert.Contains(days, d => d.Status == RuleStatus.BuySignal);
    }

    [Theory]
    [InlineData("comeback-MOD-800")]
    [InlineData("comeback-NOW-2400")]
    [InlineData("comeback-VRT-800")]
    public void The_comeback(string name)
    {
        var bars = Bars(name);
        var days = RulesRunner.Run(new ComebackRules(bars, new ComebackParams()), bars, new StepPlan(5)).Where(d => d.Checks.Count > 0).ToList();

        foreach (var day in days.Where(d => !Group(d, CheckGroup.Next).Any()))
        {
            var beaten = day.Checks.Single(c => c.Key == "beaten");
            if (day.Status == RuleStatus.NotCandidate) Holds(beaten.Met == false, day, "not a candidate is not beaten down lately");
            if (beaten.Met == false) Holds(day.Status is RuleStatus.NotCandidate or RuleStatus.SignalEnded, day, "not beaten down lately is no candidate");
            if (day.Status == RuleStatus.BuySignal) Holds(AllMet(day, CheckGroup.Candidate) && AllMet(day, CheckGroup.Buy), day, "a signal meets every check");
        }
        // Holding a position: a step's signal is above the last step's price, up to the chase limit, past the cooldown.
        foreach (var day in days.Where(d => d.Status == RuleStatus.BuySignal && Group(d, CheckGroup.Next).Any()))
        {
            var last = day.Checks.Single(c => c.Key == "lastStep");
            Holds(last.Met == true && last.Value <= last.Max && !day.Checks.Any(c => c.Key == "cooldown"), day,
                "a step's signal is above the last step, within the chase limit, and not cooling");
        }
        Assert.Contains(days, d => d.Status == RuleStatus.BuySignal && Group(d, CheckGroup.Next).Any());
        // The day after, the rules' own buy starts the cooldown, but the signal's window stays open while the close is above the
        // step price it came from (or a Manual signal would read missed).
        var close = bars.ToDictionary(b => b.Date, b => b.Close);
        // Every day after it, until the next signal: open only while each close since has stayed in that range.
        for (var s = 0; s < days.Count; s++)
        {
            if (days[s].Status != RuleStatus.BuySignal || !Group(days[s], CheckGroup.Next).Any()) continue;
            var last = days[s].Checks.Single(c => c.Key == "lastStep");
            var (from, upTo) = (last.Level!.Value, last.EndLevel!.Value);
            var held = true;
            for (var k = s + 1; k < days.Count && days[k].Status != RuleStatus.BuySignal; k++)
            {
                // The check's levels are rounded to the cent, the engine's aren't: a close within half a cent of a bound can't tell.
                var c = close[days[k].Date];
                if (Math.Abs(c - from) <= 0.005m || Math.Abs(c - upTo) <= 0.005m) break;
                held &= c > from && c <= upTo;
                Holds(days[k].WindowOpen == held, days[k], $"the window after a step's signal follows the close vs {from} to {upTo}");
            }
        }
        // Held: the turn, step 1, comes first, bought on its day.
        foreach (var day in days.Where(d => Group(d, CheckGroup.Next).Any()))
        {
            var turn = Group(day, CheckGroup.Next).First();
            Holds(turn.Key == "turn" && turn.Used == true && turn.Date is not null, day, "the turn is the first next-step row, bought");
            Holds(Group(day, CheckGroup.Next).All(c => c.Used != true || c.Key == "turn"), day, "only the turn is used");
        }
        Assert.Contains(days, d => d.Status == RuleStatus.BuySignal);
    }

    [Fact]
    public void Once_the_first_step_is_bought_the_checks_show_the_next_steps_and_the_cooldown()
    {
        var all = Bars("comeback-NOW-2400");
        var turn = RulesRunner.Run(new ComebackRules(all, new ComebackParams()), all, new StepPlan(5))
            .First(d => d.NewBuy && !Group(d, CheckGroup.Next).Any(c => c.Preview != true));
        var bars = all.TakeWhile(b => b.Date <= turn.Date).ToList();
        var buyDay = turn.Date.AddDays(1);

        var after = RulesRunner.Run(new ComebackRules(bars, new ComebackParams()), bars, new StepPlan(5), 0, boughtBeforeLast: buyDay)[^1].Checks;

        // The last step is the buy, no longer in preview, and the cooldown holds the next step back, all of it to wait.
        Assert.DoesNotContain(after, c => c.Group is CheckGroup.Candidate or CheckGroup.Buy);
        Assert.All(after.Where(c => c.Group == CheckGroup.Next), c => Assert.Null(c.Preview));
        Assert.False(Assert.Single(after, c => c.Key == "lastStep").Met);
        var cooldown = Assert.Single(after, c => c.Key == "cooldown");
        Assert.Equal(CheckGroup.Next, cooldown.Group);
        Assert.Equal((decimal)new ComebackParams().CooldownDays, cooldown.Value);
        Assert.Equal(buyDay, Assert.Single(after, c => c.Key == "turn").Date);
    }

    [Fact]
    public void Before_the_start_the_chart_gets_the_candidate_checks_of_a_stock_never_bought()
    {
        var bars = Bars("comeback-SMCI-800");
        var from = bars[300].Date;
        var start = bars[^20].Date;
        var watched = StrategyTradingLab.Api.Strategies.StockChart.WatchedChecks(new ComebackRules(bars, new ComebackParams()), bars, from, start, 5);

        Assert.Equal(bars.Count(b => b.Date >= from && b.Date < start), watched.Count);
        // A run that buys swaps the candidate checks for the next steps; a stock never bought keeps them every day.
        Assert.All(watched.Values, checks => Assert.Contains(checks, c => c.Key == "beaten"));
        // With the next steps' preview.
        Assert.All(watched.Values.SelectMany(c => c), c => Assert.True(c.Group == CheckGroup.Candidate || c.Preview == true));
        Assert.All(watched.Values, checks => Assert.Contains(checks, c => c.Key == "lastStep" && c.Preview == true));
    }

    [Theory]
    [InlineData("bear-SPY-5600")]
    [InlineData("bear-SPY-3800")]
    public void Bear_markets(string name)
    {
        var bars = Bars(name);
        var days = RulesRunner.Run(new BearRules(bars, new BearParams()), bars, new StepPlan(5)).Where(d => d.Checks.Count > 0).ToList();

        foreach (var day in days)
        {
            var drop = day.Checks.Single(c => c.Key == "drop");
            Holds((day.Status == RuleStatus.NotCandidate) == (drop.Met == false), day, "not a candidate exactly when not in a drop");
            if (day.Status == RuleStatus.BuySignal) Holds(AllMet(day, CheckGroup.Buy) && AllMet(day, CheckGroup.Next), day, "a signal meets every check");
        }
        Assert.Contains(days, d => d.Status == RuleStatus.BuySignal);
    }

    [Theory]
    [InlineData("trend-SPY-5600")]
    [InlineData("trend-SPY-0")]
    public void Index_trend(string name)
    {
        var bars = Bars(name);
        var days = RulesRunner.Run(new TrendRules(bars, new TrendParams()), bars, new StepPlan(1)).Where(d => d.Checks.Count > 0).ToList();

        foreach (var day in days)
        {
            if (day.Status == RuleStatus.BuySignal)
            {
                var check = day.Checks.Single(c => c.Key == "buyLine");
                Holds(check.Met == true && day.Checks.Single(c => c.Key == "chase").Met == true && day.Checks.All(c => c.Key != "cooldown"),
                    day, "a buy is above the buy line and below the chase limit, with no cooldown");
                Holds(check.Progress > 0, day, "a buy has progress toward the buy line");
            }
            if (day.Status == RuleStatus.Watching)
            {
                // Below the buy line, past the chase limit, or (after a sale) cooling down.
                Holds(day.Checks.Any(c => c.Met == false), day, "watching misses a buy rule");
                Holds(day.Checks.Single(c => c.Key == "chase").Met == false || day.Checks.Single(c => c.Key == "buyLine").Progress is > 0 and <= 1
                    || day.Checks.Any(c => c.Key == "cooldown"), day, "watching has progress toward the buy line");
            }
            if (day.Status == RuleStatus.SellSignal) Holds(day.Checks.Single().Key == "sellLine" && day.Checks.Single().Met == true, day, "a sale is below the sell line");
            if (day.Status == RuleStatus.Holding) Holds(day.Checks.Single().Met == false, day, "holding is above the sell line");
        }
        Assert.Contains(days, d => d.Checks.Any(c => c.Key == "cooldown" && c.Value is > 0 && c.Group == CheckGroup.Buy));
    }

    [Theory]
    [InlineData("dip", "dip-NOW")]
    [InlineData("comeback", "comeback-NOW-2400")]
    [InlineData("bear", "bear-SPY-5600")]
    [InlineData("trend", "trend-SPY-5600")]
    public void Every_check_has_words_in_each_language(string templateKey, string name)
    {
        var bars = Bars(name);
        var template = TemplateCatalog.Find(templateKey)!;
        IBuyRules rules = templateKey switch
        {
            "dip" => new DipRules(bars, new DipParams()),
            "comeback" => new ComebackRules(bars, new ComebackParams()),
            "bear" => new BearRules(bars, new BearParams()),
            _ => new TrendRules(bars, new TrendParams()),
        };
        var keys = RulesRunner.Run(rules, bars, new StepPlan(templateKey == "trend" ? 1 : 5)).SelectMany(d => d.Checks).Select(c => c.Key).ToHashSet();

        Assert.NotEmpty(keys);
        foreach (var locale in new[] { "en", "ca" })
        {
            var checks = TemplateTexts.For(template, locale).Checks;
            Assert.NotNull(checks);
            foreach (var key in keys) Assert.True(checks.ContainsKey(key), $"{templateKey} has no {locale} words for the check '{key}'.");
        }
    }

    [Fact]
    public void A_watched_stock_that_fails_a_candidate_check_is_not_a_candidate()
    {
        RuleCheck[] lost = [new("gain", CheckGroup.Candidate, false), new("zone", CheckGroup.Buy, true)];
        RuleCheck[] waiting = [new("gain", CheckGroup.Candidate, true), new("drop", CheckGroup.Candidate, null), new("zone", CheckGroup.Buy, false)];

        Assert.Equal(Strategies.StockStatus.NotCandidate, Strategies.StrategyPage.WithCandidacy(Strategies.StockStatus.Watching, lost));
        Assert.Equal(Strategies.StockStatus.Watching, Strategies.StrategyPage.WithCandidacy(Strategies.StockStatus.Watching, waiting));
        Assert.Equal(Strategies.StockStatus.Watching, Strategies.StrategyPage.WithCandidacy(Strategies.StockStatus.Watching, []));
        Assert.Equal(Strategies.StockStatus.Building, Strategies.StrategyPage.WithCandidacy(Strategies.StockStatus.Building, lost));
    }

    [Theory]
    [InlineData("dip", "dip-NOW")]
    [InlineData("comeback", "comeback-NOW-2400")]
    [InlineData("bear", "bear-SPY-5600")]
    [InlineData("trend", "trend-SPY-5600")]
    public void Every_check_has_a_boolean_verdict_and_candidates_report_candidate_since(string templateKey, string name)
    {
        var bars = Bars(name);
        IBuyRules rules = templateKey switch
        {
            "dip" => new DipRules(bars, new DipParams()),
            "comeback" => new ComebackRules(bars, new ComebackParams()),
            "bear" => new BearRules(bars, new BearParams()),
            _ => new TrendRules(bars, new TrendParams()),
        };
        var days = RulesRunner.Run(rules, bars, new StepPlan(templateKey == "trend" ? 1 : 5)).Where(d => d.Checks.Count > 0).ToList();

        Assert.All(days.SelectMany(d => d.Checks), c => Assert.NotNull(c.Met));
        if (templateKey != "trend")
        {
            var candidateDays = days.Where(d => Group(d, CheckGroup.Candidate).Any() && Group(d, CheckGroup.Candidate).All(c => c.Met == true)).ToList();
            Assert.NotEmpty(candidateDays);
            Assert.All(candidateDays, d => Assert.True(d.Facts?.ContainsKey("candidateSince") == true));
            // "Candidate since" is the first day of the run: it holds from one candidate day to the next (the comeback's moved
            // with each new beaten-down day, feedback 2026-11-21).
            var since = candidateDays.Select(d => (string?)d.Facts!["candidateSince"].ToString()).ToList();
            for (var k = 1; k < candidateDays.Count; k++)
                if (days.IndexOf(candidateDays[k]) == days.IndexOf(candidateDays[k - 1]) + 1)
                    Assert.Equal(since[k - 1], since[k]);
        }
        if (templateKey is "comeback" or "bear")
        {
            var prePosition = days.First(d => !Group(d, CheckGroup.Next).Any());
            Assert.Contains(prePosition.Checks, c => c.Group == CheckGroup.Next && c.Preview == true);
        }
    }
}
