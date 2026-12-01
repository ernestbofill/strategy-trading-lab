using System.Text.Json;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace StrategyTradingLab.Api.Data.Migrations
{
    /// <inheritdoc />
    public partial class AddTemplateTestDefaults : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<JsonDocument>(
                name: "backtest_defaults",
                table: "template_versions",
                type: "jsonb",
                nullable: true);

            // A strategy's saved test settings keep only what differs from what it gets anyway (BacktestDefaults.Unpinned): the
            // code's test defaults (no template has its own yet) and its own money, so the rest follows the template's from now on.
            // The tests resolve to the same values as before.
            migrationBuilder.Sql("""
                UPDATE strategies SET backtest_defaults = backtest_defaults
                    || CASE WHEN (backtest_defaults->>'years')::numeric = 16 THEN '{"years": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'periodYears')::numeric = 4 THEN '{"periodYears": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'feePct')::numeric = 0.1 THEN '{"feePct": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'spreadPct')::numeric = 0.1 THEN '{"spreadPct": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'budget')::numeric = budget_amount THEN '{"budget": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'amountPerTrade')::numeric = budget_step THEN '{"amountPerTrade": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'maxTrades')::numeric = budget_max_steps THEN '{"maxTrades": null}'::jsonb ELSE '{}'::jsonb END
                    || CASE WHEN (backtest_defaults->>'monthlyLimit')::numeric = LEAST(COALESCE(budget_monthly_limit, budget_amount), budget_amount)
                        THEN '{"monthlyLimit": null}'::jsonb ELSE '{}'::jsonb END
                WHERE backtest_defaults IS NOT NULL;
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "backtest_defaults",
                table: "template_versions");
        }
    }
}
