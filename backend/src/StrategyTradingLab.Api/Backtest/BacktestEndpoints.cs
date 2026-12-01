using Microsoft.AspNetCore.Http.HttpResults;
using Microsoft.EntityFrameworkCore;
using StrategyTradingLab.Api.Auth;
using StrategyTradingLab.Api.Data;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Backtest;

/// <summary>
/// /admin/backtest, for the owner (the admin group's policy): runs one backtest in the request (ROADMAP item 54), and saves a strategy's
/// own test settings.
/// </summary>
public static class BacktestEndpoints
{
    public static void MapBacktest(RouteGroupBuilder admin)
    {
        admin.MapPost("/backtest", async Task<Results<Ok<BacktestRun>, BadRequest<string>, Conflict<string>>> (BacktestRequest request, BacktestRunner runner,
            CancellationToken cancellationToken) =>
        {
            try
            {
                return TypedResults.Ok(await runner.RunAsync(request, cancellationToken));
            }
            catch (BacktestRunException error) when (error.MissingData)
            {
                return TypedResults.Conflict(error.Message);
            }
            catch (BacktestRunException error)
            {
                return TypedResults.BadRequest(error.Message);
            }
        })
        .WithSummary("Runs one backtest: the rules over the test draft, a list, one stock or an index fund, with the test's money; kept by its key.");

        admin.MapPut("/backtest/defaults/{strategyId:guid}", async Task<Results<Ok<BacktestDefaults>, NotFound, BadRequest<string>>> (Guid strategyId,
            BacktestDefaults defaults, AppDbContext db, Sessions sessions, TemplateStore templates, CancellationToken cancellationToken) =>
        {
            var user = await sessions.RequiredAsync(cancellationToken);
            // Locked first, so a template version's move of its test settings (TemplateFollow) goes before or after, never in between.
            await using var transaction = await db.Database.BeginTransactionAsync(cancellationToken);
            if (!await db.LockStrategyAsync(strategyId, user.Id, cancellationToken)) return TypedResults.NotFound();
            var strategy = await db.Strategies.SingleAsync(s => s.Id == strategyId, cancellationToken);
            // Against the version it follows: a cleared value takes that version's, and the ranges are checked as a test of it is.
            var template = await templates.VersionAsync(strategy.TemplateKey, strategy.DefaultsVersion, cancellationToken);
            if (template.TestDefaults is not { } version) return TypedResults.NotFound();
            var saved = defaults.Saved(version, strategy.Budget);
            // As its test will open on them: the money left to its budget filled in.
            var opens = saved.WithMoney(strategy.Budget);
            if (opens.Error(template) is { } error) return TypedResults.BadRequest(error);
            strategy.BacktestDefaults = saved.ToJson();
            await db.SaveChangesAsync(cancellationToken);
            await transaction.CommitAsync(cancellationToken);
            return TypedResults.Ok(opens);
        })
        .WithSummary("Saves a strategy's own test settings, and answers with what its backtest now opens on.");
    }
}
