# Change Log
## AI-Augmented RPA Portfolio Modernization

All significant changes to baselined documents are recorded here per SEMP-001 Section 12.3.

---

## Format

```
### [DATE] CHANGE-NNN — Document ID: Brief description
**Change type**: Addition | Modification | Removal
**Requested by**: [Role]
**Impact assessment**: [Which downstream deliverables are affected]
**Approved by**: SE Lead
**Summary**: [What changed and why]
```

---

## v1.0 — Initial Baseline (2026-05-05)

All documents baselined at project inception. See phase gate tags in git:
- `phase/concept-complete` — SEMP-001, RPAR-001 baselined
- `phase/design-complete` — SDD-001, TSD-001/2/3, ICD-001/2/3/4/5 baselined
- `phase/fabrication-complete` — CODE-001, CI/CD baselined
- `phase/test-complete` — VVP-001, CBRA-001 baselined
- `phase/operation-complete` — OSP-001, DDP-001 baselined

---

## Post-Baseline Changes

### [2026-05-06] CHANGE-001 — ci-cd/prometheus.yml, ci-cd/alertmanager.yml: Fix monitoring stack config schema errors
**Change type**: Modification
**Requested by**: SE Lead (found during local stack stand-up)
**Impact assessment**: OSP-001 (monitoring stack must be operable); no other deliverables affected.
**Approved by**: SE Lead
**Summary**: Prometheus 2.51 and the installed Alertmanager version rejected the baselined configs. `prometheus.yml` had `labels:` at the job level instead of nested under `static_configs:` (invalid field). `alertmanager.yml` used `subject`/`body` fields in `email_configs` (not supported by `config.plain`) and old `match:` block syntax instead of `matchers:` lists. Fixed both files; all 5 stack containers (postgres, redis, prometheus, grafana, alertmanager) verified healthy after fix. See commit `f93d2c8`.

---

## Pending Change Requests

| ID | Document | Description | Status |
|----|----------|-------------|--------|
| — | ICD-003 | Confirm compliance portal API base path (`/api/v2/`) with portal admin before production deployment | Open |
| — | CBRA-001 | Re-run ROI model with actual developer rate once HR confirms billing rate for project | Open |
| — | OSP-001 | Add Slack webhook integration to Alert Manager once ENH-001 is implemented | Planned |
