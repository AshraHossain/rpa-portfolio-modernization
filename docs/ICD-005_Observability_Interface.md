# ICD-005: Interface Control Document
## All Bots ↔ Observability Stack (Prometheus, Grafana, PostgreSQL, Redis)

| Field | Value |
|-------|-------|
| **Document ID** | ICD-005 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Consumers** | BOT-001, BOT-002, BOT-004, BOT-005 |

---

## 1. Prometheus Metrics Interface

### 1.1 Scrape Configuration

Every bot exposes a `/metrics` endpoint on its `METRICS_PORT` (default 8001–8005 per bot). Prometheus scrapes every 15 seconds.

### 1.2 Standard Metrics (all bots)

| Metric Name | Type | Labels | Description |
|-------------|------|--------|-------------|
| `rpa_bot_runs_total` | Counter | `bot_id`, `outcome` | Execution count by outcome |
| `rpa_bot_run_duration_seconds` | Histogram | `bot_id` | Buckets: 1s, 5s, 30s, 60s, 300s, 600s |
| `rpa_bot_records_processed_total` | Counter | `bot_id` | Total records handled |
| `rpa_bot_records_failed_total` | Counter | `bot_id` | Records that failed processing |
| `rpa_bot_last_run_timestamp` | Gauge | `bot_id` | Unix epoch of last completed run |
| `rpa_bot_health` | Gauge | `bot_id` | 1 = healthy, 0 = degraded |

### 1.3 Bot-Specific Metrics

| Bot | Metric | Description |
|-----|--------|-------------|
| BOT-001 | `rpa_invoice_amount_posted_total` | Sum of USD invoice amounts posted to ERP |
| BOT-004 | `rpa_recon_match_rate` | Gauge: matched / total for last run |
| BOT-004 | `rpa_recon_unmatched_total` | Counter: cumulative unmatched records |
| BOT-005 | `rpa_compliance_controls_compliant` | Gauge: count of COMPLIANT controls |
| BOT-005 | `rpa_compliance_controls_noncompliant` | Gauge: count of NON_COMPLIANT controls |

---

## 2. Health Endpoint Interface

All bots respond to `GET /health`:

```json
{
  "status": "ok",
  "bot_id": "BOT-001",
  "version": "2.0.0",
  "uptime_seconds": 3600,
  "last_run_id": "uuid",
  "last_run_outcome": "success",
  "last_run_at": "2026-05-05T14:00:00Z"
}
```

Status `"ok"` = HTTP 200. Status `"degraded"` = HTTP 503 (triggers Prometheus alert).

---

## 3. PostgreSQL Interface

- **Connection**: `DATABASE_URL` env var (asyncpg driver)
- **Schema**: Defined in SDD-001 Section 7.1
- **Migrations**: Alembic; run at container startup via `alembic upgrade head`
- **Connection pool**: max 10 connections per bot container

---

## 4. Redis Streams Interface (BOT-004 only)

- **Connection**: `REDIS_URL` env var
- **Stream key**: `rpa:recon:results`
- **Message fields**:

```
run_id: <uuid>
match_rate: <float>
matched_count: <int>
unmatched_erp: <int>
unmatched_bank: <int>
run_date: <ISO8601>
```

- **Consumer group**: `audit-group`
- **Retention**: Stream maxlen 10,000 messages (MAXLEN ~ 10000)
