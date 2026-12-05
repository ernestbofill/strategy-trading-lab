using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace StrategyTradingLab.Api.Data.Migrations
{
    /// <summary>
    /// The comeback's buy line setting is <c>aboveLowPct</c>, was <c>aboveSma50Pct</c>: it is measured from the recent low since #234.
    /// Additive, so the previous release still reads the params stored before it if the deploy falls back to it (the migrations
    /// stay applied): the value is copied into the new key and the old one stays, as do the dip's <c>lowBeforePeakFrom</c> dates,
    /// which this release ignores (#270). Params this release writes have no old keys (accepted, <c>docs/decisions.md</c>). A settings save rewrites the params from the template's keys, which drops them; a later
    /// migration removes what's left. Down copies a value saved since back to the old key.
    /// </summary>
    public partial class DipLowRuleAndComebackAboveLow : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE strategies SET params = params || jsonb_build_object('aboveLowPct', params->'aboveSma50Pct')
                WHERE template_key = 'comeback' AND params ? 'aboveSma50Pct';
                UPDATE template_versions SET defaults = defaults || jsonb_build_object('aboveLowPct', defaults->'aboveSma50Pct')
                WHERE template_key = 'comeback' AND defaults ? 'aboveSma50Pct';
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE strategies SET params = (params - 'aboveLowPct') || jsonb_build_object('aboveSma50Pct', params->'aboveLowPct')
                WHERE template_key = 'comeback' AND params ? 'aboveLowPct';
                UPDATE template_versions SET defaults = (defaults - 'aboveLowPct') || jsonb_build_object('aboveSma50Pct', defaults->'aboveLowPct')
                WHERE template_key = 'comeback' AND defaults ? 'aboveLowPct';
                """);
        }
    }
}
