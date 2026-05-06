# AI-Augmented RPA Portfolio Refactoring & Lifecycle Systems Engineering

**Project:** Intelligent RPA Portfolio Modernization via Claude Code-Driven Systems Engineering  
**Context:** Lockheed Martin Systems Engineering Role — Portfolio Project  
**Primary Tool:** Claude Code  
**Lifecycle Standard:** INCOSE SE Handbook v5 / IEEE 15288-2023

---

## What This Project Demonstrates

A full-lifecycle systems engineering project applying Claude Code as the primary technical orchestration tool to assess, refactor, and validate a portfolio of 5 legacy RPA bots.

| Metric | Value |
|--------|-------|
| Lifecycle phases covered | 8 / 8 (Concept → Disposal) |
| Formal deliverables | 10 |
| Claude Code session logs | 7 |
| Legacy bots analyzed | 5 |
| Bots refactored/replaced | 4 (1 retired) |
| Hardcoded credentials eliminated | 7 → 0 |
| Annual cost reduction | $88K → $13K (85%) |
| 3-year ROI | 107% |

---

## Quick Start — Running the Stack

### Prerequisites
- Docker Desktop (with Compose V2)
- Python 3.11+ (for running tests locally)
- Git

### 1. Clone and configure

```bash
git clone <repo-url>
cd rpa-portfolio-modernization

# Copy env examples and fill in values (or use the stub values for local testing)
cp portfolio/bots/bot-001-invoice-processor/.env.example portfolio/bots/bot-001-invoice-processor/.env
cp portfolio/bots/bot-002-employee-onboarding/.env.example portfolio/bots/bot-002-employee-onboarding/.env
cp portfolio/bots/bot-004-data-reconciliation/.env.example portfolio/bots/bot-004-data-reconciliation/.env
cp portfolio/bots/bot-005-compliance-audit/.env.example portfolio/bots/bot-005-compliance-audit/.env
```

### 2. Start infrastructure (postgres + redis + monitoring)

```bash
cd ci-cd
docker compose up -d postgres redis prometheus grafana alertmanager
```

### 3. Verify infrastructure health

```bash
docker compose ps
# All services should show "healthy"

# Grafana: http://localhost:3000  (admin / see GRAFANA_ADMIN_PASSWORD in .env)
# Prometheus: http://localhost:9090
# Alert Manager: http://localhost:9093
```

### 4. Start a bot

```bash
docker compose up -d bot-001
curl http://localhost:8001/health
# {"status": "ok", "bot_id": "BOT-001", "version": "2.0.0", ...}

curl http://localhost:8001/metrics
# Prometheus text format metrics
```

### 5. Trigger a bot run

```bash
curl -X POST http://localhost:8001/run
# {"run_id": "uuid", "status": "accepted"}

curl http://localhost:8001/status/<run_id>
# {"status": "complete", "outcome": "success", ...}
```

### 6. Run the test suite

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov httpx

# Run all unit tests
pytest vv/test-cases/ -v

# Run with coverage
pytest vv/test-cases/ --cov=portfolio --cov-report=term-missing
```

### 7. Run security scan

```bash
pip install bandit pip-audit
bandit -r portfolio/bots/bot-001-invoice-processor/refactored/ portfolio/shared/ -ll
pip-audit -r portfolio/bots/bot-001-invoice-processor/requirements.txt
```

---

## Project Structure

```
rpa-portfolio-modernization/
├── .github/workflows/ci.yml        # GitHub Actions: security → test → Docker build
├── docs/                           # All SE deliverables
│   ├── SEMP-001_*.md               # Systems Engineering Management Plan
│   ├── SDD-001_*.md                # System Architecture Document
│   ├── TSD-001/2/3_*.md            # Trade Study Reports
│   ├── ICD-001/2/3/4/5_*.md        # Interface Control Documents
│   ├── OSP-001_*.md                # Operational Support Plan + runbooks
│   ├── DDP-001_*.md                # Decommissioning & Disposal Plan
│   └── change-log.md               # Post-baseline change tracking
├── portfolio/
│   ├── shared/                     # Shared library: logger, http_client, metrics, bot_server
│   └── bots/
│       ├── bot-001-invoice-processor/
│       │   ├── invoice_processor.py      # Legacy code (intentional anti-patterns)
│       │   └── refactored/               # Clean implementation
│       ├── bot-002-employee-onboarding/  # API-first onboarding service
│       ├── bot-003-report-generator/     # Retired + disposal script
│       ├── bot-004-data-reconciliation/  # Cloud-native + event-driven
│       └── bot-005-compliance-audit/     # REST API replacement for Selenium
├── ci-cd/
│   ├── docker-compose.yml          # Full stack: bots + postgres + redis + monitoring
│   ├── init-db.sql                 # PostgreSQL schema
│   └── prometheus/                 # Prometheus + Alert Manager configs
├── vv/
│   ├── VVP-001_*.md                # V&V Master Plan (6 levels)
│   ├── RTM.md                      # Requirements Traceability Matrix
│   ├── test-cases/                 # 22 pytest unit tests
│   └── scripts/locustfile.py       # Performance tests
├── reports/
│   ├── RPAR-001_*.md               # Portfolio Assessment (Claude Code static analysis)
│   └── CBRA-001_*.md               # Cost-Benefit & Risk Analysis
├── claude-sessions/                # 7 Claude Code session logs (deliverable #9)
├── monitoring/                     # Grafana dashboard specification
├── presentation/EXEC-001_*.md      # Executive Presentation (10 slides)
└── pyproject.toml                  # pytest + coverage + bandit configuration
```

---

## Deliverables Index

| # | Deliverable | Document ID | File |
|---|-------------|-------------|------|
| 1 | Systems Engineering Management Plan | SEMP-001 | `docs/SEMP-001_*.md` |
| 2 | RPA Portfolio Assessment Report | RPAR-001 | `reports/RPAR-001_*.md` |
| 3 | Refactored RPA Codebase | CODE-001 | `portfolio/bots/*/refactored/` |
| 4 | System Architecture Document | SDD-001 | `docs/SDD-001_*.md` |
| 5 | V&V Master Plan & Automated Test Suite | VVP-001 | `vv/VVP-001_*.md`, `vv/test-cases/` |
| 6 | Cost-Benefit & Risk Analysis | CBRA-001 | `reports/CBRA-001_*.md` |
| 7 | Operational Support Plan | OSP-001 | `docs/OSP-001_*.md` |
| 8 | Decommissioning & Disposal Plan | DDP-001 | `docs/DDP-001_*.md` |
| 9 | Claude Code Session Logs | CCL-001 | `claude-sessions/session-00*.md` |
| 10 | Executive Presentation | EXEC-001 | `presentation/EXEC-001_*.md` |

## Evaluation Criteria Alignment

| Criterion | Weight | Evidence |
|-----------|--------|---------|
| Lifecycle coverage | 20% | 8 phases × deliverables table in SEMP-001 §4; all phase gate tags in git |
| **Claude Code depth** | **25%** | **7 session logs; every artifact CC-assisted; prompt → output → review chain documented** |
| Architecture & integration rigor | 20% | SDD-001: 4 ADRs, 5 ICDs, 3 trade studies, 4 integration patterns |
| V&V, cost, and risk quality | 20% | VVP-001: 6 V&V levels, full RTM; CBRA-001: 10-risk register, ROI model, sensitivity analysis |
| Documentation clarity | 15% | Standardized doc IDs; cross-document traceability; this README |
