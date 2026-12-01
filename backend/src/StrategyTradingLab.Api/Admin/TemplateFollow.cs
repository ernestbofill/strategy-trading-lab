using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using StrategyTradingLab.Api.Data;
using StrategyTradingLab.Api.Data.Entities;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Admin;

/// <summary>How many running strategies moved to the active version, and how many kept theirs (their own values clash with it).</summary>
public record Followed(int Moved, int Kept);

/// <summary>
/// Running strategies follow their template's active version (Ernest, 2026-12-01): when the owner saves a version or makes one
/// active, each setting a strategy still has at its version's default takes the new default; a setting the user changed stays.
/// A strategy whose own values and the new defaults together break a rule (a setting that must stay under another) keeps its version.
/// Stock lists, budgets and ended strategies don't change. Test settings follow by themselves: a strategy saves only those it changed
/// (<see cref="Backtest.BacktestDefaults.Unpinned"/>).
/// </summary>
public static class TemplateFollow
{
    /// <summary>
    /// <paramref name="current"/> params moved from the defaults <paramref name="from"/> to <paramref name="to"/>, or null when they
    /// can't be (a rule broken). A setting the params lack runs on what its absence means, never chosen: it takes the new default.
    /// </summary>
    public static JsonDocument? Move(Template tested, JsonDocument current, IReadOnlyDictionary<string, decimal> from, IReadOnlyDictionary<string, decimal> to)
    {
        var own = current.RootElement.Numbers(tested.Settings.Select(s => s.Key));
        var settings = tested.Settings.ToDictionary(s => s.Key,
            s => own.TryGetValue(s.Key, out var value) && value != from[s.Key] ? value : to[s.Key]);
        return TemplateSettings.Apply(tested, settings, (_, _) => { }, current: current);
    }

    /// <summary>
    /// Moves the template's running strategies on another version to <paramref name="to"/>, saved with the caller's transaction.
    /// <paramref name="versions"/> are the template's, the new one included.
    /// </summary>
    public static async Task<Followed> MoveAsync(AppDbContext db, Template tested, IReadOnlyList<TemplateVersion> versions, int to,
        CancellationToken cancellationToken)
    {
        var defaults = versions.ToDictionary(v => v.Version, v => AdminTemplates.Values(tested, v));
        var strategies = await db.Strategies
            .Where(s => s.TemplateKey == tested.Key && s.Status == StrategyStatus.Running && s.DefaultsVersion != to)
            .ToListAsync(cancellationToken);
        var kept = 0;
        foreach (var strategy in strategies)
        {
            // A version no longer stored reads as the catalogue's, as TemplateStore does.
            var from = defaults.GetValueOrDefault(strategy.DefaultsVersion) ?? AdminTemplates.Values(tested, null);
            if (Move(tested, strategy.Params, from, defaults[to]) is { } moved)
            {
                strategy.Params = moved;
                strategy.DefaultsVersion = to;
            }
            else kept++;
        }
        await db.SaveChangesAsync(cancellationToken);
        return new(strategies.Count - kept, kept);
    }
}
