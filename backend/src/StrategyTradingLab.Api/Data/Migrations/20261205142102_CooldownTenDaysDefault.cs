using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace StrategyTradingLab.Api.Data.Migrations
{
    /// <summary>
    /// The cooldown's default is 10 calendar days for every template (Ernest, 2026-12-05). The comeback's and index trend's saved
    /// defaults still at the old 5 move to 10; one the owner changed stays. Running strategies keep their own.
    /// </summary>
    public partial class CooldownTenDaysDefault : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE template_versions
                SET defaults = jsonb_set(defaults, '{cooldownDays}', '10')
                WHERE template_key IN ('comeback', 'trend') AND (defaults->>'cooldownDays')::int = 5;
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE template_versions
                SET defaults = jsonb_set(defaults, '{cooldownDays}', '5')
                WHERE template_key IN ('comeback', 'trend') AND (defaults->>'cooldownDays')::int = 10;
                """);
        }
    }
}
