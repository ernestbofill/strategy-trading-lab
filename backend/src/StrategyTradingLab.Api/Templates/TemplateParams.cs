using System.ComponentModel.DataAnnotations;

namespace StrategyTradingLab.Api.Templates;

// What a strategy stores in strategies.params, one record per template (camelCase JSON).
// Defaults and ranges are the POC's (trading-strategies-bot, strategies/*.py), except the ranges of
// TrendDays, FloorDays and the AI params, which the POC doesn't have. These ranges are what the engine accepts; what the
// user can choose is narrower, the template's Settings (Advanced settings). Left out on purpose: the stop-loss and trailing stop (not in the product),
// the "getting close" alert threshold and the backtest's baseline. Day counts are trading days unless they say otherwise.

/// <summary>Winners at a discount (POC Leader pullback, <c>stage2_pullback</c>).</summary>
public record DipParams : IValidatableObject
{
    /// <summary>Proven growth: rose at least this % from its low.</summary>
    [Range(10, 500)] public decimal MinGainPct { get; init; } = 50;

    /// <summary>The low is measured over this many days (~8 months).</summary>
    [Range(60, 252)] public int GainDays { get; init; } = 168;

    /// <summary>
    /// From this day on the low is the lowest close up to the peak's day, so a fall after the peak is no rise; earlier days keep
    /// the POC's rule (the window's low, whatever the order). A strategy that ran before the rule existed has the day it came
    /// (set by migration), so the daily replay of its past, which rebuilds the steps it holds, reads as it did. Params stored
    /// without it keep the POC's rule for good (the default): a lost date must never rewrite a strategy's past. The template
    /// turns the rule on for new strategies (<c>TemplateCatalog.Dip</c>).
    /// </summary>
    public DateOnly LowBeforePeakFrom { get; init; } = DateOnly.MaxValue;

    /// <summary>Recent peak: the highest close of this many days.</summary>
    [Range(10, 120)] public int PeakDays { get; init; } = 60;

    /// <summary>The discount zone starts this % below the recent peak.</summary>
    [Range(0.5, 39)] public decimal ZoneStartPct { get; init; } = 5;

    /// <summary>The discount zone ends this % below the recent peak.</summary>
    [Range(2, 40)] public decimal ZoneEndPct { get; init; } = 15;

    /// <summary>The long trend: SMA of this many days, which must be rising.</summary>
    [Range(100, 300)] public int TrendDays { get; init; } = 200;

    /// <summary>The floor a healthy dip stays above: SMA of this many days.</summary>
    [Range(20, 100)] public int FloorDays { get; init; } = 50;

    /// <summary>Calendar days after a step before the next buy signal.</summary>
    [Range(0, 120)] public int CooldownDays { get; init; } = 10;

    public IEnumerable<ValidationResult> Validate(ValidationContext validationContext)
    {
        if (ZoneStartPct >= ZoneEndPct)
        {
            yield return new ValidationResult("The discount zone must start before it ends.",
                [nameof(ZoneStartPct), nameof(ZoneEndPct)]);
        }
        // The low is looked for up to the peak's day: a peak window as long as the low's could leave no day before the peak.
        if (PeakDays >= GainDays)
        {
            yield return new ValidationResult("The peak's days must be fewer than the low's.", [nameof(PeakDays), nameof(GainDays)]);
        }
    }
}

/// <summary>The comeback (POC Confirmed turnaround, <c>turnaround</c>).</summary>
public record ComebackParams
{
    /// <summary>Beaten down: at least this % below the 52-week high.</summary>
    [Range(5, 90)] public decimal DrawdownPct { get; init; } = 30;

    /// <summary>Beaten down also needs the price below its SMA 200.</summary>
    public bool BelowSma200 { get; init; } = true;

    /// <summary>Stays a candidate for this many days after it was last beaten down.</summary>
    [Range(0, 250)] public int CandidateDays { get; init; } = 60;

    /// <summary>The signal line: this % above the recent low.</summary>
    [Range(0, 50)] public decimal AboveSma50Pct { get; init; } = 10;

    /// <summary>The low the buy line is measured from: the lowest close of this many trading days.</summary>
    [Range(10, 250)] public int LowDays { get; init; } = 50;

    /// <summary>The 5-day average volume is at least this multiple of the 50-day.</summary>
    [Range(1, 5)] public decimal VolumeRatio { get; init; } = 1.2m;

    /// <summary>
    /// The first step only up to <c>AboveSma50Pct + MaxChasePct</c> above the recent low (+10% to +18% by default).
    /// </summary>
    [Range(0, 30)] public decimal MaxChasePct { get; init; } = 8;

    /// <summary>
    /// After the first step, one more while the close is above the last step's price, but at most this % above it: further
    /// above, it waits for a pullback (Ernest, 2026-12-05). The cooldown sets the pace.
    /// </summary>
    [Range(1, 30)] public decimal StepChasePct { get; init; } = 10;

    /// <summary>
    /// Calendar days after a step before the next buy signal: the next steps' only pace, so at least 1 (no comeback in
    /// production stored 0 when this changed, 2026-12-05).
    /// </summary>
    [Range(1, 120)] public int CooldownDays { get; init; } = 10;
}

/// <summary>Bear markets (POC Bear-market accumulation, <c>bear_accumulation</c>).</summary>
public record BearParams
{
    /// <summary>A bear market: this % below the recent high.</summary>
    [Range(5, 60)] public decimal DrawdownPct { get; init; } = 20;

    /// <summary>Recent high: the highest close of this many days (~6 months).</summary>
    [Range(20, 252)] public int HighDays { get; init; } = 126;

    /// <summary>The first step: this % above the lowest close since the drop.</summary>
    [Range(1, 30)] public decimal ReboundPct { get; init; } = 5;

    /// <summary>Days between steps (10 ≈ 2 weeks).</summary>
    [Range(1, 60)] public int StepEveryDays { get; init; } = 10;

    /// <summary>
    /// Once the cycle's steps are done and the drop is older than the recent-high period, a new
    /// fall from the recent high starts a new cycle without waiting for the old high.
    /// </summary>
    public bool Rearm { get; init; } = true;
}

/// <summary>Index trend (POC <c>index_trend</c>). All in, all out.</summary>
public record TrendParams : IValidatableObject
{
    /// <summary>The trend line: SMA of this many days.</summary>
    [Range(50, 300)] public int SmaDays { get; init; } = 200;

    /// <summary>Buy when the close is more than this % above the trend line, sell when this % below.</summary>
    [Range(0, 10)] public decimal BandPct { get; init; } = 3;

    /// <summary>
    /// The buy only up to this % above the trend line (+3% to +10% by default, Ernest, 2026-11-24): further above, the price
    /// got too expensive, so it waits for a pullback. Above <c>BandPct</c>. Null: no limit, as the POC (its golden tests).
    /// </summary>
    [Range(1, 40)] public decimal? MaxChasePct { get; init; } = 10;

    /// <summary>Calendar days after a signal before the next one (10 for every template, Ernest, 2026-12-05; the POC's 5).</summary>
    [Range(0, 120)] public int CooldownDays { get; init; } = 10;

    public IEnumerable<ValidationResult> Validate(ValidationContext validationContext)
    {
        // At or under the buy line the buy window would be empty: the strategy would never buy.
        if (MaxChasePct <= BandPct)
            yield return new ValidationResult("The chase limit must be above the buy line.", [nameof(MaxChasePct), nameof(BandPct)]);
    }
}

/// <summary>Your AI's top picks (new, no POC rules): the round's pace and what the prompt asks for.</summary>
public record AiParams : IValidatableObject
{
    /// <summary>The longest instructions an edited prompt may have.</summary>
    public const int MaxInstructions = 4000;

    /// <summary>An AI round every this many days.</summary>
    [Range(1, 60)] public int EveryDays { get; init; } = 14;

    /// <summary>How many top-scored stocks get a step per round.</summary>
    [Range(1, 5)] public int TopN { get; init; } = 1;

    /// <summary>What the AI reads (spec: "What the AI reads"): each source on adds a section and a column to the prompt.</summary>
    public bool News { get; init; } = true;
    public bool Mood { get; init; } = true;
    public bool Figures { get; init; } = true;

    /// <summary>The user's own instructions (Edit prompt); null for the suggested ones.</summary>
    [MaxLength(MaxInstructions)] public string? Instructions { get; init; }

    public IEnumerable<ValidationResult> Validate(ValidationContext validationContext)
    {
        if (!News && !Mood && !Figures)
            yield return new ValidationResult("At least one source stays on.", [nameof(News), nameof(Mood), nameof(Figures)]);
        if (Instructions is not null && string.IsNullOrWhiteSpace(Instructions))
            yield return new ValidationResult("Write the instructions, or reset to the suggested ones.", [nameof(Instructions)]);
    }
}
