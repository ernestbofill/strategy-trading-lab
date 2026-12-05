using System.Text.Json;
using StrategyTradingLab.Api.Data;
using StrategyTradingLab.Api.Data.Entities;
using StrategyTradingLab.Api.Engine;
using StrategyTradingLab.Api.Evaluation;
using StrategyTradingLab.Api.Signals;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Strategies;

/// <summary>Where each stock of a strategy stands (spec: Strategy page), for the strategy page and the dashboard card's counts.</summary>
public static class StockStates
{
    /// <summary>A running strategy's followed stocks counted by pill, for its dashboard card.</summary>
    public static StockCounts CountsOf(Strategy strategy, Template template, StrategyBook book, IEnumerable<Signal> signals,
        IReadOnlyDictionary<(Guid, Guid), DailyEvaluation> latest, IReadOnlyDictionary<Guid, decimal>? aiScores)
    {
        var you = book.You(strategy);
        var own = signals.ToList();
        var used = own.BudgetUsed();
        var states = strategy.Assets.Where(a => a.IsFollowed).Select(a => StockStateOf(strategy, a.AssetId, false,
            latest.GetValueOrDefault((strategy.Id, a.AssetId)), [.. own.Where(s => s.AssetId == a.AssetId)], [.. you.Where(b => b.AssetId == a.AssetId)], book, used, aiScores))
            .ToList();
        bool Close(StockState s) => IsClose(strategy.TemplateKey, template.ClosePct, s.Status, s.Distance);
        return new StockCounts(
            states.Count(s => s.Status is StockStatus.WaitingForYou or StockStatus.Signal),
            states.Count(Close),
            states.Count(s => s.Status is StockStatus.Watching or StockStatus.OutOfTheMarket or StockStatus.NoBudget or StockStatus.MonthlyLimit && !Close(s)),
            states.Count(s => s.Status is StockStatus.Holding or StockStatus.Building or StockStatus.Done),
            states.Count(s => s.Status == StockStatus.NotCandidate));
    }

    /// <summary>
    /// Getting close: a candidate within <paramref name="closePct"/> of its buy rule. Bear markets' distance is above the low,
    /// not from a buy rule, so it is never close.
    /// </summary>
    public static bool IsClose(string templateKey, decimal closePct, StockStatus status, decimal? distance) =>
        status is StockStatus.Watching or StockStatus.OutOfTheMarket && templateKey != TemplateKeys.Bear
        && distance is > 0 && distance <= closePct;

    /// <summary>
    /// A buy rule the price went past (the comeback's chase limit, past the dip's zone): too late for this signal. A price
    /// window (a check with a level) unmet at its rounded bound is just past it: 18.04% is sent as 18% (the stock page's isPastMax).
    /// </summary>
    public static bool PastBuyRule(IReadOnlyList<RuleCheck> checks) =>
        checks.Any(c => c.Group == CheckGroup.Buy && c.Met == false && c.Value is { } value && c.Max is { } max
            && (value > max || (value == max && c.Level is not null)));

    /// <summary>Where a stock stands today: its pill, the steps and signal behind it, and how far the price is from the rules.</summary>
    public record StockState(StockStatus Status, int Steps, decimal? Distance, Signal? Signal, IReadOnlyList<RuleCheck> Checks);

    /// <summary>
    /// A stock's state from its latest evaluation, its signals and the trades the results count (spec: Strategy page). For an AI
    /// strategy, <paramref name="aiScores"/> holds the last round's scores (null for other templates).
    /// </summary>
    /// <param name="used">What all the strategy's signals use of its budget (<see cref="SignalBudget.BudgetUsed"/>), as the daily check counts it.</param>
    public static StockState StockStateOf(Strategy strategy, Guid assetId, bool removed, DailyEvaluation? evaluation, IReadOnlyList<Signal> own,
        IReadOnlyList<Buy> trades, StrategyBook book, decimal used, IReadOnlyDictionary<Guid, decimal>? aiScores)
    {
        var live = strategy.Mode == StrategyMode.Live;
        var maxSteps = strategy.Budget.MaxSteps;
        var waiting = own.Where(s => s.Status == SignalStatus.Waiting).OrderBy(s => s.SignalDate).FirstOrDefault();
        // A simulation's signal of the latest checked day is a SIGNAL until its own trade is in: the next open's, or at once for an
        // AI round (spec §5, F-007). Of several that day, the one still waiting.
        var todays = evaluation is null ? null : own.FirstOrDefault(s => s.SignalDate == evaluation.Date && !book.HasTrade(s.Id));
        var (doneSteps, cycleStart) = strategy.TemplateKey == TemplateKeys.Bear ? StrategyPage.BearCycle(evaluation?.Facts.RootElement) : default;
        // A simulation holds a step for every buy signal; a Manual strategy what the user bought: a step skipped or missed isn't held
        // (Ernest, 2026-11-24).
        var buySignals = own.Count(s => s.Side == TradeSide.Buy && (cycleStart is null || s.SignalDate >= cycleStart));
        var signalled = maxSteps is null
            ? (own.OrderBy(s => s.SignalDate).ThenBy(s => s.CreatedAt).LastOrDefault()?.Side == TradeSide.Buy ? 1 : 0)
            : doneSteps is { } done ? Math.Min(done, buySignals) : buySignals;
        var steps = maxSteps is null ? (Performance.Used(trades) > 0 ? 1 : 0)
            : strategy.TemplateKey == TemplateKeys.Bear && !live ? signalled
            : doneSteps == 0 ? 0
            : trades.Count(b => b.Side == TradeSide.Buy && (cycleStart is null || b.Date >= cycleStart));

        // Before an AI strategy's daily check has a verdict: watching once a round scored the stock, else not scored yet.
        var latestStatus = evaluation?.Status
            ?? (aiScores is null ? null : aiScores.ContainsKey(assetId) ? EvaluationStatus.Watching : EvaluationStatus.NotCandidate);
        var checks = evaluation is null ? [] : ChecksOf(evaluation.Facts);
        // Manual: a buy signal skipped or missed whose window is still open, until the next check signals it again: the day reads as a buy signal.
        var unbought = live ? own.Where(s => s.Side == TradeSide.Buy && s.Status is SignalStatus.Skipped or SignalStatus.Missed
            && (s.EndedOn is null || s.EndedOn > evaluation?.Date)).OrderBy(s => s.SignalDate).LastOrDefault() : null;
        var status = removed ? StockStatus.Removed : StrategyPage.WithCandidacy(
            StrategyPage.Status(strategy.Mode, latestStatus, waiting is not null, todays is not null, live ? steps : signalled, maxSteps, strategy.TemplateKey,
                unboughtSignal: unbought is not null), checks);
        // Held back while the budget still has room for a step: only the monthly limit's room, on the day it was held, can have held
        // it, as signals only add to what is used (ROADMAP item 57). A held step isn't counted: it signals once the month has room.
        if (status == StockStatus.NoBudget && strategy.Budget is { MonthlyLimit: not null, Step: { } step } budget && used + step <= budget.Amount)
            status = StockStatus.MonthlyLimit;
        // The row names the signal it stands for: waiting for the user, today's, or one the user skipped (or missed) while its window is open.
        var signal = status switch
        {
            StockStatus.WaitingForYou => waiting,
            StockStatus.Signal => todays,
            StockStatus.Watching or StockStatus.OutOfTheMarket when latestStatus == EvaluationStatus.BuySignal => unbought,
            _ => null,
        };
        var distanceKey = strategy.TemplateKey == TemplateKeys.Bear && evaluation?.Status == EvaluationStatus.Watching ? "aboveLowPct" : "distancePct";
        var distance = evaluation?.Facts.RootElement.Number(distanceKey);
        return new StockState(status, steps, distance, signal, checks);
    }

    /// <summary>
    /// The latest check's Manual buy signal is done: its step is bought at the next open, so the page shows where the rules stand
    /// after it, its next steps and cooldown, without waiting for the next check. Null otherwise (a skip buys nothing).
    /// </summary>
    public static IReadOnlyList<RuleCheck>? ChecksAfterBuy(DailyEvaluation? evaluation, IReadOnlyList<Signal> own) =>
        evaluation is not null && own.Any(s => s.Side == TradeSide.Buy && s.SignalDate == evaluation.Date && s.Status == SignalStatus.Confirmed)
            && ChecksOf(evaluation.Facts, StrategyEvaluator.ChecksAfterBuyKey) is { Count: > 0 } afterBuy
            ? afterBuy : null;

    /// <summary>The rule checks a daily evaluation stored under <paramref name="key"/> (none before they were stored).</summary>
    public static IReadOnlyList<RuleCheck> ChecksOf(JsonDocument facts, string key = StrategyEvaluator.ChecksKey) =>
        facts.RootElement.ValueKind == JsonValueKind.Object && facts.RootElement.TryGetProperty(key, out var checks)
            && checks.ValueKind == JsonValueKind.Array
            ? checks.Deserialize<List<RuleCheck>>(JsonSerializerOptions.Web) ?? []
            : [];
}
