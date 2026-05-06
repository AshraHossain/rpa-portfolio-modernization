# OSP-001: Operational Support Plan
## AI-Augmented RPA Portfolio Refactoring & Lifecycle Systems Engineering

| Field | Value |
|-------|-------|
| **Document ID** | OSP-001 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **References** | SEMP-001, SDD-001, ICD-005, VVP-001 |

---

## 1. SLA Definitions

| Bot | Business Process | Availability SLA | Recovery Time Objective (RTO) | Max Tolerable Downtime |
|-----|-----------------|-----------------|-------------------------------|----------------------|
| BOT-001 | Invoice ingestion | 99% | 30 minutes | 4 hours/month |
| BOT-002 | Employee onboarding | 99% | 30 minutes | 4 hours/month |
| BOT-004 | GL reconciliation | 99.5% | 30 minutes | 2 hours/month |
| BOT-005 | Compliance audit | 99.9% | 15 minutes | 45 min/month |

**Success rate SLA**: ≥ 99% execution success rate for all bots (measured monthly).

---

## 2. Monitoring and Alerting

### 2.1 Monitoring Stack

| Component | URL | Purpose |
|-----------|-----|---------|
| Grafana | http://localhost:3000 | Operational dashboards |
| Prometheus | http://localhost:9090 | Metrics backend; alert rule evaluation |
| Alert Manager | http://localhost:9093 | Alert routing and deduplication |

### 2.2 Alert Routing Summary

| Alert | Severity | Recipients | Response Time |
|-------|----------|-----------|---------------|
| BotHealthDegraded | Critical | OPS-pagerduty + email | Immediate |
| BotFailureRateHigh | Critical | OPS-pagerduty + email | < 15 minutes |
| ComplianceControlNonCompliant | Critical | OPS + Compliance team | < 1 hour |
| ReconciliationMatchRateLow | High | OPS + Finance team | < 2 hours |
| BotNotRunning | Warning | OPS email | < 4 hours |
| BotMetricsScrapeFailing | Warning | OPS email | < 30 minutes |

### 2.3 Health Check Schedule

- Automated: Prometheus scrapes `/health` every 15 seconds
- Manual: On-call engineer reviews Grafana dashboard at start of each business day
- Weekly: On-call reviews 7-day trend for all bots, documents in ops log

---

## 3. Patch Management

| Component | Patch Cadence | Owner | Process |
|-----------|--------------|-------|---------|
| Python runtime | Monthly (security releases) | IT Infra | Update base image tag; rebuild; test; deploy |
| Python dependencies | Monthly (`pip-audit` driven) | Dev Lead | Update requirements.txt; run CI; deploy |
| PostgreSQL | Monthly minor; immediate on critical CVE | IT Infra | Docker image update |
| Redis | Monthly minor | IT Infra | Docker image update |
| Prometheus/Grafana | Quarterly | IT Infra | Docker image update |

**Patch deployment process:**
1. Update dependency/image version in relevant file
2. Push to `develop` branch → CI runs full test suite
3. If CI passes: merge to `main` → new Docker image built and tagged
4. Deploy to test stack → smoke test
5. Deploy to production via blue/green cutover

---

## 4. Incident Response Playbooks

### Playbook 001: Bot Health Degraded

**Trigger**: `BotHealthDegraded` alert — `/health` returns 0

| Step | Action |
|------|--------|
| 1 | Check Grafana: is the bot container running? (`docker compose ps`) |
| 2 | Check container logs: `docker compose logs bot-NNN --tail 100` |
| 3 | Check for OOM kill: `docker stats` — if memory spike, restart container |
| 4 | Check database connectivity: `docker compose exec bot-NNN python -c "import asyncpg; ..."` |
| 5 | If root cause unknown: roll back to previous Docker image (see Playbook 003) |
| 6 | Document incident in ops log with timeline and resolution |

**Resolution time target**: < 30 minutes

---

### Playbook 002: High Failure Rate

**Trigger**: `BotFailureRateHigh` alert — failure rate > 1%

| Step | Action |
|------|--------|
| 1 | Check structured logs: `docker compose logs bot-NNN --tail 200 \| grep '"outcome": "failure"'` |
| 2 | Identify failing step from `"step"` field in log JSON |
| 3 | Check upstream API availability (external system status page) |
| 4 | If upstream API is down: bot will retry automatically (tenacity) — monitor for recovery |
| 5 | If bot logic is failing: check for recent deployment; roll back if correlation found |
| 6 | If unresolved after 30 min: escalate to Dev Lead |

---

### Playbook 003: Rollback Procedure

**Trigger**: New deployment causes regression or health degradation

| Step | Action | Command |
|------|--------|---------|
| 1 | Identify current image tag | `docker compose images` |
| 2 | Identify prior stable image | Check CI build history for previous `main` SHA |
| 3 | Update image tag in docker-compose.yml | Edit `image:` field to prior SHA |
| 4 | Pull prior image | `docker compose pull bot-NNN` |
| 5 | Restart with prior image | `docker compose up -d bot-NNN` |
| 6 | Verify health | `curl http://localhost:8NNN/health` |
| 7 | Alert resolved | Confirm alert clears in Alert Manager |

**Target**: Rollback complete in < 30 minutes (RTO compliance).

---

### Playbook 004: Low Reconciliation Match Rate (BOT-004)

**Trigger**: `ReconciliationMatchRateLow` — match rate < 95%

| Step | Action |
|------|--------|
| 1 | Check Grafana: when did match rate drop? Correlate with any data changes |
| 2 | Download latest unmatched_erp and unmatched_bank sheets from recon output |
| 3 | Inspect unmatched records: are reference keys malformed? Are amounts outside tolerance? |
| 4 | Check if bank file format changed (new header rows, date format change) |
| 5 | If format changed: update `load_bank_data()` config; test; redeploy |
| 6 | Notify finance team with unmatched record list for manual investigation |
| 7 | Re-run bot after fix: `curl -X POST http://localhost:8004/run` |

---

### Playbook 005: Compliance Audit Non-Compliant Controls (BOT-005)

**Trigger**: `ComplianceControlNonCompliant` alert

| Step | Action |
|------|--------|
| 1 | Download audit CSV from `/app/audit-output/` |
| 2 | Identify which controls are NON_COMPLIANT |
| 3 | Notify compliance officer and control owner immediately |
| 4 | Open remediation ticket in IT ITSM system |
| 5 | Schedule re-audit after remediation |
| 6 | Document in compliance log with timeline |

**Note**: Never suppress this alert. Non-compliant controls must be escalated regardless of time of day.

---

## 5. Enhancement Backlog

| ID | Enhancement | Priority | Estimated Effort |
|----|-------------|----------|-----------------|
| ENH-001 | Add Slack webhook notifications to Alert Manager | Medium | 2 hours |
| ENH-002 | Implement BOT-001 UI fallback (Playwright) testing harness | Low | 1 week |
| ENH-003 | Add BOT-004 auto-reconciliation report to finance email | Medium | 3 days |
| ENH-004 | PostgreSQL backup automation (pg_dump to S3) | High | 1 day |
| ENH-005 | Grafana alerting → PagerDuty native integration | Medium | 4 hours |
| ENH-006 | BOT-002 onboarding status webhook back to HR system | Low | 1 week |

---

## 6. Technical Debt Register

| ID | Item | Bot | Severity | When to Address |
|----|------|-----|----------|----------------|
| TD-001 | BOT-001 Playwright fallback not implemented (config flag only) | BOT-001 | Low | Next major release |
| TD-002 | No distributed tracing (no correlation ID across bot → API calls) | All | Medium | Q3 2026 |
| TD-003 | Redis Streams consumer group not fully implemented | BOT-004 | Medium | Q2 2026 |
| TD-004 | No Alembic migrations yet — schema applied via init-db.sql | All | Medium | Q2 2026 |
| TD-005 | Bot /run endpoint is synchronous — long runs block HTTP | All | Low | Q3 2026 |

---

*Document ID: OSP-001 | Version 1.0 | 2026-05-05*
*Generated with Claude Code assistance — Session: session-007-operations | Reviewed by SE Lead*
