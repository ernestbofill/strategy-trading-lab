using StrategyTradingLab.Api.Engine;

namespace StrategyTradingLab.Api.Tests;

public class EngineTests
{
    [Fact]
    public void An_average_is_null_until_its_window_is_full_and_then_trails()
    {
        var sma = Indicators.Sma([1, 2, 3, 4, 5], 3);

        Assert.Equal([null, null, 2m, 3m, 4m], sma);
    }

    [Fact]
    public void The_rolling_high_and_low_include_today_and_leave_out_older_days()
    {
        Assert.Equal([null, 5m, 4m, 4m], Indicators.RollingHigh([5, 1, 4, 3], 2));
        Assert.Equal([null, 1m, 1m, 3m], Indicators.RollingLow([5, 1, 4, 3], 2));
    }

    [Fact]
    public void Rising_compares_with_days_ago_and_is_false_without_both()
    {
        var rising = Indicators.Rising([null, 1m, 2m, 2m, 3m], 2);

        Assert.Equal([false, false, false, true, true], rising); // Day 2: 2 against a missing value is false.
    }

    /// <summary>Rules whose window is open on the listed days; always a candidate.</summary>
    sealed class OpenOn(params int[] days) : IBuyRules
    {
        readonly BuyWindow window = new();
        public int MinHistory => 1;
        public int Length { get; init; }
        public int CooldownDays { get; init; } = 3;

        public RuleDecision Decide(int i, DayContext context)
        {
            var (status, reason) = window.Compose(context, candidate: true, entryOk: days.Contains(i), extended: false, "lost", "ran");
            return new RuleDecision(status, reason, new Dictionary<string, object>());
        }
    }

    static IReadOnlyList<PriceBar> Bars(int count) =>
        [.. Enumerable.Range(0, count).Select(i => new PriceBar(new DateOnly(2026, 1, 1).AddDays(i), 10, 10, 10, 10, 0))];

    static IEnumerable<int> NewBuyDays(IReadOnlyList<DayEvaluation> days) => days.Select((d, i) => (d, i)).Where(x => x.d.NewBuy).Select(x => x.i);

    [Fact]
    public void A_signal_is_acted_on_the_next_day_and_the_cooldown_holds_the_next_one_back()
    {
        // Open on days 1-2 and 4-9, cooldown 3 days from the fill: the fill is day 2 (cooldown to day 5), so day 4 is still cooling.
        var days = RulesRunner.Run(new OpenOn(1, 2, 4, 5, 6, 7, 8, 9) { Length = 12 }, Bars(12), new StepPlan(3));

        Assert.Equal(RuleStatus.Watching, days[0].Status);
        Assert.True(days[1].NewBuy);
        Assert.Equal(1, days[1].StepNo);
        Assert.Equal(RuleStatus.Building, days[2].Status); // Bought at day 2's open; the same window gives no second step.
        Assert.Equal(RuleStatus.Building, days[4].Status); // Day 4: still in the cooldown (until day 5).
        Assert.Equal(RuleStatus.BuySignal, days[5].Status); // The window is still open and the cooldown is over.
        Assert.Equal(2, days[5].StepNo);
    }

    [Fact]
    public void The_last_step_makes_it_holding_and_no_more_signals_follow()
    {
        // Two windows (days 1-2 and 5-6), no cooldown, two steps: one step per window, then holding.
        var days = RulesRunner.Run(new OpenOn(1, 2, 5, 6, 9, 10) { CooldownDays = 0, Length = 14 }, Bars(14), new StepPlan(2));

        Assert.Equal([1, 5], NewBuyDays(days));
        Assert.Equal(RuleStatus.Holding, days[^1].Status);
    }

    [Fact]
    public void An_open_window_gives_one_step_however_long_it_stays_open()
    {
        var days = RulesRunner.Run(new OpenOn([.. Enumerable.Range(1, 20)]) { CooldownDays = 0, Length = 25 }, Bars(25), new StepPlan(5));

        Assert.Equal(1, days.Count(d => d.NewBuy));
    }

    [Fact]
    public void Days_already_checked_follow_their_recorded_signals_not_the_rules_of_today()
    {
        // Windows on days 1-2 and 5-6; days 0-3 were checked before.
        var rules = () => new OpenOn(1, 2, 5, 6) { CooldownDays = 0, Length = 10 };
        CheckedDays Past(int[] buys, int until = 3) =>
            new(Bars(10)[until].Date, buys.Select(i => Bars(10)[i].Date).ToHashSet(), new HashSet<DateOnly>());

        // Day 1's buy has no signal (the rules changed since, or the budget held it back): no step held, so day 5's window is step 1 again.
        var unsignalled = RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Past([]));
        Assert.Equal([5], NewBuyDays(unsignalled));
        Assert.Equal(1, unsignalled[5].StepNo);

        // Its window still open on the first day not checked yet: that day gets the signal.
        Assert.Equal([2, 5], NewBuyDays(RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Past([], until: 1))));

        // A signal the rules of today don't call for still counts: bought at day 4's open.
        var signalled = RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Past([3]));
        Assert.Equal(RuleStatus.Building, signalled[4].Status);
        Assert.Equal(2, signalled[5].StepNo);

        // Manual: only the signals the user did are bought. One still waiting stands, so its window gives no second signal, and the
        // next window signals step 1 again. One skipped or missed doesn't count: its window, still open on a day not checked yet,
        // signals it again.
        HashSet<DateOnly> Dates(int[] days) => [.. days.Select(i => Bars(10)[i].Date)];
        CheckedDays Manual(CheckedDays past, int[] did, int[]? dropped = null) =>
            past with { Done = new(Dates(did), new HashSet<DateOnly>()), DroppedBuys = Dates(dropped ?? []) };
        var waiting = RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Manual(Past([1]), []));
        Assert.Equal([1, 5], NewBuyDays(waiting));
        Assert.Equal(1, waiting[5].StepNo);
        Assert.Equal(2, RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Manual(Past([1]), [1]))[5].StepNo);
        Assert.Equal([1, 2, 5], NewBuyDays(RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Manual(Past([1], until: 1), [], [1]))));
        // A simulation's buy missed (its stock removed before the trade) doesn't count either.
        Assert.Equal([1, 2, 5], NewBuyDays(RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Past([1], until: 1) with { DroppedBuys = Dates([1]) })));
        // A new signal on a day not checked yet waits for the user: nothing is bought.
        Assert.Equal(1, RulesRunner.Run(rules(), Bars(10), new StepPlan(3), checkedDays: Manual(Past([], until: 0), []))[5].StepNo);
    }

    [Fact]
    public void A_refused_buy_is_not_counted_and_its_open_window_signals_it_again()
    {
        // Window on days 1-3, one step a window, no cooldown: day 1's buy is refused (no money), day 2's is bought at day 3's open.
        var bars = Bars(8);
        var steps = RulesRunner.Steps(new OpenOn(1, 2, 3, 5, 6) { CooldownDays = 0, Length = 8 }, bars, new StepPlan(3));
        var days = new List<DayEvaluation>();
        while (steps.Next < bars.Count)
        {
            days.Add(steps.Step());
            if (days.Count == 2) steps.Refuse();
        }

        Assert.Equal([1, 2, 5], NewBuyDays(days));
        Assert.Equal([1, 1, 2], days.Where(d => d.NewBuy).Select(d => d.StepNo!.Value));
    }

    [Fact]
    public void Nothing_is_said_before_enough_history()
    {
        var days = RulesRunner.Run(new Late(new OpenOn(0, 1, 2, 3) { Length = 6 }), Bars(6), new StepPlan(3));

        Assert.All(days.Take(3), d => Assert.Equal(RuleStatus.NotEnoughData, d.Status));
    }

    sealed class Late(IBuyRules inner) : IBuyRules
    {
        public int MinHistory => 4;
        public int Length => inner.Length;
        public int CooldownDays => inner.CooldownDays;
        public RuleDecision Decide(int i, DayContext context) => inner.Decide(i, context);
    }

    [Fact]
    public void Rules_prepared_over_another_history_are_refused()
    {
        Assert.Throws<ArgumentException>(() => RulesRunner.Run(new OpenOn(1) { Length = 5 }, Bars(6), new StepPlan(1)));
    }

    [Fact]
    public void The_rolling_extremes_match_a_plain_scan_on_noisy_data()
    {
        var random = new Random(7);
        decimal[] values = [.. Enumerable.Range(0, 400).Select(_ => (decimal)random.Next(1, 60))];

        foreach (var days in new[] { 1, 2, 5, 60, 168, 400 })
        {
            var high = Indicators.RollingHigh(values, days);
            var low = Indicators.RollingLow(values, days);
            for (var i = 0; i < values.Length; i++)
            {
                if (i < days - 1) { Assert.Null(high[i]); continue; }
                var window = values.Skip(i - days + 1).Take(days).ToList();
                Assert.Equal(window.Max(), high[i]);
                Assert.Equal(window.Min(), low[i]);
            }
        }
    }
}
