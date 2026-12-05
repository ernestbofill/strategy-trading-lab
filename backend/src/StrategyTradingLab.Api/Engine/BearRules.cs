using System.Globalization;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Engine;

/// <summary>
/// Bear markets (POC Bear-market accumulation, <c>bear_accumulation</c>). Tracks its own cycle through four phases:
/// <c>normal</c> → <c>drawdown</c> (at least <c>DrawdownPct</c> below the recent <c>HighDays</c> high) → <c>accumulating</c>
/// (the first step once the close rebounds <c>ReboundPct</c> off the drop's low, then a step every <c>StepEveryDays</c>
/// trading days) → <c>done</c> once all steps are bought. Resets to <c>normal</c> when the price recovers the pre-drop high,
/// or, when <c>Rearm</c> is on and the drop is at least <c>HighDays</c> trading days old, rearms for a second leg down.
/// </summary>
public class BearRules : BuyRulesBase
{
    readonly BearParams p;
    readonly IReadOnlyList<decimal> close;
    readonly DateOnly[] dates;
    readonly decimal?[] recentHigh;

    string phase = "normal";
    int age;
    int sinceLast;
    decimal peak;
    decimal low;
    DateOnly? dropSince;
    int doneSteps;
    bool rearmed;
    DateOnly cycleStart;
    // The cycle before today's buy signal, to take it back when the buy isn't made (DayContext.NotBought); null on other days.
    (string Phase, int DoneSteps, int SinceLast)? beforeSignal;
    // A later step taken back is due again only while the buy window is open: from the bounce line up to the drop's peak.
    bool retrying;
    int firstDecided = -1;

    public BearRules(IReadOnlyList<PriceBar> bars, BearParams parameters) : base(bars.Count)
    {
        p = parameters;
        close = [.. bars.Select(b => b.Close)];
        dates = [.. bars.Select(b => b.Date)];
        recentHigh = Indicators.RollingHigh(close, p.HighDays);
    }

    public override int MinHistory => p.HighDays;

    public override int CooldownDays => 0;

    /// <summary>
    /// A drop already under way on the first day decided (a strategy's start day, a backtest's first day) keeps its low and start
    /// from the closes since the recent high: "+20% above the drop's low", not "0%" off the first day's close. A drop entered on a
    /// later day began during the run, so a run that saw the drop begin is unchanged. The bounce is still checked from the next
    /// day, so a first day already checked gives no signal that the replay would hold without one.
    /// </summary>
    void SeedFromUncheckedDays(int i, decimal high)
    {
        if (i != firstDecided) return;
        var threshold = high * (1 - p.DrawdownPct / 100);
        for (var j = i - 1; j > i - p.HighDays && j >= 0 && close[j] < high; j--)
        {
            low = Math.Min(low, close[j]);
            if (close[j] <= threshold)
            {
                dropSince = dates[j];
                age = i - j;
            }
        }
    }

    protected override RuleDecision DecideDay(int i, DayContext day)
    {
        if (firstDecided < 0) firstDecided = i;
        if (recentHigh[i] is not { } high)
            return new RuleDecision(RuleStatus.NotEnoughData, $"Waiting for {p.HighDays} trading days of history.", new Dictionary<string, object>());

        // Yesterday's step wasn't bought (no money, or a Manual one skipped or missed): it doesn't count, so it is due again, while
        // the buy window is open.
        if (day.NotBought && beforeSignal is { } undo)
        {
            (phase, doneSteps, sinceLast) = undo;
            // The first step: the drop goes on, so its low still moves and a new bounce starts the cycle afresh. A later one waits.
            if (doneSteps == 0) phase = "drawdown";
            else retrying = true;
        }
        beforeSignal = null;

        var price = close[i];
        var count = Math.Max(1, day.MaxSteps);
        if (phase != "normal") age++;
        if (phase is "accumulating" or "done") sinceLast++;

        string? reason = null;
        var rearmedToday = false;
        if (phase == "done")
        {
            if (price >= peak)
            {
                phase = "normal";
                dropSince = null;
                reason = "Recovered its previous high: the cycle is complete.";
            }
            else if (p.Rearm && age >= p.HighDays)
            {
                // A long bear market that never recovered its old peak: the 6-month high has rolled
                // into post-crash prices, so watch for a fresh leg down from that lower high.
                phase = "normal";
                dropSince = null;
                rearmed = true;
                rearmedToday = true;
                reason = string.Create(CultureInfo.InvariantCulture,
                    $"The drop began {age} trading days ago and this cycle's buys are done: watching for a second leg (a new {p.DrawdownPct:0.##}% fall from the recent high) without waiting for the old high.");
            }
        }
        else if (phase == "normal" && rearmed && price >= peak)
        {
            rearmed = false;
        }

        if (phase == "normal" && !rearmedToday && price <= high * (1 - p.DrawdownPct / 100))
        {
            phase = "drawdown";
            peak = high;
            low = price;
            dropSince = dates[i];
            age = 0;
            rearmed = false;
            SeedFromUncheckedDays(i, high);
            reason = string.Create(CultureInfo.InvariantCulture,
                $"Fell {p.DrawdownPct:0.##}% or more from its recent high ({high:N2}).");
        }
        else if (phase == "drawdown" && price >= peak)
        {
            // Back at the drop's peak with no step bought (its first step was taken back): the drop is over.
            phase = "normal";
            dropSince = null;
        }
        else if (phase == "drawdown")
        {
            low = Math.Min(low, price);
            if (price >= low * (1 + p.ReboundPct / 100))
            {
                phase = "accumulating";
                doneSteps = 0;
                retrying = false;
                sinceLast = 0;
                cycleStart = day.Day;
            }
        }

        RuleStatus status;
        int? stepNo = null;
        if (phase == "normal")
        {
            status = RuleStatus.NotCandidate;
        }
        else if (phase == "drawdown")
        {
            status = RuleStatus.Watching;
        }
        else if (phase == "accumulating")
        {
            var due = doneSteps == 0 || sinceLast >= p.StepEveryDays;
            if (retrying && price >= peak)
            {
                // Back at the drop's peak before the step taken back was bought: the drop is over, the cycle ends with the steps made.
                phase = "done";
                retrying = false;
                status = RuleStatus.Holding;
            }
            else if (due && retrying && price < low * (1 + p.ReboundPct / 100))
            {
                // The step taken back waits for the price to come back above the bounce line.
                status = RuleStatus.Building;
            }
            else if (due)
            {
                beforeSignal = (phase, doneSteps, sinceLast);
                retrying = false;
                doneSteps++;
                sinceLast = 0;
                stepNo = doneSteps <= count ? doneSteps : null;
                if (doneSteps >= count) phase = "done";
                status = RuleStatus.BuySignal;
            }
            else
            {
                status = RuleStatus.Building;
            }
        }
        else
        {
            status = RuleStatus.Holding;
        }

        var bounceLine = low > 0 ? low * (1 + p.ReboundPct / 100) : price;
        var belowHighPct = Math.Round(Math.Max(0, -Indicators.PctFrom(price, high)), 2);
        var belowDropPeakPct = peak > 0 ? Math.Round(Math.Max(0, -Indicators.PctFrom(price, peak)), 2) : belowHighPct;
        var aboveLowPct = low > 0 ? Math.Round(Math.Max(0, Indicators.PctFrom(price, low)), 2) : 0m;
        var done = phase is "accumulating" or "done" || status == RuleStatus.BuySignal ? doneSteps : 0;
        var facts = new Dictionary<string, object>
        {
            ["belowHighPct"] = belowHighPct,
            ["belowDropPeakPct"] = belowDropPeakPct,
            ["aboveLowPct"] = aboveLowPct,
            ["doneSteps"] = done,
            // In a drawdown, how far the price still has to bounce to reach the first step ("close to the line").
            ["distancePct"] = phase == "drawdown"
                ? Math.Round(Math.Max(0, Indicators.PctFrom(bounceLine, price)), 2)
                : belowHighPct,
        };
        if (done > 0) facts["cycleStart"] = cycleStart.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
        var windowOpen = status == RuleStatus.BuySignal
            || (phase is "accumulating" or "done" && price >= bounceLine);
        var inDrop = phase != "normal";
        if (inDrop && dropSince is { } ds) facts["candidateSince"] = ds.ToString("yyyy-MM-dd");
        var dropPct = inDrop ? belowDropPeakPct : belowHighPct;
        var dropLevel = Math.Round(inDrop ? peak : high, 2);
        var bounced = inDrop && phase != "drawdown";
        var dropProgress = RuleCheck.ProgressOf(dropPct, p.DrawdownPct);
        var bounceProgress = RuleCheck.ProgressOf(aboveLowPct, p.ReboundPct);
        List<RuleCheck> checks =
        [
            new("drop", CheckGroup.Candidate, inDrop, dropPct, p.DrawdownPct, Level: dropLevel,
                Progress: inDrop ? Math.Max(1m, dropProgress ?? 1m) : dropProgress, Date: inDrop ? dropSince : null),
            inDrop
                ? new("bounce", CheckGroup.Buy, bounced, aboveLowPct, p.ReboundPct,
                    Level: Math.Round(bounceLine, 2), EndLevel: Math.Round(low, 2),
                    Progress: bounced ? Math.Max(1m, bounceProgress ?? 1m) : bounceProgress)
                : new("bounce", CheckGroup.Buy, false, null, p.ReboundPct),
            phase == "accumulating" && status != RuleStatus.BuySignal
                ? new("pace", CheckGroup.Next, false, sinceLast, p.StepEveryDays,
                    Progress: RuleCheck.ProgressOf(sinceLast, p.StepEveryDays))
                : phase == "done" || (phase == "accumulating" && status == RuleStatus.BuySignal && doneSteps > 1)
                    ? new("pace", CheckGroup.Next, true, p.StepEveryDays, p.StepEveryDays, Progress: 1,
                        Used: phase == "done" ? true : null)
                    : new("pace", CheckGroup.Next, false, null, p.StepEveryDays, Preview: true),
        ];
        return new RuleDecision(status, reason, facts, windowOpen, stepNo) { Checks = checks };
    }
}
