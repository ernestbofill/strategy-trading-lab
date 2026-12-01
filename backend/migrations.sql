CREATE TABLE IF NOT EXISTS "__EFMigrationsHistory" (
    migration_id character varying(150) NOT NULL,
    product_version character varying(32) NOT NULL,
    CONSTRAINT pk___ef_migrations_history PRIMARY KEY (migration_id)
);

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE EXTENSION IF NOT EXISTS citext;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE assets (
        id uuid NOT NULL,
        symbol text NOT NULL,
        exchange text NOT NULL,
        name text NOT NULL,
        kind text NOT NULL,
        currency char(3) NOT NULL,
        active boolean NOT NULL DEFAULT TRUE,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_assets PRIMARY KEY (id),
        CONSTRAINT ck_assets_kind CHECK (kind IN ('stock', 'fund'))
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE users (
        id uuid NOT NULL,
        email citext NOT NULL,
        password_hash text,
        email_verified_at timestamptz,
        time_zone text NOT NULL,
        locale text NOT NULL,
        currency char(3) NOT NULL DEFAULT 'EUR',
        overview_email boolean NOT NULL DEFAULT TRUE,
        disclaimer_accepted_at timestamptz,
        created_at timestamptz NOT NULL DEFAULT (now()),
        updated_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_users PRIMARY KEY (id)
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE asset_texts (
        asset_id uuid NOT NULL,
        locale text NOT NULL,
        what text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_asset_texts PRIMARY KEY (asset_id, locale),
        CONSTRAINT fk_asset_texts_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE push_subscriptions (
        id uuid NOT NULL,
        user_id uuid NOT NULL,
        endpoint text NOT NULL,
        p256dh text NOT NULL,
        auth text NOT NULL,
        last_failed_at timestamptz,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_push_subscriptions PRIMARY KEY (id),
        CONSTRAINT fk_push_subscriptions_users_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE strategies (
        id uuid NOT NULL,
        user_id uuid NOT NULL,
        template_key text NOT NULL,
        defaults_version integer NOT NULL,
        name text NOT NULL,
        mode text NOT NULL,
        status text NOT NULL,
        started_on date NOT NULL,
        ended_at timestamptz,
        notifications boolean NOT NULL DEFAULT TRUE,
        currency char(3) NOT NULL,
        params jsonb NOT NULL,
        source_strategy_id uuid,
        created_at timestamptz NOT NULL DEFAULT (now()),
        updated_at timestamptz NOT NULL DEFAULT (now()),
        budget_amount numeric(14,2) NOT NULL,
        budget_max_steps integer,
        budget_step numeric(14,2),
        CONSTRAINT pk_strategies PRIMARY KEY (id),
        CONSTRAINT ck_strategies_budget_step CHECK (budget_step <= budget_amount),
        CONSTRAINT ck_strategies_budget_steps CHECK ((budget_step IS NULL) = (budget_max_steps IS NULL)),
        CONSTRAINT ck_strategies_ended_at CHECK ((status = 'ended') = (ended_at IS NOT NULL)),
        CONSTRAINT ck_strategies_mode CHECK (mode IN ('simulation', 'live')),
        CONSTRAINT ck_strategies_status CHECK (status IN ('running', 'ended')),
        CONSTRAINT ck_strategies_template_key CHECK (template_key IN ('dip', 'comeback', 'bear', 'trend', 'ai')),
        CONSTRAINT fk_strategies_strategies_source_strategy_id FOREIGN KEY (source_strategy_id) REFERENCES strategies (id) ON DELETE SET NULL,
        CONSTRAINT fk_strategies_users_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE signals (
        id uuid NOT NULL,
        strategy_id uuid NOT NULL,
        asset_id uuid NOT NULL,
        side text NOT NULL,
        step_no integer,
        max_steps integer,
        step_amount numeric(14,2),
        signal_date date NOT NULL,
        close_price numeric(14,4) NOT NULL,
        facts jsonb NOT NULL,
        status text NOT NULL,
        skip_reason text,
        answered_at timestamptz,
        snoozed_until date,
        ended_on date,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_signals PRIMARY KEY (id),
        CONSTRAINT ck_signals_answered_at CHECK ((status IN ('confirmed', 'skipped')) = (answered_at IS NOT NULL)),
        CONSTRAINT ck_signals_close_price CHECK (close_price > 0),
        CONSTRAINT ck_signals_missed_ended_on CHECK (status <> 'missed' OR ended_on IS NOT NULL),
        CONSTRAINT ck_signals_sell_no_step CHECK (side = 'buy' OR (step_no IS NULL AND max_steps IS NULL AND step_amount IS NULL)),
        CONSTRAINT ck_signals_side CHECK (side IN ('buy', 'sell')),
        CONSTRAINT ck_signals_skip_reason CHECK (skip_reason IN ('price_ran_away', 'didnt_trust_it', 'no_cash', 'other')),
        CONSTRAINT ck_signals_skip_reason_skipped CHECK (skip_reason IS NULL OR status = 'skipped'),
        CONSTRAINT ck_signals_snoozed_until CHECK (snoozed_until IS NULL OR status = 'waiting'),
        CONSTRAINT ck_signals_status CHECK (status IN ('waiting', 'confirmed', 'skipped', 'missed')),
        CONSTRAINT ck_signals_step_no CHECK (step_no IS NULL OR step_no BETWEEN 1 AND max_steps),
        CONSTRAINT ck_signals_step_together CHECK ((step_no IS NULL) = (max_steps IS NULL) AND (step_no IS NULL) = (step_amount IS NULL)),
        CONSTRAINT fk_signals_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id),
        CONSTRAINT fk_signals_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE strategy_assets (
        strategy_id uuid NOT NULL,
        asset_id uuid NOT NULL,
        active boolean NOT NULL,
        added_at timestamptz NOT NULL,
        removed_at timestamptz,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_strategy_assets PRIMARY KEY (strategy_id, asset_id),
        CONSTRAINT ck_strategy_assets_removed CHECK (removed_at IS NULL OR NOT active),
        CONSTRAINT fk_strategy_assets_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id),
        CONSTRAINT fk_strategy_assets_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE notifications (
        id uuid NOT NULL,
        user_id uuid NOT NULL,
        signal_id uuid,
        kind text NOT NULL,
        channel text NOT NULL,
        for_date date NOT NULL,
        sent_at timestamptz,
        failed_at timestamptz,
        error text,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_notifications PRIMARY KEY (id),
        CONSTRAINT ck_notifications_channel CHECK (channel IN ('push', 'email')),
        CONSTRAINT ck_notifications_kind CHECK (kind IN ('signal', 'snoozed')),
        CONSTRAINT ck_notifications_signal_id CHECK ((kind IN ('signal', 'snoozed')) = (signal_id IS NOT NULL)),
        CONSTRAINT fk_notifications_signals_signal_id FOREIGN KEY (signal_id) REFERENCES signals (id) ON DELETE CASCADE,
        CONSTRAINT fk_notifications_users_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE signal_trades (
        id uuid NOT NULL,
        signal_id uuid NOT NULL,
        strategy_id uuid NOT NULL,
        asset_id uuid NOT NULL,
        trade_date date NOT NULL,
        side text NOT NULL,
        step_no integer,
        price numeric(14,4) NOT NULL,
        shares numeric(18,6) NOT NULL,
        amount numeric(14,2) NOT NULL,
        fee numeric(14,2) NOT NULL DEFAULT 0.0,
        fx_rate numeric(18,8) NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_signal_trades PRIMARY KEY (id),
        CONSTRAINT ck_signal_trades_amount CHECK (amount > 0),
        CONSTRAINT ck_signal_trades_fee CHECK (fee >= 0),
        CONSTRAINT ck_signal_trades_fx_rate CHECK (fx_rate > 0),
        CONSTRAINT ck_signal_trades_price CHECK (price > 0),
        CONSTRAINT ck_signal_trades_shares CHECK (shares > 0),
        CONSTRAINT ck_signal_trades_side CHECK (side IN ('buy', 'sell')),
        CONSTRAINT ck_signal_trades_step_no CHECK (step_no IS NULL OR step_no >= 1),
        CONSTRAINT fk_signal_trades_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id),
        CONSTRAINT fk_signal_trades_signals_signal_id FOREIGN KEY (signal_id) REFERENCES signals (id) ON DELETE CASCADE,
        CONSTRAINT fk_signal_trades_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE TABLE user_trades (
        id uuid NOT NULL,
        strategy_id uuid NOT NULL,
        asset_id uuid NOT NULL,
        trade_date date NOT NULL,
        side text NOT NULL,
        price numeric(14,4) NOT NULL,
        entered_as text NOT NULL,
        amount numeric(14,2) NOT NULL,
        shares numeric(18,6) NOT NULL,
        fee numeric(14,2) NOT NULL DEFAULT 0.0,
        fx_rate numeric(18,8) NOT NULL,
        fx_source text NOT NULL,
        source text NOT NULL,
        signal_id uuid,
        deleted_at timestamptz,
        created_at timestamptz NOT NULL DEFAULT (now()),
        updated_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_user_trades PRIMARY KEY (id),
        CONSTRAINT ck_user_trades_amount CHECK (amount > 0),
        CONSTRAINT ck_user_trades_entered_as CHECK (entered_as IN ('amount', 'shares')),
        CONSTRAINT ck_user_trades_fee CHECK (fee >= 0),
        CONSTRAINT ck_user_trades_fx_rate CHECK (fx_rate > 0),
        CONSTRAINT ck_user_trades_fx_source CHECK (fx_source IN ('reference', 'user')),
        CONSTRAINT ck_user_trades_price CHECK (price > 0),
        CONSTRAINT ck_user_trades_shares CHECK (shares > 0),
        CONSTRAINT ck_user_trades_side CHECK (side IN ('buy', 'sell')),
        CONSTRAINT ck_user_trades_source CHECK (source IN ('signal', 'manual')),
        CONSTRAINT ck_user_trades_source_signal CHECK ((source = 'signal') = (signal_id IS NOT NULL)),
        CONSTRAINT fk_user_trades_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id),
        CONSTRAINT fk_user_trades_signals_signal_id FOREIGN KEY (signal_id) REFERENCES signals (id),
        CONSTRAINT fk_user_trades_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    INSERT INTO users (id, created_at, currency, disclaimer_accepted_at, email, email_verified_at, locale, overview_email, password_hash, time_zone, updated_at)
    VALUES ('019a0000-0000-7000-8000-000000000001', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'EUR', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'dev@strategytradinglab.local', NULL, 'en', TRUE, NULL, 'Europe/Madrid', TIMESTAMPTZ '2026-10-18T00:00:00+00:00');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_assets_symbol_exchange ON assets (symbol, exchange);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_notifications_signal_id ON notifications (signal_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_notifications_user_id_kind_channel_for_date_signal_id ON notifications (user_id, kind, channel, for_date, signal_id) NULLS NOT DISTINCT;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_push_subscriptions_endpoint ON push_subscriptions (endpoint);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_push_subscriptions_user_id ON push_subscriptions (user_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_signal_trades_asset_id ON signal_trades (asset_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_signal_trades_signal_id ON signal_trades (signal_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_signal_trades_strategy_id_asset_id_trade_date ON signal_trades (strategy_id, asset_id, trade_date);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_signals_asset_id ON signals (asset_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_signals_strategy_id_asset_id_signal_date_side ON signals (strategy_id, asset_id, signal_date, side);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_signals_strategy_id_status ON signals (strategy_id, status);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_signals_strategy_id_waiting ON signals (strategy_id) WHERE status = 'waiting';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_strategies_source_strategy_id ON strategies (source_strategy_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_strategies_user_id ON strategies (user_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_strategy_assets_asset_id ON strategy_assets (asset_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_user_trades_asset_id ON user_trades (asset_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_user_trades_signal_id ON user_trades (signal_id) WHERE deleted_at IS NULL;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE INDEX ix_user_trades_strategy_id_asset_id_trade_date ON user_trades (strategy_id, asset_id, trade_date);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ix_users_email ON users (email);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    CREATE UNIQUE INDEX ux_strategies_user_id_running_name ON strategies (user_id, lower(name)) WHERE status = 'running';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018102306_InitialCreate') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261018102306_InitialCreate', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018132440_SeedTemplateAssets') THEN
    ALTER TABLE assets DROP CONSTRAINT ck_assets_kind;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018132440_SeedTemplateAssets') THEN
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000001', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Eaton', 'ETN');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000002', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Modine', 'MOD');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000003', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Monolithic Power Systems', 'MPWR');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000004', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'nVent Electric', 'NVT');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000005', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Super Micro Computer', 'SMCI');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000006', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Vertiv', 'VRT');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000007', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Vicor', 'VICR');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000008', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Moderna', 'MRNA');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000009', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Palantir Technologies', 'PLTR');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000010', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Salesforce', 'CRM');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000011', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'ServiceNow', 'NOW');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000012', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Snowflake', 'SNOW');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000013', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Tesla', 'TSLA');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000014', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Zeta Global', 'ZETA');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000015', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'stock', 'Zscaler', 'ZS');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000016', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNYS', 'stock', 'Coherent', 'COHR');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000017', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'EUR', 'XPAR', 'stock', 'Schneider Electric', 'SU.PA');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000018', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'HKD', 'XHKG', 'stock', 'BYD', '1211.HK');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000019', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'GBP', 'XLON', 'stock', 'Molten Ventures', 'GROW.L');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000000020', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'DKK', 'XCSE', 'stock', 'cBrain', 'CBRAIN.CO');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000001001', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'ARCX', 'fund', 'SPDR S&P 500 ETF', 'SPY');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000001002', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XLON', 'fund', 'iShares Core S&P 500 UCITS ETF', 'CSPX.L');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000001003', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'EUR', 'XAMS', 'fund', 'iShares Core MSCI World UCITS ETF', 'IWDA.AS');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000001004', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'fund', 'Invesco QQQ Trust', 'QQQ');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000001005', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'ARCX', 'fund', 'iShares MSCI South Korea ETF', 'EWY');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000001006', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'fund', 'iShares MSCI China ETF', 'MCHI');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000002001', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'USD', 'XNAS', 'index', 'Nasdaq-100', '^NDX');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000002002', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'EUR', 'XETR', 'index', 'DAX', '^GDAXI');
    INSERT INTO assets (id, active, created_at, currency, exchange, kind, name, symbol)
    VALUES ('019a0000-0000-7000-8001-000000002003', TRUE, TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'JPY', 'XJPX', 'index', 'Nikkei 225', '^N225');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018132440_SeedTemplateAssets') THEN
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000001', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Electrical power equipment');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000002', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Cooling for data centres and vehicles');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000003', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Power chips for computers and cars');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000004', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Electrical enclosures and cooling');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000005', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Servers for AI and data centres');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000006', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Power and cooling for data centres');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000007', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Power modules for servers and electronics');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000008', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'mRNA vaccines and medicines');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000009', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Data analysis software');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000010', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Customer management software');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000011', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Workflow software for companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000012', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Cloud data platform');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000013', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Electric cars and batteries');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000014', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Marketing software and data');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000015', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Cloud security software');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000016', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Lasers and optical parts for networks');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000017', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Electrical power and automation equipment');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000018', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Electric cars and batteries');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000019', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Invests in young tech companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000000020', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Software for governments');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000001001', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Tracks the 500 largest US companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000001002', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Tracks the 500 largest US companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000001003', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Large companies in developed countries');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000001004', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Tracks the Nasdaq-100');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000001005', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Large South Korean companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000001006', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'Large Chinese companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000002001', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'The 100 largest non-financial Nasdaq companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000002002', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', 'The 40 largest German companies');
    INSERT INTO asset_texts (asset_id, locale, created_at, what)
    VALUES ('019a0000-0000-7000-8001-000000002003', 'en', TIMESTAMPTZ '2026-10-18T00:00:00+00:00', '225 large Japanese companies');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018132440_SeedTemplateAssets') THEN
    ALTER TABLE assets ADD CONSTRAINT ck_assets_kind CHECK (kind IN ('stock', 'fund', 'index'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261018132440_SeedTemplateAssets') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261018132440_SeedTemplateAssets', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261020210314_SeedErnest') THEN
    UPDATE users SET email = 'ernest@strategytradinglab.local', password_hash = 'AQAAAAIAAYagAAAAEEkw/SFwEfBT+xCwwf3uaFOLXNoGjm9pJWiDNunC/TnZTcSPl8IDVQolTo5td97WGA=='
    WHERE id = '019a0000-0000-7000-8000-000000000001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261020210314_SeedErnest') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261020210314_SeedErnest', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021191601_AddAppSettings') THEN
    CREATE TABLE app_settings (
        key text NOT NULL,
        value text,
        created_at timestamptz NOT NULL DEFAULT (now()),
        updated_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_app_settings PRIMARY KEY (key)
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021191601_AddAppSettings') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261021191601_AddAppSettings', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    DELETE FROM users
    WHERE id = '019a0000-0000-7000-8000-000000000001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    CREATE TABLE email_tokens (
        id uuid NOT NULL,
        user_id uuid NOT NULL,
        purpose text NOT NULL,
        token_hash bytea NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        expires_at timestamptz NOT NULL,
        used_at timestamptz,
        CONSTRAINT pk_email_tokens PRIMARY KEY (id),
        CONSTRAINT ck_email_tokens_purpose CHECK (purpose IN ('verify_email', 'reset_password')),
        CONSTRAINT fk_email_tokens_users_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    CREATE TABLE sessions (
        id uuid NOT NULL,
        user_id uuid NOT NULL,
        token_hash bytea NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        last_used_at timestamptz NOT NULL,
        expires_at timestamptz NOT NULL,
        user_agent text,
        CONSTRAINT pk_sessions PRIMARY KEY (id),
        CONSTRAINT fk_sessions_users_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    CREATE UNIQUE INDEX ix_email_tokens_token_hash ON email_tokens (token_hash);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    CREATE INDEX ix_email_tokens_user_id ON email_tokens (user_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    CREATE UNIQUE INDEX ix_sessions_token_hash ON sessions (token_hash);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    CREATE INDEX ix_sessions_user_id ON sessions (user_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261021204337_AddAccounts') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261021204337_AddAccounts', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023165230_AddPrices') THEN
    CREATE TABLE fx_rates (
        date date NOT NULL,
        base char(3) NOT NULL,
        quote char(3) NOT NULL,
        rate numeric(18,8) NOT NULL,
        CONSTRAINT pk_fx_rates PRIMARY KEY (date, base, quote),
        CONSTRAINT ck_fx_rates_rate CHECK (rate > 0)
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023165230_AddPrices') THEN
    CREATE TABLE prices_daily (
        asset_id uuid NOT NULL,
        date date NOT NULL,
        open numeric(14,4) NOT NULL,
        high numeric(14,4) NOT NULL,
        low numeric(14,4) NOT NULL,
        close numeric(14,4) NOT NULL,
        volume bigint NOT NULL,
        CONSTRAINT pk_prices_daily PRIMARY KEY (asset_id, date),
        CONSTRAINT ck_prices_daily_prices CHECK (open > 0 AND high > 0 AND low > 0 AND close > 0),
        CONSTRAINT ck_prices_daily_range CHECK (low <= high),
        CONSTRAINT ck_prices_daily_volume CHECK (volume >= 0),
        CONSTRAINT fk_prices_daily_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023165230_AddPrices') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261023165230_AddPrices', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023165841_AddUserRole') THEN
    ALTER TABLE users ADD role text NOT NULL DEFAULT 'user';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023165841_AddUserRole') THEN
    ALTER TABLE users ADD CONSTRAINT ck_users_role CHECK (role IN ('user', 'vip', 'owner'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023165841_AddUserRole') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261023165841_AddUserRole', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023172056_IndexPricesByDate') THEN
    CREATE INDEX ix_prices_daily_date ON prices_daily (date);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023172056_IndexPricesByDate') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261023172056_IndexPricesByDate', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023181830_AddDailyEvaluations') THEN
    CREATE TABLE daily_evaluations (
        strategy_id uuid NOT NULL,
        asset_id uuid NOT NULL,
        date date NOT NULL,
        status text NOT NULL,
        step_no integer,
        facts jsonb NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_daily_evaluations PRIMARY KEY (strategy_id, asset_id, date),
        CONSTRAINT ck_daily_evaluations_status CHECK (status IN ('not_enough_data', 'not_candidate', 'watching', 'buy_signal', 'signal_ended', 'building', 'holding')),
        CONSTRAINT ck_daily_evaluations_step_no CHECK (step_no IS NULL OR step_no >= 1),
        CONSTRAINT fk_daily_evaluations_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id),
        CONSTRAINT fk_daily_evaluations_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023181830_AddDailyEvaluations') THEN
    CREATE INDEX ix_daily_evaluations_asset_id ON daily_evaluations (asset_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261023181830_AddDailyEvaluations') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261023181830_AddDailyEvaluations', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261024072454_AddOverviewNotification') THEN
    ALTER TABLE notifications DROP CONSTRAINT ck_notifications_kind;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261024072454_AddOverviewNotification') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_kind CHECK (kind IN ('signal', 'snoozed', 'overview'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261024072454_AddOverviewNotification') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261024072454_AddOverviewNotification', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025111405_AddFeedbackItems') THEN
    CREATE TABLE feedback_items (
        id uuid NOT NULL,
        user_id uuid NOT NULL,
        kind text NOT NULL,
        status text NOT NULL DEFAULT 'open',
        text text NOT NULL,
        route text,
        element text,
        selected_text text,
        closed_at timestamptz,
        created_at timestamptz NOT NULL DEFAULT (now()),
        updated_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_feedback_items PRIMARY KEY (id),
        CONSTRAINT ck_feedback_items_closed_at CHECK ((status = 'closed') = (closed_at IS NOT NULL)),
        CONSTRAINT ck_feedback_items_kind CHECK (kind IN ('bug', 'idea', 'note', 'feature')),
        CONSTRAINT ck_feedback_items_status CHECK (status IN ('open', 'closed')),
        CONSTRAINT fk_feedback_items_users_user_id FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025111405_AddFeedbackItems') THEN
    CREATE INDEX ix_feedback_items_status_created_at ON feedback_items (status, created_at);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025111405_AddFeedbackItems') THEN
    CREATE INDEX ix_feedback_items_user_id ON feedback_items (user_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025111405_AddFeedbackItems') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261025111405_AddFeedbackItems', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025120000_AddSellSignalEvaluation') THEN
    ALTER TABLE daily_evaluations DROP CONSTRAINT ck_daily_evaluations_status;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025120000_AddSellSignalEvaluation') THEN
    ALTER TABLE daily_evaluations ADD CONSTRAINT ck_daily_evaluations_status CHECK (status IN ('not_enough_data', 'not_candidate', 'watching', 'buy_signal', 'signal_ended', 'building', 'holding', 'sell_signal'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025120000_AddSellSignalEvaluation') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261025120000_AddSellSignalEvaluation', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    ALTER TABLE assets ADD added_by uuid;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    ALTER TABLE assets ADD industry text;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    ALTER TABLE assets ADD sector text;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000002';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000003';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000004';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000005';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000006';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000007';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000008';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000009';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000010';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000011';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000012';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000013';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000014';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000015';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000016';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000017';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000018';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000019';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000020';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001002';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001003';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001004';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001005';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001006';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000002001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000002002';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    UPDATE assets SET added_by = NULL, industry = NULL, sector = NULL
    WHERE id = '019a0000-0000-7000-8001-000000002003';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    CREATE INDEX ix_assets_added_by ON assets (added_by);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    ALTER TABLE assets ADD CONSTRAINT fk_assets_users_added_by FOREIGN KEY (added_by) REFERENCES users (id) ON DELETE SET NULL;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183235_AddAssetSource') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261025183235_AddAssetSource', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    ALTER TABLE notifications DROP CONSTRAINT ck_notifications_kind;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    ALTER TABLE users ADD ai_sharing boolean NOT NULL DEFAULT FALSE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    ALTER TABLE users ADD ai_sharing_changed_at timestamptz;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    CREATE TABLE ai_rounds (
        id uuid NOT NULL,
        strategy_id uuid NOT NULL,
        due_on date NOT NULL,
        status text NOT NULL,
        done_at timestamptz,
        session_date date,
        prompt_version integer,
        prompt_edited boolean NOT NULL DEFAULT FALSE,
        prompt_text text,
        ai_model text,
        answer text,
        scores jsonb,
        created_at timestamptz NOT NULL DEFAULT (now()),
        updated_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_ai_rounds PRIMARY KEY (id),
        CONSTRAINT ck_ai_rounds_done CHECK ((status = 'done') = (done_at IS NOT NULL)),
        CONSTRAINT ck_ai_rounds_done_answer CHECK (status <> 'done' OR (answer IS NOT NULL AND scores IS NOT NULL AND ai_model IS NOT NULL AND session_date IS NOT NULL)),
        CONSTRAINT ck_ai_rounds_status CHECK (status IN ('due', 'done', 'skipped')),
        CONSTRAINT fk_ai_rounds_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    CREATE TABLE shared_ai_rounds (
        id uuid NOT NULL,
        round_on date NOT NULL,
        ai_model text NOT NULL,
        prompt_version integer NOT NULL,
        prompt_edited boolean NOT NULL,
        sources jsonb NOT NULL,
        stocks jsonb NOT NULL,
        answer text NOT NULL,
        scores jsonb NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_shared_ai_rounds PRIMARY KEY (id)
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_kind CHECK (kind IN ('signal', 'snoozed', 'overview', 'ai_round'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    CREATE UNIQUE INDEX ix_ai_rounds_strategy_id_due_on ON ai_rounds (strategy_id, due_on);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    CREATE UNIQUE INDEX ux_ai_rounds_strategy_id_due ON ai_rounds (strategy_id) WHERE status = 'due';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    CREATE INDEX ix_shared_ai_rounds_round_on ON shared_ai_rounds (round_on);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025183508_AddAiRounds') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261025183508_AddAiRounds', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025223640_LinkSharedAiRounds') THEN
    ALTER TABLE ai_rounds ADD shared_round_id uuid;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025223640_LinkSharedAiRounds') THEN
    CREATE INDEX ix_ai_rounds_shared_round_id ON ai_rounds (shared_round_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025223640_LinkSharedAiRounds') THEN
    ALTER TABLE ai_rounds ADD CONSTRAINT fk_ai_rounds_shared_ai_rounds_shared_round_id FOREIGN KEY (shared_round_id) REFERENCES shared_ai_rounds (id) ON DELETE SET NULL;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261025223640_LinkSharedAiRounds') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261025223640_LinkSharedAiRounds', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261027195630_AiRoundsInDaysAndExtra') THEN
    DROP INDEX ix_ai_rounds_strategy_id_due_on;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261027195630_AiRoundsInDaysAndExtra') THEN
    ALTER TABLE ai_rounds ADD extra boolean NOT NULL DEFAULT FALSE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261027195630_AiRoundsInDaysAndExtra') THEN
    CREATE UNIQUE INDEX ix_ai_rounds_strategy_id_due_on_extra ON ai_rounds (strategy_id, due_on, extra);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261027195630_AiRoundsInDaysAndExtra') THEN
    UPDATE strategies
    SET params = (params - 'everyWeeks') || jsonb_build_object('everyDays', (params->>'everyWeeks')::int * 7)
    WHERE template_key = 'ai' AND params ? 'everyWeeks';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261027195630_AiRoundsInDaysAndExtra') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261027195630_AiRoundsInDaysAndExtra', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261028205950_AddStrategyArchivedAt') THEN
    ALTER TABLE strategies ADD archived_at timestamptz;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261028205950_AddStrategyArchivedAt') THEN
    ALTER TABLE strategies ADD CONSTRAINT ck_strategies_archived_at CHECK (archived_at IS NULL OR status = 'ended');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261028205950_AddStrategyArchivedAt') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261028205950_AddStrategyArchivedAt', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030173342_MergeEndIntoArchive') THEN
    ALTER TABLE strategies DROP CONSTRAINT ck_strategies_archived_at;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030173342_MergeEndIntoArchive') THEN
    ALTER TABLE strategies DROP COLUMN archived_at;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030173342_MergeEndIntoArchive') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261030173342_MergeEndIntoArchive', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    ALTER TABLE users ADD first_name character varying(100);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    ALTER TABLE users ADD invite_id uuid;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    ALTER TABLE users ADD last_name character varying(100);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    CREATE TABLE invites (
        id uuid NOT NULL,
        code character varying(9) NOT NULL,
        created_by uuid NOT NULL,
        role text NOT NULL DEFAULT 'vip',
        first_name character varying(100) NOT NULL,
        last_name character varying(100),
        email citext,
        locale text NOT NULL,
        max_uses integer NOT NULL DEFAULT 1,
        uses integer NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        sent_at timestamptz,
        revoked_at timestamptz,
        CONSTRAINT pk_invites PRIMARY KEY (id),
        CONSTRAINT ck_invites_locale CHECK (locale IN ('en', 'ca')),
        CONSTRAINT ck_invites_role CHECK (role IN ('user', 'vip', 'owner')),
        CONSTRAINT ck_invites_uses CHECK (uses >= 0 AND uses <= max_uses),
        CONSTRAINT fk_invites_users_created_by FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    CREATE INDEX ix_users_invite_id ON users (invite_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    CREATE UNIQUE INDEX ix_invites_code ON invites (code);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    CREATE INDEX ix_invites_created_by ON invites (created_by);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    ALTER TABLE users ADD CONSTRAINT fk_users_invites_invite_id FOREIGN KEY (invite_id) REFERENCES invites (id) ON DELETE SET NULL;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030175433_AddInvites') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261030175433_AddInvites', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030182805_KeepInvitesOfDeletedUsers') THEN
    ALTER TABLE invites DROP CONSTRAINT fk_invites_users_created_by;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030182805_KeepInvitesOfDeletedUsers') THEN
    ALTER TABLE invites ALTER COLUMN created_by DROP NOT NULL;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030182805_KeepInvitesOfDeletedUsers') THEN
    ALTER TABLE invites ADD CONSTRAINT fk_invites_users_created_by FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE SET NULL;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261030182805_KeepInvitesOfDeletedUsers') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261030182805_KeepInvitesOfDeletedUsers', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    ALTER TABLE assets ADD prices_checked_at timestamptz;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    ALTER TABLE assets ADD prices_problem text;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000002';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000003';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000004';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000005';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000006';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000007';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000008';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000009';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000010';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000011';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000012';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000013';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000014';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000015';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000016';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000017';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000018';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000019';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000000020';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001002';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001003';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001004';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001005';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000001006';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000002001';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000002002';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    UPDATE assets SET prices_checked_at = NULL, prices_problem = NULL
    WHERE id = '019a0000-0000-7000-8001-000000002003';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031092835_AddAssetPricesProblem') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261031092835_AddAssetPricesProblem', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031093333_AddTermsAccepted') THEN
    ALTER TABLE users ADD terms_accepted_at timestamptz;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031093333_AddTermsAccepted') THEN
    ALTER TABLE users ADD terms_version_accepted character varying(32);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261031093333_AddTermsAccepted') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261031093333_AddTermsAccepted', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101100746_AddAdminAlerts') THEN
    CREATE TABLE admin_alerts (
        id uuid NOT NULL,
        key character varying(200) NOT NULL,
        source text NOT NULL,
        status text NOT NULL DEFAULT 'open',
        title character varying(200) NOT NULL,
        detail character varying(2000),
        strategy_id uuid,
        count integer NOT NULL,
        first_seen_at timestamptz NOT NULL,
        last_seen_at timestamptz NOT NULL,
        closed_at timestamptz,
        CONSTRAINT pk_admin_alerts PRIMARY KEY (id),
        CONSTRAINT ck_admin_alerts_closed_at CHECK ((status = 'open') = (closed_at IS NULL)),
        CONSTRAINT ck_admin_alerts_count CHECK (count >= 1),
        CONSTRAINT ck_admin_alerts_source CHECK (source IN ('daily_check', 'prices', 'strategies', 'ai_strategies', 'email')),
        CONSTRAINT ck_admin_alerts_status CHECK (status IN ('open', 'dismissed', 'cleared')),
        CONSTRAINT fk_admin_alerts_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101100746_AddAdminAlerts') THEN
    CREATE UNIQUE INDEX ix_admin_alerts_key ON admin_alerts (key);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101100746_AddAdminAlerts') THEN
    CREATE INDEX ix_admin_alerts_status_last_seen_at ON admin_alerts (status, last_seen_at);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101100746_AddAdminAlerts') THEN
    CREATE INDEX ix_admin_alerts_strategy_id ON admin_alerts (strategy_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101100746_AddAdminAlerts') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101100746_AddAdminAlerts', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101112713_AddEmailUnsubscribe') THEN
    ALTER TABLE users ADD alert_emails boolean NOT NULL DEFAULT TRUE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101112713_AddEmailUnsubscribe') THEN
    ALTER TABLE users ADD unsubscribe_token text NOT NULL DEFAULT '';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101112713_AddEmailUnsubscribe') THEN
    UPDATE users SET unsubscribe_token = replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101112713_AddEmailUnsubscribe') THEN
    ALTER TABLE users ALTER COLUMN unsubscribe_token DROP DEFAULT;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101112713_AddEmailUnsubscribe') THEN
    CREATE UNIQUE INDEX ix_users_unsubscribe_token ON users (unsubscribe_token);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101112713_AddEmailUnsubscribe') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101112713_AddEmailUnsubscribe', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101121233_AddEmailSuppressions') THEN
    CREATE TABLE email_suppressions (
        id uuid NOT NULL,
        email citext NOT NULL,
        reason text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_email_suppressions PRIMARY KEY (id),
        CONSTRAINT ck_email_suppressions_reason CHECK (reason IN ('bounced', 'invalid', 'complaint'))
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101121233_AddEmailSuppressions') THEN
    CREATE UNIQUE INDEX ix_email_suppressions_email ON email_suppressions (email);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101121233_AddEmailSuppressions') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101121233_AddEmailSuppressions', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101135757_AddStockChangeEmails') THEN
    ALTER TABLE strategies ADD stock_change_emails boolean NOT NULL DEFAULT FALSE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101135757_AddStockChangeEmails') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101135757_AddStockChangeEmails', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101140435_AddUnconfirmedWarnedAt') THEN
    ALTER TABLE users ADD unconfirmed_warned_at timestamptz;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101140435_AddUnconfirmedWarnedAt') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101140435_AddUnconfirmedWarnedAt', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101141407_AddStrategyPush') THEN
    ALTER TABLE strategies ADD push boolean NOT NULL DEFAULT FALSE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101141407_AddStrategyPush') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101141407_AddStrategyPush', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101204559_SimplerNotifications') THEN
    ALTER TABLE strategies DROP COLUMN notifications;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101204559_SimplerNotifications') THEN
    ALTER TABLE strategies DROP COLUMN push;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101204559_SimplerNotifications') THEN
    ALTER TABLE strategies DROP COLUMN stock_change_emails;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101204559_SimplerNotifications') THEN
    ALTER TABLE users ADD alert_push boolean NOT NULL DEFAULT TRUE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261101204559_SimplerNotifications') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261101204559_SimplerNotifications', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261103201546_AddSignalEndedNotification') THEN
    ALTER TABLE notifications DROP CONSTRAINT ck_notifications_kind;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261103201546_AddSignalEndedNotification') THEN
    ALTER TABLE notifications DROP CONSTRAINT ck_notifications_signal_id;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261103201546_AddSignalEndedNotification') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_kind CHECK (kind IN ('signal', 'snoozed', 'overview', 'ai_round', 'signal_ended'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261103201546_AddSignalEndedNotification') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_signal_id CHECK ((kind IN ('signal', 'snoozed', 'signal_ended')) = (signal_id IS NOT NULL));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261103201546_AddSignalEndedNotification') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261103201546_AddSignalEndedNotification', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108071756_AddTemplateVersions') THEN
    CREATE TABLE template_versions (
        template_key text NOT NULL,
        version integer NOT NULL,
        defaults jsonb NOT NULL,
        asset_ids uuid[] NOT NULL,
        close_pct numeric(4,1) NOT NULL,
        active boolean NOT NULL,
        created_at timestamptz NOT NULL DEFAULT (now()),
        CONSTRAINT pk_template_versions PRIMARY KEY (template_key, version),
        CONSTRAINT ck_template_versions_template_key CHECK (template_key IN ('dip', 'comeback', 'bear', 'trend', 'ai')),
        CONSTRAINT ck_template_versions_version CHECK (version >= 1)
    );
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108071756_AddTemplateVersions') THEN
    CREATE UNIQUE INDEX ux_template_versions_active ON template_versions (template_key) WHERE active;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108071756_AddTemplateVersions') THEN
    INSERT INTO template_versions (template_key, version, defaults, asset_ids, close_pct, active) VALUES
    ('dip', 1,
     '{"minGainPct":50,"gainDays":168,"trendDays":200,"peakDays":60,"zoneStartPct":5,"zoneEndPct":15,"floorDays":50,"cooldownDays":10}',
     ARRAY['019a0000-0000-7000-8001-000000000016','019a0000-0000-7000-8001-000000000001','019a0000-0000-7000-8001-000000000002',
           '019a0000-0000-7000-8001-000000000003','019a0000-0000-7000-8001-000000000004','019a0000-0000-7000-8001-000000000017',
           '019a0000-0000-7000-8001-000000000005','019a0000-0000-7000-8001-000000000006','019a0000-0000-7000-8001-000000000007']::uuid[],
     3, true),
    ('comeback', 1,
     '{"drawdownPct":30,"candidateDays":60,"aboveSma50Pct":15,"volumeRatio":1.2,"maxChasePct":8,"nearHighPct":15,"breakoutPullbackPct":8,"cooldownDays":5}',
     ARRAY['019a0000-0000-7000-8001-000000000018','019a0000-0000-7000-8001-000000000016','019a0000-0000-7000-8001-000000000001',
           '019a0000-0000-7000-8001-000000000002','019a0000-0000-7000-8001-000000000008','019a0000-0000-7000-8001-000000000019',
           '019a0000-0000-7000-8001-000000000003','019a0000-0000-7000-8001-000000000009','019a0000-0000-7000-8001-000000000010',
           '019a0000-0000-7000-8001-000000000011','019a0000-0000-7000-8001-000000000012','019a0000-0000-7000-8001-000000000013',
           '019a0000-0000-7000-8001-000000000006','019a0000-0000-7000-8001-000000000007','019a0000-0000-7000-8001-000000000014',
           '019a0000-0000-7000-8001-000000000015']::uuid[],
     3, true),
    ('bear', 1, '{"drawdownPct":20,"highDays":126,"reboundPct":5,"stepEveryDays":10}',
     ARRAY['019a0000-0000-7000-8001-000000001002']::uuid[], 3, true),
    ('trend', 1, '{"smaDays":200,"bandPct":3,"cooldownDays":5}',
     ARRAY['019a0000-0000-7000-8001-000000001002']::uuid[], 3, true),
    ('ai', 1, '{"everyDays":14,"topN":1}',
     ARRAY['019a0000-0000-7000-8001-000000000016','019a0000-0000-7000-8001-000000000001','019a0000-0000-7000-8001-000000000002',
           '019a0000-0000-7000-8001-000000000003','019a0000-0000-7000-8001-000000000004','019a0000-0000-7000-8001-000000000017',
           '019a0000-0000-7000-8001-000000000005','019a0000-0000-7000-8001-000000000006','019a0000-0000-7000-8001-000000000007',
           '019a0000-0000-7000-8001-000000000018','019a0000-0000-7000-8001-000000000008','019a0000-0000-7000-8001-000000000019',
           '019a0000-0000-7000-8001-000000000009','019a0000-0000-7000-8001-000000000010','019a0000-0000-7000-8001-000000000011',
           '019a0000-0000-7000-8001-000000000012','019a0000-0000-7000-8001-000000000013','019a0000-0000-7000-8001-000000000014',
           '019a0000-0000-7000-8001-000000000015']::uuid[],
     3, true);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108071756_AddTemplateVersions') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261108071756_AddTemplateVersions', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108130823_AddNotifyHour') THEN
    ALTER TABLE users ADD notify_hour integer DEFAULT 7;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108130823_AddNotifyHour') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261108130823_AddNotifyHour', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108131121_AddOverviewPush') THEN
    ALTER TABLE users ADD overview_push boolean NOT NULL DEFAULT TRUE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261108131121_AddOverviewPush') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261108131121_AddOverviewPush', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    DROP INDEX ix_notifications_user_id_kind_channel_for_date_signal_id;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications DROP CONSTRAINT ck_notifications_kind;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE users DROP COLUMN overview_push;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications ADD asset_id uuid;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications ADD strategy_id uuid;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    CREATE INDEX ix_notifications_asset_id ON notifications (asset_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    CREATE INDEX ix_notifications_strategy_id ON notifications (strategy_id);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    CREATE UNIQUE INDEX ix_notifications_user_id_kind_channel_for_date_signal_id_strat ON notifications (user_id, kind, channel, for_date, signal_id, strategy_id, asset_id) NULLS NOT DISTINCT;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_kind CHECK (kind IN ('signal', 'snoozed', 'overview', 'ai_round', 'signal_ended', 'stock_candidate', 'stock_close'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_stock CHECK ((kind IN ('stock_candidate', 'stock_close')) = (strategy_id IS NOT NULL AND asset_id IS NOT NULL));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications ADD CONSTRAINT fk_notifications_assets_asset_id FOREIGN KEY (asset_id) REFERENCES assets (id) ON DELETE CASCADE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    ALTER TABLE notifications ADD CONSTRAINT fk_notifications_strategies_strategy_id FOREIGN KEY (strategy_id) REFERENCES strategies (id) ON DELETE CASCADE;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261112182025_PushStockChanges') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261112182025_PushStockChanges', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261114165408_ComebackTenPctDefault') THEN
    UPDATE template_versions
    SET defaults = '{"drawdownPct":30,"candidateDays":60,"aboveSma50Pct":10,"lowDays":50,"volumeRatio":1.2,"maxChasePct":8,"nearHighPct":15,"breakoutPullbackPct":8,"cooldownDays":5}'::jsonb
    WHERE template_key = 'comeback' AND version = 1;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261114165408_ComebackTenPctDefault') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261114165408_ComebackTenPctDefault', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261116121917_ComebackVolumeOnRiseFrom') THEN
    UPDATE strategies
    SET params = params || jsonb_build_object('volumeOnRiseFrom', to_char(CURRENT_DATE + 1, 'YYYY-MM-DD'))
    WHERE template_key = 'comeback' AND NOT params ? 'volumeOnRiseFrom';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261116121917_ComebackVolumeOnRiseFrom') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261116121917_ComebackVolumeOnRiseFrom', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261116132855_DipLowBeforePeakFrom') THEN
    UPDATE strategies
    SET params = params || jsonb_build_object('lowBeforePeakFrom', to_char(CURRENT_DATE + 1, 'YYYY-MM-DD'))
    WHERE template_key = 'dip' AND NOT params ? 'lowBeforePeakFrom';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261116132855_DipLowBeforePeakFrom') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261116132855_DipLowBeforePeakFrom', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261117211503_ValidatedFeedback') THEN
    ALTER TABLE feedback_items DROP CONSTRAINT ck_feedback_items_closed_at;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261117211503_ValidatedFeedback') THEN
    ALTER TABLE feedback_items DROP CONSTRAINT ck_feedback_items_status;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261117211503_ValidatedFeedback') THEN
    ALTER TABLE feedback_items ADD CONSTRAINT ck_feedback_items_closed_at CHECK ((status <> 'open') = (closed_at IS NOT NULL));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261117211503_ValidatedFeedback') THEN
    ALTER TABLE feedback_items ADD CONSTRAINT ck_feedback_items_status CHECK (status IN ('open', 'closed', 'validated'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261117211503_ValidatedFeedback') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261117211503_ValidatedFeedback', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    DROP INDEX ix_notifications_user_id_kind_channel_for_date_signal_id_strat;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    ALTER TABLE notifications DROP CONSTRAINT ck_notifications_kind;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    ALTER TABLE notifications ADD body character varying(1000);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    ALTER TABLE notifications ADD title character varying(200);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    CREATE INDEX ix_notifications_channel_created_at ON notifications (channel, created_at);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    CREATE UNIQUE INDEX ix_notifications_user_id_kind_channel_for_date_signal_id_strat ON notifications (user_id, kind, channel, for_date, signal_id, strategy_id, asset_id) NULLS NOT DISTINCT WHERE kind <> 'test';
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    ALTER TABLE notifications ADD CONSTRAINT ck_notifications_kind CHECK (kind IN ('signal', 'snoozed', 'overview', 'ai_round', 'signal_ended', 'stock_candidate', 'stock_close', 'test'));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124021610_AdminTestPushes') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261124021610_AdminTestPushes', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124133036_DropManualSignalTrades') THEN
    DELETE FROM signal_trades WHERE strategy_id IN (SELECT id FROM strategies WHERE mode = 'live');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261124133036_DropManualSignalTrades') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261124133036_DropManualSignalTrades', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261126093732_AddMonthlyLimit') THEN
    ALTER TABLE strategies ADD budget_monthly_limit numeric(14,2);
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261126093732_AddMonthlyLimit') THEN
    ALTER TABLE strategies ADD CONSTRAINT ck_strategies_budget_monthly_limit CHECK (budget_monthly_limit IS NULL OR (budget_step IS NOT NULL AND budget_monthly_limit >= budget_step AND budget_monthly_limit <= budget_amount));
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261126093732_AddMonthlyLimit') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261126093732_AddMonthlyLimit', '10.0.4');
    END IF;
END $EF$;
COMMIT;


START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261127095110_AddBacktestDefaults') THEN
    ALTER TABLE strategies ADD backtest_defaults jsonb;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261127095110_AddBacktestDefaults') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261127095110_AddBacktestDefaults', '10.0.4');
    END IF;
END $EF$;
COMMIT;

START TRANSACTION;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261201032953_AddTemplateTestDefaults') THEN
    ALTER TABLE template_versions ADD backtest_defaults jsonb;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261201032953_AddTemplateTestDefaults') THEN
    ALTER TABLE strategies ADD started_version integer NOT NULL DEFAULT 0;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261201032953_AddTemplateTestDefaults') THEN
    UPDATE strategies SET started_version = defaults_version;
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261201032953_AddTemplateTestDefaults') THEN
    UPDATE template_versions SET backtest_defaults = (CASE template_key
        WHEN 'dip' THEN '{"years": 16, "periodYears": 4, "budget": 6000, "amountPerTrade": 100, "maxTrades": 5, "monthlyLimit": 400, "feePct": 0.1, "spreadPct": 0.1}'
        WHEN 'comeback' THEN '{"years": 16, "periodYears": 4, "budget": 6000, "amountPerTrade": 200, "maxTrades": 2, "monthlyLimit": 400, "feePct": 0.1, "spreadPct": 0.1}'
        WHEN 'bear' THEN '{"years": 16, "periodYears": 4, "budget": 3000, "amountPerTrade": 600, "maxTrades": 5, "monthlyLimit": 3000, "feePct": 0.1, "spreadPct": 0.1}'
        WHEN 'trend' THEN '{"years": 16, "periodYears": 4, "budget": 3000, "amountPerTrade": null, "maxTrades": null, "monthlyLimit": 3000, "feePct": 0.1, "spreadPct": 0.1}'
        END)::jsonb
    WHERE template_key IN ('dip', 'comeback', 'bear', 'trend');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261201032953_AddTemplateTestDefaults') THEN
    UPDATE strategies SET backtest_defaults = jsonb_build_object(
        'years', COALESCE((backtest_defaults->>'years')::int,
            16 / COALESCE((backtest_defaults->>'periodYears')::int, 4) * COALESCE((backtest_defaults->>'periodYears')::int, 4)),
        'periodYears', COALESCE((backtest_defaults->>'periodYears')::int, 4),
        'budget', NULLIF((backtest_defaults->>'budget')::numeric, budget_amount),
        'amountPerTrade', NULLIF((backtest_defaults->>'amountPerTrade')::numeric, budget_step),
        'maxTrades', NULLIF((backtest_defaults->>'maxTrades')::int, budget_max_steps),
        'monthlyLimit', NULLIF((backtest_defaults->>'monthlyLimit')::numeric,
            LEAST(COALESCE(budget_monthly_limit, budget_amount), budget_amount)),
        'feePct', COALESCE((backtest_defaults->>'feePct')::numeric, 0.1),
        'spreadPct', COALESCE((backtest_defaults->>'spreadPct')::numeric, 0.1))
    WHERE template_key IN ('dip', 'comeback', 'bear', 'trend');
    END IF;
END $EF$;

DO $EF$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM "__EFMigrationsHistory" WHERE "migration_id" = '20261201032953_AddTemplateTestDefaults') THEN
    INSERT INTO "__EFMigrationsHistory" (migration_id, product_version)
    VALUES ('20261201032953_AddTemplateTestDefaults', '10.0.4');
    END IF;
END $EF$;
COMMIT;

