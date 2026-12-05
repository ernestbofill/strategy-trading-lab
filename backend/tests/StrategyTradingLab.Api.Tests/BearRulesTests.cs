using StrategyTradingLab.Api.Engine;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Tests;

public class BearRulesTests
{
    static IReadOnlyList<PriceBar> Rising(int days) =>
        [.. Enumerable.Range(0, days).Select(i => new PriceBar(new DateOnly(2020, 1, 1).AddDays(i), 100 + i, 100 + i, 100 + i, 100 + i, 0))];

    [Fact]
    public void It_asks_for_the_history_its_longest_window_needs()
    {
        var bars = Rising(10);
        Assert.Equal(126, new BearRules(bars, new BearParams()).MinHistory);
        Assert.Equal(63, new BearRules(bars, new BearParams { HighDays = 63 }).MinHistory);
    }

    [Fact]
    public void A_drop_that_began_before_the_first_day_keeps_its_low_and_bounces_the_next_day()
    {
        // 200 at the high, down to 120 (-40%) before the first day, 150 on the first day: +25% off the low.
        decimal[] closes = [.. Enumerable.Repeat(200m, 130), 170m, 150m, 120m, 135m, 150m, 150m];
        var bars = closes.Select((c, i) => new PriceBar(new DateOnly(2020, 1, 1).AddDays(i), c, c, c, c, 0)).ToList();
        var first = closes.Length - 2;
        var days = RulesRunner.Run(new BearRules(bars, new BearParams()), bars, new StepPlan(3), first);

        var bounce = days[0].Checks!.Single(c => c.Key == "bounce");
        Assert.Equal(RuleStatus.Watching, days[0].Status);
        Assert.Equal(120m, bounce.EndLevel);
        Assert.Equal(25m, bounce.Value);
        Assert.Equal(bars[131].Date.ToString("yyyy-MM-dd"), days[0].Facts["candidateSince"]);
        Assert.Equal(RuleStatus.BuySignal, days[1].Status);
    }

    [Fact]
    public void Rules_that_were_already_run_are_refused_a_second_time()
    {
        var bars = Rising(300);
        var bear = new BearRules(bars, new BearParams());
        var context = new DayContext(new DateOnly(2021, 1, 1), null, 0, default, false, false, false);
        bear.Decide(260, context);

        Assert.Throws<InvalidOperationException>(() => bear.Decide(260, context));
    }

    [Fact]
    public void Each_cycle_records_when_its_first_step_signalled_and_clears_it_between_drops()
    {
        decimal[] closes =
        [
            .. Enumerable.Repeat(100m, 126), // 126-day high at 100.
            75m, // Drop 1: 25% below 100 (Watching).
            .. Enumerable.Repeat(80m, 25), // +6.67% bounce: 3 steps (days 0, 10, 20), then Holding.
            100m, // Recovers old peak (100): back to NotCandidate.
            75m, // Drop 2: 25% below 100 (Watching).
            .. Enumerable.Repeat(80m, 15), // +6.67% bounce: new cycle starts on this day.
        ];

        var first = new DateOnly(2024, 1, 1);
        var bars = closes.Select((c, i) => new PriceBar(first.AddDays(i), c, c, c, c, 0)).ToList();
        var days = RulesRunner.Run(new BearRules(bars, new BearParams()), bars, new StepPlan(3));

        var drop1Watch = days[126];
        Assert.Equal(RuleStatus.Watching, drop1Watch.Status);
        Assert.Equal(0, drop1Watch.Facts["doneSteps"]);
        Assert.False(drop1Watch.Facts.ContainsKey("cycleStart"));

        var cycle1Start = days[127].Date.ToString("yyyy-MM-dd");
        for (var i = 127; i < 152; i++)
        {
            Assert.True((int)days[i].Facts["doneSteps"] >= 1);
            Assert.Equal(cycle1Start, days[i].Facts["cycleStart"]);
        }

        var recovered = days[152];
        Assert.Equal(RuleStatus.NotCandidate, recovered.Status);
        Assert.Equal(0, recovered.Facts["doneSteps"]);
        Assert.False(recovered.Facts.ContainsKey("cycleStart"));

        var drop2Watch = days[153];
        Assert.Equal(RuleStatus.Watching, drop2Watch.Status);
        Assert.Equal(0, drop2Watch.Facts["doneSteps"]);
        Assert.False(drop2Watch.Facts.ContainsKey("cycleStart"));

        var cycle2Start = days[154].Date.ToString("yyyy-MM-dd");
        Assert.NotEqual(cycle1Start, cycle2Start);
        for (var i = 154; i < days.Count; i++)
        {
            Assert.True((int)days[i].Facts["doneSteps"] >= 1);
            Assert.Equal(cycle2Start, days[i].Facts["cycleStart"]);
        }
    }

    [Fact]
    public void A_step_with_no_money_is_taken_back_and_stays_due()
    {
        // A 25% drop, then a bounce: the first step signals on day 127. Refused (no money), it signals again on day 128, and the
        // next step comes 10 trading days after that one.
        decimal[] closes = [.. Enumerable.Repeat(100m, 126), 75m, .. Enumerable.Repeat(80m, 25)];
        var bars = closes.Select((c, i) => new PriceBar(new DateOnly(2024, 1, 1).AddDays(i), c, c, c, c, 0)).ToList();
        var steps = RulesRunner.Steps(new BearRules(bars, new BearParams()), bars, new StepPlan(3));
        var days = new List<DayEvaluation>();
        while (steps.Next < bars.Count)
        {
            days.Add(steps.Step());
            if (days.Count == 128) steps.Refuse();
        }

        var buys = days.Select((d, i) => (d, i)).Where(x => x.d.NewBuy).Select(x => (x.i, x.d.StepNo)).ToList();
        Assert.Equal([(127, 1), (128, 1), (138, 2), (148, 3)], buys);
    }

    [Fact]
    public void A_step_taken_back_waits_while_the_price_is_below_the_bounce_line()
    {
        // The first step signals on day 127 and isn't bought; the price then falls below the bounce line (78.75) for 5 days: no
        // signal until it is back above it, on day 133.
        decimal[] closes = [.. Enumerable.Repeat(100m, 126), 75m, 80m, .. Enumerable.Repeat(76m, 5), .. Enumerable.Repeat(80m, 5)];
        var bars = closes.Select((c, i) => new PriceBar(new DateOnly(2024, 1, 1).AddDays(i), c, c, c, c, 0)).ToList();
        var steps = RulesRunner.Steps(new BearRules(bars, new BearParams()), bars, new StepPlan(3));
        var days = new List<DayEvaluation>();
        while (steps.Next < bars.Count)
        {
            days.Add(steps.Step());
            if (days.Count == 128) steps.Refuse();
        }

        Assert.Equal([127, 133], days.Select((d, i) => (d, i)).Where(x => x.d.NewBuy).Select(x => x.i));
    }

    [Theory]
    [InlineData(40, 42, true)] // A further fall to 40 lowers the bounce line to 42: the step signals there.
    [InlineData(100, 100, false)] // Back at the peak with nothing bought: the drop is over, no signal.
    public void A_first_step_taken_back_follows_a_new_low_and_ends_at_the_peak(int dip, int recovery, bool signals)
    {
        // The first step signals on day 127 and isn't bought; then the price goes to `dip` for 5 days and to `recovery` after.
        decimal[] closes = [.. Enumerable.Repeat(100m, 126), 75m, 80m, .. Enumerable.Repeat((decimal)dip, 5), .. Enumerable.Repeat((decimal)recovery, 5)];
        var bars = closes.Select((c, i) => new PriceBar(new DateOnly(2024, 1, 1).AddDays(i), c, c, c, c, 0)).ToList();
        var steps = RulesRunner.Steps(new BearRules(bars, new BearParams()), bars, new StepPlan(3));
        var days = new List<DayEvaluation>();
        while (steps.Next < bars.Count)
        {
            days.Add(steps.Step());
            if (days.Count == 128) steps.Refuse();
        }

        Assert.Equal(signals ? [127, 133] : [127], days.Select((d, i) => (d, i)).Where(x => x.d.NewBuy).Select(x => x.i));
        if (!signals) Assert.Equal(RuleStatus.NotCandidate, days[^1].Status);
    }
}
