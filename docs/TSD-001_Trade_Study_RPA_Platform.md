# TSD-001: Trade Study — RPA Platform Selection
## AI-Augmented RPA Portfolio Modernization

| Field | Value |
|-------|-------|
| **Document ID** | TSD-001 |
| **Version** | 1.0 | **Date** | 2026-05-05 |
| **Decision** | Python 3.11 + httpx/Playwright |
| **Session Log** | claude-sessions/session-003-architecture-2026-05-05.md |

---

## 1. Study Objective

Select the RPA runtime platform for the modernized portfolio, balancing cost, technical capability, maintainability, and alignment with the portfolio's API-first modernization direction.

## 2. Alternatives Evaluated

| ID | Alternative | Description |
|----|-------------|-------------|
| ALT-A | UiPath Community/Enterprise | Commercial low-code RPA platform |
| ALT-B | Automation Anywhere Cloud | SaaS-based commercial RPA |
| ALT-C | Blue Prism | Enterprise RPA, on-prem focus |
| ALT-D | Python 3.11 + httpx + Playwright | Open-source code-based automation |

## 3. Evaluation Criteria and Weights

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| Total Cost of Ownership (3-year) | 25% | ROI constraint from SEMP-001 |
| API integration capability | 20% | API-first modernization target |
| Testability and CI/CD compatibility | 20% | V&V rigor requirement |
| Developer skill availability | 15% | Existing team profile |
| Observability / monitoring | 10% | SYS-REQ-004 monitoring requirement |
| Vendor lock-in risk | 10% | Strategic flexibility |

## 4. Scoring (1–5, 5 = best)

| Criterion | Weight | ALT-A UiPath | ALT-B AA Cloud | ALT-C Blue Prism | ALT-D Python |
|-----------|--------|-------------|----------------|-----------------|-------------|
| TCO (3-year) | 25% | 2 | 1 | 1 | 5 |
| API integration | 20% | 3 | 3 | 3 | 5 |
| Testability/CI/CD | 20% | 2 | 2 | 2 | 5 |
| Skill availability | 15% | 3 | 3 | 2 | 5 |
| Observability | 10% | 3 | 3 | 2 | 4 |
| Vendor lock-in | 10% | 2 | 1 | 2 | 5 |
| **Weighted Score** | | **2.45** | **2.20** | **2.05** | **4.90** |

## 5. Cost Analysis

| Platform | Year 1 | Year 2 | Year 3 | 3-Year Total |
|----------|--------|--------|--------|-------------|
| UiPath Enterprise (5 robots) | $37,500 | $37,500 | $37,500 | $112,500 |
| Automation Anywhere Cloud | $45,000 | $45,000 | $45,000 | $135,000 |
| Blue Prism (5 licenses) | $50,000 | $50,000 | $50,000 | $150,000 |
| Python (open-source) | $0 | $0 | $0 | $0 |

## 6. Decision: ALT-D — Python 3.11

**Rationale**: Python scores 4.90/5.00 — highest by large margin. Zero license cost eliminates the primary financial risk. The existing portfolio is already Python-based, meaning zero skill ramp. Full testability enables the rigorous V&V program required by VVP-001. API-first integration is a first-class Python capability.

**See**: ADR-001 in SDD-001 Section 8.
