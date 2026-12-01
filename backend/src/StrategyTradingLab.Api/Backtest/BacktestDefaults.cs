using System.Text.Json;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Backtest;

/// <summary>
/// A strategy's own test settings, saved from the Backtest page's <i>Save as defaults</i> (owner only): the years, money and costs its
/// backtest opens on in place of the test defaults, and that <i>Reset</i> goes back to. Which stocks a test runs on (the draft, the list,
/// one stock, the fund) is the test's mode, not a setting, so it isn't saved; nor are the rules and currency, which stay the strategy's.
/// Null fields take the test defaults (<see cref="BacktestRunner.Resolve"/>): the template version's own (/admin/templates), else the
/// code's. Also a template version's own test settings (<see cref="Template.TestDefaults"/>), where null fields take the code's.
/// </summary>
public record BacktestDefaults(int? Years = null, int? PeriodYears = null, decimal? Budget = null, decimal? AmountPerTrade = null,
    int? MaxTrades = null, decimal? MonthlyLimit = null, decimal? FeePct = null, decimal? SpreadPct = null)
{
    public JsonDocument ToJson() => JsonSerializer.SerializeToDocument(this, JsonSerializerOptions.Web);

    public static BacktestDefaults? From(JsonDocument? json) => json?.Deserialize<BacktestDefaults>(JsonSerializerOptions.Web);

    /// <summary>Why these can't be saved for <paramref name="template"/>, or null: the ranges a test is held to.</summary>
    public string? Error(Template template)
    {
        // Over the test draft, which a strategy's backtest opens on: left out, the years are its 16, which the period must divide.
        var request = new BacktestRequest(template.Key, null, TestStocks.Draft, null, null, Years, PeriodYears, Budget, AmountPerTrade, MaxTrades,
            MonthlyLimit, FeePct, SpreadPct);
        try
        {
            BacktestRunner.Resolve(request, template);
            return null;
        }
        catch (BacktestRunException error)
        {
            return error.Message;
        }
    }

    /// <summary>What a test of <paramref name="template"/> over the test draft takes when it leaves everything out.</summary>
    public static BacktestDefaults Of(Template template)
    {
        var setup = BacktestRunner.Resolve(new BacktestRequest(template.Key), template);
        return new(setup.Years, setup.PeriodYears, setup.Budget, setup.AmountPerTrade, setup.AmountPerTrade is null ? null : setup.MaxTrades,
            setup.MonthlyLimit, setup.FeePct, setup.SpreadPct);
    }

    /// <summary>
    /// These for a strategy, less each value it would get anyway: its own money (as its backtest opens on it) or <paramref name="template"/>'s
    /// test settings. A value left out follows the template when the owner changes its test settings; only one the user changed stays.
    /// The years and the period go together (the years a multiple of the period): both stay, or both follow.
    /// </summary>
    public BacktestDefaults Unpinned(Template template, Data.Entities.Budget money)
    {
        if (Over(new(), template, money) is not { } baseline) return this;
        static T? Unless<T>(T? value, T? same) where T : struct => Nullable.Equals(value, same) ? null : value;
        var (years, period) = (Years ?? baseline.Years, PeriodYears ?? baseline.PeriodYears);
        var follow = years == baseline.Years && period == baseline.PeriodYears;
        return new(follow ? null : years, follow ? null : period, Unless(Budget, baseline.Budget),
            Unless(AmountPerTrade, baseline.AmountPerTrade), Unless(MaxTrades, baseline.MaxTrades), Unless(MonthlyLimit, baseline.MonthlyLimit),
            Unless(FeePct, baseline.FeePct), Unless(SpreadPct, baseline.SpreadPct));
    }

    /// <summary>
    /// What a strategy's backtest opens on: these, with what they leave out filled in from <paramref name="template"/>'s test settings and
    /// its own money; as saved when they can't be resolved (the page then says why).
    /// </summary>
    public BacktestDefaults Resolved(Template template, Data.Entities.Budget money) =>
        Over(this, template, money) is { } s ? new(s.Years, s.PeriodYears, s.Budget, s.AmountPerTrade, s.MaxTrades, s.MonthlyLimit, s.FeePct, s.SpreadPct) : this;

    /// <summary>A strategy's test over the draft: <paramref name="saved"/> over its own money and the template's test settings; null when refused.</summary>
    static BacktestSetup? Over(BacktestDefaults saved, Template template, Data.Entities.Budget money)
    {
        try
        {
            return BacktestRunner.Resolve(new BacktestRequest(template.Key, null, TestStocks.Draft, null, null, saved.Years, saved.PeriodYears,
                saved.Budget ?? money.Amount, saved.AmountPerTrade ?? money.Step, saved.MaxTrades ?? money.MaxSteps,
                saved.MonthlyLimit ?? money.MonthlyLimit ?? money.Amount, saved.FeePct, saved.SpreadPct), template);
        }
        catch (BacktestRunException)
        {
            return null;
        }
    }
}
