using Microsoft.EntityFrameworkCore;
using System.ComponentModel.DataAnnotations;
using System.Reflection;
using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using StrategyTradingLab.Api.Admin;
using StrategyTradingLab.Api.Backtest;
using StrategyTradingLab.Api.Templates;

namespace StrategyTradingLab.Api.Tests;

/// <summary>Advanced settings: each template's tunable rules, and the user's values over the tested defaults. No database.</summary>
public class TemplateSettingsTests
{
    static (JsonDocument? Params, Dictionary<string, string> Errors) Apply(Template template, Dictionary<string, decimal>? settings)
    {
        var errors = new Dictionary<string, string>();
        return (TemplateSettings.Apply(template, settings, (field, message) => errors[field] = message), errors);
    }

    [Fact]
    public void Every_setting_is_a_param_with_words_a_reachable_default_and_a_range_the_engine_accepts()
    {
        foreach (var template in TemplateCatalog.All)
        {
            var defaults = template.ParamsJson().RootElement;
            var texts = TemplateTexts.For(template, "en");
            foreach (var setting in template.Settings)
            {
                var label = $"{template.Key}.{setting.Key}";
                Assert.True(defaults.TryGetProperty(setting.Key, out var tested), label);
                var value = tested.GetDecimal();
                Assert.InRange(value, setting.Min, setting.Max);
                Assert.Equal(0, (value - setting.Min) % setting.Step);

                Assert.True(texts.Settings?.ContainsKey(setting.Key), label);
                // Exactly one: Advanced settings and /admin/templates fill a single value.
                Assert.Single(texts.Settings![setting.Key].Sentence.Split("{value}").Skip(1));
                Assert.Contains("{n}", texts.Settings[setting.Key].Value);

                // The screen's range stays inside the params' own [Range].
                var property = template.Params.GetType().GetProperties()
                    .Single(p => JsonNamingPolicy.CamelCase.ConvertName(p.Name) == setting.Key);
                var range = property.GetCustomAttribute<RangeAttribute>()!;
                Assert.True(setting.Min >= Convert.ToDecimal(range.Minimum) && setting.Max <= Convert.ToDecimal(range.Maximum), label);

                if (setting.Below is { } above) Assert.Contains(template.Settings, s => s.Key == above);
                if (setting.Group is { } group) Assert.True(texts.SettingGroups?.ContainsKey(group), $"{label} group {group}");
            }
        }
    }

    [Fact]
    public void Dip_in_winners_exposes_the_POCs_rules_grouped_by_candidate_signal_and_pace()
    {
        Assert.Equal(["minGainPct", "gainDays", "trendDays", "peakDays", "zoneStartPct", "zoneEndPct", "floorDays", "cooldownDays"],
            TemplateCatalog.Dip.Settings.Select(s => s.Key));
        Assert.Equal(["candidate", "candidate", "candidate", "signal", "signal", "signal", "signal", "pace"],
            TemplateCatalog.Dip.Settings.Select(s => s.Group));

        var (stored, errors) = Apply(TemplateCatalog.Dip, new() { ["minGainPct"] = 80, ["gainDays"] = 126, ["cooldownDays"] = 20 });
        Assert.Empty(errors);
        var dip = stored!.Deserialize<DipParams>(JsonSerializerOptions.Web)!;
        Assert.Equal((80m, 126, 20), (dip.MinGainPct, dip.GainDays, dip.CooldownDays));
        // A new strategy has STL's low rule from its first day. A running one keeps its own date through a save, and one stored
        // without the date keeps the POC's rule: the save must not turn the rule on over its past.
        Assert.Equal(DateOnly.MinValue, dip.LowBeforePeakFrom);
        DipParams Saved(string current) => TemplateSettings.Apply(TemplateCatalog.Dip, new Dictionary<string, decimal> { ["cooldownDays"] = 20 }, (_, _) => { },
            current: JsonDocument.Parse(current))!.Deserialize<DipParams>(JsonSerializerOptions.Web)!;
        Assert.Equal(new DateOnly(2026, 11, 17), Saved("""{"lowBeforePeakFrom":"2026-11-17"}""").LowBeforePeakFrom);
        Assert.Equal(DateOnly.MaxValue, Saved("""{"minGainPct":50}""").LowBeforePeakFrom);

        // The middle average is always the POC's 150 days (rule 01 says so): the floor stays under it and the long one over it.
        var floor = TemplateCatalog.Dip.Settings.Single(s => s.Key == "floorDays");
        var trend = TemplateCatalog.Dip.Settings.Single(s => s.Key == "trendDays");
        Assert.True(floor.Max < 150 && trend.Min > 150);

        // The low period moves in steps of 21 trading days (about a month).
        (_, errors) = Apply(TemplateCatalog.Dip, new() { ["gainDays"] = 130 });
        Assert.True(errors.ContainsKey("settings.gainDays"));
    }

    [Fact]
    public void Ride_the_long_trend_exposes_its_average_signal_band_and_cooldown()
    {
        Assert.Equal(["smaDays", "bandPct", "maxChasePct", "cooldownDays"], TemplateCatalog.Trend.Settings.Select(s => s.Key));

        var (stored, errors) = Apply(TemplateCatalog.Trend, new() { ["smaDays"] = 150, ["bandPct"] = 4 });

        Assert.Empty(errors);
        Assert.Equal(150, stored!.RootElement.GetProperty("smaDays").GetInt32());
        Assert.Equal(4, stored.RootElement.GetProperty("bandPct").GetDecimal());
        Assert.Equal(10, stored.RootElement.GetProperty("maxChasePct").GetDecimal());
        Assert.Equal(5, stored.RootElement.GetProperty("cooldownDays").GetInt32());
    }

    [Fact]
    public void No_settings_keep_the_tested_defaults()
    {
        var (stored, errors) = Apply(TemplateCatalog.Dip, null);

        Assert.Empty(errors);
        Assert.Equal(TemplateCatalog.Dip.ParamsJson().RootElement.GetRawText(), stored!.RootElement.GetRawText());
    }

    [Fact]
    public void Changed_settings_replace_only_their_defaults()
    {
        var (stored, errors) = Apply(TemplateCatalog.Dip, new() { ["zoneStartPct"] = 3, ["peakDays"] = 40 });

        Assert.Empty(errors);
        var json = stored!.RootElement;
        Assert.Equal(3, json.GetProperty("zoneStartPct").GetDecimal());
        Assert.Equal(40, json.GetProperty("peakDays").GetInt32());
        Assert.Equal(15, json.GetProperty("zoneEndPct").GetDecimal());
        Assert.Equal(10, json.GetProperty("cooldownDays").GetInt32());
    }

    [Theory]
    [InlineData("cooldownDays", 7)]  // off the 5-day steps
    [InlineData("nope", 5)]
    [InlineData("peakDays", 15)]     // under the minimum
    [InlineData("peakDays", 65)]     // over the maximum
    [InlineData("peakDays", 42)]     // off the 5-day steps
    [InlineData("zoneStartPct", 2.5)]
    public void A_setting_the_screen_does_not_offer_is_refused(string key, double value)
    {
        var (stored, errors) = Apply(TemplateCatalog.Dip, new() { [key] = (decimal)value });

        Assert.Null(stored);
        Assert.Contains($"settings.{key}", errors.Keys);
    }

    [Theory]
    [InlineData(20, 10)]
    [InlineData(10, 10)]
    public void A_zone_that_does_not_end_a_step_after_it_starts_is_refused(int start, int end)
    {
        var (stored, errors) = Apply(TemplateCatalog.Dip, new() { ["zoneStartPct"] = start, ["zoneEndPct"] = end });

        Assert.Null(stored);
        Assert.Contains("settings.zoneStartPct", errors.Keys);
    }

    [Fact]
    public void A_whole_number_written_with_a_decimal_point_is_accepted_for_a_day_count()
    {
        var (stored, errors) = Apply(TemplateCatalog.Dip, new() { ["peakDays"] = 40.0m, ["zoneEndPct"] = 12.0m });

        Assert.Empty(errors);
        Assert.Equal(40, stored!.RootElement.GetProperty("peakDays").GetInt32());
        Assert.Equal(12, stored.RootElement.GetProperty("zoneEndPct").GetDecimal());
    }

    [Fact]
    public void A_param_that_is_not_a_setting_is_refused()
    {
        // The comeback's "below its SMA 200" is a yes/no the screen has no control for.
        var (stored, errors) = Apply(TemplateCatalog.Comeback, new() { ["belowSma200"] = 0 });

        Assert.Null(stored);
        Assert.Contains("settings.belowSma200", errors.Keys);
    }

    [Fact]
    public void The_comeback_and_the_big_market_drop_expose_their_numeric_rules()
    {
        Assert.Equal(["drawdownPct", "candidateDays", "aboveSma50Pct", "lowDays", "volumeRatio", "maxChasePct", "stepEveryDays", "cooldownDays"],
            TemplateCatalog.Comeback.Settings.Select(s => s.Key));
        Assert.Equal(["drawdownPct", "highDays", "reboundPct", "stepEveryDays"], TemplateCatalog.Bear.Settings.Select(s => s.Key));

        // A decimal step: the volume ratio moves by 0.1.
        var (stored, errors) = Apply(TemplateCatalog.Comeback, new() { ["volumeRatio"] = 1.5m });
        Assert.Empty(errors);
        Assert.Equal(1.5m, stored!.Deserialize<ComebackParams>(JsonSerializerOptions.Web)!.VolumeRatio);
        (_, errors) = Apply(TemplateCatalog.Comeback, new() { ["volumeRatio"] = 1.25m });
        Assert.True(errors.ContainsKey("settings.volumeRatio"));
    }

    [Theory]
    [InlineData("smaDays", 55)]
    [InlineData("bandPct", 10.5)]
    public void Ride_refuses_values_outside_its_settings_steps(string key, double value)
    {
        var (stored, errors) = Apply(TemplateCatalog.Trend, new() { [key] = (decimal)value });

        Assert.Null(stored);
        Assert.Contains($"settings.{key}", errors.Keys);
    }

    [Fact]
    public void A_refused_setting_is_worded_in_the_users_language()
    {
        var template = TemplateCatalog.All.First(t => t.Settings.Count > 0);
        var setting = template.Settings[0];
        var bad = new Dictionary<string, decimal> { [setting.Key] = setting.Max + setting.Step };
        string? Refused(string locale)
        {
            var errors = new Dictionary<string, string>();
            TemplateSettings.Apply(template, bad, (field, message) => errors[field] = message, locale);
            return errors[$"settings.{setting.Key}"];
        }

        Assert.StartsWith("Use ", Refused("en"));
        Assert.StartsWith("Fes servir ", Refused("ca"));
    }
}

/// <summary>/admin/templates: template versions over the catalogue, and what the page refuses. Nothing is saved, as other tests start strategies from the same templates.</summary>
public class TemplateVersionTests(AdminFixture fixture) : IClassFixture<AdminFixture>
{
    static Data.Entities.TemplateVersion Version(string key, string defaults, List<Guid> assetIds, decimal closePct = Template.DefaultClosePct) =>
        new() { TemplateKey = key, Version = 2, Defaults = JsonDocument.Parse(defaults), AssetIds = assetIds, ClosePct = closePct, Active = true };

    [Fact]
    public void A_versions_defaults_list_and_getting_close_replace_the_catalogues()
    {
        var dip = TemplateCatalog.Dip;
        var stocks = new List<Guid> { TemplateAssets.Eaton.Id, TemplateAssets.Tesla.Id };
        var inUse = TemplateStore.Effective(dip, Version(dip.Key, """{"zoneEndPct": 12}""", stocks, 4.5m));
        Assert.Equal(12, ((DipParams)inUse.Params).ZoneEndPct);
        Assert.Equal(((DipParams)dip.Params).ZoneStartPct, ((DipParams)inUse.Params).ZoneStartPct);
        Assert.Equal(stocks, inUse.Watches.AssetIds);
        Assert.Equal(4.5m, inUse.ClosePct);
        Assert.Equal(2, inUse.DefaultsVersion);

        // A saved default the code no longer accepts leaves every default as the catalogue's; a fund template keeps one fund.
        Assert.Equal(dip.Params, TemplateStore.Effective(dip, Version(dip.Key, """{"zoneEndPct": 99}""", stocks)).Params);
        var trend = TemplateStore.Effective(TemplateCatalog.Trend, Version("trend", "{}", [TemplateAssets.Spy.Id]));
        Assert.Equal(new DefaultFund(TemplateAssets.Spy), trend.Watches);

        // A fund hidden since is left out: the catalogue's fund again.
        var hidden = TemplateStore.Effective(TemplateCatalog.Trend, Version("trend", "{}", [TemplateAssets.Spy.Id]), _ => false);
        Assert.Equal(TemplateCatalog.Trend.Watches, hidden.Watches);
    }

    [Fact]
    public void Running_strategies_follow_new_defaults_except_the_settings_their_users_changed()
    {
        var dip = TemplateCatalog.Dip;
        var v1 = TemplateFollow.Defaults(dip, null);
        var v2 = new Dictionary<string, decimal>(v1) { ["minGainPct"] = 60, ["cooldownDays"] = 20, ["zoneEndPct"] = 20 };
        // Tuned: the gain and the zone's start. A hidden param (the low rule's date) is the strategy's own.
        var current = JsonDocument.Parse("""{"minGainPct": 80, "zoneStartPct": 12, "zoneEndPct": 15, "cooldownDays": 10, "lowBeforePeakFrom": "2026-11-17"}""");
        var moved = TemplateFollow.Move(dip, current, v1, v2)!.Deserialize<DipParams>(JsonSerializerOptions.Web)!;
        Assert.Equal((80m, 12m, 20m, 20), (moved.MinGainPct, moved.ZoneStartPct, moved.ZoneEndPct, moved.CooldownDays));
        Assert.Equal(new DateOnly(2026, 11, 17), moved.LowBeforePeakFrom);
        // A setting the strategy lacks takes the new default.
        Assert.Equal(v2["gainDays"], moved.GainDays);

        // The user's zone start and a new zone end that ends before it: the strategy keeps its version.
        Assert.Null(TemplateFollow.Move(dip, current, v1, new Dictionary<string, decimal>(v1) { ["zoneEndPct"] = 10 }));
    }

    [Fact]
    public void A_versions_test_settings_come_between_the_tests_and_the_codes()
    {
        // A fund template's version limit as large as its budget is no limit: a test with more money isn't held to it.
        var bear = TemplateCatalog.Bear with { TestDefaults = new BacktestDefaults(16, 4, 3000, 600, 5, 3000, 0.1m, 0.1m) };
        Assert.Equal(10000, BacktestRunner.Resolve(new BacktestRequest(bear.Key, Budget: 10000), bear).MonthlyLimit);

        var dip = TemplateCatalog.Dip with { TestDefaults = new BacktestDefaults(Years: 8, PeriodYears: 2, Budget: 9000, FeePct: 0.2m) };
        var draft = BacktestRunner.Resolve(new BacktestRequest(dip.Key, FeePct: 0.3m), dip);
        Assert.Equal((8, 2, 9000m, 0.3m, BacktestRunner.DefaultMoney.SpreadPct), (draft.Years, draft.PeriodYears, draft.Budget, draft.FeePct, draft.SpreadPct));
        // One stock keeps its own: the latest period, and its trades' money.
        var stock = BacktestRunner.Resolve(new BacktestRequest(dip.Key, Stocks: TestStocks.Stock, Symbols: ["NVDA"]), dip);
        Assert.Equal((2, 2, dip.Budget.Step!.Value * dip.Budget.MaxSteps!.Value), (stock.Years, stock.PeriodYears, stock.Budget));

    }

    [Fact]
    public void A_strategys_test_settings_follow_its_version_and_its_money_follows_its_budget()
    {
        var v1 = new BacktestDefaults(16, 4, 6000, 100, 5, 400, 0.1m, 0.1m);
        var v2 = v1 with { Years = 15, PeriodYears = 5, FeePct = 0.2m, SpreadPct = 0.2m };
        var money = new Data.Entities.Budget(48000, 500, 3, 3000);

        // A new strategy holds the version's years, period, fee and spread in full; its money is its budget's.
        var started = BacktestDefaults.ForStrategy(v1);
        Assert.Equal(new BacktestDefaults(16, 4, 48000, 500, 3, 3000, 0.1m, 0.1m), started.WithMoney(money));

        // Saved from the page: a changed spread stays, a cleared fee takes the version's, money equal to its budget isn't kept.
        var saved = new BacktestDefaults(16, 4, 48000, 250, 3, 3000, null, 0.3m).Saved(v1, money);
        Assert.Equal(new BacktestDefaults(16, 4, null, 250, null, null, 0.1m, 0.3m), saved);
        // A cleared period is the version's; cleared years are the version's rounded down to a multiple of the period typed.
        Assert.Equal((12, 4), new BacktestDefaults(12, null).Saved(v1, money) is var pair ? (pair.Years, pair.PeriodYears) : default);
        Assert.Equal((15, 5), new BacktestDefaults(null, 5).Saved(v1, money) is var round ? (round.Years, round.PeriodYears) : default);

        // The owner moves the template to v2: what is still v1's follows, the user's spread stays, and so does the test's own money.
        Assert.Equal(new BacktestDefaults(15, 5, null, 250, null, null, 0.2m, 0.3m), saved.Follow(v1, v2));
        // Years and period changed by the user stay together.
        Assert.Equal((12, 3), saved with { Years = 12, PeriodYears = 3 } is var own && own.Follow(v1, v2) is var moved ? (moved.Years, moved.PeriodYears) : default);
    }

    [NeonFact]
    public async Task Version_1_is_the_catalogues_tested_template()
    {
        // The migration seeds version 1 with literal values: it must stay what the catalogue tested.
        var store = new TemplateStore(fixture.Db());
        foreach (var tested in TemplateCatalog.All)
        {
            var v1 = await store.VersionAsync(tested.Key, 1, CancellationToken.None);
            Assert.Equal(1, v1.DefaultsVersion);
            Assert.Equal(tested.ParamsJson().RootElement.GetRawText(), v1.ParamsJson().RootElement.GetRawText());
            Assert.Equal(tested.Watches.AssetIds, v1.Watches.AssetIds);
            Assert.Equal(tested.ClosePct, v1.ClosePct);
        }
        // Its test settings as seeded are the code's.
        var rows = await fixture.Db().TemplateVersions.AsNoTracking().Where(v => v.Version == 1).ToListAsync();
        foreach (var tested in TemplateCatalog.All.Where(t => Evaluation.TemplateRules.Supports(t.Key)))
            Assert.Equal(BacktestDefaults.Of(tested), BacktestDefaults.From(rows.Single(r => r.TemplateKey == tested.Key).BacktestDefaults));
    }

    [NeonFact]
    public async Task The_page_is_the_owners_and_refuses_values_new_strategies_could_not_start_with()
    {
        using var user = await fixture.SignedUpAsync(Data.Entities.UserRole.User);
        Assert.Equal(HttpStatusCode.Forbidden, (await user.GetAsync("/admin/templates")).StatusCode);

        var listed = await fixture.Admin.GetFromJsonAsync<JsonElement>("/admin/templates");
        Assert.Equal(TemplateCatalog.Keys, listed.EnumerateArray().Select(t => t.GetProperty("key").GetString()));
        Assert.All(listed.EnumerateArray(), t => Assert.Contains(t.GetProperty("versions").EnumerateArray(), v => v.GetProperty("version").GetInt32() == 1));

        var response = await fixture.Admin.PostAsJsonAsync("/admin/templates/trend/versions", new
        {
            defaults = new Dictionary<string, decimal> { ["bandPct"] = 0.3m },
            assetIds = new[] { TemplateAssets.Eaton.Id },
            closePct = 11m,
            test = new { periodYears = 3 },
        });
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        var errors = (await response.Content.ReadFromJsonAsync<JsonElement>()).GetProperty("errors");
        Assert.True(errors.TryGetProperty("settings.bandPct", out _));
        Assert.True(errors.TryGetProperty("assetIds", out _));
        Assert.True(errors.TryGetProperty("closePct", out _));
        // Left out, the years are the test draft's 16, which 3 doesn't divide.
        Assert.True(errors.TryGetProperty("test", out _));
        Assert.Equal(HttpStatusCode.NotFound, (await fixture.Admin.PutAsJsonAsync("/admin/templates/trend/active", new { version = 999 })).StatusCode);
    }
}
