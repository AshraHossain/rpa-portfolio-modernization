# Graph Report - .  (2026-06-27)

## Corpus Check
- Corpus is ~36,796 words - fits in a single context window. You may not need a graph.

## Summary
- 543 nodes · 886 edges · 50 communities (37 shown, 13 thin omitted)
- Extraction: 85% EXTRACTED · 14% INFERRED · 1% AMBIGUOUS · INFERRED: 127 edges (avg confidence: 0.74)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Architecture Decision Records|Architecture Decision Records]]
- [[_COMMUNITY_Prometheus Alert Rules|Prometheus Alert Rules]]
- [[_COMMUNITY_Shared Runner Internals|Shared Runner Internals]]
- [[_COMMUNITY_BOT-001 Invoice Processor (Refactored)|BOT-001 Invoice Processor (Refactored)]]
- [[_COMMUNITY_Reconciliation Runner Internals|Reconciliation Runner Internals]]
- [[_COMMUNITY_Runner Helper Types|Runner Helper Types]]
- [[_COMMUNITY_BOT-002 Onboarding Runner|BOT-002 Onboarding Runner]]
- [[_COMMUNITY_CICD Pipeline Jobs|CI/CD Pipeline Jobs]]
- [[_COMMUNITY_Bot Config Pattern (pydantic Settings)|Bot Config Pattern (pydantic Settings)]]
- [[_COMMUNITY_BOT-004 Reconciliation (Refactored)|BOT-004 Reconciliation (Refactored)]]
- [[_COMMUNITY_Trade Study + Test Cross-Refs|Trade Study + Test Cross-Refs]]
- [[_COMMUNITY_Detect Manifest Artifact|Detect Manifest Artifact]]
- [[_COMMUNITY_Shared JSON Logger|Shared JSON Logger]]
- [[_COMMUNITY_Locust Load Test Users|Locust Load Test Users]]
- [[_COMMUNITY_BOT-004 Reconciliation Requirements|BOT-004 Reconciliation Requirements]]
- [[_COMMUNITY_Shared Python Dependencies|Shared Python Dependencies]]
- [[_COMMUNITY_RunResult  Report Panels|RunResult / Report Panels]]
- [[_COMMUNITY_BOT-003 Disposal Script|BOT-003 Disposal Script]]
- [[_COMMUNITY_Cost-Benefit & Risk Register|Cost-Benefit & Risk Register]]
- [[_COMMUNITY_BOT-005 Legacy Compliance Scraper|BOT-005 Legacy Compliance Scraper]]
- [[_COMMUNITY_FastAPI Bot Server Factory|FastAPI Bot Server Factory]]
- [[_COMMUNITY_BOT-001 Legacy Invoice Bot|BOT-001 Legacy Invoice Bot]]
- [[_COMMUNITY_BOT-003 Legacy Report Generator|BOT-003 Legacy Report Generator]]
- [[_COMMUNITY_BOT-004 Legacy Reconciliation|BOT-004 Legacy Reconciliation]]
- [[_COMMUNITY_Integration Pattern Trade Study|Integration Pattern Trade Study]]
- [[_COMMUNITY_Grafana Dashboard Definition|Grafana Dashboard Definition]]
- [[_COMMUNITY_BOT-002 Legacy Onboarding Bot|BOT-002 Legacy Onboarding Bot]]
- [[_COMMUNITY_BOT-005 Requirements & Risk|BOT-005 Requirements & Risk]]
- [[_COMMUNITY_BOT-001 Rollback Requirements|BOT-001 Rollback Requirements]]
- [[_COMMUNITY_BOT-003 Report KPI Functions|BOT-003 Report KPI Functions]]
- [[_COMMUNITY_Deployment Trade Study Alternatives|Deployment Trade Study Alternatives]]
- [[_COMMUNITY_RPA Platform Trade Study Alternatives|RPA Platform Trade Study Alternatives]]
- [[_COMMUNITY_Monitoring Stack Change Log|Monitoring Stack Change Log]]
- [[_COMMUNITY_BOT-004 Entrypoint|BOT-004 Entrypoint]]
- [[_COMMUNITY_BOT-003 Disposal Entrypoint|BOT-003 Disposal Entrypoint]]
- [[_COMMUNITY_V&V Pytest Config|V&V Pytest Config]]
- [[_COMMUNITY_BOT-003 Shell Wrapper|BOT-003 Shell Wrapper]]
- [[_COMMUNITY_BOT-001 Entrypoint|BOT-001 Entrypoint]]
- [[_COMMUNITY_BOT-002 Entrypoint|BOT-002 Entrypoint]]
- [[_COMMUNITY_BOT-005 Entrypoint|BOT-005 Entrypoint]]
- [[_COMMUNITY_Shared Prometheus Metrics Factory|Shared Prometheus Metrics Factory]]
- [[_COMMUNITY_Grafana Dashboard Title|Grafana Dashboard Title]]
- [[_COMMUNITY_Employee Dataclass|Employee Dataclass]]
- [[_COMMUNITY_Records Processed Counter|Records Processed Counter]]
- [[_COMMUNITY_Records Failed Counter|Records Failed Counter]]

## God Nodes (most connected - your core abstractions)
1. `ApiClient` - 37 edges
2. `SEMP-001 Systems Engineering Management Plan` - 28 edges
3. `SDD-001 System Architecture Document` - 19 edges
4. `EXEC-001: Executive Presentation` - 16 edges
5. `RTM: Requirements Traceability Matrix` - 14 edges
6. `CBRA-001: Cost-Benefit & Risk Analysis Report` - 13 edges
7. `Portfolio Shared Library Requirements` - 13 edges
8. `onboard_employee()` - 12 edges
9. `RPAR-001: RPA Portfolio Assessment Report` - 12 edges
10. `Employee` - 11 edges

## Surprising Connections (you probably didn't know these)
- `security-scan job (bandit, pip-audit)` --semantically_similar_to--> `ComplianceApiError exception`  [INFERRED] [semantically similar]
  .github/workflows/ci.yml → portfolio/bots/bot-005-compliance-audit/refactored/runner.py
- `bot-005 service` --shares_data_with--> `BOT-005 run()`  [INFERRED]
  ci-cd/docker-compose.yml → portfolio/bots/bot-005-compliance-audit/refactored/runner.py
- `DDP-001 Decommissioning & Disposal Plan` --semantically_similar_to--> `Prometheus for:0s Alert Design Decision`  [AMBIGUOUS] [semantically similar]
  docs/DDP-001_Decommissioning_Disposal_Plan.md → claude-sessions/session-007-operations-2026-05-05.md
- `ApiClient Shared HTTP Client Class` --shares_data_with--> `ICD-001 BOT-001 Supplier/ERP Interface`  [INFERRED]
  portfolio/shared/http_client.py → docs/ICD-001_BOT001_Supplier_ERP_Interface.md
- `EXEC-001: Executive Presentation` --semantically_similar_to--> `RTM: Requirements Traceability Matrix`  [INFERRED] [semantically similar]
  presentation/EXEC-001_Executive_Presentation.md → vv/RTM.md

## Hyperedges (group relationships)
- **BOT-001 Monolith Decomposed into Config/Main/Runner** — invoiceprocessor_legacy_module, bot001config_class, bot001main_app, bot001runner_run [INFERRED 0.85]
- **Shared pydantic-settings BaseSettings Config Pattern Across Bots** — bot001config_class, bot002config_class, bot004config_class, bot005config_class [INFERRED 0.75]
- **Reconciliation Result Flows from Bot Run to DB to Dashboard** — bot004runner_publish_result_event, initdb_recon_results_table, grafana_panel_recon_match_rate [INFERRED 0.65]
- **Bot metrics -> Prometheus scrape -> Alertmanager routing pipeline** — metrics_RUNS_TOTAL, prometheus_scrape_config, prometheus_alert_rules, prometheus_alertmanager_config, docker_compose_grafana [INFERRED 0.85]
- **Standard bot run lifecycle: trigger, execute, track, expose status** — bot_server_run_endpoint, bot_server_execute_run, bot_server_status_endpoint, runner_bot005_run, metrics_RUNS_TOTAL [INFERRED 0.85]
- **CI/CD pipeline: security scan, test, build, integration check** — ci_security_scan_job, ci_test_job, ci_build_job, ci_integration_check_job [EXTRACTED 1.00]
- **BOT-005 Audit Data Integrity Fix Flow** — rpar_001, compliance_audit_critical_rule, compliance_api_error, icd_004, rsk_008 [EXTRACTED 0.90]
- **BOT-004 Reconciliation Modernization** — adr_004_pandas_merge, reconcile_function, bot_req_004_006, bot_req_004_007, redis_streams [EXTRACTED 0.85]
- **SDD-001 Interface Definition Set** — sdd_001, icd_001, icd_002, icd_003, icd_004, icd_005 [EXTRACTED 0.95]
- **Three Trade Studies Driving Architecture Decisions** — tsd001_trade_study_rpa_platform, tsd002_trade_study_deployment, tsd003_trade_study_integration_pattern, sdd001_doc [EXTRACTED 0.90]
- **BOT-005 Critical Defect Redesign and Verification** — rsk_008, bot_req_005_001, bot_req_005_002, ut_bot5_003, bot005_compliance_audit [EXTRACTED 0.90]
- **Portfolio Governance Documentation Chain** — semp001_doc, rpar001_portfolio_assessment_report, cbra001_cost_benefit_risk_analysis, vvp001_vv_master_plan, exec001_executive_presentation [INFERRED 0.85]

## Communities (50 total, 13 thin omitted)

### Community 0 - "Architecture Decision Records"
Cohesion: 0.07
Nodes (62): ADR-001: Python over Commercial RPA Platform, ADR-002: Event-Driven Architecture for BOT-004, ADR-003: Docker Compose over Kubernetes, ADR-004: Pandas Merge over Nested Loop, Prometheus for:0s Alert Design Decision, ApiClient Shared HTTP Client Class, Bank SFTP Interface, BOT-001 Invoice Processor (+54 more)

### Community 1 - "Prometheus Alert Rules"
Cohesion: 0.07
Nodes (45): BotFailureRateHigh alert (SYS-REQ-004), BotHealthDegraded alert, BotMetricsScrapeFailing alert, BotNotRunning alert, BotRunDurationAnomaly alert, ComplianceControlNonCompliant alert, ReconciliationMatchRateLow alert, ComplianceControlNonCompliant -> compliance-team route (+37 more)

### Community 2 - "Shared Runner Internals"
Cohesion: 0.10
Nodes (30): Exception, Path, Any, ApiClient, outcome(), BOT-005 Compliance Auditor — REST API replacement for Selenium scraping., run(), RunResult (+22 more)

### Community 3 - "BOT-001 Invoice Processor (Refactored)"
Cohesion: 0.07
Nodes (34): Bot001Config, BOT-001 main.py FastAPI app, fetch_pending_invoices(), Invoice dataclass, post_invoice_to_erp(), run() (BOT-001 runner), Bot002Config, BOT-002 main.py FastAPI app (+26 more)

### Community 4 - "Reconciliation Runner Internals"
Cohesion: 0.12
Nodes (23): DataFrame, Any, ApiClient, bool, float, outcome(), BOT-004 Data Reconciliation — cloud-native, event-driven, O(n log n) pandas merg, run() (+15 more)

### Community 5 - "Runner Helper Types"
Cohesion: 0.14
Nodes (23): int, Any, ApiClient, bool, outcome(), BOT-001 Invoice Processor — core business logic (pure, testable functions)., run(), RunResult (+15 more)

### Community 6 - "BOT-002 Onboarding Runner"
Cohesion: 0.22
Nodes (22): Any, ApiClient, outcome(), BOT-002 Employee Onboarding — API-first service, no browser dependency., run(), RunResult, str, create_hr_profile() (+14 more)

### Community 7 - "CI/CD Pipeline Jobs"
Cohesion: 0.15
Nodes (22): build job (Docker images), integration-check job, security-scan job (bandit, pip-audit), test job (matrix bot 001/002/004/005), RPA Portfolio CI/CD GitHub Actions workflow, BaseConfig (pydantic settings), pytest_configure() shared config, ApiClient (httpx wrapper w/ retry+OAuth2) (+14 more)

### Community 8 - "Bot Config Pattern (pydantic Settings)"
Cohesion: 0.09
Nodes (17): BaseSettings, Config, BOT-001 configuration — all values from environment variables., Config, BOT-002 configuration — all values from environment variables., Config, BOT-004 configuration., Config (+9 more)

### Community 9 - "BOT-004 Reconciliation (Refactored)"
Cohesion: 0.15
Nodes (15): Bot004Config, BOT-004 main.py FastAPI app, load_bank_data(), load_erp_data(), publish_result_event(), reconcile() (merge-based O(n log n)), run() (BOT-004 runner), BOT-004 Reconciliation Match Rate Panel (+7 more)

### Community 10 - "Trade Study + Test Cross-Refs"
Cohesion: 0.18
Nodes (15): ADR-001 (RPA Platform Decision), ADR-003 (Deployment Decision), AT-005: Simulated bot failure alert test, CCL-001 Claude Code Session Logs, CODE-001 Refactored RPA Codebase, Nested Loop Reconciliation (O(nÃ—m)) - Legacy Anti-Pattern, DDP-001 Decommissioning & Disposal Plan, EXEC-001: Executive Presentation (+7 more)

### Community 11 - "Detect Manifest Artifact"
Cohesion: 0.14
Nodes (13): files, code, document, image, paper, video, graphifyignore_patterns, needs_graph (+5 more)

### Community 12 - "Shared JSON Logger"
Cohesion: 0.22
Nodes (11): Logger, LogRecord, str, get_logger(), JsonFormatter, Structured JSON logger for all bots., Unit tests for shared JSON logger — VVP-001 UT-001., test_get_logger_returns_same_instance() (+3 more)

### Community 13 - "Locust Load Test Users"
Cohesion: 0.17
Nodes (6): HttpUser, BotHealthUser, BotRunTriggerUser, Performance test suite — VVP-001 PERF-001 through PERF-004.  Usage:     locus, PERF-004: 50 concurrent /health requests at steady state., PERF-001/003: Trigger bot runs and measure end-to-end latency.

### Community 14 - "BOT-004 Reconciliation Requirements"
Cohesion: 0.22
Nodes (10): BOT-004 Data Reconciliation, BOT-REQ-004-001: Reconciliation O(n log n) or better, Pandas Merge Reconciliation (O(n log n)), Grafana Dashboard Specification, asyncssh, pandas, rpa_bot_health metric, rpa_compliance_controls_compliant metric (+2 more)

### Community 15 - "Shared Python Dependencies"
Cohesion: 0.20
Nodes (10): asyncpg, fastapi, httpx, prometheus-client, pydantic-settings, redis, SQLAlchemy (asyncio), tenacity (+2 more)

### Community 16 - "RunResult / Report Panels"
Cohesion: 0.31
Nodes (9): RunResult dataclass (BOT-001), RunResult dataclass (BOT-002), RunResult dataclass (BOT-004), generate_report.py (BOT-003 weekly KPI report), Bot Failure Rate Over Time Panel, Portfolio Health Panel, bot_runs Table, retirement_disposal.py (BOT-003 disposal script) (+1 more)

### Community 17 - "BOT-003 Disposal Script"
Cohesion: 0.33
Nodes (8): archive_reports(), compute_sha256(), main(), BOT-003 Report Generator — Retirement Disposal Script Ref: DDP-001  This scri, Copy all report files to archive directory, compute checksums., Write JSON disposal audit record — signed with metadata., write_disposal_record(), str

### Community 18 - "Cost-Benefit & Risk Register"
Cohesion: 0.33
Nodes (9): BOT-003 Report Generator, CBRA-001: Cost-Benefit & Risk Analysis Report, Strangler Fig Migration Pattern, RPAR-001: RPA Portfolio Assessment Report, RSK-001: Legacy regression risk, RSK-005: Hardcoded credentials exposure, RSK-006: Stale email alias data leakage, RSK-010: Claude Code output correction risk (+1 more)

### Community 19 - "BOT-005 Legacy Compliance Scraper"
Cohesion: 0.46
Nodes (7): check_compliance_status(), generate_audit_trail(), login(), main(), navigate_to_controls(), scrape_control(), setup_driver()

### Community 20 - "FastAPI Bot Server Factory"
Cohesion: 0.36
Nodes (7): FastAPI, Any, str, create_app(), _execute_run(), Shared FastAPI server factory — implements the standard bot HTTP interface (SDD-, Create a FastAPI application for a bot.      Args:         bot_id: e.g. "BOT-

### Community 21 - "BOT-001 Legacy Invoice Bot"
Cohesion: 0.43
Nodes (6): get_invoices(), login_to_portal(), post_to_erp(), process_invoices(), # TODO: replace this with actual ERP API call someday, # NOTE: do not change the sleep times or it breaks

### Community 22 - "BOT-003 Legacy Report Generator"
Cohesion: 0.48
Nodes (6): calculate_kpis(), generate_html_report(), load_all_spreadsheets(), main(), # IMPORTANT: must be run as Administrator on REPORTSERVER01, send_report()

### Community 23 - "BOT-004 Legacy Reconciliation"
Cohesion: 0.57
Nodes (6): load_bank_data(), load_erp_data(), load_latest_file(), main(), reconcile(), send_alert()

### Community 24 - "Integration Pattern Trade Study"
Cohesion: 0.29
Nodes (7): ALT-B: API-first with documented hybrid fallback (integration pattern decision), ALT-C: Hybrid API+UI fallback pattern, ALT-B: REST API for all bots, ALT-A: UI Automation (Playwright/Selenium) for all bots, BOT-002 Employee Onboarding, ICD-001, TSD-003: Trade Study - Integration Pattern (API vs UI)

### Community 25 - "Grafana Dashboard Definition"
Cohesion: 0.29
Nodes (6): panels, refresh, schemaVersion, tags, title, uid

### Community 26 - "BOT-002 Legacy Onboarding Bot"
Cohesion: 0.60
Nodes (5): create_hr_profile(), create_it_ticket(), process_new_hire(), request_facilities_badge(), run_onboarding()

### Community 27 - "BOT-005 Requirements & Risk"
Cohesion: 0.53
Nodes (6): BOT-005 Compliance Audit, BOT-REQ-005-001: ComplianceApiError on fetch failure, BOT-REQ-005-002: write_audit_csv filters failed fetches, RSK-008 BOT-005 Compliance Data Integrity (Critical), RTM: Requirements Traceability Matrix, SYS-REQ-003 Config from Environment Variables

### Community 28 - "BOT-001 Rollback Requirements"
Cohesion: 0.33
Nodes (6): AT-006: BOT-001 Docker rollback test, BOT-001 Invoice Processor, alembic, playwright, RSK-003: ERP SSL cert expired, SYS-REQ-005 Versioned Docker Images for Rollback

### Community 30 - "Deployment Trade Study Alternatives"
Cohesion: 0.50
Nodes (4): ALT-A: Bare-metal / VM (no containers), ALT-B: Docker Compose (deployment decision), ALT-C: Kubernetes (self-managed), ALT-D: Managed cloud (AWS ECS / Azure ACI)

### Community 31 - "RPA Platform Trade Study Alternatives"
Cohesion: 0.50
Nodes (4): ALT-B: Automation Anywhere Cloud, ALT-C: Blue Prism, ALT-D: Python 3.11 + httpx + Playwright (RPA platform decision), ALT-A: UiPath Community/Enterprise

### Community 32 - "Monitoring Stack Change Log"
Cohesion: 0.50
Nodes (4): CHANGE-001: Fix monitoring stack config schema errors, Change Log, OSP-001 Operational Support Plan, Prometheus/Alertmanager config schema fix (commit f93d2c8)

## Ambiguous Edges - Review These
- `bot_runs Table` → `Portfolio Health Panel`  [AMBIGUOUS]
  ci-cd/grafana/dashboards/rpa-portfolio.json · relation: shares_data_with
- `bot_runs Table` → `retirement_disposal.py (BOT-003 disposal script)`  [AMBIGUOUS]
  portfolio/bots/bot-003-report-generator/retirement_disposal.py · relation: conceptually_related_to
- `BOT-005 Compliant Controls Panel` → `check_compliance_status() (legacy)`  [AMBIGUOUS]
  ci-cd/grafana/dashboards/rpa-portfolio.json · relation: shares_data_with
- `run() (BOT-001 runner)` → `generate_report.py (BOT-003 weekly KPI report)`  [AMBIGUOUS]
  portfolio/bots/bot-003-report-generator/generate_report.py · relation: semantically_similar_to
- `VVP-001 PERF-001..004 requirements` → `BOT-001 runner unit tests (UT-BOT1-001..005)`  [AMBIGUOUS]
  vv/test-cases/test_bot001_runner.py · relation: references
- `DDP-001 Decommissioning & Disposal Plan` → `Prometheus for:0s Alert Design Decision`  [AMBIGUOUS]
  claude-sessions/session-007-operations-2026-05-05.md · relation: semantically_similar_to

## Knowledge Gaps
- **87 isolated node(s):** `code`, `document`, `paper`, `image`, `video` (+82 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `bot_runs Table` and `Portfolio Health Panel`?**
  _Edge tagged AMBIGUOUS (relation: shares_data_with) - confidence is low._
- **What is the exact relationship between `bot_runs Table` and `retirement_disposal.py (BOT-003 disposal script)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `BOT-005 Compliant Controls Panel` and `check_compliance_status() (legacy)`?**
  _Edge tagged AMBIGUOUS (relation: shares_data_with) - confidence is low._
- **What is the exact relationship between `run() (BOT-001 runner)` and `generate_report.py (BOT-003 weekly KPI report)`?**
  _Edge tagged AMBIGUOUS (relation: semantically_similar_to) - confidence is low._
- **What is the exact relationship between `VVP-001 PERF-001..004 requirements` and `BOT-001 runner unit tests (UT-BOT1-001..005)`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._
- **What is the exact relationship between `DDP-001 Decommissioning & Disposal Plan` and `Prometheus for:0s Alert Design Decision`?**
  _Edge tagged AMBIGUOUS (relation: semantically_similar_to) - confidence is low._
- **Why does `ApiClient` connect `Shared Runner Internals` to `Reconciliation Runner Internals`, `Runner Helper Types`, `BOT-002 Onboarding Runner`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._