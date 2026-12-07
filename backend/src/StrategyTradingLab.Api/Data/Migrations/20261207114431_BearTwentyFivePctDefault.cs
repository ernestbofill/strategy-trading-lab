using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace StrategyTradingLab.Api.Data.Migrations
{
    /// <summary>
    /// *Bear markets*' drop defaults to 25% for new strategies (Ernest, 2026-12-07, research-bear/). As saving on /admin/templates
    /// does: a new version, copied from the active one with the drop at 25, becomes active. Earlier versions stay as they were, so a
    /// strategy keeps comparing with the version it started from ("tuned"). The catalogue stays at the tested 20% (version 1).
    /// Only when the active version's drop is 20, so a drop the owner chose stays.
    /// </summary>
    public partial class BearTwentyFivePctDefault : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                DO $bear$
                DECLARE active_row template_versions%ROWTYPE;
                BEGIN
                    SELECT * INTO active_row FROM template_versions WHERE template_key = 'bear' AND active;
                    IF FOUND AND (active_row.defaults->>'drawdownPct')::numeric = 20 THEN
                        UPDATE template_versions SET active = false WHERE template_key = 'bear' AND version = active_row.version;
                        INSERT INTO template_versions (template_key, version, defaults, asset_ids, close_pct, active)
                        SELECT 'bear', max(version) + 1, jsonb_set(active_row.defaults, '{drawdownPct}', '25'), active_row.asset_ids,
                               active_row.close_pct, true
                        FROM template_versions WHERE template_key = 'bear';
                    END IF;
                END $bear$;
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Removes the version Up added while it is still the newest, active, at 25 and no strategy started from it; the version
            // it was copied from (the same values at 20) becomes active again.
            migrationBuilder.Sql("""
                DO $bear$
                DECLARE active_row template_versions%ROWTYPE;
                BEGIN
                    SELECT * INTO active_row FROM template_versions WHERE template_key = 'bear' AND active;
                    IF FOUND AND (active_row.defaults->>'drawdownPct')::numeric = 25 AND active_row.version > 1
                        AND active_row.version = (SELECT max(version) FROM template_versions WHERE template_key = 'bear')
                        AND NOT EXISTS (SELECT 1 FROM strategies WHERE template_key = 'bear' AND defaults_version = active_row.version) THEN
                        DELETE FROM template_versions WHERE template_key = 'bear' AND version = active_row.version;
                        UPDATE template_versions SET active = true WHERE template_key = 'bear' AND version = COALESCE(
                            (SELECT max(version) FROM template_versions
                             WHERE template_key = 'bear' AND defaults = jsonb_set(active_row.defaults, '{drawdownPct}', '20')),
                            active_row.version - 1);
                    END IF;
                END $bear$;
                """);
        }
    }
}
