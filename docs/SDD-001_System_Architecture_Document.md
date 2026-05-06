# SDD-001: System Architecture Document
## AI-Augmented RPA Portfolio Refactoring & Lifecycle Systems Engineering

---

| Field | Value |
|-------|-------|
| **Document ID** | SDD-001 |
| **Version** | 1.0 |
| **Status** | Approved — PDR Baseline |
| **Date** | 2026-05-05 |
| **Phase** | Design |
| **References** | SEMP-001, RPAR-001, TSD-001, TSD-002, TSD-003 |
| **Session Log** | claude-sessions/session-003-architecture-2026-05-05.md |

---

## Table of Contents

1. [System Context](#1-system-context)
2. [Logical Architecture](#2-logical-architecture)
3. [Physical Architecture](#3-physical-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Integration Patterns](#5-integration-patterns)
6. [Bot Architecture Specifications](#6-bot-architecture-specifications)
7. [Shared Infrastructure](#7-shared-infrastructure)
8. [Architecture Decision Records](#8-architecture-decision-records)
9. [Interface Summary](#9-interface-summary)

---

## 1. System Context

### 1.1 Context Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         EXTERNAL SYSTEMS                                    │
│                                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  ┌────────────┐  │
│  │ Supplier     │  │ HR System    │  │ Compliance      │  │ Bank       │  │
│  │ Portal       │  │ REST API     │  │ Portal REST API │  │ SFTP/API   │  │
│  │ (REST API)   │  │              │  │ /api/v2/        │  │            │  │
│  └──────┬───────┘  └──────┬───────┘  └────────┬────────┘  └─────┬──────┘  │
└─────────┼─────────────────┼───────────────────┼────────────────┼──────────┘
          │                 │                   │                │
┌─────────▼─────────────────▼───────────────────▼────────────────▼──────────┐
│                    RPA MODERNIZATION PLATFORM                              │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        API Gateway Layer                             │  │
│  │              (config-driven routing, auth, retry)                    │  │
│  └──────┬────────────┬────────────────┬────────────────┬───────────────┘  │
│         │            │                │                │                  │
│  ┌──────▼──┐  ┌──────▼──┐  ┌─────────▼──┐  ┌─────────▼──┐              │
│  │ BOT-001 │  │ BOT-002 │  │  BOT-004   │  │  BOT-005   │              │
│  │ Invoice │  │ Onboard │  │  Recon     │  │ Compliance │              │
│  │Processor│  │ Service │  │  Service   │  │  Auditor   │              │
│  └──────┬──┘  └──────┬──┘  └─────────┬──┘  └─────────┬──┘              │
│         │            │                │                │                  │
│  ┌──────▼────────────▼────────────────▼────────────────▼───────────────┐  │
│  │                    Shared Services Layer                             │  │
│  │  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌────────────────────┐   │  │
│  │  │ Config  │  │  Logger  │  │  Redis   │  │   PostgreSQL DB     │   │  │
│  │  │ Service │  │  (JSON)  │  │  Streams │  │  (audit + results)  │   │  │
│  │  └─────────┘  └──────────┘  └──────────┘  └────────────────────┘   │  │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                            │
│  ┌────────────────────────────────────────────────────────────────────┐   │
│  │                   Observability Stack                              │   │
│  │   Prometheus ──► Grafana ──► Alert Manager ──► Notification       │   │
│  └────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────────┘
          │
┌─────────▼──────────────────┐
│     ERP System             │
│  (Internal REST API)       │
│  /api/invoices, /api/gl    │
└────────────────────────────┘
```

### 1.2 System Boundaries

| Boundary | Description |
|----------|-------------|
| **Within scope** | All 4 active bots, shared services layer, observability stack, CI/CD pipeline |
| **External (consumed)** | Supplier Portal API, HR API, IT ITSM API, Facilities API, Compliance Portal API, ERP API, Bank data source |
| **External (notified)** | Email/Slack notification endpoints for alerts |
| **Out of scope** | External system internals; production cloud infrastructure; authentication provider internals |

---

## 2. Logical Architecture

### 2.1 Layered Architecture Model

```
┌────────────────────────────────────────────────┐
│              Presentation / Trigger Layer       │  Schedulers, CI/CD, manual triggers
├────────────────────────────────────────────────┤
│               Bot Execution Layer               │  BOT-001, 002, 004, 005 — isolated
├────────────────────────────────────────────────┤
│           Integration / Client Layer            │  HTTP clients, API wrappers, auth handlers
├────────────────────────────────────────────────┤
│             Shared Services Layer               │  Config, logging, DB, message queue
├────────────────────────────────────────────────┤
│            Infrastructure Layer                 │  Docker, GitHub Actions, host OS
└────────────────────────────────────────────────┘
```

### 2.2 Component Responsibilities

| Component | Type | Responsibility |
|-----------|------|---------------|
| `bot_001_invoice` | Bot service | Fetch pending invoices via API; post to ERP; emit metrics |
| `bot_002_onboarding` | Bot service | Orchestrate HR/IT/Facilities API calls for new hire setup |
| `bot_004_reconciliation` | Bot service | Consume ERP + bank data; reconcile via pandas merge; publish results event |
| `bot_005_compliance` | Bot service | Query compliance portal API for control status; write structured audit CSV + DB record |
| `shared.config` | Module | Load all configuration from environment; validate at startup; expose typed config object |
| `shared.logger` | Module | Structured JSON logger with bot_id, run_id, step, outcome fields |
| `shared.http_client` | Module | Retry-enabled async HTTP client (httpx); handles auth, timeouts, backoff |
| `shared.db` | Module | SQLAlchemy async session factory; migrations via Alembic |
| `redis_streams` | Infrastructure | Event bus for BOT-004 result publishing; consumed by monitoring |
| `prometheus` | Infrastructure | Scrapes `/metrics` from each bot container |
| `grafana` | Infrastructure | Dashboards; connected to Prometheus data source |
| `alert_manager` | Infrastructure | Routes alerts to email/Slack based on severity rules |

---

## 3. Physical Architecture

### 3.1 Container Layout

```
docker-compose.yml
├── bot-001          (Python 3.11-slim; port 8001)
├── bot-002          (Python 3.11-slim; port 8002)
├── bot-004          (Python 3.11-slim; port 8004)
├── bot-005          (Python 3.11-slim; port 8005)
├── postgres         (postgres:15-alpine; port 5432)
├── redis            (redis:7-alpine; port 6379)
├── prometheus       (prom/prometheus; port 9090)
├── grafana          (grafana/grafana; port 3000)
└── alertmanager     (prom/alertmanager; port 9093)
```

### 3.2 Network Topology

All containers share a single Docker bridge network (`rpa-net`) with DNS resolution by service name. Bots reach external APIs via the host network. No inter-bot direct communication — all coordination is through shared DB or Redis Streams.

### 3.3 Data Flow

```
[Scheduler/Trigger]
       │
       ▼
[Bot Container]
   │    │    │
   │    │    └──► [Redis Streams] ──► [Monitoring consumer]
   │    └──────► [PostgreSQL] ──────► [Audit trail / results]
   └──────────► [External API] ──────► [Business data returned]
                                              │
                                              ▼
                                     [Bot processes + stores]
```

---

## 4. Technology Stack

Full trade study rationale in TSD-001, TSD-002, TSD-003.

| Category | Selection | Version | Rationale Summary |
|----------|-----------|---------|-------------------|
| Runtime | Python | 3.11 | Type hints, async/await, rich ecosystem; no license cost |
| HTTP client | httpx | 0.27 | Async-native, sync fallback, built-in timeout/retry support |
| Browser automation | Playwright (BOT-001 fallback only) | 1.44 | Modern, stable, async-native; replaces Selenium |
| Data processing | pandas | 2.2 | Industry standard; vectorized merge replaces O(n×m) loop |
| Database ORM | SQLAlchemy + asyncpg | 2.0 | Async-native ORM; Alembic migrations |
| Database | PostgreSQL | 15 | ACID compliance; JSON column for structured log persistence |
| Message queue | Redis Streams | 7.x | Lightweight event bus; persistent; consumer groups |
| Retry logic | tenacity | 8.x | Declarative retry with exponential backoff |
| Configuration | pydantic-settings | 2.x | Typed config from env vars; validation at startup |
| Logging | Python stdlib `logging` + JSON formatter | — | Structured JSON; no external dependency |
| Metrics | prometheus-client | 0.20 | Counters, histograms, gauges; `/metrics` endpoint |
| Containerization | Docker + Docker Compose | 27 / 2.27 | Environment parity; image-based rollback |
| CI/CD | GitHub Actions | — | Free tier; Docker build/push; test runner |
| Monitoring | Prometheus + Grafana | 2.x / 10.x | Industry standard observability stack |
| Testing | pytest + pytest-asyncio + httpx | — | Async test support; rich fixture ecosystem |
| Security scan | bandit + pip-audit | — | SAST for Python; dependency vulnerability check |

---

## 5. Integration Patterns

### 5.1 Pattern 1: Synchronous REST (BOT-002, BOT-005)

**Used when**: Low latency required; caller needs immediate confirmation; simple request-response.

```
Bot ──[POST/GET]──► External API ──[200 + payload]──► Bot processes response
  └── on failure: tenacity retry with exponential backoff (max 3 attempts)
  └── on final failure: log structured error; raise BotExecutionError; alert
```

**Implementation**: `shared.http_client.ApiClient` wraps httpx with retry decorator.

### 5.2 Pattern 2: Batch Processing (BOT-001, BOT-004)

**Used when**: Bulk data processing; scheduled workloads; throughput > latency.

```
Trigger ──► Bot fetches batch ──► Process N records ──► Write results to DB
                                         │
                                   per-record outcome logged
                                   partial failure handled (record skipped, logged)
                                   batch summary metric emitted
```

**Implementation**: Async generator pattern — yields processed records; writer consumes stream.

### 5.3 Pattern 3: Event-Driven (BOT-004 results publishing)

**Used when**: Decoupled consumers; audit trail; monitoring integration.

```
BOT-004 ──[XADD]──► Redis Stream: recon-results
                          │
              ┌───────────┴────────────┐
              ▼                        ▼
     Monitoring consumer         Audit consumer
     (updates Grafana counter)   (persists to PostgreSQL)
```

**Implementation**: `redis.asyncio` client; stream key `rpa:recon:results`; consumer group `audit-group`.

---

## 6. Bot Architecture Specifications

### 6.1 Standardized Bot Structure

Every refactored bot follows this directory and module layout:

```
bot-NNN-name/
├── Dockerfile
├── requirements.txt
├── .env.example           # documents all required env vars
├── bot_NNN/
│   ├── __init__.py
│   ├── main.py            # entrypoint; health server + bot runner
│   ├── config.py          # pydantic-settings config model
│   ├── runner.py          # core bot logic (pure functions)
│   ├── client.py          # API client(s) for this bot
│   └── metrics.py         # prometheus counters/histograms
└── tests/
    ├── test_runner.py
    └── test_client.py
```

### 6.2 Standard Bot Interface Contract

Every bot exposes:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Returns `{"status": "ok", "bot_id": "BOT-NNN", "uptime_seconds": N}` |
| `/metrics` | GET | Prometheus text format metrics |
| `/run` | POST | Trigger a bot execution (for manual/CI invocation); returns run_id |
| `/status/{run_id}` | GET | Returns status of a specific run |

### 6.3 Standard Log Schema

Every log entry is a JSON object:

```json
{
  "timestamp": "2026-05-05T14:23:01.234Z",
  "level": "INFO",
  "bot_id": "BOT-001",
  "run_id": "uuid-v4",
  "step": "fetch_invoices",
  "outcome": "success",
  "record_count": 42,
  "duration_ms": 1234,
  "message": "Fetched 42 pending invoices from supplier portal"
}
```

### 6.4 Standard Metrics Schema

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `rpa_bot_runs_total` | Counter | `bot_id`, `outcome` | Total executions by outcome (success/failure) |
| `rpa_bot_run_duration_seconds` | Histogram | `bot_id` | Execution duration distribution |
| `rpa_bot_records_processed_total` | Counter | `bot_id` | Total records processed |
| `rpa_bot_records_failed_total` | Counter | `bot_id` | Total records failed |
| `rpa_bot_last_run_timestamp` | Gauge | `bot_id` | Unix timestamp of last execution |
| `rpa_bot_health` | Gauge | `bot_id` | 1=healthy, 0=unhealthy |

---

## 7. Shared Infrastructure

### 7.1 Database Schema

```sql
-- Audit log: every bot execution
CREATE TABLE bot_runs (
    run_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    bot_id          VARCHAR(10) NOT NULL,
    started_at      TIMESTAMPTZ NOT NULL,
    completed_at    TIMESTAMPTZ,
    outcome         VARCHAR(20),   -- success, partial, failed
    records_total   INTEGER,
    records_success INTEGER,
    records_failed  INTEGER,
    error_message   TEXT,
    metadata        JSONB
);

-- Per-record outcomes for high-value bots
CREATE TABLE bot_run_records (
    id              BIGSERIAL PRIMARY KEY,
    run_id          UUID REFERENCES bot_runs(run_id),
    record_ref      VARCHAR(100),  -- invoice_id, employee_email, control_id, etc.
    outcome         VARCHAR(20),
    error_detail    TEXT,
    processed_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Reconciliation results (BOT-004)
CREATE TABLE recon_results (
    id              BIGSERIAL PRIMARY KEY,
    run_id          UUID REFERENCES bot_runs(run_id),
    erp_ref         VARCHAR(100),
    bank_ref        VARCHAR(100),
    erp_amount      NUMERIC(15,2),
    bank_amount     NUMERIC(15,2),
    delta           NUMERIC(15,2),
    match_status    VARCHAR(20),  -- matched, unmatched_erp, unmatched_bank
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Compliance audit results (BOT-005)
CREATE TABLE compliance_results (
    id              BIGSERIAL PRIMARY KEY,
    run_id          UUID REFERENCES bot_runs(run_id),
    control_id      VARCHAR(50),
    control_name    VARCHAR(200),
    status          VARCHAR(50),
    last_tested     DATE,
    owner           VARCHAR(100),
    evidence_ref    TEXT,
    scraped_at      TIMESTAMPTZ
);
```

### 7.2 Configuration Management

All bots read configuration from environment variables validated at startup by `pydantic-settings`. No defaults for secrets — missing secrets cause startup failure with a clear error.

```
# .env.example (committed; actual .env is gitignored)
# === Database ===
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/rpa_db

# === Redis ===
REDIS_URL=redis://redis:6379

# === Bot-specific (BOT-001 example) ===
SUPPLIER_PORTAL_BASE_URL=https://supplier-portal.acme.com
SUPPLIER_PORTAL_CLIENT_ID=<client-id>
SUPPLIER_PORTAL_CLIENT_SECRET=<secret>
ERP_BASE_URL=http://erp-internal.corp.local
ERP_CLIENT_ID=<client-id>
ERP_CLIENT_SECRET=<secret>

# === Observability ===
LOG_LEVEL=INFO
METRICS_PORT=8001
HEALTH_PORT=8001
```

---

## 8. Architecture Decision Records

### ADR-001: Python over Commercial RPA Platform

| Field | Detail |
|-------|--------|
| **Date** | 2026-05-05 |
| **Status** | Accepted |
| **Decision** | Use Python 3.11 + httpx/Playwright as the RPA runtime instead of UiPath, Blue Prism, or Automation Anywhere |

**Context**: Trade study TSD-001 evaluated all four options. Commercial platforms require per-robot licensing ($5,000–$15,000/year/robot) and vendor lock-in. The existing portfolio already uses Python/Selenium, meaning team skills are present.

**Consequences**:
- (+) Zero license cost; full observability; unit-testable; version-controlled
- (+) Direct API integration without RPA platform abstraction layer
- (-) No low-code designer for non-technical stakeholders
- (-) Must build retry/logging/monitoring from scratch (mitigated by shared library)

---

### ADR-002: Event-Driven Architecture for BOT-004

| Field | Detail |
|-------|--------|
| **Date** | 2026-05-05 |
| **Status** | Accepted |
| **Decision** | BOT-004 publishes reconciliation results to Redis Streams rather than writing only to file |

**Context**: Legacy BOT-004 writes results to a network share with no notification mechanism. Finance team discovers results by manually checking the file. Event-driven pattern enables real-time monitoring and decoupled consumers.

**Consequences**:
- (+) Monitoring stack can react to reconciliation events in real-time
- (+) Future consumers (e.g., ERP auto-posting) can subscribe without bot changes
- (-) Redis becomes a dependency; mitigated by Docker Compose always-restart policy

---

### ADR-003: Docker Compose over Kubernetes

| Field | Detail |
|-------|--------|
| **Date** | 2026-05-05 |
| **Status** | Accepted |
| **Decision** | Use Docker Compose for container orchestration rather than Kubernetes |

**Context**: Trade study TSD-002 evaluated Docker Compose vs. Kubernetes for this portfolio. Five bots with simple scaling needs do not justify Kubernetes operational overhead for a portfolio demonstration project.

**Consequences**:
- (+) Simple local development; easy portfolio demonstration; zero cloud cost
- (+) Same Dockerfiles work in Kubernetes if production deployment requires it
- (-) No horizontal auto-scaling; mitigated by bot design (each bot is stateless, re-runnable)

---

### ADR-004: Pandas Merge over Nested Loop for Reconciliation

| Field | Detail |
|-------|--------|
| **Date** | 2026-05-05 |
| **Status** | Accepted |
| **Decision** | Replace BOT-004's O(n×m) nested loop reconciliation with a pandas merge on reference key |

**Context**: Legacy implementation iterates every ERP row against every bank row — O(n×m) complexity. At 10,000 ERP rows × 10,000 bank rows = 100M comparisons. Pandas merge on reference key is O(n log n).

**Consequences**:
- (+) Orders-of-magnitude performance improvement at scale
- (+) Cleaner, more readable code; easier to unit test
- (-) Requires reference key quality — records without reference numbers must be handled separately (added as BOT-REQ-004-006)

---

## 9. Interface Summary

Full detail in ICD-001 through ICD-005. Summary:

| ICD | Interface | Bot | Protocol | Auth | Pattern |
|-----|-----------|-----|----------|------|---------|
| ICD-001 | Supplier Portal API ↔ BOT-001 | BOT-001 | REST/HTTPS | OAuth2 client credentials | Batch |
| ICD-001 | ERP API ↔ BOT-001 | BOT-001 | REST/HTTPS | OAuth2 client credentials | Batch |
| ICD-002 | HR API ↔ BOT-002 | BOT-002 | REST/HTTPS | OAuth2 client credentials | Synchronous |
| ICD-002 | IT ITSM API ↔ BOT-002 | BOT-002 | REST/HTTPS | API Key (header) | Synchronous |
| ICD-002 | Facilities API ↔ BOT-002 | BOT-002 | REST/HTTPS | OAuth2 client credentials | Synchronous |
| ICD-003 | ERP GL API ↔ BOT-004 | BOT-004 | REST/HTTPS | OAuth2 client credentials | Batch |
| ICD-003 | Bank data ↔ BOT-004 | BOT-004 | SFTP + CSV | SSH key | Batch |
| ICD-004 | Compliance Portal API ↔ BOT-005 | BOT-005 | REST/HTTPS | API Key (header) | Synchronous |
| ICD-005 | All bots ↔ Prometheus | All | HTTP (scrape) | None (internal) | Pull |
| ICD-005 | All bots ↔ PostgreSQL | All | TCP/asyncpg | DB credentials (env) | Direct |
| ICD-005 | BOT-004 ↔ Redis Streams | BOT-004 | TCP/redis | None (internal) | Publish |

---

*Document ID: SDD-001 | Version 1.0 | 2026-05-05 | PDR Baseline*
*Generated with Claude Code assistance — Session: session-003 | Reviewed and approved by SE Lead*
