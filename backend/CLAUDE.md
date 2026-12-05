# Backend (C# .NET + PostgreSQL)

## Versions

- Don't bump it. `deploy/backend/deploy.ps1` publishes with `0.<main's commit count>.0-alpha`; `<Version>` in `Directory.Build.props` stays `0.0.0-dev` for local builds.
- Merging to `main` deploys it: [deploy/backend/README.md](../deploy/backend/README.md).

## Workflow

How to run it, the Neon variables and migrations: [backend/README.md](README.md).

- Before opening a PR, from the repo root: `backend/scripts/test-local.sh` passes (it builds, then `dotnet test`).
- **The tests never use Neon** (Ernest, 2026-12-05): a run against the dev branch over the internet took half an hour. Locally they use CI's services in Docker (`backend/test-services.yml`: PostgreSQL 16 and RustFS), which `backend/scripts/test-local.sh` starts, migrates from `migrations.sql` into a fresh database, and gives a fresh bucket, then runs `dotnet test` (about 2 minutes). Pass `dotnet test` arguments through (`--filter …`); `--down` throws the services away. With them up, a plain `dotnet test` uses them too. The test project ignores `.env.local` (and so does the API it starts: `STL_NO_DOTENV`); without database variables it takes the local services' (`TestServices` in `NeonFactAttribute.cs`). In CI and cloud sessions the environment's variables win.
- Tests marked `[NeonFact]` need that database and bucket: they skip, saying how to start them, when the database doesn't answer. CI always runs them.
- A new migration: also regenerate `migrations.sql` (the idempotent script), and say in the PR whether it changes or drops existing data.
- The dev database migrates itself, so nobody applies a migration by hand: the API does it on startup when run from its launch profile (F5, `dotnet run`), and so does a local `dotnet test` that opted in; in cloud sessions the session start hook runs `python3 backend/scripts/migrate-dev-https.py`, and so do you right after adding a migration there. Production gets its migrations from the deploy. Never point that script at production.

## Worktrees (local only)

In a worktree, apply the workspace theme in .vscode/settings.json in the worktree folder.
{
    "workbench.colorTheme": "Activate SCARLET protocol (beta)"
}
