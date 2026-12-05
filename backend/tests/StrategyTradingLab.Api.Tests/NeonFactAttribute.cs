using System.Net.Sockets;
using System.Runtime.CompilerServices;
using Microsoft.Extensions.Configuration;
using StrategyTradingLab.Api.Neon;

[assembly: CollectionBehavior(DisableTestParallelization = true)]

namespace StrategyTradingLab.Api.Tests;

/// <summary>
/// The tests' database and bucket: never a Neon branch (Ernest, 2026-12-05: a run against the dev branch over the internet took
/// half an hour). The environment's variables when set (CI's services), else the local services of <c>backend/test-services.yml</c>,
/// which <c>backend/scripts/test-local.sh</c> starts and prepares. <c>.env.local</c> is ignored, by the tests and by the API they start.
/// </summary>
static class TestServices
{
    [ModuleInitializer]
    internal static void UseTestServices()
    {
        Environment.SetEnvironmentVariable("STL_NO_DOTENV", "true");
        if (Environment.GetEnvironmentVariable("DATABASE_URL") is not null) return;
        foreach (var (name, value) in new[]
        {
            ("DATABASE_URL", "postgresql://stl:stl@127.0.0.1:55432/stl_test?sslmode=disable"),
            ("ConnectionStrings__Default", "Host=127.0.0.1;Port=55432;Database=stl_test;Username=stl;Password=stl"),
            ("AWS_ENDPOINT_URL_S3", "http://127.0.0.1:59000"),
            ("AWS_REGION", "us-east-1"),
            ("AWS_ACCESS_KEY_ID", "stl-ci"),
            ("AWS_SECRET_ACCESS_KEY", "stl-ci-secret"),
        })
            Environment.SetEnvironmentVariable(name, value);
    }
}

/// <summary>
/// A test against the test database and bucket (<see cref="TestServices"/>). Skipped when the database doesn't answer: locally,
/// start it with <c>backend/scripts/test-local.sh</c>.
/// </summary>
public sealed class NeonFactAttribute : FactAttribute
{
    public const string NotRunning = "The test database isn't running: run backend/scripts/test-local.sh (Docker).";

    public NeonFactAttribute()
    {
        if (!Configured) Skip = NotRunning;
    }

    /// <summary>The environment's variables (<see cref="TestServices"/> fills them in locally).</summary>
    public static readonly IConfiguration Configuration = new ConfigurationBuilder().AddEnvironmentVariables().Build();

    // After Configuration, which it reads: static fields start in order.
    public static readonly bool Configured = IsConfigured();

    static bool IsConfigured()
    {
        if (NeonEnvironment.ConnectionString(Configuration) is not { } connection || !ObjectStorage.IsConfigured(Configuration)) return false;
        // A quick look that the database answers, so a run without the services skips these tests instead of failing each one.
        var builder = new Npgsql.NpgsqlConnectionStringBuilder(connection);
        try
        {
            using var client = new TcpClient();
            return client.ConnectAsync(builder.Host!, builder.Port).Wait(TimeSpan.FromSeconds(2)) && client.Connected;
        }
        catch (Exception)
        {
            return false;
        }
    }
}

/// <summary>A theory against the test database, skipped as <see cref="NeonFactAttribute"/> is.</summary>
public sealed class NeonTheoryAttribute : TheoryAttribute
{
    public NeonTheoryAttribute()
    {
        if (!NeonFactAttribute.Configured) Skip = NeonFactAttribute.NotRunning;
    }
}
