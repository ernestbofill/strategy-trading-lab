using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace StrategyTradingLab.Api.Data.Migrations
{
    /// <summary>
    /// Winners at a discount takes its low up to the peak's day for every strategy, with no date (#270): since #261 the daily
    /// replay follows the recorded signals on the days it already checked, so the rule can't move a past buy. The stored dates
    /// (<c>lowBeforePeakFrom</c>) go, and so does the comeback's <c>volumeOnRiseFrom</c>, which nothing reads since #271. The
    /// comeback's buy line setting is renamed from <c>aboveSma50Pct</c> to <c>aboveLowPct</c>: it is measured from the recent low
    /// since #234. Down renames it back; the removed dates don't come back (the old code reads a missing one as the POC's rule).
    /// </summary>
    public partial class DipLowRuleAndComebackAboveLow : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE strategies SET params = params - 'lowBeforePeakFrom' WHERE template_key = 'dip' AND params ? 'lowBeforePeakFrom';
                UPDATE strategies SET params = params - 'volumeOnRiseFrom' WHERE template_key = 'comeback' AND params ? 'volumeOnRiseFrom';
                UPDATE strategies
                SET params = (params - 'aboveSma50Pct') || jsonb_build_object('aboveLowPct', params->'aboveSma50Pct')
                WHERE template_key = 'comeback' AND params ? 'aboveSma50Pct';
                UPDATE template_versions
                SET defaults = (defaults - 'aboveSma50Pct') || jsonb_build_object('aboveLowPct', defaults->'aboveSma50Pct')
                WHERE template_key = 'comeback' AND defaults ? 'aboveSma50Pct';
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                UPDATE strategies
                SET params = (params - 'aboveLowPct') || jsonb_build_object('aboveSma50Pct', params->'aboveLowPct')
                WHERE template_key = 'comeback' AND params ? 'aboveLowPct';
                UPDATE template_versions
                SET defaults = (defaults - 'aboveLowPct') || jsonb_build_object('aboveSma50Pct', defaults->'aboveLowPct')
                WHERE template_key = 'comeback' AND defaults ? 'aboveLowPct';
                """);
        }
    }
}
