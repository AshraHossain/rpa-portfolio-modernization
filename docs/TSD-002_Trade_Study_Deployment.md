# TSD-002: Trade Study — Deployment Architecture
## AI-Augmented RPA Portfolio Modernization

| Field | Value |
|-------|-------|
| **Document ID** | TSD-002 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Decision** | Docker Compose (local/on-prem) |

---

## 1. Alternatives Evaluated

| ID | Alternative |
|----|-------------|
| ALT-A | Bare-metal / VM (no containers) |
| ALT-B | Docker Compose |
| ALT-C | Kubernetes (self-managed) |
| ALT-D | Managed cloud (AWS ECS / Azure ACI) |

## 2. Criteria and Weights

| Criterion | Weight |
|-----------|--------|
| Operational complexity | 25% |
| Environment reproducibility | 25% |
| Cost (portfolio project) | 20% |
| Rollback capability | 15% |
| Production upgrade path | 15% |

## 3. Scoring

| Criterion | Weight | ALT-A Bare Metal | ALT-B Compose | ALT-C K8s | ALT-D Cloud |
|-----------|--------|-----------------|---------------|-----------|-------------|
| Operational complexity | 25% | 4 | 5 | 2 | 3 |
| Reproducibility | 25% | 1 | 5 | 5 | 5 |
| Cost | 20% | 3 | 5 | 3 | 2 |
| Rollback | 15% | 1 | 4 | 5 | 4 |
| Production path | 15% | 1 | 4 | 5 | 4 |
| **Weighted Score** | | **2.20** | **4.70** | **3.85** | **3.55** |

## 4. Decision: ALT-B — Docker Compose

**Rationale**: Highest score (4.70). Provides environment reproducibility and image-based rollback at zero operational complexity cost. Dockerfiles produced here are directly portable to Kubernetes or ECS if production scale requires it — no rework needed. See ADR-003 in SDD-001.
