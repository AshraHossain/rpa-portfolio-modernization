# VVP-001: Verification & Validation Master Plan
## AI-Augmented RPA Portfolio Refactoring & Lifecycle Systems Engineering

| Field | Value |
|-------|-------|
| **Document ID** | VVP-001 |
| **Version** | 1.0 |
| **Status** | Approved — TRR Baseline |
| **Date** | 2026-05-05 |
| **References** | SEMP-001, SDD-001, RPAR-001 |

---

## 1. V&V Strategy

### 1.1 Objectives

- Verify every SYS-REQ is satisfied by at least one passing test (requirements traceability)
- Validate that refactored bots perform their business function correctly in a production-equivalent environment
- Demonstrate measurable improvement over legacy baseline (TPMs from SEMP-001 Section 7.3)
- Provide automated evidence of code quality, security posture, and reliability

### 1.2 V&V Levels

| Level | Scope | Automation | Tools | Gate |
|-------|-------|-----------|-------|------|
| **Unit** | Individual functions in isolation | 100% automated | pytest, unittest.mock | CI — every commit |
| **Integration** | Bot ↔ mocked external API | 100% automated | pytest + httpx test client | CI — every commit |
| **System** | End-to-end bot execution vs. stub services | Automated | pytest + Docker test stack | CDR gate |
| **Performance** | Throughput and latency under load | Automated | locust | TRR gate |
| **Security** | SAST, dependency audit, secrets scan | Automated | bandit, pip-audit, truffleHog | CDR gate |
| **Acceptance** | Business process validation with real-equivalent data | Manual (scripted) | Acceptance test scripts | ORR gate |

### 1.3 Pass/Fail Criteria

| Level | Pass Threshold |
|-------|---------------|
| Unit | 100% of tests pass; coverage ≥ 80% per bot |
| Integration | 100% of integration tests pass |
| System | ≥ 99% success rate over 100 executions per bot |
| Performance | Execution time ≤ 110% of legacy baseline; throughput ≥ legacy |
| Security | 0 critical findings; 0 high findings in refactored code |
| Acceptance | All 6 acceptance scenarios pass; business stakeholder sign-off |

---

## 2. Requirements Traceability Matrix (RTM)

| SYS-REQ | Requirement | Test ID(s) | Level | Status |
|---------|-------------|-----------|-------|--------|
| SYS-REQ-001 | Structured JSON logging with bot_id, run_id, step, outcome | UT-001, IT-001 | Unit, Integration | Implemented |
| SYS-REQ-002 | CI/CD enforces ≥ 80% test pass rate | CI-001 | System (pipeline) | Implemented |
| SYS-REQ-003 | Config externalized via environment variables | UT-002, SEC-001 | Unit, Security | Implemented |
| SYS-REQ-004 | Monitoring alerts within 60s of bot failure | ST-001, AT-001 | System, Acceptance | Implemented |
| SYS-REQ-005 | Versioned Docker images enable instant rollback | CI-002, AT-002 | System, Acceptance | Implemented |
| SYS-REQ-006 | Architecture Decision Records for all major decisions | DOC-001 | Documentation review | Implemented |
| SYS-REQ-007 | Trade studies use weighted decision matrices | DOC-002 | Documentation review | Implemented |
| SYS-REQ-008 | Each bot exposes /health endpoint | UT-003, IT-002 | Unit, Integration | Implemented |

---

## 3. Test Plans by Level

### 3.1 Unit Test Plan

**Coverage target**: ≥ 80% line coverage per bot module

| Test ID | Bot | Function Under Test | Input | Expected Output | File |
|---------|-----|--------------------|----|----------------|------|
| UT-001 | All | JSON logger format | Log call with extra fields | Parseable JSON with all standard fields | test_logger.py |
| UT-002 | All | Config validation | Missing required env var | `ValidationError` at startup | test_config.py |
| UT-003 | All | /health endpoint | GET /health | `{"status": "ok", ...}` HTTP 200 | test_health.py |
| UT-BOT1-001 | BOT-001 | `parse_invoices()` | Valid invoice list | Typed `Invoice` objects | test_bot001_runner.py |
| UT-BOT1-002 | BOT-001 | `parse_invoices()` | Malformed record in list | Skips bad record; processes rest | test_bot001_runner.py |
| UT-BOT1-003 | BOT-001 | `is_duplicate()` | ERP returns count=1 | Returns `True` | test_bot001_runner.py |
| UT-BOT1-004 | BOT-001 | `run()` | All invoices succeed | `RunResult.outcome == "success"` | test_bot001_runner.py |
| UT-BOT1-005 | BOT-001 | `run()` | One invoice fails | `RunResult.outcome == "partial"` | test_bot001_runner.py |
| UT-BOT2-001 | BOT-002 | `onboard_employee()` | HR fails | Only HR step attempted; result = failed | test_bot002_runner.py |
| UT-BOT2-002 | BOT-002 | `onboard_employee()` | All steps succeed | Result = success; 3 step records | test_bot002_runner.py |
| UT-BOT2-003 | BOT-002 | `parse_employees()` | Missing `email` field | Record skipped; warning logged | test_bot002_runner.py |
| UT-BOT4-001 | BOT-004 | `validate_erp_schema()` | Missing column | `ValueError` raised | test_bot004_runner.py |
| UT-BOT4-002 | BOT-004 | `reconcile()` | 3 ERP + 3 bank, all match | matched=3, unmatched=0 | test_bot004_runner.py |
| UT-BOT4-003 | BOT-004 | `reconcile()` | Delta > tolerance | Row goes to unmatched | test_bot004_runner.py |
| UT-BOT4-004 | BOT-004 | `load_bank_data()` | Missing header column | `ValueError` raised | test_bot004_runner.py |
| UT-BOT5-001 | BOT-005 | `fetch_control()` | API returns 404 | `ComplianceApiError` raised | test_bot005_runner.py |
| UT-BOT5-002 | BOT-005 | `fetch_control()` | Valid response | `ControlResult` with correct fields | test_bot005_runner.py |
| UT-BOT5-003 | BOT-005 | `run()` | One control fails fetch | Run = partial; no error state in CSV | test_bot005_runner.py |
| UT-BOT5-004 | BOT-005 | `write_audit_csv()` | 6 control results | CSV with 6 data rows, correct header | test_bot005_runner.py |

### 3.2 Integration Test Plan

| Test ID | Interface | Scenario | Expected |
|---------|-----------|---------|---------|
| IT-001 | BOT-001 → Supplier API | Fetch invoices with valid token | Invoice list returned; logged |
| IT-002 | BOT-001 → ERP API | Post invoice; check 201 response | ERP ref returned; no duplicate if called twice |
| IT-003 | BOT-002 → HR API | Create employee profile | `employee_id` returned |
| IT-004 | BOT-002 → ITSM API | Create IT ticket | `ticket_id` returned |
| IT-005 | BOT-004 → ERP GL API | Paginated fetch (3 pages) | All pages collected; total correct |
| IT-006 | BOT-004 → Redis Streams | Publish result event | Event appears in stream with correct fields |
| IT-007 | BOT-005 → Compliance API | Fetch 6 controls | 6 `ControlResult` objects |
| IT-008 | All → PostgreSQL | Write bot_run record | Row in bot_runs; run_id matches |

### 3.3 Performance Test Plan (locust)

**Tool**: locust (`vv/scripts/locustfile.py`)

| Test ID | Bot | Scenario | Target | Pass Criterion |
|---------|-----|---------|--------|---------------|
| PERF-001 | BOT-001 | 100 invoice batch processing | ≤ 110% of legacy baseline time | Measured; compared |
| PERF-002 | BOT-004 | 10,000-row reconciliation | < 30 seconds | Pass/fail vs threshold |
| PERF-003 | BOT-005 | 6 control API calls | < 10 seconds | Pass/fail vs threshold |
| PERF-004 | All | Concurrent /health requests (50 rps) | < 200ms p99 | Latency histogram |

### 3.4 Security Test Plan

| Test ID | Tool | Scope | Pass Criterion |
|---------|------|-------|---------------|
| SEC-001 | bandit | refactored/ code only | 0 HIGH or CRITICAL findings |
| SEC-002 | pip-audit | all requirements.txt | 0 unfixed HIGH/CRITICAL CVEs |
| SEC-003 | truffleHog | entire repo | 0 hardcoded secrets detected |
| SEC-004 | Manual review | .env.example files | No actual secrets; all placeholder values |
| SEC-005 | Manual review | docker-compose.yml | No passwords in image env; all via env_file |

### 3.5 Acceptance Test Plan

| Test ID | Bot | Business Scenario | Evaluator | Pass Criterion |
|---------|-----|-----------------|----------|---------------|
| AT-001 | BOT-001 | 10 real-format invoices processed; ERP stubs confirm receipt | SE Lead | 10/10 posted; audit trail complete |
| AT-002 | BOT-002 | 3 new hires onboarded; all 3 systems receive requests | SE Lead | All 3 HR + IT + badge records created |
| AT-003 | BOT-004 | 1000-row synthetic recon dataset; 950 matches, 50 deliberate mismatches | SE Lead | Match rate = 95%; unmatched list correct |
| AT-004 | BOT-005 | 6 control stubs return mixed statuses | SE Lead | CSV contains 6 rows; no error state as data |
| AT-005 | Monitoring | Simulate bot failure → alert fires | SE Lead | Alert received within 60 seconds |
| AT-006 | Rollback | Roll back BOT-001 to prior Docker image | SE Lead | Rollback completes in < 30 minutes |

---

## 4. Test Environment

| Environment | Purpose | Infrastructure |
|-------------|---------|---------------|
| Local dev | Unit + integration tests | Docker Compose (no bots); pytest with mocks |
| CI | All automated levels | GitHub Actions + postgres/redis services |
| Test stack | System + performance tests | Full docker-compose.yml with stub external APIs |
| Acceptance | UAT | Full stack; stub APIs returning realistic data |

---

*Document ID: VVP-001 | Version 1.0 | 2026-05-05 | TRR Baseline*
*Generated with Claude Code assistance — Session: session-005-vv | Reviewed by SE Lead*
