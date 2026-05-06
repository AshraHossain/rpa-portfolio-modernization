# Requirements Traceability Matrix (RTM)
## AI-Augmented RPA Portfolio Modernization

**Document**: RTM-001 | **Version**: 1.0 | **Date**: 2026-05-05  
**References**: SEMP-001 §3.3 (SYS-REQs), VVP-001 §2 (test IDs)

---

## System-Level Requirements → Test Cases

| SYS-REQ | Requirement | Acceptance Criteria | Test ID(s) | V&V Level | Artifact | Status |
|---------|-------------|--------------------|-----------|----|---|---|
| SYS-REQ-001 | Each bot SHALL implement structured JSON logging with bot_id, run_id, step, outcome | Log output parses as valid JSON with all 4 required fields | UT-001 `test_shared_logger.py::test_json_formatter_output_is_valid_json` | Unit | `vv/test-cases/test_shared_logger.py` | ✅ Implemented |
| SYS-REQ-002 | CI/CD pipeline SHALL enforce automated test pass rate ≥ 80% | GitHub Actions blocks merge on coverage < 80% (`--cov-fail-under=80`) | CI-001 `.github/workflows/ci.yml` coverage step | System (pipeline) | `.github/workflows/ci.yml` | ✅ Implemented |
| SYS-REQ-003 | Each bot SHALL externalize all configuration via env vars; missing secrets SHALL cause startup failure | `pydantic-settings` raises `ValidationError` on missing required field | UT-002 `test_config.py::test_missing_required_field_raises` | Unit | Each bot's `config.py` | ✅ Implemented |
| SYS-REQ-004 | Monitoring stack SHALL alert within 60 seconds of bot failure detection | `BotFailureRateHigh` alert uses `for: 0s` — fires on first evaluation cycle (15s) | ST-001 alert rule review; AT-001 `alert fires within 60s` | System, Acceptance | `ci-cd/prometheus/alert_rules.yml` line 22 | ✅ Implemented |
| SYS-REQ-005 | Each refactored bot SHALL have a versioned Docker image enabling instant rollback | Docker images tagged with git SHA; rollback via image tag change (Playbook 003) | CI-002 Docker build step; AT-002 rollback scenario | System, Acceptance | `Dockerfile` (all bots); `ci-cd/docker-compose.yml` | ✅ Implemented |
| SYS-REQ-006 | All architecture decisions SHALL be recorded as ADRs | SDD-001 contains 4 ADRs covering all major decisions | DOC-001 ADR completeness review | Documentation | `docs/SDD-001_*.md §8` | ✅ Implemented |
| SYS-REQ-007 | Trade studies SHALL use weighted decision matrices with documented scoring rationale | 3 trade studies with criteria weights, scores per alternative, and decision rationale | DOC-002 trade study review | Documentation | `docs/TSD-001/2/3_*.md` | ✅ Implemented |
| SYS-REQ-008 | Each bot SHALL expose a `/health` endpoint returning status and uptime | GET /health returns HTTP 200 with `{"status": "ok", "bot_id": ...}` | UT-003 `test_health.py`; IT-002 integration health check | Unit, Integration | `portfolio/shared/bot_server.py` `/health` route | ✅ Implemented |

---

## Bot-Level Requirements → Implementation

| BOT-REQ | Requirement | Bot | Source SYS-REQ | Implementation | Test |
|---------|-------------|-----|----------------|----------------|------|
| BOT-REQ-001-001 | Invoice fetch SHALL use OAuth2 client credentials, not hardcoded username | BOT-001 | SYS-REQ-003 | `shared/http_client.py ApiClient` OAuth2 flow | UT-BOT1-001 |
| BOT-REQ-001-002 | Invoice POST SHALL check for duplicate before submitting (idempotency) | BOT-001 | STK-001 | `runner.py::is_duplicate()` GET before POST | UT-BOT1-003 |
| BOT-REQ-001-003 | Malformed invoice records SHALL be skipped with warning; valid records SHALL continue | BOT-001 | SYS-REQ-001 | `runner.py::parse_invoices()` try/except per record | UT-BOT1-002 |
| BOT-REQ-002-001 | HR profile failure SHALL abort IT and Facilities steps | BOT-002 | STK-001 | `runner.py::onboard_employee()` early return on hr_step.outcome=="failed" | UT-BOT2-001 |
| BOT-REQ-002-002 | Existing HR profile SHALL be skipped (not errored) for idempotency | BOT-002 | STK-001 | `runner.py::create_hr_profile()` GET count check | UT-BOT2-002 (skipped step check) |
| BOT-REQ-004-001 | Reconciliation algorithm SHALL be O(n log n) or better | BOT-004 | RPAR-001 RSK-ADR-004 | `runner.py::reconcile()` pandas merge | UT-BOT4-002/003 |
| BOT-REQ-004-002 | Bank CSV schema SHALL be validated by column name before processing | BOT-004 | SYS-REQ-001 | `runner.py::validate_bank_schema()` | UT-BOT4-004 |
| BOT-REQ-004-003 | Match tolerance SHALL be configurable via env var (not magic constant) | BOT-004 | RPAR-001 RSK-009 | `config.py::recon_match_tolerance` | Config test |
| BOT-REQ-005-001 | ComplianceApiError SHALL be raised on ANY control fetch failure — never return error state as data | BOT-005 | RPAR-001 RSK-008 | `runner.py::fetch_control()` typed exception | UT-BOT5-001 |
| BOT-REQ-005-002 | write_audit_csv SHALL only write successfully fetched ControlResult objects | BOT-005 | RPAR-001 RSK-008 | `runner.py::run()` filters failed_fetch from control_results | UT-BOT5-003 |
| BOT-REQ-005-003 | If ALL controls fail to fetch, run SHALL raise RuntimeError; no partial CSV written | BOT-005 | STK-002 | `runner.py::run()` guard `if failed_fetch == total` | UT-BOT5-003 (edge case) |

---

## Traceability Summary

| Metric | Count |
|--------|-------|
| SYS-REQs defined | 8 |
| SYS-REQs with ≥ 1 test | **8 / 8 (100%)** |
| BOT-REQs defined | 11 |
| BOT-REQs with implementation reference | **11 / 11 (100%)** |
| Unit test cases | 22 |
| Integration test cases | 8 |
| Acceptance scenarios | 6 |
| Security checks | 5 |

**Traceability is bidirectional**: every SYS-REQ → test, and every test → SYS-REQ.
