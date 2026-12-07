using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace StrategyTradingLab.Api.Data.Migrations
{
    /// <summary>
    /// *Bear markets*' drop defaults to 25% (Ernest, 2026-12-07, research-bear/). Its saved defaults still at the old 20 move to
    /// 25; one the owner changed stays. Running strategies keep their own.
    /// </summary>
    public partial class BearTwentyFivePctDefault : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE template_versions
                SET defaults = jsonb_set(defaults, '{drawdownPct}', '25')
                WHERE template_key = 'bear' AND (defaults->>'drawdownPct')::numeric = 20;
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE template_versions
                SET defaults = jsonb_set(defaults, '{drawdownPct}', '20')
                WHERE template_key = 'bear' AND (defaults->>'drawdownPct')::numeric = 25;
                """);
        }
    }
}
