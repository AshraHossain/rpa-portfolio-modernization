-- RPA Portfolio Database Schema
-- Applied automatically on first postgres container start

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS bot_runs (
    run_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    bot_id          VARCHAR(10) NOT NULL,
    started_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at    TIMESTAMPTZ,
    outcome         VARCHAR(30),
    records_total   INTEGER,
    records_success INTEGER,
    records_failed  INTEGER,
    error_message   TEXT,
    metadata        JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot_run_records (
    id              BIGSERIAL PRIMARY KEY,
    run_id          UUID REFERENCES bot_runs(run_id) ON DELETE CASCADE,
    record_ref      VARCHAR(200),
    outcome         VARCHAR(20),
    error_detail    TEXT,
    processed_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS recon_results (
    id              BIGSERIAL PRIMARY KEY,
    run_id          UUID REFERENCES bot_runs(run_id) ON DELETE CASCADE,
    erp_ref         VARCHAR(100),
    bank_ref        VARCHAR(100),
    erp_amount      NUMERIC(15,2),
    bank_amount     NUMERIC(15,2),
    delta           NUMERIC(15,2),
    match_status    VARCHAR(20),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS compliance_results (
    id              BIGSERIAL PRIMARY KEY,
    run_id          UUID REFERENCES bot_runs(run_id) ON DELETE CASCADE,
    control_id      VARCHAR(50) NOT NULL,
    control_name    VARCHAR(200),
    status          VARCHAR(50),
    last_tested     DATE,
    owner           VARCHAR(100),
    evidence_ref    TEXT,
    framework       VARCHAR(100),
    audited_at      TIMESTAMPTZ
);

-- Indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_bot_runs_bot_id ON bot_runs(bot_id);
CREATE INDEX IF NOT EXISTS idx_bot_runs_started_at ON bot_runs(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_compliance_results_control_id ON compliance_results(control_id);
CREATE INDEX IF NOT EXISTS idx_recon_results_run_id ON recon_results(run_id);
