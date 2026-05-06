# TSD-003: Trade Study — Integration Pattern (API vs UI Automation)
## AI-Augmented RPA Portfolio Modernization

| Field | Value |
|-------|-------|
| **Document ID** | TSD-003 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Decision** | API-first; UI automation only as documented fallback |

---

## 1. Study Objective

Determine the primary integration pattern for each bot: direct REST API calls vs. UI (browser) automation.

## 2. Alternatives

| ID | Alternative |
|----|-------------|
| ALT-A | UI Automation (Playwright/Selenium) for all bots |
| ALT-B | REST API for all bots (where available) |
| ALT-C | Hybrid: API where available, UI as documented fallback |

## 3. Criteria and Weights

| Criterion | Weight |
|-----------|--------|
| Reliability / brittleness | 30% |
| Maintenance burden | 25% |
| Implementation speed | 15% |
| Testability | 20% |
| Security (credential handling) | 10% |

## 4. Scoring

| Criterion | Weight | ALT-A UI Only | ALT-B API Only | ALT-C Hybrid |
|-----------|--------|--------------|----------------|-------------|
| Reliability | 30% | 1 | 5 | 4 |
| Maintenance | 25% | 1 | 5 | 4 |
| Implementation speed | 15% | 3 | 4 | 3 |
| Testability | 20% | 2 | 5 | 4 |
| Security | 10% | 2 | 4 | 4 |
| **Weighted Score** | | **1.55** | **4.75** | **3.85** |

## 5. API Availability Assessment per Bot

| Bot | External System | API Available? | Evidence |
|-----|----------------|---------------|---------|
| BOT-001 | Supplier Portal | Yes | REST API documented in portal developer guide |
| BOT-001 | ERP | Yes | Internal REST API used by other integrations |
| BOT-002 | HR System | Yes | OpenAPI spec available on internal developer portal |
| BOT-002 | IT ITSM | Yes | Already called via aiohttp in legacy bot |
| BOT-002 | Facilities | Yes | REST API confirmed by facilities team |
| BOT-004 | ERP GL | Yes | Same ERP API as BOT-001 |
| BOT-004 | Bank | Partial | Bank provides SFTP CSV export; no REST API |
| BOT-005 | Compliance Portal | Yes | `/api/v2/controls/{id}` confirmed in portal redesign docs |

## 6. Decision: ALT-B — API-first with documented hybrid fallback for BOT-001

**Rationale**: All target systems have REST APIs. ALT-B scores 4.75 vs 3.85 for hybrid. BOT-001 retains a Playwright fallback (documented in ICD-001) only for edge cases where the supplier portal API is unavailable — this is explicitly conditional and logged. BOT-004 bank integration uses SFTP file transfer (the bank does not offer REST) — this is an API-equivalent structured interface, not UI scraping.
