using System.Text.Json;
using StrategyTradingLab.Api.Engine;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Tests;

/// <summary>The engine against the POC's own output on real prices (Golden/README.md): same status, step and signals, every day.</summary>
public class EngineGoldenTests
{
    record Golden(string Symbol, string[] Dates, decimal[] Close, long[]? Volume, string[] Status, int[] Step, string?[] Reason, int[] NewBuy, int[]? NewSell = null);

    static Golden Load(string name) =>
        JsonSerializer.Deserialize<Golden>(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "Golden", $"{name}.json")), JsonSerializerOptions.Web)!;

    static IReadOnlyList<PriceBar> Bars(Golden g) =>
        [.. g.Dates.Select((d, i) => new PriceBar(DateOnly.Parse(d), g.Close[i], g.Close[i], g.Close[i], g.Close[i], g.Volume?[i] ?? 0))];

    /// <summary>The POC's status words ("not_enough_data") as the engine's names.</summary>
    static RuleStatus Status(string word) => Enum.Parse<RuleStatus>(word.Replace("_", ""), ignoreCase: true);

    /// <param name="upTo">Compare only the days before this index (all of them when null).</param>
    static void Matches(Golden g, IReadOnlyList<DayEvaluation> days, int? upTo = null)
    {
        Assert.Equal(g.Dates.Length, days.Count);
        var end = upTo ?? days.Count;
        for (var i = 0; i < end; i++)
        {
            Assert.True(Status(g.Status[i]) == days[i].Status, $"{g.Symbol} {g.Dates[i]}: expected {g.Status[i]}, got {days[i].Status}");
            Assert.True(g.Step[i] == (days[i].StepNo ?? 0), $"{g.Symbol} {g.Dates[i]}: expected step {g.Step[i]}, got {days[i].StepNo}");
            Assert.True(g.Reason[i] == days[i].Reason, $"{g.Symbol} {g.Dates[i]}: expected reason '{g.Reason[i]}', got '{days[i].Reason}'");
        }
        Assert.Equal(g.NewBuy.Where(i => i < end), days.Select((d, i) => (d, i)).Where(x => x.d.NewBuy && x.i < end).Select(x => x.i));
        if (g.NewSell is not null)
            Assert.Equal(g.NewSell, days.Select((d, i) => (d, i)).Where(x => x.d.NewSell).Select(x => x.i));
    }

    [Theory]
    [InlineData("dip-ETN-a")]
    [InlineData("dip-ETN-b")]
    [InlineData("dip-MPWR")]
    [InlineData("dip-NOW")]
    [InlineData("dip-CRM")]
    public void Dip_in_winners_matches_the_POC_day_by_day(string name)
    {
        var golden = Load(name);
        var bars = Bars(golden);

        // The POC's low (anywhere in the window) and stack of three averages: STL's own rules are off here.
        var days = RulesRunner.Run(new DipRules(bars, new DipParams { CooldownDays = 10 }, poc: true), bars, new StepPlan(5));

        Matches(golden, days);
    }

    [Theory]
    [InlineData("comeback-MOD-800")]
    [InlineData("comeback-NOW-2400")]
    [InlineData("comeback-SMCI-800")]
    [InlineData("comeback-TSLA-0")]
    [InlineData("comeback-VICR-1600")]
    [InlineData("comeback-VRT-800")]
    public void The_comeback_matches_the_POC_day_by_day(string name)
    {
        var golden = Load(name);
        var bars = Bars(golden);

        // The POC counts the volume whatever the price did, and the turn's chase limit from the buy line: STL's own first step
        // (on an up day, the limit from the low, a pullback from above without volume) is off here.
        var days = RulesRunner.Run(new ComebackRules(bars, new ComebackParams { CooldownDays = 5 }, pocTurn: true), bars, new StepPlan(5));

        // Up to the first step held: the POC's later steps are milestones, which STL replaced with a pace (#268).
        var held = Array.FindIndex(golden.Status, s => s is "building" or "holding");
        Matches(golden, days, held < 0 ? null : held);
    }

    [Theory]
    [InlineData("bear-SPY-5600")]
    [InlineData("bear-SPY-3800")]
    [InlineData("bear-SPY-800")]
    public void The_big_market_drop_matches_the_POC_day_by_day(string name)
    {
        var golden = Load(name);
        var bars = Bars(golden);

        // The POC's drop: 20% (the template's default is 25% since research-bear/).
        var days = RulesRunner.Run(new BearRules(bars, new BearParams { DrawdownPct = 20 }), bars, new StepPlan(5));

        Matches(golden, days);
    }

    [Theory]
    [InlineData("trend-SPY-5600")]
    [InlineData("trend-SPY-3600")]
    [InlineData("trend-SPY-0")]
    public void Ride_the_long_trend_matches_the_POC_day_by_day(string name)
    {
        var golden = Load(name);
        var bars = Bars(golden);

        // The POC has no chase limit.
        var days = RulesRunner.Run(new TrendRules(bars, new TrendParams { MaxChasePct = null, CooldownDays = 5 }), bars, new StepPlan(1));

        Matches(golden, days);
    }
}
