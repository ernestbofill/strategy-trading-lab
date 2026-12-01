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
    /// A version's defaults by setting key, as new strategies get them and "tuned" reads them (<see cref="TemplateStore.Effective"/>:
    /// the catalogue's when a saved one is refused since); the catalogue's for a version not stored.
    /// </summary>
    public static Dictionary<string, decimal> Defaults(Template tested, TemplateVersion? version) =>
        TemplateStore.Effective(tested, version).ParamsJson().RootElement.Numbers(tested.Settings.Select(s => s.Key));

    /// <summary>
    /// Moves the template's running strategies on another version to <paramref name="to"/>, saved with the caller's transaction,
    /// which holds the template's lock. <paramref name="versions"/> are the template's, the new one included.
    /// </summary>
    public static async Task<Followed> MoveAsync(AppDbContext db, Template tested, IReadOnlyList<TemplateVersion> versions, int to,
        CancellationToken cancellationToken)
    {
        var defaults = versions.ToDictionary(v => v.Version, v => Defaults(tested, v));
        // Locked before they are read, as a user's save of its settings locks first (StrategyLocks): neither overwrites the other.
        var ids = await db.Database.SqlQuery<Guid>($"""
            SELECT id AS "Value" FROM strategies
            WHERE template_key = {tested.Key} AND status = 'running' AND defaults_version <> {to}
            FOR NO KEY UPDATE
            """).ToListAsync(cancellationToken);
        var strategies = await db.Strategies.Where(s => ids.Contains(s.Id) && s.Status == StrategyStatus.Running).ToListAsync(cancellationToken);
        var kept = 0;
        foreach (var strategy in strategies)
        {
            var from = defaults.GetValueOrDefault(strategy.DefaultsVersion) ?? Defaults(tested, null);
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

    /// <summary>
    /// A new strategy's params and version, moved to the active version when they come from another (a tab opened before the owner
    /// saved one), in the caller's transaction. It takes the template's lock, so a save on /admin/templates goes before (and this
    /// catches up) or after (and moves it).
    /// </summary>
    public static async Task<(JsonDocument Params, int Version)> CatchUpAsync(AppDbContext db, string key, int version, JsonDocument parameters,
        CancellationToken cancellationToken)
    {
        await AdminTemplates.Lock(db, key, cancellationToken);
        var rows = await db.TemplateVersions.AsNoTracking().Where(v => v.TemplateKey == key && (v.Active || v.Version == version))
            .ToListAsync(cancellationToken);
        if (rows.FirstOrDefault(v => v.Active) is not { } active || active.Version == version || TemplateCatalog.Find(key) is not { } tested)
            return (parameters, version);
        var moved = Move(tested, parameters, Defaults(tested, rows.FirstOrDefault(v => v.Version == version)), Defaults(tested, active));
        return moved is null ? (parameters, version) : (moved, active.Version);
    }
}
