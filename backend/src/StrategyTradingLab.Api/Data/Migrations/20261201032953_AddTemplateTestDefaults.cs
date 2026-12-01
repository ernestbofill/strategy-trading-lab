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

            migrationBuilder.AddColumn<int>(
                name: "started_version",
                table: "strategies",
                type: "integer",
                nullable: false,
                defaultValue: 0);

            // Every strategy so far follows the version it started from.
            migrationBuilder.Sql("UPDATE strategies SET started_version = defaults_version;");

            // Every version's test settings in full: the code's (BacktestDefaults.Of), which versions had until now. A test asserts
            // version 1 equals them (TemplateVersionTests).
            migrationBuilder.Sql("""
                UPDATE template_versions SET backtest_defaults = (CASE template_key
                    WHEN 'dip' THEN '{"years": 16, "periodYears": 4, "budget": 6000, "amountPerTrade": 100, "maxTrades": 5, "monthlyLimit": 400, "feePct": 0.1, "spreadPct": 0.1}'
                    WHEN 'comeback' THEN '{"years": 16, "periodYears": 4, "budget": 6000, "amountPerTrade": 200, "maxTrades": 2, "monthlyLimit": 400, "feePct": 0.1, "spreadPct": 0.1}'
                    WHEN 'bear' THEN '{"years": 16, "periodYears": 4, "budget": 3000, "amountPerTrade": 600, "maxTrades": 5, "monthlyLimit": 3000, "feePct": 0.1, "spreadPct": 0.1}'
                    WHEN 'trend' THEN '{"years": 16, "periodYears": 4, "budget": 3000, "amountPerTrade": null, "maxTrades": null, "monthlyLimit": 3000, "feePct": 0.1, "spreadPct": 0.1}'
                    END)::jsonb
                WHERE template_key IN ('dip', 'comeback', 'bear', 'trend');
                """);

            // Every strategy that can be backtested gets its test settings in full: the years, period, fee and spread it saved, else
            // the version's (the code's so far). A list's saved years left out are the draft's, the largest multiple of the period up
            // to 16. Its test's money stays only where it differs from its own budget (null: its budget).
            migrationBuilder.Sql("""
                UPDATE strategies SET backtest_defaults = jsonb_build_object(
                    'years', COALESCE((backtest_defaults->>'years')::int,
                        16 / COALESCE((backtest_defaults->>'periodYears')::int, 4) * COALESCE((backtest_defaults->>'periodYears')::int, 4)),
                    'periodYears', COALESCE((backtest_defaults->>'periodYears')::int, 4),
                    'budget', NULLIF((backtest_defaults->>'budget')::numeric, budget_amount),
                    'amountPerTrade', NULLIF((backtest_defaults->>'amountPerTrade')::numeric, budget_step),
                    'maxTrades', NULLIF((backtest_defaults->>'maxTrades')::int, budget_max_steps),
                    'monthlyLimit', NULLIF((backtest_defaults->>'monthlyLimit')::numeric,
                        LEAST(COALESCE(budget_monthly_limit, budget_amount), budget_amount)),
                    'feePct', COALESCE((backtest_defaults->>'feePct')::numeric, 0.1),
                    'spreadPct', COALESCE((backtest_defaults->>'spreadPct')::numeric, 0.1))
                WHERE template_key IN ('dip', 'comeback', 'bear', 'trend');
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "backtest_defaults",
                table: "template_versions");

            migrationBuilder.DropColumn(
                name: "started_version",
                table: "strategies");
        }
    }
}
