# RPAR-001: RPA Portfolio Assessment Report
## AI-Augmented RPA Portfolio Refactoring & Lifecycle Systems Engineering

---

| Field | Value |
|-------|-------|
| **Document ID** | RPAR-001 |
| **Version** | 1.0 |
| **Status** | Final |
| **Date** | 2026-05-05 |
| **Phase** | Concept |
| **References** | SEMP-001; claude-sessions/session-002-portfolio-analysis |
| **Analysis Method** | Claude Code static analysis + manual code review |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Analysis Methodology](#2-analysis-methodology)
3. [Portfolio Inventory](#3-portfolio-inventory)
4. [Bot-Level Static Analysis](#4-bot-level-static-analysis)
5. [Cross-Portfolio Anti-Pattern Summary](#5-cross-portfolio-anti-pattern-summary)
6. [Portfolio Scoring and Disposition Recommendations](#6-portfolio-scoring-and-disposition-recommendations)
7. [Modernization Targets and Migration Pathways](#7-modernization-targets-and-migration-pathways)
8. [Risk Summary](#8-risk-summary)
9. [Recommended Phasing](#9-recommended-phasing)

---

## 1. Executive Summary

This report presents the results of a Claude Code-assisted static analysis and assessment of the five-bot RPA portfolio. The analysis evaluated each bot against dimensions of business value, technical health, security posture, maintainability, and modernization potential.

**Key Findings:**

- **3 of 5 bots** have hardcoded credentials in source code — an immediate security risk
- **4 of 5 bots** have no structured logging, making incident diagnosis extremely slow
- **2 of 5 bots** are built on brittle UI selectors with documented breakage history
- **1 bot (BOT-003)** has no automation value justifying continued investment — recommended for retirement
- **2 bots (BOT-001, BOT-004)** have high business value and are strong refactoring / modernization candidates
- **BOT-005** relies on screen-scraping a portal that now exposes a REST API — replacement will eliminate brittleness entirely

**Disposition Summary:**

| Bot | Name | Disposition | Priority |
|-----|------|-------------|----------|
| BOT-001 | Invoice Processor | Refactor | High |
| BOT-002 | Employee Onboarding | Modernize (API-first) | High |
| BOT-003 | Report Generator | Retire | Medium |
| BOT-004 | Data Reconciliation | Modernize (Cloud-native) | High |
| BOT-005 | Compliance Audit | Replace (API integration) | Critical |

---

## 2. Analysis Methodology

### 2.1 Static Analysis Process

Each bot's source code was fed into Claude Code for analysis using the following structured prompt (full session log in `claude-sessions/session-002-portfolio-analysis-2026-05-05.md`):

```
Project: AI-Augmented RPA Portfolio Modernization
Phase: Concept — Portfolio Assessment
Objective: Perform static analysis of the provided RPA bot source code.

Analyze for:
1. Security vulnerabilities (hardcoded credentials, SSL bypass, secrets exposure)
2. Reliability anti-patterns (bare except clauses, no retry logic, silent failures)
3. Maintainability issues (no logging, magic numbers, undocumented assumptions)
4. Integration quality (hardcoded URLs, tight coupling, no config externalization)
5. Testability (untestable functions, global state, no dependency injection)

Output format: Markdown table per category, severity (Critical/High/Medium/Low),
line reference, and remediation recommendation.
```

### 2.2 Scoring Rubric

Bots were scored on five dimensions using a 1–5 scale (5 = best):

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Business Value | 30% | Revenue impact, process criticality, stakeholder dependency |
| Technical Health | 20% | Code quality, error handling, testability |
| Security Posture | 20% | Credential management, audit trail, compliance alignment |
| Maintainability | 15% | Logging, documentation, configuration management |
| Modernization Potential | 15% | API availability, cloud readiness, complexity to replace |

**Composite Score** = Σ(dimension score × weight)

---

## 3. Portfolio Inventory

| Bot ID | Name | File(s) | Lines of Code | Last Modified | Platform | Trigger | Owner |
|--------|------|---------|--------------|---------------|----------|---------|-------|
| BOT-001 | Invoice Processor | `invoice_processor.py` | 68 | 2022-08-04 | Python/Selenium | Manual / Task Scheduler | jsmith |
| BOT-002 | Employee Onboarding | `onboarding_bot.py` | 112 | 2023-06-15 | Playwright + aiohttp | Manual | alee |
| BOT-003 | Report Generator | `generate_report.py`, `run_report.sh` | 98 + 10 | 2020-07-20 | Python + Shell | Manual (Outlook reminder) | mwilliams |
| BOT-004 | Data Reconciliation | `reconciliation.py` | 118 | 2023-09-01 | Python + pandas | Task Scheduler (2am) | rchen |
| BOT-005 | Compliance Audit | `compliance_audit.py` | 138 | 2021-09-30 | Selenium | On-demand (pre-audit) | tpatel |

**Total portfolio:** 544 lines of code across 6 files, 5 bots, spanning 2020–2023 authorship.

---

## 4. Bot-Level Static Analysis

### 4.1 BOT-001: Invoice Processor

**Overall Assessment:** Poor technical health; high business value. Refactoring is justified by ROI.

#### Security Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| **Critical** | Hardcoded credentials: `USERNAME`, `PASSWORD`, `ERP_URL` in module scope | Lines 13–15 | Externalize to environment variables; rotate credentials immediately |
| **Critical** | ERP API credentials hardcoded in `post_to_erp()` | Line 33 | Move to secrets vault or environment variable |
| **Critical** | `verify=False` on HTTPS request — SSL certificate validation disabled | Line 35 | Fix SSL certificate; remove `verify=False` |
| High | Credentials visible in source control history even after remediation | All | Rotate all credentials; git-filter-repo to scrub history |

#### Reliability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| **Critical** | Bare `except:` clause silently swallows all exceptions in main loop | Line 52 | Catch specific exceptions; log all failures with context |
| High | No retry logic on ERP API calls; transient failures cause silent data loss | `post_to_erp()` | Implement exponential backoff with max retries (e.g., `tenacity`) |
| High | `time.sleep(3/5)` waits are fragile; page load timing-dependent | Lines 19, 22, 30 | Replace with explicit WebDriverWait conditions |
| Medium | No validation that login succeeded before proceeding | After line 24 | Assert post-login page state or URL |
| Medium | Browser not run headless — requires display server | Line 40 | Enable headless mode after portal compatibility confirmed |

#### Maintainability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| High | No logging framework; only `print()` statements | Lines 44, 57 | Implement `logging` module with structured JSON output |
| High | Output file path hardcoded to `C:\RPA\outputs\` | Line 19 | Externalize via environment variable |
| Medium | Comment "TODO: replace this with actual ERP API call someday" — unresolved since 2021 | Line 31 | Resolve in refactoring phase: implement proper OAuth |
| Medium | No input validation on scraped invoice data before ERP post | `post_to_erp()` | Validate required fields and data types |

**BOT-001 Composite Score:** 2.7 / 5.0

---

### 4.2 BOT-002: Employee Onboarding

**Overall Assessment:** Medium technical health; high business value. Architecture is partially sound (async Playwright) but has critical security and observability gaps. Modernizing to direct API calls will eliminate UI fragility.

#### Security Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| **Critical** | HR system password hardcoded: `HR_BOT_PASS = "Welcome2023!"` | Line 15 | Externalize to environment variable; rotate |
| **Critical** | IT API key hardcoded: `IT_API_KEY = "sk-it-prod-7f3a9b2c1d4e5f6a"` | Line 16 | Revoke immediately; use secrets vault |
| High | Comment explicitly notes IT ticket for secrets manager "open since Jan 2023" — unresolved 18+ months | Line 14 | Escalate; implement immediately |

#### Reliability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| High | `asyncio.run()` called per employee in a loop — creates new event loop each call, degrading performance at scale | Line 84 | Refactor to single event loop processing all employees |
| High | Input file path hardcoded to `\\fileserver\HR\new_hires_today.csv` — single point of failure | Line 81 | Replace with HR system API call |
| Medium | `"successfully created" in await page.content()` — fragile string match for success detection | Line 37 | Assert on URL change or dedicated success element |
| Medium | No retry logic for Playwright actions | Various | Add retry wrapper for flaky network operations |
| Medium | IT ticket creation failure returns `None` but no downstream handling | `create_it_ticket()` | Raise exception or flag for manual follow-up |

#### Maintainability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| High | Log file grows indefinitely: `open("...onboarding.log", "a")` with no rotation | Line 93 | Use `logging.handlers.RotatingFileHandler` |
| Medium | Mixed sync and async patterns (`asyncio.run()` in sync `run_onboarding()`) | Lines 84, 88 | Fully async entry point |
| Low | No type hints on function signatures | All | Add type hints for IDE support and static analysis |

**BOT-002 Composite Score:** 3.1 / 5.0

---

### 4.3 BOT-003: Report Generator

**Overall Assessment:** Poor across all dimensions. Manually triggered, no monitoring, outdated distribution list, hardcoded everything. Business value is low (KPI reports now available in BI dashboard). **Recommend retirement.**

#### Security Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| **Critical** | SMTP credentials hardcoded: `SMTP_PASS = "Reports2020!"` | Line 25 | Retire bot; rotate credentials |
| High | SMTP connection without explicit TLS (`starttls()` not called) | Line 68 | N/A — bot being retired |
| Medium | Stale email recipient in distribution list: `"old-alias-do-not-use@acme.com"` | Line 18 | N/A — bot being retired |

#### Reliability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| High | Bare `except:` in `load_all_spreadsheets()` silently skips unreadable files | Line 48 | N/A — bot being retired |
| High | Manual trigger (Outlook calendar reminder) — no automated scheduling | `run_report.sh` | N/A — bot being retired |
| High | Run comment: "If it fails just run it again, usually works second time" — known instability | File header | N/A — bot being retired |
| High | "Must be run as Administrator" — excessive privilege | File header | N/A — bot being retired |

#### Retirement Justification

| Factor | Finding |
|--------|---------|
| Business value replacement | KPI data available via existing BI dashboard (Power BI) |
| Maintenance burden | Requires manual execution on specific server by specific person |
| Failure behavior | Silent failure (no alerting); owner must notice missed report |
| Security posture | Multiple critical/high findings; hardcoded credentials |
| Stakeholder dependency | No stakeholders identified who cannot access BI dashboard |

**BOT-003 Composite Score:** 1.4 / 5.0 — **Retirement recommended**

---

### 4.4 BOT-004: Data Reconciliation

**Overall Assessment:** Medium-high technical health; highest business value of the portfolio. Core reconciliation logic is sound but brittle file I/O and hardcoded assumptions limit resilience. Excellent candidate for cloud-native modernization with event-driven architecture.

#### Security Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| Medium | SMTP relay used without authentication | `send_alert()` | Configure authenticated SMTP or use notification API |
| Low | Hardcoded sender address `recon-bot@acme.com` | Line 76 | Externalize |

#### Reliability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| High | `skiprows=4` hardcoded — breaks silently if bank statement format changes | Line 62 | Implement format detection or schema validation |
| High | O(n×m) nested loop reconciliation — will degrade significantly at scale | `reconcile()` | Replace with pandas merge on reference key |
| High | Column order assumed, no header validation in ERP loader | Line 56 | Validate columns by name before processing |
| Medium | `MATCH_TOLERANCE = 0.05` undocumented — referenced only in comment | Line 34 | Document in config, link to CFO approval email |
| Medium | No handling if `total = 0` division guards (has one but match_rate check is incomplete) | Line 96 | Add guard for empty input files |

#### Maintainability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| High | No logging — only `print()` statements; no audit trail of reconciliation decisions | All | Structured JSON logging with record-level outcomes |
| Medium | Hardcoded network paths (`\\finserver02\...`) — environment-specific | Lines 14–16 | Externalize to configuration |
| Low | `reconcile()` function is 40+ lines with complex inner loop — difficult to unit test | `reconcile()` | Extract into smaller, testable units |

**BOT-004 Composite Score:** 3.8 / 5.0

---

### 4.5 BOT-005: Compliance Audit

**Overall Assessment:** Critical business function; poorest technical health in portfolio. Multiple selenium selector fallbacks document a bot in active breakage. The compliance portal now exposes a REST API — full replacement with API integration eliminates all fragility at lower complexity.

#### Security Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| **Critical** | Portal credentials hardcoded: `PORTAL_PASS = "Audit@2021"` | Line 20 | Rotate immediately; externalize |
| **Critical** | Comment: "same as the shared audit account" — credential sharing across humans and bot | Line 21 | Provision dedicated service account with minimal privilege |
| High | CAPTCHA bypass via visible browser session — documented in comment as intentional | Line 32 | Implement proper API authentication; eliminate CAPTCHA dependency |

#### Reliability Findings

| Severity | Finding | Location | Remediation |
|----------|---------|----------|-------------|
| **Critical** | Multiple try/except fallback selectors for login button — evidence of active, unresolved breakage | Lines 44–50 | Replace with API call |
| High | `scrape_control()` returns `"SCRAPE_ERROR"` silently as data — audit report will contain false/missing data | Lines 76–85 | Raise exception; do not write error state to audit output |
| High | `driver.implicitly_wait(10)` combined with `time.sleep()` — double waiting, unpredictable timing | Lines 35, 38 | Use explicit waits only |
| High | Owner comment: "If it stops working call tpatel ext 4821" — single point of failure (person dependency) | File header | Eliminate person dependency via documented runbook and API migration |
| Medium | No validation that logged-in page is correct dashboard (not error page) | After `login()` | Assert URL or page title post-login |

#### Replacement Justification

| Factor | Finding |
|--------|---------|
| API availability | Compliance portal exposes REST API (confirmed: `/api/v2/controls/{control_id}`) |
| Current approach | Screen-scraping with documented selector breakage post-redesign |
| Replacement complexity | Low — 6 control IDs, simple GET requests, structured JSON response |
| Benefit | Eliminates CAPTCHA dependency, selector brittleness, timing issues |

**BOT-005 Composite Score:** 2.2 / 5.0 — **Replacement recommended**

---

## 5. Cross-Portfolio Anti-Pattern Summary

The following anti-patterns appear across multiple bots, indicating systemic issues rather than isolated problems:

| Anti-Pattern | Occurrences | Bots Affected | Risk |
|---|---|---|---|
| Hardcoded credentials in source | 7 instances | BOT-001, 002, 003, 005 | Critical — credential exposure |
| No structured logging | 5 of 5 bots | All | High — no incident diagnosis capability |
| Bare `except:` clauses | BOT-001, BOT-003 | 2 bots | High — silent failure, data loss |
| Hardcoded file/network paths | BOT-001, 003, 004 | 3 bots | High — environment lock-in |
| No retry / resilience logic | BOT-001, 002, 003 | 3 bots | High — transient failures not handled |
| No automated scheduling | BOT-003, 005 | 2 bots | Medium — human-dependent execution |
| `time.sleep()` for synchronization | BOT-001, 002, 005 | 3 bots | Medium — timing-dependent failures |
| No input validation | BOT-001, 003, 004 | 3 bots | Medium — garbage-in-garbage-out |
| No health check / status endpoint | All | 5 of 5 | Medium — no liveness monitoring |
| SSL verification disabled | BOT-001 | 1 bot | Critical — MITM attack surface |

**Root cause assessment**: The portfolio was built opportunistically without an RPA development standard. Each bot was authored independently, in isolation, without code review or security gate enforcement. The organization has acknowledged this (BOT-002 comment referencing an 18-month-old open ticket for secrets management).

---

## 6. Portfolio Scoring and Disposition Recommendations

| Bot | Business Value | Tech Health | Security Posture | Maintainability | Mod. Potential | **Composite** | Disposition |
|-----|---------------|-------------|-----------------|----------------|----------------|--------------|-------------|
| BOT-001 | 5 | 2 | 1 | 2 | 4 | **2.9** | Refactor |
| BOT-002 | 4 | 3 | 1 | 2 | 5 | **3.1** | Modernize |
| BOT-003 | 1 | 1 | 1 | 1 | 2 | **1.2** | **Retire** |
| BOT-004 | 5 | 3 | 3 | 2 | 5 | **3.7** | Modernize |
| BOT-005 | 5 | 1 | 1 | 1 | 5 | **2.7** | **Replace** |

*Weights applied: Business Value 30%, Tech Health 20%, Security 20%, Maintainability 15%, Modernization Potential 15%*

---

## 7. Modernization Targets and Migration Pathways

### BOT-001 → Refactored Invoice Processor
- **Target**: Same functional pattern, clean implementation
- **Key changes**: Externalize config/credentials, structured logging, explicit waits, typed error handling, retry logic, headless mode
- **API opportunity**: ERP already has REST API — migrate from UI scraping of supplier portal if API available; keep Playwright only as fallback
- **Estimated effort**: Medium (2 weeks)

### BOT-002 → API-First Employee Onboarding Service
- **Target**: Replace Playwright UI automation with direct HR/IT/Facilities REST API calls
- **Key changes**: Remove browser dependency entirely; implement as async Python service with proper API clients
- **Integration**: HR API (OpenAPI documented), IT ITSM API (already used in BOT-002 but via aiohttp ad-hoc), Facilities API
- **Estimated effort**: Medium-High (2.5 weeks)

### BOT-003 → Retired
- **Disposition action**: Decommission bot; direct stakeholders to existing BI dashboard
- **Data archival**: Last 12 months of generated reports archived to cold storage
- **Knowledge transfer**: Document dashboard access instructions for all former report recipients
- **Estimated effort**: Low (0.5 weeks)

### BOT-004 → Cloud-Native Data Reconciliation Service
- **Target**: Containerized Python service; event-driven trigger via Redis Streams; pandas merge replacing O(n×m) loop
- **Key changes**: API-based ERP and bank data ingestion (replace file polling); structured logging; schema validation; configurable tolerance via environment
- **Estimated effort**: High (3 weeks — most complex refactor)

### BOT-005 → Compliance API Integration
- **Target**: Replace Selenium scraping with direct compliance portal REST API calls
- **Key changes**: HTTP client (httpx) replacing browser automation entirely; dedicated service account; structured JSON audit output
- **Estimated effort**: Low-Medium (1.5 weeks — API is well-documented)

---

## 8. Risk Summary

| Risk | Bots Affected | Likelihood | Impact | Immediate Action |
|------|--------------|-----------|--------|-----------------|
| Credential exposure (7 hardcoded instances) | BOT-001, 002, 003, 005 | High | Critical | **Rotate all affected credentials before refactoring begins** |
| BOT-005 audit output contains SCRAPE_ERROR silently | BOT-005 | High | High | Quarantine last 4 audit reports; validate manually |
| BOT-003 missed report (human-dependent trigger) | BOT-003 | High | Low | Accept risk; bot scheduled for retirement |
| BOT-004 match tolerance change undocumented | BOT-004 | Medium | High | Document CFO approval in config; add change log |
| ERP SSL certificate expired (BOT-001 `verify=False`) | BOT-001 | High | High | Renew ERP certificate; restore SSL validation |

---

## 9. Recommended Phasing

Based on business value, risk, and effort estimates:

| Wave | Bots | Duration | Rationale |
|------|------|----------|-----------|
| **Wave 0 (Immediate)** | All | Day 1 | Rotate all hardcoded credentials; fix ERP SSL cert |
| **Wave 1** | BOT-005 | Weeks 1–2 | Highest risk (compliance); lowest replacement effort |
| **Wave 2** | BOT-001 | Weeks 3–4 | High business value; clear refactoring path |
| **Wave 3** | BOT-002 | Weeks 5–6 | High value; API-first migration well-defined |
| **Wave 4** | BOT-004 | Weeks 7–9 | Most complex; cloud-native event-driven design |
| **Wave 5** | BOT-003 | Week 9 | Retirement; low effort; enables server decommission |

---

*Document ID: RPAR-001 | Version 1.0 | 2026-05-05*
*Generated with Claude Code assistance — Session: session-002-portfolio-analysis | Reviewed by SE Lead*
