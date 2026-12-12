# Strategy Trading Lab — working on this repo

These are the instructions for every AI tool on this repo. Claude Code is the default, so this file is the single source of truth and the other tools point here (see *AI tools*). Edit the rules here, never in a vendor file; a vendor file only holds what is specific to its tool.

Strategy Trading Lab (STL) is a strategy lab and monitoring side app. A user picks a strategy template, reviews and tunes it, gives it a budget and runs it as a **simulation** (the app records the trades the rules call for) or **manual** (the user gets an alert for each signal and records their own trades, at their broker or just to track; `live` in the code). The app never places orders and never connects to a broker.

The owner and engineer is Mr Ernest.

It is a personal project for Mr Ernest's own use only (no public launch). A broken screen or a failed deploy costs little, so favour progress over ceremony and keep reviews light where nothing is at stake. Don't overly add tests: we want to keep CI/CD light and fast. Prefer updating existing tests when behaviour changes over creating new test suites or multiplying test cases for simple UI, copy, templates or low-risk tweaks. Secrets, security and the product rules still apply in full, and the *High risk* list stays high risk.

## Sources of truth

Read these before building a screen. Don't invent copy or behaviour that they already define.

- [ROADMAP.md](ROADMAP.md): what is built, what comes next and the open decisions. It is the backlog: take work from it and keep it up to date.
- [docs/strategy-trading-lab-app-spec.md](docs/strategy-trading-lab-app-spec.md): every screen and behaviour. It is work in progress, and so is the implementation:
  - Its copy is the current version, not final. You may shorten or improve it (see *Writing* below and *UI simplicity* in the frontend instructions), except the disclaimers, which stay word for word.
  - Text in `[brackets]` is a placeholder for data or copy still to be written.
  - It has gaps, and some parts are only ideas. Where it is unclear or doesn't fit, make a reasonable assumption, build it, and update the spec in the same PR. List each assumption in the PR description.
- [wireframes/](wireframes/): one `.dc.html` per screen (design-tool format, not runnable). Use their markup for layout, spacing and colours.
- [design-system/cyberpunk/](design-system/cyberpunk/): the visual style. Tokens are in `tokens.json`.

## Repo layout

- `frontend/`: React + TypeScript PWA (Vite). It talks to the .NET API. Read [frontend/CLAUDE.md](frontend/CLAUDE.md) before changing it.
- `backend/`: C# .NET API with PostgreSQL on Neon. Read [backend/CLAUDE.md](backend/CLAUDE.md) before changing it.
- `deploy/`: the Oracle server setup and deploy scripts.
- `docs/`: the spec and product docs. Keep them in step with what was built.
- `qa/`: the manual QA sessions an AI agent runs on production (`/qa-session <account email>`). Read [qa/README.md](qa/README.md) before running one. When a feature ships or goes, add or remove its row in `qa/STATE.md`'s coverage map in the same PR.
- `research-bear/`: a study of *Bear markets*' first trade, spread and later trades (script and findings).
- `research-comeback/`: studies of *Comeback* variations (2-beatdown vs. deeper drawdown, index regime filters, shared cash and survivorship).
- `research/`: strategy studies, one folder each (a replay script, its results and a README with the findings). Not the engine and not run by CI; price downloads stay out of git.
- `wireframes/`, `design-system/`: reference material. Don't edit them unless asked.

## AI tools

| Tool | Reads | Holds |
| --- | --- | --- |
| Claude Code (default) | `CLAUDE.md`, plus `frontend/CLAUDE.md` or `backend/CLAUDE.md` when it works there | These rules and the Claude specifics (last sections) |
| GitHub Copilot | [.github/copilot-instructions.md](.github/copilot-instructions.md), and [.github/instructions/](.github/instructions/) for `frontend/**` and `backend/**` | A pointer here, and the Copilot specifics |
| OpenAI Codex | [AGENTS.md](AGENTS.md) | A pointer here, and the Codex specifics |
| Google Antigravity (Gemini) | [AGENTS.md](AGENTS.md) (IDE 1.20.5 or later) | The same file as Codex, with a Gemini section |

The workflow below names Claude's model and command (`opus`, `/code-review`). Another tool does the same step with its own equivalent: its strongest model, with more effort for complex or high-risk work, and its own review tool. It names the model in the step's PR comment, as Claude does.

To add or change a rule, change it here. To add a tool, add a row and a pointer file that says "read `CLAUDE.md`".

## Environments

Ernest works from a Mac and a Windows PC with VS Code. The AI tools run both locally (on the Mac and the PC) and in cloud sessions. Keep the project ready for all three, so work can continue from one to another: no machine-specific paths, scripts that run on both shells, and every manual setup step written down.

| | Mac / Windows (local) | Cloud session |
| --- | --- | --- |
| Tools | Node 24, .NET 10. Ask before installing anything new. | The session start hook runs `npm ci` and `dotnet tool restore` where the tools exist. Tools it lacks are a setup step for Ernest in the cloud environment's settings. |
| Dev database | The Neon `dev` branch, variables in `.env.local` (gitignored, written by `neon deploy`). | Only if Ernest has added the variables to the cloud environment. Otherwise the API can't reach a database: say so in the PR. |
| Browser check | The built-in browser or Chrome, at phone and desktop width. | Headless Chromium with Playwright (pre-installed, no install step). The local API can't reach the dev database (port 5432 is blocked), so a check that needs data runs the frontend with mocked API replies, or uses the live app once deployed. Say in the PR which screens were checked and how. |
| Production | Allowed (see below). | The database: read it through the Neon connector, if it's on (see below). The live app: as a user, in a headless browser. The server: not available (no server key), so hand that to Ernest. |
| GitHub | `gh` CLI. | The GitHub connector, or `gh` if it is logged in. |

**Test accounts.** When a feature needs a signed-in check, make disposable accounts on the dev database: sign up on the local app with a `claude-<feature>-<yyyymmdd>@stl.invalid` address and a fresh password you don't keep, and set what the check needs (a confirmed email, the owner role) on that row in the dev database. How: [docs/dev-browser-test-account.md](docs/dev-browser-test-account.md).

Secrets are never committed and never pasted into chat, PRs or logs. When a step needs a secret or a manual setting (a new variable, an API key, a cloud environment setting), tell Ernest exactly what to set and where, by name, never by value. Keep working if it doesn't block you, and stop only when you can't go on without it.

Every manual step for Ernest goes in two places: the PR's *Manual steps for Ernest*, and `TODO.md` under *Todos from Claude to Ernest*, with the PR number. Ernest works from `TODO.md`, so a step only in a PR gets lost. When a step is done, tick it.

## Production

The API runs on an Oracle Cloud server ([deploy/](deploy/)) with the Neon `production` branch. Merging to `main` deploys the backend.

You can manage them as an admin. Ask Ernest first for anything critical or security related:

- writing to, migrating or restoring the production database by hand, or deleting any Neon branch;
- changing the server's firewall, nginx, TLS, users or SSH access;
- creating, rotating or revoking secrets and credentials;
- anything that can't be undone.

Ask for a credential when you need one.

**Troubleshooting on production** (Ernest, 2026-11-17). When it's the most direct way to find a problem, read the production database on Neon or use the live app at `https://strategytradinglab.com`. Read-only SQL needs no approval. Writes still follow the list above. Keep personal data (emails, names, feedback text that identifies someone) out of PRs, commits and logs, and refer to a user by their id.

**The agent's own account** (Ernest, 2026-11-17). `STL_QA_USER` is the agents' own production account. Log in with `STL_QA_USER` and `STL_QA_PASSWORD` whenever a task needs it, without asking. The account may be used in full as a user. It tries the log-in once, never prints either value, and follows `qa/README.md`'s safety rules. It may be made an admin when needed. On production, admin features are read-only for any agent: changing admin data or settings needs Ernest's explicit yes.

**User feedback.** Users' feedback is in the production `feedback_items` table, and the owner sees it on `/feedback`. When Ernest asks, read the open items, group them, and work on them like any other change: one PR per fix, citing the item's id, never its sender. Closing or editing an item is a write, so ask Ernest first. Ernest plans to have an agent do this on a schedule (`ROADMAP.md`, *A feedback agent*).

## Product rules

- **One disclaimer, in the site footer.** Every screen ends with "Not financial advice. Signals follow your rules." and the legal links; screens don't repeat it or add other disclaimer lines, because the app is already text heavy (Ernest, #105). The full one, "Not financial advice. Signals follow your rules; you decide and trade at your own broker.", is accepted once at sign-up and opens the Disclaimer and Terms pages, which hold the details (including "Past results don't promise future ones."). Emails, which have no app footer, keep the short one.
- Results are always shown next to the index fund and the worst year. The dashboard card is the exception: it shows the index fund only, and the strategy page keeps the worst year (Ernest, 2026-11-07).
- Words: say *stock* or *fund*, *amount per trade* and *trades*, not *step* or *tranche* (the code keeps `step`; issue #277).
- Every strategy shows its mode (*Simulation* or *Manual*; Manual is `live` in the code). Results of the two modes are never mixed.
- Mobile first (wireframes are 390px wide), but every screen must also work on desktop, with no horizontal scrolling.
- Touch targets are at least 44 × 44px. Text meets WCAG AA contrast.

## Writing

For app copy, emails, docs, PRs, commits and chat (Ernest, #278). AI text tends to pad; cut it.

- **Direct and specific.** Say the thing. If a word or clause can go and the meaning stays, it goes.
- **The standard term, not a paraphrase.** Use the term that exists (IRR, SMA 200, drawdown, spread), explained the first time a screen shows it, in brackets or an info tip. Never write a term out as a sentence, and never invent a name for something that has one.
- **No filler.** No "Here's how", "Note that", "simply", "exactly", "in order to"; no restating a label; no reassurance; a "so that…" only when the reader needs the reason; no metaphors.
- **Labels say what they do.** A button or link names its action or its destination, not where something can be found.
- **Numbers over adjectives:** "60 stocks", not "a large sample".
- **Before → after:**
  - "Rates count only the money invested, for as long as it was invested; idle budget isn't counted." → "Money-weighted returns (IRR) on the money invested: idle cash is left out."
  - "Change them in Advanced settings →" → "Edit rules"
  - "This PR introduces a new section that aims to provide guidance on how to write." → "Adds a Writing section."

Existing copy changes when it is next touched; no sweep is needed.

## Git workflow

- Work on a feature branch (`feature/<short-name>`, `fix/<short-name>`) and open a small PR into `main`. Don't push to `main` directly.
- One logical change per commit, with an imperative subject line ("Add Choose the mode screen").
- Changes Ernest has staged go into your next commit, together with yours. Don't unstage or stash them.
- Merge PRs with **squash merge** (`gh pr merge --squash --delete-branch`), so `main` stays linear with one commit per PR. Write the PR title as the final commit subject (imperative, with `(#number)`), because the squash uses it. Merge only when asked, or in a loop (see *Iterating*).
- **`main` is protected** (Ernest, 2026-11-02): GitHub merges a PR only when the `backend` and `frontend` checks pass. Each check skips its steps when its folder didn't change. The branch doesn't have to be up to date with `main` (Ernest, 2026-11-08).
- **Versions:** never bump one. Each deploy makes it from `main`'s commit count (`0.<count>.0-alpha`), so concurrent PRs can't clash (#185).
- **A branch behind `main`:** `gh pr update-branch <PR>` merges `main` into it on GitHub (never rebase). Only on a conflict, merge `origin/main` locally, fix it and push.
- **Merge with auto-merge:** when a merge is due (Ernest said yes, or in a loop), `gh pr merge <PR> --auto --squash --delete-branch`. GitHub merges once CI is green, so don't watch CI. Never turn it on before the reviews are done: CI passes in minutes and would merge first.

## Feature, fixes and agentic workflow

Follow these steps for every change, without being asked. Questions and pure research don't need them. The PR is the record: the plan, every review finding and what happened to it go on the PR, not only in the chat. One session (chat) is one branch and one PR, except in a loop.

Models: `opus` for every step (analyze, implement, review), including subagents. Set the effort by complexity: `medium` by default, `high` for high-risk, foundational or complex work. When Ernest names a model or effort for a task or step (for example `fable`, or `opus` at `xhigh`), use it for that work instead. Name the model and effort in that step's PR comment.

### Kinds of change

- **Docs and tooling only** (`docs/`, `ROADMAP.md`, `CLAUDE.md`, `AGENTS.md`, READMEs, instructions, `.claude/`, comments): no `/code-review`. Steps 1, 3 and 6 only.
- **Normal** (UI, an isolated fix or feature): steps 1–4, with one review round.
- **High risk**: strategy and budget calculations (signals, steps, results, backtests), authentication, and security. Also foundational work that much else will build on. All steps, at `high` effort, and a second round after any real finding.

### Steps

1. **Analyze and orchestrate.** Read the relevant code, docs and `ROADMAP.md`, then state the plan in a few lines: what changes, which files, the kind of change, and any risks. Ask only when a decision is really Ernest's to make.
2. **Implement.** Work on the session's branch. Update existing tests when behaviour changes, and only add new tests for critical business logic or complex calculations (don't overly add tests; keep CI/CD light and fast). Keep `ROADMAP.md`, the spec and these instructions up to date.

   **Log every test failure** you see, local or CI, in [docs/test-metrics.md](docs/test-metrics.md): a *true positive* when the fix is in the product code, a *false positive* when the fix is in the test itself. Commit the row with the fix. It is bookkeeping on runs that happen anyway: never run tests extra times for it.
3. **PR.** Run the checks in the frontend and backend instructions, then commit, push, and open a pull request into `main`. Don't wait to be asked. Fill in the PR template.
4. **Code review.** Run `/code-review <PR> --comment` in a subagent, so the findings land as inline PR comments. Besides bugs, ask it to pay particular attention to:
   - duplication and reuse opportunities;
   - unnecessary complexity;
   - architecture and maintainability concerns.

   Fix the real ones, run the checks again, and push all of the round's fixes at once. Reply on each finding's thread with the fixing commit, or with why it stays as is, then resolve it.
5. **More review rounds (only when they pay off).** Run `/code-review <PR> --comment` again on the new head when the PR is large (roughly 400+ changed lines or 10+ files), high risk, or the last round found a real bug (not nits). Stop when a round finds nothing serious, or after 3 rounds in total; then list what is still open in the closing comment.
6. **Report and stop.** Post a closing PR comment: what changed, what the reviews found and fixed, and the CI state. Then ask Ernest before merging (in a loop, see below); on his yes, turn on auto-merge.

**Push in batches.** Every push re-runs CI on the whole PR (about two minutes), even a commit that only touches docs, because each check looks at the PR's whole diff. So push once per step, not once per commit: commit the `ROADMAP.md`, spec, `TODO.md` and memory edits together with the code they go with, and push a step's commits together. Never push a docs-only commit on its own while a code push is still to come in the same step.

At any time, be critical: point out inconsistencies, problems and possible improvements. Ideas are welcome; add the ones worth keeping to `ROADMAP.md`.

### Iterating

When the goal needs several features, decide how to split it into PRs and run the steps above in a loop, one PR per item, taking items from `ROADMAP.md` in order.

**In a loop, work on your own.** Ernest does not approve each step: don't ask "shall I merge?", don't stop to report between PRs, and don't wait for a go-ahead. Do the whole cycle for each item (plan, build, PR, reviews, fixes, merge, deploy check) and start the next one.

- Merge your own PRs yourself: once the reviews the kind of change requires are done and their fixes pushed, turn on auto-merge. This includes high-risk PRs, docs-only PRs and backend PRs, which deploy to production. After a backend merge, check that the deploy workflow passed and `/api/health` answers before starting the next item.
- Stop only for a decision that is Ernest's (a product or money choice, a secret, a setting only he can change, something the PR couldn't verify that he must check), when you are stuck, or when the goal is reached. Say what the decision is and what you recommend, in the PR and in the chat, and keep working on anything that doesn't depend on it. A PR waiting on such a decision stays open; every other PR is merged.
- If the tool refuses a step the loop needs (for example a permission check blocks `gh pr merge`), that is a settings problem, not a decision: say which permission rule to add, and carry on with whatever doesn't need it. Never work around a refusal.

### Feature acceptance

- The spec, `ROADMAP.md`, `docs/decisions.md` and other docs are updated.
- The code follows these instructions and the frontend or backend ones.
- It has meaningful tests, or needs none (avoid overly adding tests; keep suites lean and fast).
- The PR is open and CI passes (GitHub won't merge it otherwise).
- It was reviewed as its kind of change requires.

## Claude Code: tools for STL work

The other AI tools use the same sources (`gh`, the Neon dev database, a browser, web search) and the same limits: no Gmail, Google Drive or eToro. The rest of this section is about Claude Code.

Tools come from Ernest's claude.ai connectors, switched in the desktop app's + → Connectors. That switch is account-wide and the default for new sessions, and the app loads connectors whatever the repo's settings say, so the repo can't limit them. Use only these for STL work:

| Need | Use |
| --- | --- |
| GitHub (PRs, reviews, CI) | `gh` locally; the GitHub connector in cloud sessions |
| Dev database, Neon branches, schema checks | The Neon connector (production: see *Production*) |
| Running and checking screens | The built-in browser, with the `.claude/launch.json` configs (`frontend`, `backend`) |
| Web research (price data, regulation, libraries) | Exa. Firecrawl, if it's on, only for legal or government sources or to scrape a page. |
| Diagrams in chat | visualize |

Don't use Gmail, Google Drive, Claude Docs or eToro (the app never connects to a broker) for STL work, even when they are on. If a task really needs one, ask Ernest first.

## Working with Ernest

- When Ernest asks for an opinion or a review ("wdyt", "review this"), write the full review in the chat first, with numbered or headed points he can quote. Change things only after he answers.
- When Ernest says "let's plan it" or "plan it first" (even with "then you build"), show the plan in the chat and stop. For a visual feature (a screen, a chart, a new component), the plan includes a simple wireframe, drawn in the chat with visualize. Start implementing only after he answers (Ernest, #164).

## Claude Code: memory, the repo is what's shared

Other tools have no repo memory of their own. They read `.claude/memories/` as notes and put anything new in the places in the table below.

Claude's memory for this repo lives in the repo, in `.claude/memories/`, so it is the same on the Mac, the PC and in cloud sessions, and Ernest can see everything that was added. Claude Code's auto memory stays on, but in this repo save memories to `.claude/memories/`, never to its default folder (`~/.claude/projects/…/memory/`). If something is already in the default folder, move it here.

| What to remember | Where |
| --- | --- |
| Rules and Ernest's preferences | These instructions |
| What's built, what's next, open decisions | `ROADMAP.md` |
| Steps waiting on Ernest | `TODO.md` → *Todos from Claude to Ernest* |
| Decisions that outlive a PR, and why | `docs/decisions.md`: one dated line each, with the PR number |
| Test failures, true or false positive | `docs/test-metrics.md` |
| Small things learned while working that fit none of the above | `.claude/memories/` |
| Plans, review findings, what was done | The PR |

How to use `.claude/memories/`:

- One fact per file (`kebab-case-name.md`), with a short **Why** and **How to apply**, and the date and PR it came from. Add a one-line link to it in `.claude/memories/MEMORY.md`, which `CLAUDE.md` imports into every session (the last line of this file).
- Save it in the session's branch and commit it with the PR, so Ernest reviews it like any other change.
- Update or delete a memory that turns out wrong; don't add a second one. A memory never overrides these instructions: if it turns into a rule, move it here and delete the memory.

## Rules and permissions

The rules and permissions in this document are guidelines. Ernest can override a rule, change a decision or grant a permission at any time, and the agent follows that. Ask when something is unclear.

## Claude's memory index

@.claude/memories/MEMORY.md
