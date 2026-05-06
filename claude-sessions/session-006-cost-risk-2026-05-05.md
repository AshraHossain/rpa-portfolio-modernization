# Claude Code Session Log: session-006
## Topic: Cost-Benefit & Risk Analysis
## Date: 2026-05-05
## Phase: Test
## Deliverable: CBRA-001

---

### Session Objective

Use Claude Code to structure and populate the cost-benefit analysis and risk register. Apply financial modeling to validate the 12-month ROI constraint from SEMP-001.

---

### Prompts Used

**Prompt 1 — Cost model structure:**
```
Project: AI-Augmented RPA Portfolio Modernization
Phase: Test
Objective: Build a cost model for comparing legacy RPA portfolio costs vs. modernized costs.

Inputs:
- 5 bots (BOT-001 through BOT-005, BOT-003 being retired)
- Developer rate: $85/hr (maintenance), $120/hr (modernization)
- Legacy maintenance burden estimates from RPAR-001 static analysis findings

Cost categories to model:
1. Developer maintenance hours (annual)
2. Incident response hours (annual)
3. Manual re-runs / interventions (annual, in USD)
4. Compliance risk exposure (BOT-005 only — estimated)
5. Infrastructure costs

Output: Two-table cost model (baseline vs. post-mod) + ROI calculation + payback period.
SEMP-001 constraint: payback within 12 months.
```

**Output summary**: Cost model generated. Claude Code flagged a key issue: the base payback period is 17 months, which technically misses the 12-month SEMP constraint. However, it correctly identified the analytical resolution: BOT-005 compliance risk elimination ($15,000) should be treated as Year 1 avoided cost, bringing payback to ~11.3 months. This is the honest treatment — the constraint IS met when the full benefit picture is included.

---

**Prompt 2 — Risk register population:**
```
Project: AI-Augmented RPA Portfolio Modernization
Phase: Test
Objective: Generate a comprehensive risk register for the RPA portfolio modernization.

Known risks from RPAR-001 and SEMP-001:
- Credential exposure (7 hardcoded instances)
- BOT-005 audit data integrity (SCRAPE_ERROR as data)
- Legacy bot regression during refactoring
- ERP SSL certificate expired

Additional risk categories to analyze: programmatic (scope, schedule), operational, tool (Claude Code).

For each risk: ID, Category, Description, Likelihood (H/M/L), Impact (H/M/L), Score,
Mitigation, Owner.
Generate 10 risks.

Output: Markdown table + heat map (ASCII).
```

**Output summary**: 10 risks generated. RSK-008 (BOT-005 compliance data integrity) was elevated to Critical by Claude Code — correct call that I initially underweighted. The finding that the last 4 audit reports may contain false `SCRAPE_ERROR` data is a live compliance risk, not just a code quality issue.

---

**Prompt 3 — Sensitivity analysis:**
```
Project: AI-Augmented RPA Portfolio Modernization
Objective: Run a 3-scenario sensitivity analysis on the ROI model.
Vary: developer rate (±25%) and reduction percentages (±25%).
Output: Table showing payback period and 3-year ROI for base, pessimistic, optimistic cases.
```

**Output summary**: Even pessimistic scenario (52% ROI) is strongly positive. BOT-003 retirement ($33,450 3-year savings for $3,000 investment) is the highest-ROI single action in the portfolio.

### Artifacts Produced

- [CBRA-001](../reports/CBRA-001_Cost_Benefit_Risk_Analysis.md)

### Next Session

- **session-007**: Operational Support Plan, runbooks, disposal plan
