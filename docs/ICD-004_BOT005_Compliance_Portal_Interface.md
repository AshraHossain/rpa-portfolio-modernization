# ICD-004: Interface Control Document
## BOT-005 ↔ Compliance Portal REST API

| Field | Value |
|-------|-------|
| **Document ID** | ICD-004 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Consumer** | BOT-005 Compliance Auditor |

---

## 1. Authentication

- **Method**: API Key in request header
- **Header**: `X-Compliance-API-Key: {COMPLIANCE_PORTAL_API_KEY}` (env var)
- **Service account**: Dedicated bot service account `svc-compliance-bot` (not shared human account)
- **Permissions**: `controls:read` only (principle of least privilege)

---

## 2. Endpoints Used

| Operation | Method | Path | Response |
|-----------|--------|------|----------|
| Get control status | GET | `/api/v2/controls/{control_id}` | `200 { control: {...} }` |
| List all active controls | GET | `/api/v2/controls?status=active` | `200 { controls: [...] }` |

---

## 3. Control Response Schema

```json
{
  "control_id": "ACCESS_CTRL_001",
  "name": "User Access Review",
  "status": "COMPLIANT",
  "last_tested": "2026-04-15",
  "owner": "security-team@acme.com",
  "evidence": {
    "type": "document",
    "ref": "DOC-2026-Q1-UAR",
    "url": "https://compliance-portal.acme.com/evidence/DOC-2026-Q1-UAR"
  },
  "next_review": "2026-07-15",
  "framework": "SOC2-CC6.1"
}
```

---

## 4. Required Controls

BOT-005 audits exactly these 6 control IDs (configured via `COMPLIANCE_CONTROL_IDS` env var, comma-separated):

```
ACCESS_CTRL_001, ACCESS_CTRL_002, DATA_ENC_001, INCIDENT_001, PATCH_MGMT_001, VENDOR_001
```

---

## 5. Error Handling

| Status | Bot Action |
|--------|-----------|
| 200 | Record control data |
| 404 | Log as `CONTROL_NOT_FOUND`; mark run as `partial`; alert operations |
| 401/403 | Raise `AuthError`; abort run; alert immediately (possible key rotation needed) |
| 5xx | Retry 3× with backoff; if all fail, mark control as `API_ERROR`; do NOT write to audit CSV; alert |

**Critical rule**: BOT-005 SHALL NOT write `API_ERROR` or `CONTROL_NOT_FOUND` as data values to the audit CSV output. These conditions SHALL raise exceptions that cause the audit run to be flagged incomplete. An incomplete audit CSV is safer than a CSV with false status data. (This corrects the legacy behavior identified in RPAR-001.)

---

## 6. Audit Output Schema

BOT-005 writes two outputs:

**CSV file** (`audit_trail_YYYYMMDD.csv`):
```
control_id,name,status,last_tested,owner,evidence_ref,framework,audited_at,run_id
ACCESS_CTRL_001,User Access Review,COMPLIANT,2026-04-15,security-team@acme.com,DOC-2026-Q1-UAR,SOC2-CC6.1,2026-05-05T14:00:00Z,uuid
```

**Database record** (table: `compliance_results`): Same fields persisted to PostgreSQL for dashboard and historical trend tracking.
