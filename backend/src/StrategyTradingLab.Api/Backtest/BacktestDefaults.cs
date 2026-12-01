using System.Text.Json;
using StrategyTradingLab.Api.Templates;
using StrategyBudget = StrategyTradingLab.Api.Data.Entities.Budget;

namespace StrategyTradingLab.Api.Backtest;

/// <summary>
/// Test settings: the years, money and costs a backtest takes where the test leaves them out. Which stocks a test runs on (the draft,
/// the list, one stock, the fund) is the test's mode, not a setting; the rules and currency stay the strategy's or the template's.
/// <list type="bullet">
/// <item>A template version's (<see cref="Template.TestDefaults"/>, /admin/templates): every field filled in (no amount per trade and
/// trades for an all-in template); version 1 holds the code's (<see cref="Of"/>).</item>
/// <item>A strategy's (<c>strategies.backtest_defaults</c>, the Backtest page's <i>Save as defaults</i>, owner only): the years, the
/// period, the fee and the spread always filled in, from the version it follows and moved with it as its rules are
/// (<see cref="Follow"/>) unless the user changed them; the money only where the owner set a test's own, null for the strategy's own
/// budget (<see cref="WithMoney"/>).</item>
/// </list>
/// </summary>
public record BacktestDefaults(int? Years = null, int? PeriodYears = null, decimal? Budget = null, decimal? AmountPerTrade = null,
    int? MaxTrades = null, decimal? MonthlyLimit = null, decimal? FeePct = null, decimal? SpreadPct = null)
{
    public JsonDocument ToJson() => JsonSerializer.SerializeToDocument(this, JsonSerializerOptions.Web);

    public static BacktestDefaults? From(JsonDocument? json) => json?.Deserialize<BacktestDefaults>(JsonSerializerOptions.Web);

    /// <summary>Why these can't be saved for <paramref name="template"/>, or null: the ranges a test is held to.</summary>
    public string? Error(Template template)
    {
        // Over the test draft, which a strategy's backtest opens on: the years must be a multiple of the period.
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

    /// <summary>A new strategy's: the years, the period, the fee and the spread of <paramref name="version"/>'s; its money is its own.</summary>
    public static BacktestDefaults ForStrategy(BacktestDefaults version) =>
        new(version.Years, version.PeriodYears, FeePct: version.FeePct, SpreadPct: version.SpreadPct);

    /// <summary>
    /// A strategy's after its template moved from <paramref name="from"/> to <paramref name="to"/>: each value still the old version's
    /// takes the new one, a value the user changed stays. The years and the period go together (the years a multiple of the period).
    /// </summary>
    public BacktestDefaults Follow(BacktestDefaults from, BacktestDefaults to)
    {
        var pair = Years == from.Years && PeriodYears == from.PeriodYears;
        return this with
        {
            Years = pair ? to.Years : Years,
            PeriodYears = pair ? to.PeriodYears : PeriodYears,
            FeePct = FeePct == from.FeePct ? to.FeePct : FeePct,
            SpreadPct = SpreadPct == from.SpreadPct ? to.SpreadPct : SpreadPct,
        };
    }

    /// <summary>
    /// These as a strategy saves them from its Backtest page: a cleared period, fee or spread takes <paramref name="version"/>'s (the
    /// version it follows), cleared years the version's rounded down to a multiple of the period, and a money value equal to the
    /// strategy's own is left out, so its test keeps following its budget.
    /// </summary>
    public BacktestDefaults Saved(BacktestDefaults version, StrategyBudget money)
    {
        var period = PeriodYears ?? version.PeriodYears;
        var years = Years ?? (PeriodYears is { } p && p > 0 ? Math.Max(p, (version.Years ?? p) / p * p) : version.Years);
        var own = WithMoney(new BacktestDefaults(), money);
        static T? Unless<T>(T? value, T? same) where T : struct => Nullable.Equals(value, same) ? null : value;
        return new(years, period, Unless(Budget, own.Budget),
            Unless(AmountPerTrade, own.AmountPerTrade), Unless(MaxTrades, own.MaxTrades), Unless(MonthlyLimit, own.MonthlyLimit),
            FeePct ?? version.FeePct, SpreadPct ?? version.SpreadPct);
    }

    /// <summary>These with the money they leave out filled in from the strategy's budget: what its backtest opens on.</summary>
    public BacktestDefaults WithMoney(StrategyBudget money) => WithMoney(this, money);

    static BacktestDefaults WithMoney(BacktestDefaults saved, StrategyBudget money) => saved with
    {
        Budget = saved.Budget ?? money.Amount,
        AmountPerTrade = saved.AmountPerTrade ?? money.Step,
        MaxTrades = saved.MaxTrades ?? money.MaxSteps,
        // No limit is the budget (as the page's test has it), and a limit never above the budget.
        MonthlyLimit = saved.MonthlyLimit ?? Math.Min(money.MonthlyLimit ?? money.Amount, money.Amount),
    };
}
