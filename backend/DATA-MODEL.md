# Data model

Source: [app spec §8](../docs/strategy-trading-lab-app-spec.md#8-data-the-app-needs). Status: **reviewed, ready to build**.

## Decisions

- PostgreSQL 17 on Neon (15 is the minimum: the schema uses `NULLS NOT DISTINCT`). A `dev` branch for local work, `main` for prod.
- EF Core + Npgsql migrations, .NET 10.
- Primary keys are **UUID v7**, generated in .NET (Npgsql does this for `Guid` keys by default; no database default).
- **Templates are code, not data.** Each template (engine rules, tested defaults, starter list or fund) is defined in the backend, and its copy (name, tagline, idea, rules…) sits in a JSON file next to it. The API serves the `TemplateDetail` DTO the frontend uses now. The database only stores `template_key` on a strategy.
- **Defaults are copied into the strategy** at creation (`params`, budget, assets). After that they belong to the user and are overwritten when changed; no history. `defaults_version` records which tested defaults the strategy follows (since #297 running strategies follow the active version, their untuned rules with it), so "[n] changed" and "Reset to tested" stay right when a template's defaults are retuned.
- Per-template settings are **one `params jsonb` column**, validated by a typed C# record per template.
- **Assets** is the name for stocks and funds (the UI still says *stock* or *fund*). The API identifies an asset by its **id**, not its symbol: the frontend's `Security` DTO gains an `id`, and the draft's `unticked` becomes a list of asset ids.
- **Multi-currency ready.** Every amount is read in a stated currency. v1 runs in euro with US dollar prices, but nothing in the schema assumes it.
- **A day is the US market date** (`America/New_York`, trading calendar) for every `date` column: `started_on`, `signal_date`, `snoozed_until`, `for_date`, trade dates. The user's time zone only decides when emails arrive.
- **No pause.** A strategy runs until it is archived (status `ended`). Turning its notifications off is the quiet mode; unanswered signals become *missed* when their window closes.
- **Live signals are answered Confirm, Skip or Snooze.** There is no automatic reminder; Snooze notifies again the next day.
- **Translation-ready.** The database stores codes and facts, never display sentences: statuses, reasons and signal facts are rendered in the reader's `locale` when shown or sent. v1 ships in English and Catalan; template copy is one file per language. The only translatable database text, what an asset does, is in `asset_texts`, one row per language.
- **Accounts**: sign-up, log-in and sessions ([AUTH.md](AUTH.md)). There is no seeded user.
- **AI rounds** (*Your AI's top picks*): `ai_rounds` per strategy, `shared_ai_rounds` apart from account data, and `users.ai_sharing`. The AI template's settings (round frequency, top N, sources, the user's instructions) live in `params` like any other: `{"everyDays":14,"topN":1,"news":true,"mood":true,"figures":true,"instructions":null}`.
- **This migration has the user-facing tables only.** Market data, FX rates, daily evaluations and backtest results come with the engine (see the end).

## Conventions

- Table and column names in `snake_case`, tables plural.
- **Money:** `numeric(14,2)` for amounts in the strategy's currency (budget, step, trade amount, fee). `numeric(14,4)` for asset prices, in the asset's currency. `numeric(18,6)` for shares (fractional shares).
- **Currencies:** ISO 4217 codes, `char(3)` (`EUR`, `USD`).
- **FX on a trade:** `fx_rate numeric(18,8)` = units of the asset's currency per one unit of the strategy's currency, on the trade date (USD per EUR today). It is 1 when the two currencies are the same.
- **Trade maths:** `amount` never includes the fee. `shares = amount × fx_rate ÷ price`. Cost of a buy = `amount + fee`; proceeds of a sale = `amount − fee`.
- **A step includes its fee:** a signal trade splits the step so that `amount + fee = step` (`TestedFee.Split`: `amount = (step − fixed fee) ÷ (1 + fee %)`, rounded down to the cent, and the fee is the rest). So the budget fills exactly budget ÷ step steps. Live trades keep the fee the user entered.
- Dates are `date` (US market date, see above). Moments are `timestamptz` (UTC).
- Status and kind fields are `text` with a `CHECK` constraint, not Postgres enums (easier to extend). C# maps them to enums through one snake_case converter (`PriceRanAway` ↔ `price_ran_away`).
- Every table has `created_at timestamptz not null default now()`; mutable tables also have `updated_at`, set by a SaveChanges interceptor.
- Deletes: a user can delete a strategy for good (`DELETE /strategies/{id}`, #73): its stocks, signals, trades, evaluations and AI rounds cascade from `strategies`, and its shared AI rounds are deleted first through the rounds' `shared_round_id` (a shared round has no key to the strategy). Only an archived strategy can be deleted (the API answers 409 for a running one, #96); archiving keeps it. Deleting the account cascades everything a user owns from `users`. Manual trades are soft-deleted (`deleted_at`).
- `jsonb` columns (`params`, `facts`) map to `JsonDocument` in EF and are deserialized to the template's record by `template_key` (EF can't map a different record per template).
- Extensions: `citext` (`HasPostgresExtension("citext")`).

## Diagram

```mermaid
erDiagram
    users ||--o{ strategies : runs
    users ||--o{ push_subscriptions : has
    users ||--o{ notifications : receives
    users ||--o{ feedback_items : submits
    strategies |o--o{ strategies : "live copies of"
    strategies ||--o{ strategy_assets : watches
    assets ||--o{ strategy_assets : ""
    assets ||--|{ asset_texts : "what it does"
    strategies ||--o{ signals : raises
    signals ||--|| signal_trades : "the rules' trade"
    signals ||--o| user_trades : "confirmed as"
    strategies ||--o{ user_trades : "live trades"
    signals ||--o{ notifications : "alerted by"
    strategies ||--o{ admin_alerts : "problems of"
```

## Tables

### `assets`

Stocks, funds and indexes: names and "what it does" for lists, "+ Add a stock" search and the fund picker. Seeded with every asset a template's starter list or default fund needs, plus a few more ([template-assets.md](src/StrategyTradingLab.Api/Templates/template-assets.md)); a test fails if a template points at an asset that isn't seeded. Any other is added at run time by its Yahoo symbol (`AssetCatalog`, `POST /admin/assets`): a plain row, no migration. Prices are fetched daily only for the assets some running strategy lists, and the index fund (SPY).

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | Not the symbol: the same symbol can exist on two exchanges |
| symbol | text, not null | Yahoo Finance symbol: `ZS`, `SU.PA`, `^NDX`. Internal; the UI shows the name |
| exchange | text, not null | MIC code, e.g. `XNAS`, `XNYS`, `ARCX` |
| name | text, not null | "Zscaler" |
| kind | text, not null | `stock` \| `fund` \| `index` (followed, not bought) |
| currency | char(3), not null | Trading currency: `USD`, `EUR`, `GBP`, `HKD`… |
| active | bool, not null, default true | Delisted assets stay for history |
| sector, industry | text, null | An added stock's, as Yahoo writes them ("Technology", "Software—Infrastructure"); null for the seeded assets and for funds |
| added_by | uuid FK → users, set null, null | Who added it at run time; null for the seeded assets |
| created_at | timestamptz, not null | When it was seeded or added |

Unique `(symbol, exchange)`.

### `asset_texts`

"What it does", per language. Names are proper nouns and aren't translated.

| Column | Type | Notes |
| --- | --- | --- |
| asset_id | uuid FK → assets, cascade | PK part |
| locale | text | PK part. `en` \| `ca` |
| what | text, not null | "Cloud security software" / "Software de ciberseguretat al núvol" |

Every asset has an `en` row; a missing `ca` row falls back to `en`.

### `users`

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| email | citext, unique, not null | Case-insensitive |
| first_name, last_name | varchar(100), null | Asked at sign-up since invites; null for older accounts until they add it |
| password_hash | text, null | ASP.NET Core Identity `PasswordHasher` hash. Set at sign-up; null only for a user who can't log in |
| email_verified_at | timestamptz, null | |
| time_zone | text, not null | IANA name, e.g. `Europe/Madrid`. The overview goes out early morning in it |
| locale | text, not null | `en` \| `ca` in v1 (BCP 47 tags). Picked by the user at sign-up, never guessed; editable in the account. Sets the language and formats of emails and notifications |
| currency | char(3), not null, default `EUR` | Default currency for new strategies |
| role | text, not null, default `user` | `user` \| `vip` \| `owner`. Only the owner opens the admin page; vip comes from an owner's invite |
| overview_email | bool, not null, default true | The summary by email on/off |
| alert_emails | bool, not null, default true | Signals and reminders (signal alerts, snooze reminders, AI round reminders) by email on/off |
| alert_push | bool, not null, default true | Web push on/off, to the devices the user turned on (the account's App box): the one push switch, for signals, stock changes and reminders |
| notify_hour | int, null, default 7 | The hour (0–23, the user's time zone) alerts, the summary and reminders come; null: as soon as they're ready (Settings → Notification time) |
| unsubscribe_token | text, not null, unique | Private random token in the unsubscribe links of this user's emails; it can only turn emails off |
| disclaimer_accepted_at | timestamptz, null | Accepted once at sign-up |
| terms_version_accepted | varchar(32), null | The version of the legal terms accepted by the user (e.g. `2026-10-31`) |
| terms_accepted_at | timestamptz, null | When the terms were accepted at sign-up |
| unconfirmed_warned_at | timestamptz, null | When the 23-day warning email was sent to an unconfirmed account; null until warned |
| created_at, updated_at | timestamptz | |

| ai_sharing | bool, not null, default false | Shares AI rounds (asked at the first round, changed in the account; off removes what was shared) |
| ai_sharing_changed_at | timestamptz, null | When the user last answered; null until then (the round screen shows the consent box) |
| invite_id | uuid FK → invites, null (set null) | The invite the account signed up with; who invited it is that invite's maker |

### `invites`

An invite to sign up (spec: Sign-up, Admin · Invites). Only the owner makes them for now.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| code | varchar(9), unique, not null | "ABCD-EFGH" (`Auth/InviteCodes`). Kept as it is, so the owner can copy the message again |
| created_by | uuid FK → users (set null), null | Who made it; null once that account is deleted, so the invite and who joined with it stay |
| role | text, not null, default `vip` | The role an account made with it gets |
| first_name | varchar(100), not null | Whom it is for: the message greets them by it |
| last_name | varchar(100), null | |
| email | citext, null | Where it was emailed; the invitee may sign up with another address |
| locale | text, not null | `en` \| `ca`: the message, the email and the sign-up form's first language |
| max_uses, uses | int, not null (1, 0) | `CHECK (uses >= 0 AND uses <= max_uses)`. A sign-up claims a use with one conditional UPDATE in the same transaction as the account |
| created_at | timestamptz | |
| sent_at, revoked_at | timestamptz, null | Last emailed; revoked (it can't be used any more) |

### `sessions` and `email_tokens`

How they are used: [AUTH.md](AUTH.md). Both cascade from `users`.

`sessions`: one row per logged-in device. `token_hash bytea` unique (the SHA-256 of the cookie's token), `created_at`, `last_used_at` (written at most once a minute), `expires_at` (30 days after last use, at most 90 after creation), `user_agent text null`. No IP address.

`email_tokens`: the single-use links. `purpose` (`verify_email` | `reset_password`, CHECK), `token_hash bytea` unique, `created_at`, `expires_at` (24 hours or 1 hour), `used_at null`.

### `ai_rounds`

One AI round of a *Your AI's top picks* strategy. The first is due on the strategy's start day; each next one `everyDays` after the previous scheduled due date, whether it was done or skipped. A due round can be run from its due date for 7 days (fewer when the next is due sooner), then it is skipped (made by `AiRounds.SweepAsync`, run on reads and in the daily check); the user can skip it too (`AiRounds.SkipAsync`). An **extra** round, run before the scheduled one is due, is a done row dated the day it was run (`extra`), outside the schedule.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| strategy_id | uuid FK → strategies, cascade | |
| due_on | date, not null | Unique with strategy_id and extra: one scheduled round per date, one extra round a day |
| extra | boolean, not null, default false | Run before the scheduled round was due; doesn't move the schedule |
| status | text, not null | `due` \| `done` \| `skipped` |
| done_at | timestamptz, null | `CHECK ((status = 'done') = (done_at IS NOT NULL))` |
| session_date | date, null | The last finished US session when done: its signals' `signal_date`, and where *Picks vs the rest* starts |
| prompt_version | int, null | `AiPrompt.Version` |
| prompt_edited | bool, not null, default false | The user's own instructions |
| prompt_text | text, null | The prompt as the round showed it |
| ai_model | text, null | "Claude · Opus", or the user's own name for it (60 characters at most) |
| answer | text, null | The whole pasted answer (50,000 characters at most) |
| scores | jsonb, null | `[{assetId, symbol, name, overall, news, mood, figures, reason, step}]`, `step` null for a stock that got none |
| shared_round_id | uuid FK → shared_ai_rounds, set null, null | Its shared copy, when shared: the only link between the two, kept on the user's side |
| created_at, updated_at | timestamptz | |

A done round has its answer, scores, model and session (`CHECK`). One due round per strategy: partial unique index on `strategy_id WHERE status = 'due'`.

An AI round's signals are ordinary `signals` rows (side `buy`, the next step for the stock). Their `facts` are `{"score":83,"rank":1,"roundId":"…","tradeAfter":"2026-10-27","endsOn":"2026-11-08"}`: the signal trade is at the first open after `tradeAfter` (the round's New York date, or the day before when it ran before the open), and a live one still waiting on `endsOn` (the next round's due date) is missed.

### `shared_ai_rounds`

What a user who shares AI rounds gives, apart from account data: no user, strategy or signal id, nothing about budget, steps or trades, and only the day (`created_at` is that day's midnight UTC, not the moment). The user's round points to it (`ai_rounds.shared_round_id`); nothing here points back. Turning sharing off deletes the shared rows the user's rounds point to (`AiRounds.ForgetSharedAsync`). Deleting an account must call it before the rounds go. Saving a round locks the user's row while it reads the sharing choice, so turning sharing off at the same time either is seen or removes that round's copy too.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| round_on | date, not null | New York's date |
| ai_model | text, not null | |
| prompt_version | int, not null | |
| prompt_edited | bool, not null | |
| sources | jsonb, not null | `["news","mood","figures"]`, those on |
| stocks | jsonb, not null | The stocks' symbols |
| answer | text, not null | Without what looks like an email address, a phone number or a link's parameters |
| scores | jsonb, not null | `[{symbol, overall, news, mood, figures}]` |
| created_at | timestamptz | |

### `push_subscriptions`

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| user_id | uuid FK → users, cascade | |
| endpoint | text, unique, not null | Web push endpoint |
| p256dh, auth | text, not null | Web push keys |
| last_failed_at | timestamptz, null | Dropped after repeated 404/410 |
| created_at | timestamptz | |

### `strategies`

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| user_id | uuid FK → users, cascade | |
| template_key | text, not null | `CHECK` on the five keys (`dip`, `comeback`, `bear`, `trend`, `ai`); a new template updates the check |
| defaults_version | int, not null | The template version it follows: the one at creation, then each one the owner makes active while it runs (its untuned rules move with it) |
| started_version | int, not null | The template version at creation, never changed: its list or fund reads as tuned against that version's |
| name | text, not null | Unique per user among running strategies, case-insensitive: unique index on `(user_id, lower(name)) WHERE status = 'running'`. Archiving one frees its name |
| mode | text, not null | `simulation` \| `live`. Never changes |
| status | text, not null | `running` \| `ended` |
| started_on | date, not null | "since [date]" |
| ended_at | timestamptz, null | `CHECK ((status = 'ended') = (ended_at IS NOT NULL))`. When it was archived (the screens' word for `ended`, #96): archiving closes its waiting signals as `missed` and skips its AI round due; its results stop at this day |
| currency | char(3), not null | Fixed at creation. Budget, trade amounts and results are in it |
| budget_amount | numeric(14,2), not null | The most it can invest in total. Range checked in C# (€500 – €1,000,000 in euro) |
| budget_step | numeric(14,2), null | How much each buy is. Null for all in, all out. Check ≤ budget_amount |
| budget_max_steps | int, null | Max steps per stock, 1–20. Null for all in, all out. `CHECK ((budget_step IS NULL) = (budget_max_steps IS NULL))` |
| params | jsonb, not null | Every template setting, validated per template in C#. Winners at a discount: `{"minGainPct":50,"gainDays":168,"peakDays":60,"zoneStartPct":5,"zoneEndPct":15,"trendDays":200,"floorDays":50,"cooldownDays":10}` (records in `Templates/TemplateParams.cs`). One param is a date no screen shows, the day one of STL's own rules starts for the strategy; before it, the daily replay of the strategy's past keeps the POC's rule, so never edit or remove it: `lowBeforePeakFrom` (Winners at a discount; missing means never). Comeback strategies may still hold `volumeOnRiseFrom`, which nothing reads since #271 |
| backtest_defaults | jsonb, null | Its test settings (`Backtest/BacktestDefaults.cs`): the years, period, fee and spread always, from the version it follows and moved with it unless the user changed them; the money (budget, per trade, trades, monthly limit) only where *Save as defaults* set a test's own, null for its budget's. Null for the AI template (no backtest). Which stocks a test runs on is the test's mode, not saved |
| source_strategy_id | uuid FK → strategies, null, set null | The simulation a live strategy was copied from. A simulation can have several live copies |
| created_at, updated_at | timestamptz | |

The three `budget_*` columns map to a `Budget` value object in C#. Budget and settings can be changed while running; each change overwrites the current values.

- "[n] changed" is computed in C# from `params` vs the defaults of `defaults_version`, not stored.
- **Budget used** = cost of the buys (`amount + fee`) − cost of the shares sold, at average cost. Simulation: from `signal_trades`. Live: from non-deleted `user_trades`. A sale frees budget again. For *Index trend* the next buy reinvests what the sale returned, so budget used can go over the budget after a gain.
- **Lowering the budget** below what is used is allowed: the strategy stops signalling buys, nothing is sold, and "Budget used" can read over 100%.
- **Lowering max steps** below a stock's current step is allowed: that stock gets no more buys; its steps so far stay.

### `strategy_assets`

The stocks (or the one fund) a strategy watches. For a fund template, the fund the user picked ("Change"); exactly one active fund, checked in C#.

| Column | Type | Notes |
| --- | --- | --- |
| strategy_id | uuid FK → strategies, cascade | PK part |
| asset_id | uuid FK → assets | PK part |
| active | bool, not null | Inactive = unticked: still in the list, dimmed, and gives no signals |
| added_at | timestamptz, not null | |
| removed_at | timestamptz, null | Removed = gone from the list, and gives no signals. "Your trades in it stay in the results." |

At create time every starter-list asset is inserted active, except the ones the user unticked (the frontend draft keeps those).

`CHECK (removed_at IS NULL OR NOT active)`: a removed asset is never active.

**Can this asset signal?** One definition, in one C# query the engine and the screens share: `assets.active AND strategy_assets.active AND strategy_assets.removed_at IS NULL`. The three flags are different facts: `assets.active` is the market (delisted, for everyone), `strategy_assets.active` and `removed_at` are the user's choice for this strategy.

### `signals`

A simulation's signals each get exactly one signal trade. A Manual (`live`) strategy's signals get none since 2026-11-24 (#282): its position is the user's trades, and only signals the user did count as bought in the rules' replay.

- **Simulation:** the app acts on the signal itself, so it is created `confirmed`.
- **Live:** it starts `waiting`, and the user answers **Confirm**, **Skip** or **Snooze**. Snooze doesn't answer it: it stays `waiting` and the user is notified again the next day. It can be snoozed again until its window closes; then it is `missed`. A waiting signal can be confirmed later, with the real date.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| strategy_id | uuid FK → strategies, cascade | |
| asset_id | uuid FK → assets | |
| side | text, not null | `buy` \| `sell` |
| step_no | int, null | The "2" in "step 2 of 5"; null for sells |
| max_steps | int, null | The "5", as set on the signal day |
| step_amount | numeric(14,2), null | The "(€100)", as set on the signal day, in the strategy's currency |
| signal_date | date, not null | The close that met the rules |
| close_price | numeric(14,4), not null | "Close on [date]: $[XXX.XX]", in the asset's currency |
| facts | jsonb, not null | Rule facts for the signal text, e.g. `{"belowPeakPct":8,"aboveSma50":true}` |
| status | text, not null | `waiting` \| `confirmed` \| `skipped` \| `missed` |
| skip_reason | text, null | `price_ran_away` \| `didnt_trust_it` \| `no_cash` \| `other` |
| answered_at | timestamptz, null | Confirmed or skipped. Simulation signals get it when created |
| snoozed_until | date, null | Set by Snooze: the day the next notification goes out. Cleared when answered |
| ended_on | date, null | When the buy or sell window closed (→ `missed` if still waiting) |
| created_at | timestamptz | |

Indexes:
- Unique `(strategy_id, asset_id, signal_date, side)`, so the daily job is idempotent.
- `(strategy_id, status)` for the strategy page.
- Partial `(strategy_id) WHERE status = 'waiting'` for "Waiting for you", the snooze job and the missed-signal job.

Lifecycle checks, so an impossible state can't be stored:
- `CHECK (skip_reason IS NULL OR status = 'skipped')`
- `CHECK ((status IN ('confirmed', 'skipped')) = (answered_at IS NOT NULL))`
- `CHECK (snoozed_until IS NULL OR status = 'waiting')`
- `CHECK (status <> 'missed' OR ended_on IS NOT NULL)`
- `CHECK (side = 'buy' OR (step_no IS NULL AND max_steps IS NULL AND step_amount IS NULL))`: sells have no step. All-in buys have none either, so a buy may leave them null.
- `CHECK ((step_no IS NULL) = (max_steps IS NULL) AND (step_no IS NULL) = (step_amount IS NULL))`
- `CHECK (step_no IS NULL OR step_no BETWEEN 1 AND max_steps)`
- `CHECK (close_price > 0)`

### `signal_trades`

A simulation's trades, per strategy and asset: one trade per signal. Call them *signal trades*, not paper or rule trades. They are a simulation's results. Manual strategies get none since 2026-11-24 (#282); their older rows ("The rules alone" until then) were deleted by the `DropManualSignalTrades` migration.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| signal_id | uuid FK → signals, cascade, not null, unique | The signal that caused it |
| strategy_id | uuid FK → strategies, cascade | |
| asset_id | uuid FK → assets | |
| trade_date | date, not null | Next trading day after the signal |
| side | text, not null | `buy` \| `sell` |
| step_no | int, null | 1..max steps for buys; null for sells |
| price | numeric(14,4), not null | Opening price, in the asset's currency |
| shares | numeric(18,6), not null | |
| amount | numeric(14,2), not null | In the strategy's currency, without the fee |
| fee | numeric(14,2), not null, default 0 | The tested fee per trade, so simulations match the backtest: 0.2% of the amount plus 1 in the strategy's currency (€1, $1 or £1, not converted) |
| fx_rate | numeric(18,8), not null | Asset currency per strategy currency |
| created_at | timestamptz | |

Index `(strategy_id, asset_id, trade_date)`. The foreign key goes from `signal_trades` to `signals` only; `signals` has no `signal_trade_id`.

Sign checks: `price > 0`, `shares > 0`, `amount > 0`, `fee >= 0`, `fx_rate > 0`, `step_no IS NULL OR step_no >= 1`. The maths between them (`shares = amount × fx_rate ÷ price`) is computed in C#, not checked in the database: rounding would make an exact check fail.

### `user_trades`

Live mode only: what the user confirmed or logged by hand. Results in live come only from these.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| strategy_id | uuid FK → strategies, cascade | Checked in C#: strategy is live |
| asset_id | uuid FK → assets | |
| trade_date | date, not null | |
| side | text, not null | `buy` \| `sell` |
| price | numeric(14,4), not null | As entered, in the asset's currency |
| entered_as | text, not null | `amount` \| `shares`: what the user typed. Buys are usually entered as an amount; sells (all out) as shares |
| amount | numeric(14,2), not null | In the strategy's currency, without the fee. Entered, or derived from shares |
| shares | numeric(18,6), not null | Entered, or derived from amount |
| fee | numeric(14,2), not null, default 0 | In the strategy's currency |
| fx_rate | numeric(18,8), not null | Prefilled with the trade date's reference rate (looked up again if the date changes); the user can enter their broker's rate instead |
| fx_source | text, not null | `reference` \| `user` |
| source | text, not null | `signal` \| `manual`. `CHECK ((source = 'signal') = (signal_id IS NOT NULL))` |
| signal_id | uuid FK → signals, null | Unique among non-deleted trades: `UNIQUE (signal_id) WHERE deleted_at IS NULL` |
| deleted_at | timestamptz, null | Manual trades can be deleted |
| created_at, updated_at | timestamptz | |

Index `(strategy_id, asset_id, trade_date)`. Sign checks as on `signal_trades`: `price > 0`, `shares > 0`, `amount > 0`, `fee >= 0`, `fx_rate > 0`. The C# side derives the value that wasn't entered (`entered_as`) and is the only place that computes it.

### `daily_evaluations`

Where a stock stands under a strategy's rules on a trading day: the engine's verdict at that day's close. The daily check writes the newest evaluated day for each running strategy and each stock it can signal for; the strategy page's status pills read it. Cascades with its strategy.

| Column | Type | Notes |
| --- | --- | --- |
| strategy_id | uuid FK → strategies, cascade | PK part |
| asset_id | uuid FK → assets | PK part |
| date | date | PK part. The evaluated trading day |
| status | text, not null | `not_enough_data` \| `not_candidate` \| `watching` \| `buy_signal` \| `signal_ended` \| `building` \| `holding` \| `sell_signal` |
| step_no | int, null | The step a buy signal is for |
| facts | jsonb, not null | The numbers behind the day (`belowPeakPct`, `buyLine`…) |
| created_at | timestamptz | |

### `notifications`

Every notification the app sends, one row per channel. A notification goes out **once per channel**: the unique key stops a retry or a second job run from sending it twice.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| user_id | uuid FK → users, cascade | |
| signal_id | uuid FK → signals, cascade, null | What the notification is about, for `signal`, `snoozed` and `signal_ended`. Null for kinds about nothing in particular (`overview`, `ai_round`) |
| strategy_id | uuid FK → strategies, cascade, null | With `asset_id`, the stock a stock change push is about (`stock_candidate`, `stock_close`) |
| asset_id | uuid FK → assets, cascade, null | See `strategy_id` |
| kind | text, not null | `signal` (the first alert) \| `snoozed` (the next day after a Snooze) \| `overview` (the summary, no signal; a quiet day keeps its claim with "Not sent: nothing changed.") \| `ai_round` (AI rounds due: one per user and due day, `for_date` the due date, no signal) \| `signal_ended` (a buy signal ended unanswered) \| `stock_candidate`, `stock_close` (push only: a strategy's stock became a candidate or came close on the session `for_date`) \| `test` (push only: a test push the owner sent from `/admin/notifications`; not deduped) |
| channel | text, not null | `push` \| `email` |
| for_date | date, not null | The day it is for: the signal day, or the `snoozed_until` day |
| sent_at | timestamptz, null | Null while queued |
| failed_at | timestamptz, null | |
| error | text, null | Provider error, for support |
| title | varchar(200), null | A push's title as sent, for `/admin/notifications`. Null for emails and for pushes before 2026-11-24 |
| body | varchar(1000), null | A push's text as sent; see `title` |
| created_at | timestamptz | |

**Identity (the dedupe contract):** a notification is identified by who it's for, what kind it is, the channel, the day, and what it is about. "What it is about" is one nullable foreign key per subject: a signal, or a strategy's stock (`strategy_id` and `asset_id`).

- Unique `(user_id, kind, channel, for_date, signal_id, strategy_id, asset_id) NULLS NOT DISTINCT WHERE kind <> 'test'`, so rows with no subject (the overview) are deduplicated too. Test pushes aren't: the owner may send several a day.
- Index `(channel, created_at)` for the admin list of pushes.
- `CHECK ((kind IN ('signal', 'snoozed', 'signal_ended')) = (signal_id IS NOT NULL))` and `CHECK ((kind IN ('stock_candidate', 'stock_close')) = (strategy_id IS NOT NULL AND asset_id IS NOT NULL))`.
- A new subject adds its own column and joins the key and the check: AI rounds will add `ai_round_id` (FK → ai_rounds), not a generic id.

No row is created for a channel the user can't receive (no push subscription) or that the strategy has off (`notifications` for email, `push` for push). Push goes to all the user's devices as one row; a per-device log can come later if support needs it.

### `app_settings`

The admin page's settings (`Admin/SettingDefinitions.cs` lists which). One row per setting set or cleared on the page; no row means the server's environment, then the default.

| Column | Type | Notes |
| --- | --- | --- |
| key | text PK | `SMTP_USER`, `SMTP_PASSWORD`… |
| value | text, null | Plain text, except secrets: encrypted with ASP.NET Core Data Protection (keys in the service's systemd `StateDirectory`, not in the database). Null: cleared, which hides the server's value too |
| created_at, updated_at | timestamptz | |

### `template_versions`

Versions of what a template's new strategies start with, made on `/admin/templates` (`Admin/AdminTemplates.cs`, read by `Templates/TemplateStore.cs`). A version is a fixed snapshot, never edited or deleted. Version 1 of each template is the catalogue's tested values, seeded by the migration. Saving on the page adds the next version and makes it active; any version can be made active again. `strategies.started_version` is the version a strategy started from, never changed: its list or fund reads as tuned against that version's. `strategies.defaults_version` (not a foreign key) is the version a strategy follows: the one it started from, then each version made active while it runs (`Admin/TemplateFollow.cs`), which moves its settings still at the old version's defaults to the new ones; "tuned" on its page compares with that version. `backtest_defaults` (jsonb, null) holds the version's test settings in full (years, period, budget, per trade, trades, monthly limit, fee, spread; no per trade and trades for *Index trend*); version 1 is seeded with the code's. Null for the AI template, which has no backtest.

| Column | Type | Notes |
| --- | --- | --- |
| template_key, version | text, integer, PK | One of the catalogue's keys (CHECK); version from 1 |
| defaults | jsonb | Every Advanced settings default by setting key, `{"zoneEndPct": 12, …}`. A value the code no longer accepts makes every default the catalogue's |
| asset_ids | uuid[] | The starter list, or the one fund of a fund template. Assets hidden since are left out of new strategies |
| close_pct | numeric(4,1) | "Getting close": a candidate within this % of its buy rule (dashboard card, summary's stock changes). 0.5 to 10 |
| active | boolean | The version new strategies take: one per template (unique partial index `ux_template_versions_active`) |
| created_at | timestamptz | |

### `feedback_items`

In-app feedback notes (`bug` | `idea` | `note` | `feature`). Any logged-in user with a verified email (`email_verified_at IS NOT NULL`) can submit one (from selected text on any screen, or as a general comment); only the owner lists, edits, closes/reopens or deletes them on `/admin` and `/feedback`. Cascades from `users`.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| user_id | uuid FK → users, cascade, not null | Author |
| kind | text, not null | `bug` \| `idea` \| `note` \| `feature` (`CHECK`) |
| status | text, not null, default `open` | `open` \| `closed` \| `validated` (`CHECK`) |
| text | text, not null | The user's comment (up to 4,000 chars) |
| route | text, null | In-app path (`/dashboard`, `/strategies/…`) |
| element | text, null | Short DOM selector (`main > section.card > p:nth-of-type(2)`) |
| selected_text | text, null | Quoted text selected on the page |
| closed_at | timestamptz, null | `CHECK ((status <> 'open') = (closed_at IS NOT NULL))`; kept when an item goes from closed to validated |
| created_at, updated_at | timestamptz | |

Index `(status, created_at)` and `(user_id)`.

### `admin_alerts`

Problems the background jobs found, for the owner's Alerts page (`/admin/alerts`) instead of emails (ROADMAP item 21). One row per problem, by `key`: a job raises it each time it sees it (`count` goes up) and clears it once a run finds it gone. The owner can dismiss an open one: it stays quiet while the problem lasts, and opens again (counting from 1) only after it cleared and came back. The daily run deletes alerts cleared over 30 days ago. Cascades from `strategies`.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| key | varchar(200), unique, not null | `daily-check`, `prices:SAP.DE`, `prices:behind`, `strategy:{id}`, `ai-strategy:{id}`, `email:notifications`, `email:account` |
| source | text, not null | `daily_check` \| `prices` \| `strategies` \| `ai_strategies` \| `email` (`CHECK`). A run of one source clears that source's alerts it didn't raise. |
| status | text, not null, default `open` | `open` \| `dismissed` \| `cleared` (`CHECK`) |
| title | varchar(200), not null | |
| detail | varchar(2000), null | For a strategy: its owner's email, template and mode, then each stock's problem. Never an email's address or body. |
| strategy_id | uuid FK → strategies, cascade, null | |
| count | int, not null | Times seen since it opened (`CHECK count >= 1`) |
| first_seen_at, last_seen_at | timestamptz, not null | |
| closed_at | timestamptz, null | When dismissed or cleared: `CHECK ((status = 'open') = (closed_at IS NULL))` |

Index `(status, last_seen_at)` and `(strategy_id)`.

### `email_suppressions`

Addresses the mail service (Brevo's webhook, `POST /email/events`) reported as bounced, invalid or complaining. The sender never sends them the overview or the alerts (not the emails someone just asked for, like a confirmation or a password link). Nothing removes a row but the owner, in the database.

| Column | Type | Notes |
| --- | --- | --- |
| id | uuid PK | |
| email | citext, unique, not null | Not linked to `users`: it also holds addresses that never had an account |
| reason | text, not null | `bounced` \| `invalid` \| `complaint` (`CHECK`) |
| created_at | timestamptz, not null, default `now()` | |

### `prices_daily`

One row per asset and trading day, from Yahoo, in the asset's currency, adjusted for splits and dividends (as the POC's prices are). Refreshed once a day after the US close; a re-adjusted history (a split or dividend) is detected and replaced in full.

| Column | Type | Notes |
| --- | --- | --- |
| asset_id | uuid FK → assets, cascade | PK part |
| date | date | PK part. The day in the exchange's time zone |
| open, high, low, close | numeric(14,4), not null | `> 0`, `low <= high` |
| volume | bigint, not null | `>= 0`; 0 when Yahoo has none (indexes, rates) |

Index on `date` alone, so the newest day is found without scanning the table.

### `fx_rates`

Units of `quote` per one `base` on a day, from the day's close: `EUR`→`USD` is USD per EUR, the `fx_rate` of a trade. Only the euro as the base for now (`EURUSD=X`, `EURGBP=X`, `EURHKD=X`); other pairs are computed from two of these.

| Column | Type | Notes |
| --- | --- | --- |
| date | date | PK part |
| base, quote | char(3) | PK parts |
| rate | numeric(18,8), not null | `> 0` |

## Later, with the engine or the AI feature (not in this migration)

- `backtest_results (template_key, defaults_version or params_hash, currency, period, template_pct, index_pct, worst_year_pct, trades)`, cached by parameter set.
- AI: `ai_rounds`, `ai_round_scores`, the user's sharing consent, `signals.ai_round_id`, and `research.shared_ai_rounds` in its own schema with no user id.
