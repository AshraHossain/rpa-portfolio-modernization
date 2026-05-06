# ICD-003: Interface Control Document
## BOT-004 ↔ ERP GL API & Bank Data

| Field | Value |
|-------|-------|
| **Document ID** | ICD-003 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Consumer** | BOT-004 Data Reconciliation Service |

---

## 1. ERP General Ledger API

### 1.1 Authentication
- **Method**: OAuth2 Client Credentials (shared OAuth server with BOT-001)
- **Credentials**: `ERP_CLIENT_ID`, `ERP_CLIENT_SECRET` (env vars)
- **Scope**: `gl:read`

### 1.2 Endpoints

| Operation | Method | Path | Params | Response |
|-----------|--------|------|--------|----------|
| Fetch GL entries for period | GET | `/api/v1/gl/entries` | `date_from`, `date_to`, `limit`, `offset` | `200 { entries: [...], total: N }` |

### 1.3 GL Entry Schema

```json
{
  "transaction_id": "TXN-2026-001",
  "gl_account": "5000",
  "debit": 12500.00,
  "credit": null,
  "posting_date": "2026-04-30",
  "reference": "REF-ABC-001",
  "description": "Supplier payment - Acme Supplies"
}
```

### 1.4 Pagination
BOT-004 SHALL paginate using `offset`/`limit=500` and collect all pages before reconciling. Total pages = `ceil(total / 500)`.

---

## 2. Bank Data Interface

### 2.1 Protocol
Bank does not offer a REST API. Data is delivered via **SFTP pull**: BOT-004 connects to bank SFTP server and downloads the latest statement file.

- **SFTP host**: `{BANK_SFTP_HOST}` (env var)
- **Auth**: SSH private key (`BANK_SFTP_KEY_PATH` env var — key mounted as Docker secret)
- **Remote path**: `/outbound/statements/`
- **File pattern**: `stmt_YYYYMMDD.csv`
- **BOT-004 action**: Download latest file; validate row count > 0; proceed

### 2.2 Bank CSV Schema

```
date,description,debit,credit,balance,reference_no
04/30/2026,Payment - Acme Supplies,12500.00,,98432.10,REF-ABC-001
```

**Schema validation rules**:
- Header row must exactly match expected column names (case-sensitive)
- `date` must parse as MM/DD/YYYY
- `debit` and `credit` are mutually exclusive per row (one must be empty)
- `reference_no` must be non-null for reconciliation

### 2.3 Match Tolerance Configuration

| Parameter | Env Var | Default | Description |
|-----------|---------|---------|-------------|
| Match tolerance | `RECON_MATCH_TOLERANCE` | `0.05` | Max absolute delta (USD) to consider a match |
| Require reference | `RECON_REQUIRE_REFERENCE` | `true` | If true, rows without reference_no go to unmatched bucket |

The tolerance value is configurable (no longer a magic constant). Changes require documented approval in `docs/change-log.md`.
