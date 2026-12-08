namespace StrategyTradingLab.Api.Engine;

/// <summary>
/// The days a strategy already checked for a stock, up to <paramref name="Until"/>: the replay acts on what was recorded for them,
/// not on what the rules say now. A changed rule, setting or price history gives those days no new signal (decisions, 2026-10-23),
/// so the rules mustn't hold a step no signal stands for, nor drop one that was signalled. The rules count only the buys made
/// (Ernest, 2026-12-05): a buy the budget held back (no signal), or a buy signal skipped or missed (<see cref="DroppedBuys"/>),
/// doesn't count, so a window still open signals it again.
/// </summary>
/// <param name="Buys">The days with a buy signal: the signal stands (unless skipped or missed), so its window gives no second one while it stays open.</param>
/// <param name="Sells">The days with a sell signal.</param>
public sealed record CheckedDays(DateOnly Until, IReadOnlySet<DateOnly> Buys, IReadOnlySet<DateOnly> Sells)
{
    /// <summary>
    /// The days of buy signals skipped or missed, in either mode (a Simulation's buy is missed when its stock was removed before the
    /// trade): not bought, so they don't count.
    /// </summary>
    public IReadOnlySet<DateOnly> DroppedBuys { get; init; } = new HashSet<DateOnly>();

    /// <summary>
    /// Manual: the days of the buy and sell signals the user did. Only these are bought or sold at the next open; a signal skipped,
    /// missed or still waiting buys and sells nothing (Ernest, 2026-11-24). A new signal on a day not checked yet waits for the user,
    /// so it buys nothing either. Null for a simulation: the rules act on every signal.
    /// </summary>
    public UserDid? Done { get; init; }
}

/// <summary>The days of a Manual strategy's buy and sell signals the user did (<see cref="CheckedDays.Done"/>).</summary>
public sealed record UserDid(IReadOnlySet<DateOnly> Buys, IReadOnlySet<DateOnly> Sells);

/// <summary>
/// Runs a template's rules over an asset's history, day by day, as the POC's backtest does: a signal on day D is
/// acted on at day D+1's open, and the cooldown counts from that day. A Manual strategy acts only on the signals the user did
/// (<see cref="CheckedDays.Done"/>), so its position is the user's. The rules decide each day's status (<see cref="IBuyRules"/>);
/// this keeps the position, the cooldown and the step numbers, as the POC's <c>Strategy.step</c> does. Pure: bars in, evaluations out.
/// </summary>
public static class RulesRunner
{
    static readonly IReadOnlyDictionary<string, object> NoFacts = new Dictionary<string, object>();

    /// <summary>
    /// Evaluates the days from index <paramref name="from"/> on, as the POC's backtest starts a strategy fresh on its start day:
    /// the indicators read the earlier history, but the earlier days are not evaluated and no state is built from them.
    /// </summary>
    /// <param name="boughtBeforeLast">
    /// A step bought on that day (the next open, still to come) before the last day is decided, on top of what that day does: the
    /// last day then reads as it will once its buy signal's step is bought, the next steps and the cooldown from its close. The
    /// stock page shows it as soon as the step is taken (Ernest, 2026-11-12), instead of the signal's own checks until the next check.
    /// </param>
    /// <param name="checkedDays">The days already checked, which follow their recorded signals (<see cref="CheckedDays"/>); null: the rules decide every day.</param>
    public static IReadOnlyList<DayEvaluation> Run(IBuyRules rules, IReadOnlyList<PriceBar> bars, StepPlan plan, int from = 0,
        DateOnly? boughtBeforeLast = null, CheckedDays? checkedDays = null)
    {
        var steps = Steps(rules, bars, plan, from, checkedDays);
        var results = new List<DayEvaluation>(Math.Max(bars.Count - steps.Next, 0));
        while (steps.Next < bars.Count) results.Add(steps.Step(steps.Next == bars.Count - 1 ? boughtBeforeLast : null));
        return results;
    }

    /// <summary>
    /// The rules over one asset's history a day at a time (<see cref="Run"/>), for a caller that decides after each day whether its
    /// buy signal is bought: the backtest and the daily check, where the money decides (docs/backtest.md, *A signal with no money*).
    /// </summary>
    public static Stepper Steps(IBuyRules rules, IReadOnlyList<PriceBar> bars, StepPlan plan, int from = 0, CheckedDays? checkedDays = null)
    {
        if (rules.Length != bars.Count) throw new ArgumentException($"The rules cover {rules.Length} days but {bars.Count} bars were given.", nameof(bars));
        return new Stepper(new Machine(rules, plan, checkedDays), bars, Math.Max(from, 0));
    }

    /// <summary>One asset's rules, stepped a day at a time (<see cref="Steps"/>).</summary>
    public sealed class Stepper
    {
        readonly Machine machine;
        readonly IReadOnlyList<PriceBar> bars;

        internal Stepper(Machine machine, IReadOnlyList<PriceBar> bars, int from) => (this.machine, this.bars, Next) = (machine, bars, from);

        /// <summary>The index of the next day to step; the bars' count once every day is stepped.</summary>
        public int Next { get; private set; }

        /// <summary>The next day's evaluation, at its close.</summary>
        /// <param name="boughtOn">A step bought on that day before the day is decided (<see cref="Run"/>'s <c>boughtBeforeLast</c>).</param>
        public DayEvaluation Step(DateOnly? boughtOn = null)
        {
            var i = Next++;
            return machine.Step(i, bars[i].Date, boughtOn);
        }

        /// <summary>
        /// The last day's new buy signal is not bought (no money for it; a Manual one gets no signal either): the rules don't count it, and a window still open the next
        /// day gives the signal again, as for a signal nobody got. Bear markets takes its own step back (<see cref="DayContext.NotBought"/>).
        /// </summary>
        public void Refuse() => machine.Refuse();
    }

    /// <summary>
    /// The index the rules start from for a first day checked: the first bar on or after it. No bar from that day on (a price
    /// row revised away): the latest bar, never back to the start. <paramref name="bars"/> are oldest first and not empty.
    /// </summary>
    public static int StartIndex(IReadOnlyList<PriceBar> bars, DateOnly firstDay)
    {
        if (bars.Count == 0) throw new ArgumentException("No bars to start from.", nameof(bars));
        var start = bars.Count - 1;
        while (start > 0 && bars[start - 1].Date >= firstDay) start--;
        return start;
    }

    internal sealed class Machine(IBuyRules rules, StepPlan plan, CheckedDays? checkedDays)
    {
        RuleStatus? previous;
        int? previousStep;
        // Yesterday's status before the last Step, so a refused buy reads as no signal (Refuse).
        (RuleStatus? Status, int? Step) beforeLast;
        // The last day's new buy signal wasn't bought (refused, or a checked day without it): the next day tells the rules.
        bool notBought;
        // The last day gave a new buy signal, which Refuse can take back.
        bool newBuyLast;
        DateOnly? cooldownUntil;
        int stepsBought;
        DateOnly lastBuyDay;
        bool pendingBuy;
        bool pendingSell;
        DateOnly? lastDay;

        /// <summary>
        /// A signal recorded on <paramref name="day"/>, or since the bar before it: a revised price history can lose a signal's own bar,
        /// and the signal still counts on the next one.
        /// </summary>
        bool Recorded(IReadOnlySet<DateOnly> days, DateOnly day) => days.Any(d => d <= day && (lastDay is not { } prior || d > prior));

        /// <summary>A step is bought on <paramref name="day"/>: the cooldown counts from it.</summary>
        void Buy(DateOnly day)
        {
            stepsBought++;
            lastBuyDay = day;
            cooldownUntil = rules.CooldownDays > 0 ? day.AddDays(rules.CooldownDays) : null;
        }

        /// <summary>The last day's buy signal isn't bought: as a signal nobody got, the rules don't count it (<see cref="Stepper.Refuse"/>).</summary>
        public void Refuse()
        {
            if (!newBuyLast) return;
            newBuyLast = false;
            pendingBuy = false;
            (previous, previousStep) = beforeLast;
            notBought = true;
        }

        /// <param name="boughtOn">A step bought on that day besides yesterday's action, before today is decided (<see cref="Run"/>).</param>
        public DayEvaluation Step(int i, DateOnly day, DateOnly? boughtOn = null)
        {
            // 1) Yesterday's signal is acted on at today's open: a step is bought (or the position is sold), and the cooldown starts today.
            var actedNow = pendingBuy || pendingSell;
            if (pendingBuy)
            {
                Buy(day);
                pendingBuy = false;
            }
            else if (pendingSell)
            {
                stepsBought = 0;
                cooldownUntil = rules.CooldownDays > 0 ? day.AddDays(rules.CooldownDays) : null;
                pendingSell = false;
            }
            if (boughtOn is { } extra)
            {
                actedNow = true;
                Buy(extra);
            }

            // 2) Today's evaluation, at the close.
            if (i + 1 < rules.MinHistory)
            {
                previous = RuleStatus.NotEnoughData;
                previousStep = null;
                // A signal from when the rules needed less history (a longer setting since) still counts.
                var earlyBuy = checkedDays is { } early && day <= early.Until && Recorded(early.Buys, day);
                var earlySell = checkedDays is { } e && day <= e.Until && Recorded(e.Sells, day);
                var did = checkedDays?.Done;
                pendingBuy |= earlyBuy && (did is null || Recorded(did.Buys, day));
                pendingSell |= earlySell && (did is null || Recorded(did.Sells, day));
                newBuyLast = false;
                lastDay = day;
                return new DayEvaluation(day, RuleStatus.NotEnoughData, null, earlyBuy, null, NoFacts, NewSell: earlySell);
            }

            var cooling = cooldownUntil is { } until && day < until;
            var context = new DayContext(day, previous, stepsBought, lastBuyDay, actedNow,
                Cooling: cooling, Full: stepsBought >= plan.MaxSteps, MaxSteps: plan.MaxSteps, CooldownUntil: cooldownUntil, NotBought: notBought);
            notBought = false;
            var decision = rules.Decide(i, context);
            int? step = decision.Status == RuleStatus.BuySignal
                ? (decision.StepNo ?? Math.Clamp(stepsBought + 1, 1, plan.MaxSteps))
                : null;
            var newBuy = step is not null && (previous != RuleStatus.BuySignal || previousStep != step || (actedNow && !cooling));
            var newSell = decision.Status == RuleStatus.SellSignal && (previous != RuleStatus.SellSignal || (actedNow && !cooling));
            var unsignalled = false;
            // What is bought or sold at the next open: every signal, or for a Manual strategy only those the user did.
            var (buys, sells) = checkedDays?.Done is null ? (newBuy, newSell) : (false, false);
            if (checkedDays is { } past && day <= past.Until)
            {
                // A day already checked: its recorded signals are what happened.
                var wanted = (Buy: newBuy, Sell: newSell);
                newBuy = Recorded(past.Buys, day);
                newSell = Recorded(past.Sells, day);
                // A buy the rules call for with no signal (the budget held it back, or the rules changed since), or a Manual one the user
                // skipped or missed: not bought, so it doesn't count.
                notBought = (wanted.Buy && !newBuy) || (Recorded(past.DroppedBuys, day) && !(past.Done is { } user && Recorded(user.Buys, day)));
                unsignalled = notBought || (wanted.Sell && !newSell);
                (buys, sells) = past.Done is { } done ? (Recorded(done.Buys, day), Recorded(done.Sells, day)) : (newBuy && !notBought, newSell);
            }
            // A buy not made isn't yesterday's signal either: a window still open the next day gives one then. One that stands (bought,
            // or a Manual one still waiting) is: its window gives no second signal while it stays open.
            beforeLast = (previous, previousStep);
            if (!unsignalled) (previous, previousStep) = (decision.Status, step);
            if (buys) pendingBuy = true;
            if (sells) pendingSell = true;
            newBuyLast = newBuy && !notBought;
            lastDay = day;
            return new DayEvaluation(day, decision.Status, step, newBuy, decision.Reason, decision.Facts, decision.WindowOpen, newSell)
                { Checks = decision.Checks, SellClosed = decision.SellClosed ?? decision.WindowOpen };
        }
    }
}
